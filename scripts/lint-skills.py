#!/usr/bin/env python3
from collections import Counter
from pathlib import Path
import re
import sys
from typing import Optional


ROOT = Path(__file__).resolve().parents[1]
CANONICAL_ROOT = ROOT / ".ai_docs" / "skills"
INSTALLED_ROOT = ROOT / ".codex" / "skills"
GITHUB_ROOT = ROOT / ".github" / "skills"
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


def canonical_frontmatter_entries(
    path: Path, frontmatter: str, errors: list[str]
) -> list[tuple[str, str, int, bool]]:
    """Parse the strict top-level subset used by canonical SKILL.md files."""
    entries: list[tuple[str, str, int, bool]] = []
    for line_number, line in enumerate(frontmatter.splitlines(), start=2):
        if not line.strip() or line.startswith("#") or line[0].isspace():
            continue
        match = re.match(r"^([^:]+):(.*)$", line)
        if not match:
            errors.append(
                f"{rel(path)}:{line_number} has malformed top-level frontmatter"
            )
            continue

        raw_key = match.group(1).strip()
        key = raw_key
        if (
            len(raw_key) >= 2
            and raw_key[0] in {'\"', "'"}
            and raw_key[-1] == raw_key[0]
        ):
            key = raw_key[1:-1]

        canonical_key_syntax = bool(re.fullmatch(r"[a-z][a-z0-9-]*", raw_key))
        if not canonical_key_syntax:
            errors.append(
                f"{rel(path)}:{line_number} has non-canonical top-level key "
                f"{raw_key!r}"
            )
        entries.append(
            (key, match.group(2).strip(), line_number, canonical_key_syntax)
        )
    return entries


def description_text(
    path: Path,
    frontmatter: str,
    entry: tuple[str, str, int, bool],
    errors: list[str],
) -> Optional[str]:
    _, value, line_number, _ = entry
    if not value:
        errors.append(
            f"{rel(path)}:{line_number} description must be a string, not a mapping"
        )
        return None

    block_match = re.fullmatch(
        r"[>|](?:[1-9][+-]?|[+-][1-9]?)?(?:\s+#.*)?", value
    )
    if block_match:
        lines = frontmatter.splitlines()
        content: list[str] = []
        for line in lines[line_number - 1 :]:
            if line and not line[0].isspace():
                break
            if line.strip():
                content.append(line.strip())
        if not content:
            errors.append(f"{rel(path)}:{line_number} description must not be empty")
            return None
        return "\n".join(content)

    if value[0] in {'\"', "'"}:
        if len(value) < 2 or value[-1] != value[0]:
            errors.append(
                f"{rel(path)}:{line_number} description has an unterminated quoted string"
            )
            return None
        return value[1:-1]

    lowered = value.lower()
    non_string_literals = {
        "null",
        "~",
        "true",
        "false",
        "yes",
        "no",
        "on",
        "off",
    }
    numeric = re.fullmatch(
        r"[-+]?(?:0|[1-9][0-9_]*)(?:\.[0-9_]+)?(?:[eE][-+]?[0-9]+)?", value
    )
    if (
        lowered in non_string_literals
        or numeric
        or value.startswith(("{", "[", "&", "*", "!"))
        or re.search(r":\s", value)
    ):
        errors.append(
            f"{rel(path)}:{line_number} description must be a string scalar"
        )
        return None
    return value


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


def expected_github_frontmatter(source: Path) -> Optional[str]:
    source_frontmatter = frontmatter_block(read(source))
    if source_frontmatter is None or not is_explicit_only(source.parent):
        return source_frontmatter
    body, _ = source_frontmatter.rsplit("\n---", 1)
    return body + "\ndisable-model-invocation: true\n---"


def expected_stub(source: Path, *, github: bool) -> Optional[str]:
    source_frontmatter = (
        expected_github_frontmatter(source)
        if github
        else frontmatter_block(read(source))
    )
    if source_frontmatter is None:
        return None
    canonical_rel = source.relative_to(ROOT)
    return (
        source_frontmatter
        + "\n\n"
        + f"## Skill Detail: {canonical_rel}\n\n"
        + f"Read and follow the canonical skill definition at `{canonical_rel}`.\n"
    )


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
        entries = canonical_frontmatter_entries(path, frontmatter, errors)
        key_counts = Counter(key for key, _, _, _ in entries)
        for key, count in sorted(key_counts.items()):
            if count > 1:
                errors.append(f"{rel(path)} has duplicate frontmatter key {key!r}")

        allowed_keys = {"name", "description"}
        unexpected_keys = set(key_counts) - allowed_keys
        if unexpected_keys:
            errors.append(
                f"{rel(path)} has unsupported frontmatter keys: "
                + ", ".join(sorted(unexpected_keys))
            )

        if set(key_counts) != allowed_keys or any(
            key_counts[key] != 1 for key in allowed_keys
        ):
            errors.append(
                f"{rel(path)} frontmatter must contain exactly one name and description"
            )

        name_entries = [entry for entry in entries if entry[0] == "name"]
        name_match = None
        if len(name_entries) == 1 and name_entries[0][3]:
            name_match = re.fullmatch(r"[a-z0-9-]+", name_entries[0][1])
        if not name_match:
            errors.append(f"{rel(path)} missing name")
        elif name_match.group(0) != path.parent.name:
            errors.append(
                f"{rel(path)} name '{name_match.group(0)}' does not match directory '{path.parent.name}'"
            )

        description_entries = [
            entry for entry in entries if entry[0] == "description"
        ]
        description = None
        if len(description_entries) == 1 and description_entries[0][3]:
            description = description_text(
                path, frontmatter, description_entries[0], errors
            )
        if description is None:
            errors.append(f"{rel(path)} missing description")
        elif "Use when" not in description:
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
    experimental_entries = parse_manifest_entries(text, "experimental")
    deprecated_entries = parse_manifest_entries(text, "deprecated")
    stable = parse_manifest_names(text, "stable")
    experimental = parse_manifest_names(text, "experimental")
    deprecated = parse_manifest_names(text, "deprecated")

    if not stable:
        errors.append(f"{rel(MANIFEST)} has no stable skills")

    lifecycle_overlap = (stable & experimental) | (stable & deprecated) | (
        experimental & deprecated
    )
    if lifecycle_overlap:
        errors.append(
            f"{rel(MANIFEST)} lists skills in multiple lifecycle sections: "
            + ", ".join(sorted(lifecycle_overlap))
        )

    source_names = {path.parent.name for path in skill_files()}
    manifest_names = stable | experimental | deprecated

    lifecycle_sections = (
        ("stable", stable, stable_entries),
        ("experimental", experimental, experimental_entries),
        ("deprecated", deprecated, deprecated_entries),
    )
    for section, section_names, section_entries in lifecycle_sections:
        entry_names = {name for name, _ in section_entries}
        if entry_names != section_names:
            errors.append(
                f"{rel(MANIFEST)} {section} entries must include both name and path"
            )
        for name, path_value in section_entries:
            source = CANONICAL_ROOT / path_value / "SKILL.md"
            if not source.exists():
                errors.append(
                    f"{rel(MANIFEST)} {section} entry {name} points to missing "
                    f"{rel(source)}"
                )
            elif source.parent.name != name:
                errors.append(
                    f"{rel(MANIFEST)} {section} entry {name} points to wrong "
                    f"skill {rel(source)}"
                )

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

    github_names = {
        path.parent.name for path in sorted(GITHUB_ROOT.glob("*/SKILL.md"))
    }
    if github_names != stable:
        errors.append(
            "GitHub installed skills must match manifest stable list; "
            f"extra={sorted(github_names - stable)} "
            f"missing={sorted(stable - github_names)}"
        )

    stable_paths = dict(stable_entries)

    for name in sorted(stable):
        installed = INSTALLED_ROOT / name / "SKILL.md"
        if not installed.exists():
            continue
        path_value = stable_paths.get(name)
        if path_value is None:
            continue
        canonical = CANONICAL_ROOT / path_value / "SKILL.md"
        expected = expected_stub(canonical, github=False)
        if expected is not None and read(installed) != expected:
            errors.append(
                f"{rel(installed)} generated content is stale; "
                "run scripts/sync-codex-skill-stubs.py"
            )

    for name in sorted(stable):
        github = GITHUB_ROOT / name / "SKILL.md"
        if not github.exists():
            errors.append(
                f"{rel(github)} missing; run scripts/sync-codex-skill-stubs.py"
            )
            continue
        path_value = stable_paths.get(name)
        if path_value is None:
            continue
        github_source = CANONICAL_ROOT / path_value / "SKILL.md"
        expected = expected_stub(github_source, github=True)
        if expected is not None and read(github) != expected:
            errors.append(
                f"{rel(github)} generated content is stale; "
                "run scripts/sync-codex-skill-stubs.py"
            )


def check_openai_yaml(errors: list[str]) -> None:
    if not MANIFEST.exists():
        return
    manifest_text = read(MANIFEST)
    entries = [
        (lifecycle, name, path_value)
        for lifecycle in ("stable", "experimental", "deprecated")
        for name, path_value in parse_manifest_entries(manifest_text, lifecycle)
    ]
    for lifecycle, name, path_value in entries:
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

        if lifecycle != "stable":
            continue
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
