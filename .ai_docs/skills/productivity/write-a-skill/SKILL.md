---
name: write-a-skill
description: >
  Create or update skills in this repository's canonical catalog, including
  triggers, resources, UI metadata, lifecycle registration, adapters, and
  validation. Use when the user explicitly asks to add or change a repository
  skill or invokes write-a-skill. Do not use for a meta-review with no requested
  edits or for personal skills outside this repository.
---

# Write a Repository Skill

Treat `.ai_docs/skills/` as the source of truth. Treat `.codex/skills/` and
`.github/skills/` as generated adapters; never begin by editing them directly.
For personal or global skills outside this repository, use the platform's
`skill-creator` workflow instead.

## 1. Resolve the change

1. Read repository instructions, `.ai_docs/skills/manifest.yaml`, and the
   maintenance scripts before editing.
2. For an existing skill, read its complete `SKILL.md`, `agents/openai.yaml`,
   and every resource needed by the requested workflow. Preserve its lifecycle
   and unrelated user changes.
3. For a new skill, establish concrete trigger and non-trigger examples, the
   canonical category, expected output, and whether deterministic scripts or
   reusable references/assets are justified.
4. Ask only when a missing choice would materially change the result. Ask one
   blocking question at a time; otherwise use a reversible default and disclose
   it.

## 2. Design only reusable content

- Keep the core workflow in `SKILL.md`; keep it under 500 lines.
- Move detailed or optional material to directly linked `references/` files.
- Add a script only for repeated deterministic operations or fragile steps, and
  test every added script.
- Add assets only when the skill consumes them in its output.
- Do not create process notes, changelogs, installation guides, or a per-skill
  README.

## 3. Edit the canonical skill

Create or update `.ai_docs/skills/<category>/<skill-name>/`.

For `SKILL.md`:

- Use a kebab-case `name` of at most 64 characters that matches the directory.
- Put only `name` and `description` in canonical frontmatter.
- Keep `description` within 1024 characters. State the capability, explicit
  trigger conditions, and important non-trigger boundaries; include `Use when`.
- Write the body as imperative instructions. Include only information another
  capable agent would not reliably infer.
- Link resources one level deep and state exactly when each should be read.

For `agents/openai.yaml`:

- Quote all strings.
- Use a 25–64 character `short_description`.
- Make `default_prompt` one short sentence that names `$skill-name`.
- Declare dependencies only when the workflow actually requires them.
- Put Codex invocation policy under `policy`; do not add product-specific keys
  to canonical `SKILL.md` frontmatter.

## 4. Register lifecycle deliberately

- Preserve an existing skill's manifest lifecycle unless the user requests a
  promotion or deprecation.
- Register a new skill with both `name` and canonical `path`. When lifecycle is
  unspecified, use `experimental` as the reversible default and report it.
- Promote to `stable` only when its structure, metadata, resources, and realistic
  forward tests pass. Only stable skills are installed by the sync script.
- Never silently rename a skill; a rename requires updating references and
  deciding how to deprecate the old name.

## 5. Validate before and after generation

Before touching adapters:

1. Run the available skill validator on the canonical directory.
2. Test added scripts and check every local link.
3. For a non-trivial skill, forward-test realistic trigger, non-trigger, and
   failure cases without leaking the intended answer to the evaluator.
4. Inspect `git status --short` and `git diff` for the target canonical directory,
   `.codex/skills/<skill-name>/`, and `.github/skills/<skill-name>/`. Treat
   pre-existing adapter changes as user-owned; reconcile or stop before syncing
   rather than overwriting them blindly.

Branch validation by the target's manifest lifecycle:

- **Stable:** Check and sync only the named target, then check it again. Codex
  receives `SKILL.md` and `agents/openai.yaml`; GitHub receives only `SKILL.md`.
  Do not use an untargeted sync while other adapters are dirty.

  ```text
  python3 scripts/sync-codex-skill-stubs.py --check --name <skill-name>
  python3 scripts/sync-codex-skill-stubs.py --name <skill-name>
  python3 scripts/sync-codex-skill-stubs.py --check --name <skill-name>
  ```

- **Experimental:** Do not create adapters. Confirm that none exist:

  ```text
  python3 scripts/sync-codex-skill-stubs.py --check --name <skill-name>
  ```

- **Deprecated or explicitly demoted from stable:** Obtain explicit user
  authorization for the lifecycle change and adapter cleanup. A named sync
  removes only generated adapters whose canonical pointer matches that exact
  manifest skill; it refuses unknown pointers or unexpected files. Check after
  cleanup:

  ```text
  python3 scripts/sync-codex-skill-stubs.py --name <skill-name>
  python3 scripts/sync-codex-skill-stubs.py --check --name <skill-name>
  ```

Finally run:

```text
python3 scripts/lint-skills.py
git diff --check
```

For stable targets, re-read both generated stubs and the generated Codex
`agents/openai.yaml`; verify their metadata matches the canonical contract. For
non-stable targets, verify adapter absence. Do not hide unrelated global lint
failures; separate them from target-specific validation.

## 6. Finish

Report:

- Canonical and generated files changed.
- Lifecycle and trigger boundaries.
- Resources or dependencies added.
- Validation and forward tests actually run, with exact failures or omissions.
- Any assumptions, compatibility risks, or follow-up work.
