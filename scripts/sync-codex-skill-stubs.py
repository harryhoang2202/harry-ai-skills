#!/usr/bin/env python3
import argparse
from pathlib import Path
import re
import sys
from typing import Optional


ROOT = Path(__file__).resolve().parents[1]
CANONICAL_ROOT = ROOT / ".ai_docs" / "skills"
INSTALLED_ROOT = ROOT / ".codex" / "skills"
GITHUB_ROOT = ROOT / ".github" / "skills"
MANIFEST = CANONICAL_ROOT / "manifest.yaml"
LIFECYCLES = ("stable", "experimental", "deprecated")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def parse_manifest_entries(text: str, section: str) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    in_section = False
    current_name: Optional[str] = None
    for line in text.splitlines():
        if re.match(r"^[a-zA-Z_-]+:", line):
            if in_section and current_name:
                raise ValueError(f"manifest entry for {current_name} is missing path")
            in_section = line.strip() == f"{section}:"
            current_name = None
            continue
        if not in_section:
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
    if in_section and current_name:
        raise ValueError(f"manifest entry for {current_name} is missing path")
    return entries


def parse_manifest(text: str) -> dict[str, tuple[str, str]]:
    skills: dict[str, tuple[str, str]] = {}
    for lifecycle in LIFECYCLES:
        for name, rel_path in parse_manifest_entries(text, lifecycle):
            if name in skills:
                previous = skills[name][0]
                raise ValueError(
                    f"manifest lists {name} in both {previous} and {lifecycle}"
                )
            skills[name] = (lifecycle, rel_path)
    return skills


def frontmatter(text: str) -> str:
    match = re.match(r"^(---\n.*?\n---)", text, re.S)
    if not match:
        raise ValueError("missing frontmatter")
    return match.group(1)


def is_explicit_only(source_dir: Path) -> bool:
    metadata = source_dir / "agents" / "openai.yaml"
    if not metadata.exists():
        return False
    in_policy = False
    for line in read(metadata).splitlines():
        top_level = re.match(r"^([a-zA-Z_-][a-zA-Z0-9_-]*):\s*(?:#.*)?$", line)
        if top_level:
            in_policy = top_level.group(1) == "policy"
            continue
        if in_policy and re.match(
            r"^  allow_implicit_invocation:\s*false\s*(?:#.*)?$", line
        ):
            return True
    return False


def stub_frontmatter(source_path: Path, *, github: bool) -> str:
    source_frontmatter = frontmatter(read(source_path))
    if not github or not is_explicit_only(source_path.parent):
        return source_frontmatter
    body, _ = source_frontmatter.rsplit("\n---", 1)
    return body + "\ndisable-model-invocation: true\n---"


def stub_for(source_path: Path, *, github: bool = False) -> str:
    canonical_rel = source_path.relative_to(ROOT)
    return (
        stub_frontmatter(source_path, github=github)
        + "\n\n"
        + f"## Skill Detail: {canonical_rel}\n\n"
        + f"Read and follow the canonical skill definition at `{canonical_rel}`.\n"
    )


def canonical_source(name: str, rel_path: str) -> Path:
    source = CANONICAL_ROOT / rel_path / "SKILL.md"
    try:
        source.resolve().relative_to(CANONICAL_ROOT.resolve())
    except ValueError as error:
        raise ValueError(
            f"manifest path for {name} escapes the canonical root: {rel_path}"
        ) from error
    if not source.exists():
        raise ValueError(f"missing source for {name}: {source}")
    if source.parent.name != name:
        raise ValueError(
            f"manifest name {name} does not match source directory "
            f"{source.parent.name}"
        )
    return source


def expected_stable_files(source: Path, name: str) -> dict[Path, str]:
    source_yaml = source.parent / "agents" / "openai.yaml"
    if not source_yaml.exists():
        raise ValueError(f"missing OpenAI metadata for {name}: {source_yaml}")
    return {
        INSTALLED_ROOT / name / "SKILL.md": stub_for(source),
        INSTALLED_ROOT / name / "agents" / "openai.yaml": read(source_yaml),
        GITHUB_ROOT / name / "SKILL.md": stub_for(source, github=True),
    }


def generated_target_is_safe(path: Path) -> tuple[bool, str]:
    try:
        path.relative_to(ROOT)
        path.resolve(strict=False).relative_to(ROOT.resolve())
    except ValueError:
        return False, "target resolves outside the repository"

    candidate = path
    while candidate != ROOT:
        if candidate.is_symlink():
            return False, f"symlink at {candidate.relative_to(ROOT)}"
        parent = candidate.parent
        if parent == candidate:
            return False, "target has no repository ancestor"
        candidate = parent
    return True, ""


def sync_file(path: Path, expected: str) -> bool:
    safe, reason = generated_target_is_safe(path)
    if not safe:
        print(
            f"refusing to sync {path.relative_to(ROOT)}: {reason}",
            file=sys.stderr,
        )
        return False
    try:
        if path.exists() and path.is_file() and read(path) == expected:
            print(f"unchanged {path.relative_to(ROOT)}")
            return True
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(expected, encoding="utf-8")
    except OSError as error:
        print(f"failed to sync {path.relative_to(ROOT)}: {error}", file=sys.stderr)
        return False
    print(f"synced {path.relative_to(ROOT)}")
    return True


def check_file(path: Path, expected: str) -> bool:
    safe, reason = generated_target_is_safe(path)
    if not safe:
        print(
            f"unsafe {path.relative_to(ROOT)}: {reason}", file=sys.stderr
        )
        return False
    if not path.exists():
        print(f"missing {path.relative_to(ROOT)}", file=sys.stderr)
        return False
    if not path.is_file():
        print(f"stale {path.relative_to(ROOT)} (not a file)", file=sys.stderr)
        return False
    try:
        actual = read(path)
    except OSError as error:
        print(f"failed to read {path.relative_to(ROOT)}: {error}", file=sys.stderr)
        return False
    if actual != expected:
        print(f"stale {path.relative_to(ROOT)}", file=sys.stderr)
        return False
    print(f"current {path.relative_to(ROOT)}")
    return True


def adapter_pointer(path: Path) -> Optional[str]:
    if not path.exists() or not path.is_file():
        return None
    match = re.search(r"`(\.ai_docs/skills/[^`\n]+/SKILL\.md)`", read(path))
    return match.group(1) if match else None


def expected_pointer(source: Path) -> str:
    return str(source.relative_to(ROOT))


def unexpected_adapter_entries(target_dir: Path) -> list[str]:
    allowed_files = {Path("SKILL.md")}
    allowed_dirs: set[Path] = set()
    if target_dir.parent == INSTALLED_ROOT:
        allowed_files.add(Path("agents/openai.yaml"))
        allowed_dirs.add(Path("agents"))

    unexpected: list[str] = []
    if target_dir.is_symlink():
        return ["adapter directory is a symlink"]
    for child in target_dir.rglob("*"):
        relative = child.relative_to(target_dir)
        if child.is_symlink():
            unexpected.append(str(relative))
        elif child.is_file():
            if relative not in allowed_files:
                unexpected.append(str(relative))
        elif child.is_dir():
            if relative not in allowed_dirs:
                unexpected.append(str(relative) + "/")
        else:
            unexpected.append(str(relative))
    return sorted(unexpected)


def adapter_is_safe_to_clean(target_dir: Path, source: Path) -> tuple[bool, str]:
    safe, reason = generated_target_is_safe(target_dir)
    if not safe:
        return False, reason
    stub = target_dir / "SKILL.md"
    pointer = adapter_pointer(stub)
    expected = expected_pointer(source)
    if pointer != expected:
        actual = pointer if pointer is not None else "no canonical pointer"
        return False, f"expected {expected}, found {actual}"

    unexpected = unexpected_adapter_entries(target_dir)
    if unexpected:
        return False, "unexpected entries: " + ", ".join(unexpected)
    return True, ""


def check_adapter_shape(target_dir: Path) -> bool:
    safe, reason = generated_target_is_safe(target_dir)
    if not safe:
        print(
            f"unsafe {target_dir.relative_to(ROOT)}: {reason}", file=sys.stderr
        )
        return False
    if not target_dir.exists():
        return True
    unexpected = unexpected_adapter_entries(target_dir)
    if not unexpected:
        return True
    print(
        f"extra entries in {target_dir.relative_to(ROOT)}: "
        + ", ".join(unexpected),
        file=sys.stderr,
    )
    return False


def clean_adapter(target_dir: Path, source: Path) -> bool:
    if not target_dir.exists() and not target_dir.is_symlink():
        print(f"absent {target_dir.relative_to(ROOT)}")
        return True
    safe, reason = adapter_is_safe_to_clean(target_dir, source)
    if not safe:
        print(
            f"refusing to clean {target_dir.relative_to(ROOT)}: {reason}",
            file=sys.stderr,
        )
        return False

    for relative in (Path("agents/openai.yaml"), Path("SKILL.md")):
        candidate = target_dir / relative
        if candidate.exists():
            candidate.unlink()
    agents_dir = target_dir / "agents"
    if agents_dir.exists() and not any(agents_dir.iterdir()):
        agents_dir.rmdir()
    if not any(target_dir.iterdir()):
        target_dir.rmdir()
    print(f"cleaned {target_dir.relative_to(ROOT)}")
    return True


def check_no_adapter(target_dir: Path, source: Path) -> bool:
    if not target_dir.exists() and not target_dir.is_symlink():
        print(f"absent {target_dir.relative_to(ROOT)}")
        return True
    safe, reason = adapter_is_safe_to_clean(target_dir, source)
    suffix = "safe to clean with an explicit --name" if safe else reason
    print(f"extra {target_dir.relative_to(ROOT)} ({suffix})", file=sys.stderr)
    return False


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Synchronize stable Codex and GitHub skill adapters."
    )
    parser.add_argument(
        "--name",
        action="append",
        default=[],
        metavar="SKILL",
        help=(
            "target one manifest skill; repeat for multiple skills. An explicit "
            "non-stable target authorizes safe generated-adapter cleanup"
        ),
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="report missing, stale, or extra adapters without writing",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        manifest = parse_manifest(read(MANIFEST))
    except (OSError, ValueError) as error:
        print(f"Manifest error: {error}", file=sys.stderr)
        return 1

    requested = list(dict.fromkeys(args.name))
    unknown = [name for name in requested if name not in manifest]
    if unknown:
        print(
            "Unknown manifest skill(s): " + ", ".join(unknown),
            file=sys.stderr,
        )
        return 1

    if requested:
        selected = requested
    else:
        selected = [
            name for name, (lifecycle, _) in manifest.items() if lifecycle == "stable"
        ]
        if not selected:
            print("No stable skills found in manifest.", file=sys.stderr)
            return 1

    success = True
    for name in selected:
        lifecycle, rel_path = manifest[name]
        try:
            source = canonical_source(name, rel_path)
        except ValueError as error:
            print(error, file=sys.stderr)
            success = False
            continue

        if lifecycle == "stable":
            try:
                expected_files = expected_stable_files(source, name)
            except ValueError as error:
                print(error, file=sys.stderr)
                success = False
                continue
            shape_ok = check_adapter_shape(INSTALLED_ROOT / name)
            shape_ok = check_adapter_shape(GITHUB_ROOT / name) and shape_ok
            success = shape_ok and success
            if not shape_ok and not args.check:
                continue
            for path, expected in expected_files.items():
                if args.check:
                    success = check_file(path, expected) and success
                else:
                    success = sync_file(path, expected) and success
            continue

        if not requested:
            continue
        for target_root in (INSTALLED_ROOT, GITHUB_ROOT):
            target_dir = target_root / name
            if args.check:
                success = check_no_adapter(target_dir, source) and success
            else:
                success = clean_adapter(target_dir, source) and success

    if args.check and not requested:
        stable_names = {
            name for name, (lifecycle, _) in manifest.items() if lifecycle == "stable"
        }
        for target_root in (INSTALLED_ROOT, GITHUB_ROOT):
            if not target_root.exists():
                continue
            for target_dir in sorted(target_root.iterdir()):
                if target_dir.name in stable_names:
                    continue
                if not target_dir.is_dir() and not target_dir.is_symlink():
                    continue
                print(f"extra {target_dir.relative_to(ROOT)}", file=sys.stderr)
                success = False

    if not success:
        if args.check:
            print("Adapter check failed.", file=sys.stderr)
        else:
            print("Adapter sync failed.", file=sys.stderr)
        return 1

    if args.check:
        print("Adapter check passed.")
    else:
        print("Adapter sync completed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
