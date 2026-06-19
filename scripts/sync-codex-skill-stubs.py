#!/usr/bin/env python3
from pathlib import Path
import re
import sys
from typing import Optional


ROOT = Path(__file__).resolve().parents[1]
CANONICAL_ROOT = ROOT / ".ai_docs" / "skills"
INSTALLED_ROOT = ROOT / ".codex" / "skills"
MANIFEST = CANONICAL_ROOT / "manifest.yaml"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def parse_stable_entries(text: str) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    in_stable = False
    current_name: Optional[str] = None
    for line in text.splitlines():
        if re.match(r"^[a-zA-Z_-]+:", line):
            if in_stable and current_name:
                raise ValueError(f"manifest entry for {current_name} is missing path")
            in_stable = line.strip() == "stable:"
            current_name = None
            continue
        if not in_stable:
            continue
        name_match = re.match(r"\s*-\s+name:\s+([a-z0-9-]+)\s*$", line)
        if name_match:
            if current_name:
                raise ValueError(f"manifest entry for {current_name} is missing path")
            current_name = name_match.group(1)
            continue
        path_match = re.match(r"\s+path:\s+(.+?)\s*$", line)
        if path_match and current_name:
            entries.append((current_name, path_match.group(1)))
            current_name = None
    if in_stable and current_name:
        raise ValueError(f"manifest entry for {current_name} is missing path")
    return entries


def frontmatter(text: str) -> str:
    match = re.match(r"^(---\n.*?\n---)", text, re.S)
    if not match:
        raise ValueError("missing frontmatter")
    return match.group(1)


def stub_for(source_path: Path) -> str:
    canonical_rel = source_path.relative_to(ROOT)
    return (
        frontmatter(read(source_path))
        + "\n\n"
        + f"## Skill Detail: {canonical_rel}\n\n"
        + f"Read and follow the canonical skill definition at `{canonical_rel}`.\n"
    )


def sync_openai_yaml(source_dir: Path, target_dir: Path) -> None:
    source_yaml = source_dir / "agents" / "openai.yaml"
    if not source_yaml.exists():
        return
    target_agents = target_dir / "agents"
    target_agents.mkdir(parents=True, exist_ok=True)
    target_yaml = target_agents / "openai.yaml"
    target_yaml.write_text(read(source_yaml), encoding="utf-8")


def main() -> int:
    entries = parse_stable_entries(read(MANIFEST))
    if not entries:
        print("No stable skills found in manifest.", file=sys.stderr)
        return 1

    for name, rel_path in entries:
        source = CANONICAL_ROOT / rel_path / "SKILL.md"
        if not source.exists():
            print(f"Missing source for {name}: {source}", file=sys.stderr)
            return 1
        target_dir = INSTALLED_ROOT / name
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / "SKILL.md"
        target.write_text(stub_for(source), encoding="utf-8")
        sync_openai_yaml(source.parent, target_dir)
        print(f"synced {target.relative_to(ROOT)}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
