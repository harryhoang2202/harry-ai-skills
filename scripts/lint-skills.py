#!/usr/bin/env python3
from pathlib import Path
import re
import sys
from typing import Optional


ROOT = Path(__file__).resolve().parents[1]
CANONICAL_ROOT = ROOT / ".ai_docs" / "skills"
INSTALLED_ROOT = ROOT / ".codex" / "skills"
MANIFEST = CANONICAL_ROOT / "manifest.yaml"


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def parse_manifest_names(text: str, section: str) -> set[str]:
    names: set[str] = set()
    in_section = False
    for line in text.splitlines():
        if re.match(r"^[a-zA-Z_-]+:", line):
            in_section = line.strip() == f"{section}:"
            continue
        if in_section:
            match = re.match(r"\s*-\s+name:\s+([a-z0-9-]+)\s*$", line)
            if match:
                names.add(match.group(1))
    return names


def parse_manifest_entries(text: str, section: str) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    in_section = False
    current_name: Optional[str] = None
    for line in text.splitlines():
        if re.match(r"^[a-zA-Z_-]+:", line):
            in_section = line.strip() == f"{section}:"
            current_name = None
            continue
        if not in_section:
            continue
        name_match = re.match(r"\s*-\s+name:\s+([a-z0-9-]+)\s*$", line)
        if name_match:
            current_name = name_match.group(1)
            continue
        path_match = re.match(r"\s+path:\s+(.+?)\s*$", line)
        if path_match and current_name:
            entries.append((current_name, path_match.group(1)))
            current_name = None
    return entries


def skill_files() -> list[Path]:
    return sorted(CANONICAL_ROOT.glob("*/*/SKILL.md"))


def frontmatter_block(text: str) -> Optional[str]:
    match = re.match(r"^(---\n.*?\n---)", text, re.S)
    if not match:
        return None
    return match.group(1)


def check_frontmatter(errors: list[str]) -> None:
    for path in skill_files():
        text = read(path)
        if not text.startswith("---\n"):
            errors.append(f"{rel(path)} missing YAML frontmatter")
            continue
        end = text.find("\n---", 4)
        if end == -1:
            errors.append(f"{rel(path)} has unterminated YAML frontmatter")
            continue
        frontmatter = text[4:end]
        name_match = re.search(r"^name:\s*([a-z0-9-]+)\s*$", frontmatter, re.M)
        if not name_match:
            errors.append(f"{rel(path)} missing name")
        elif name_match.group(1) != path.parent.name:
            errors.append(
                f"{rel(path)} name '{name_match.group(1)}' does not match directory '{path.parent.name}'"
            )
        if not re.search(r"^description:\s*", frontmatter, re.M):
            errors.append(f"{rel(path)} missing description")
        if "Use when" not in frontmatter:
            errors.append(f"{rel(path)} description should include 'Use when'")


def check_markdown_links(errors: list[str]) -> None:
    link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
    for path in sorted(CANONICAL_ROOT.rglob("*.md")):
        text = re.sub(r"```.*?```", "", read(path), flags=re.S)
        for raw_link in link_re.findall(text):
            target = raw_link.strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1]
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                continue
            if target.startswith("#"):
                continue
            target = target.split("#", 1)[0]
            if not target:
                continue
            linked = (path.parent / target).resolve()
            try:
                linked.relative_to(ROOT)
            except ValueError:
                errors.append(f"{rel(path)} links outside repo: {raw_link}")
                continue
            if not linked.exists():
                errors.append(f"{rel(path)} broken link: {raw_link}")


def check_manifest(errors: list[str]) -> None:
    if not MANIFEST.exists():
        errors.append(f"{rel(MANIFEST)} missing")
        return

    text = read(MANIFEST)
    stable_entries = parse_manifest_entries(text, "stable")
    stable = parse_manifest_names(text, "stable")
    experimental = parse_manifest_names(text, "experimental")
    deprecated = parse_manifest_names(text, "deprecated")

    if not stable:
        errors.append(f"{rel(MANIFEST)} has no stable skills")

    source_names = {path.parent.name for path in skill_files()}
    manifest_names = stable | experimental | deprecated
    missing_from_manifest = source_names - manifest_names
    if missing_from_manifest:
        errors.append(
            "source skills missing from manifest: "
            + ", ".join(sorted(missing_from_manifest))
        )

    installed_names = {
        path.parent.name for path in sorted(INSTALLED_ROOT.glob("*/SKILL.md"))
    }
    if installed_names != stable:
        errors.append(
            "installed skills must match manifest stable list; "
            f"extra={sorted(installed_names - stable)} "
            f"missing={sorted(stable - installed_names)}"
        )

    for name in sorted(stable):
        installed = INSTALLED_ROOT / name / "SKILL.md"
        if not installed.exists():
            continue
        installed_text = read(installed)
        match = re.search(r"`(\.ai_docs/skills/[^`]+/SKILL\.md)`", installed_text)
        if not match:
            errors.append(f"{rel(installed)} does not point to canonical source")
            continue
        canonical = ROOT / match.group(1)
        if not canonical.exists():
            errors.append(f"{rel(installed)} points to missing {match.group(1)}")
        elif canonical.parent.name != name:
            errors.append(f"{rel(installed)} points to wrong skill {match.group(1)}")
        else:
            installed_frontmatter = frontmatter_block(installed_text)
            source_frontmatter = frontmatter_block(read(canonical))
            if installed_frontmatter != source_frontmatter:
                errors.append(f"{rel(installed)} frontmatter is stale; run scripts/sync-codex-skill-stubs.py")

    entry_names = {name for name, _ in stable_entries}
    if entry_names != stable:
        errors.append(".ai_docs/skills/manifest.yaml stable entries must include both name and path")


def check_openai_yaml(errors: list[str]) -> None:
    if not MANIFEST.exists():
        return
    entries = parse_manifest_entries(read(MANIFEST), "stable")
    for name, path_value in entries:
        yaml_path = CANONICAL_ROOT / path_value / "agents" / "openai.yaml"
        if not yaml_path.exists():
            errors.append(f"{rel(yaml_path)} missing")
            continue
        text = read(yaml_path)
        if not re.search(r"^interface:\s*$", text, re.M):
            errors.append(f"{rel(yaml_path)} missing interface")
        for key in ("display_name", "short_description", "default_prompt"):
            if not re.search(rf"^\s+{key}:\s+\".+\"\s*$", text, re.M):
                errors.append(f"{rel(yaml_path)} missing quoted interface.{key}")
        short_match = re.search(r'^\s+short_description:\s+"(.+)"\s*$', text, re.M)
        if short_match and not (25 <= len(short_match.group(1)) <= 64):
            errors.append(f"{rel(yaml_path)} short_description must be 25-64 chars")
        prompt_match = re.search(r'^\s+default_prompt:\s+"(.+)"\s*$', text, re.M)
        if prompt_match and f"${name}" not in prompt_match.group(1):
            errors.append(f"{rel(yaml_path)} default_prompt must mention ${name}")

        installed_yaml = INSTALLED_ROOT / name / "agents" / "openai.yaml"
        if not installed_yaml.exists():
            errors.append(f"{rel(installed_yaml)} missing; run scripts/sync-codex-skill-stubs.py")
        elif read(installed_yaml) != text:
            errors.append(f"{rel(installed_yaml)} is stale; run scripts/sync-codex-skill-stubs.py")


def check_banned_text(errors: list[str]) -> None:
    banned = [
        ("setup-matt-pocock-skills", re.compile(r"setup-matt-pocock-skills")),
        ("../../../../docs/skills", re.compile(r"\.\./\.\./\.\./\.\./docs/skills")),
        ("docs/adr/", re.compile(r"(?<!\.ai_)docs/adr/")),
        (
            "docs/architecture-friction.md",
            re.compile(r"(?<!\.ai_)docs/architecture-friction\.md"),
        ),
    ]
    paths = list(CANONICAL_ROOT.rglob("*.md")) + [ROOT / "huong-dan-su-dung-hq-tech-ai-skills.md"]
    for path in paths:
        if not path.exists():
            continue
        text = read(path)
        for label, pattern in banned:
            if pattern.search(text):
                errors.append(f"{rel(path)} contains banned text: {label}")


def main() -> int:
    errors: list[str] = []
    check_frontmatter(errors)
    check_markdown_links(errors)
    check_manifest(errors)
    check_openai_yaml(errors)
    check_banned_text(errors)

    if errors:
        print("Skill lint failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Skill lint passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
