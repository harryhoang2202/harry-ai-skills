# HQ Tech AI Skills Catalog — Copilot Instructions

This repository maintains a canonical catalog of reusable AI-agent skills,
generated discovery adapters, and the Python scripts that validate and sync
them. Treat `.ai_docs/skills/` as canonical source.

Before initiating any task, you **must locate and read the corresponding skill file**. 

---

## Directing to Catalog AI Skills

Below is the directory mapping of specialized AI skills. ALWAYS use the corresponding workflow by reading its `SKILL.md` file using your file-reader tool before responding or editing code:

### 1. Engineering Workflows (`.ai_docs/skills/engineering/`)

* **Diagnose Loop**
  * **Path**: `.ai_docs/skills/engineering/diagnose/SKILL.md`
  * **Trigger when**: Handling bugs, performance regressions, or debugging test failures. Follow: Reproduce ➔ Minimise ➔ Hypothesise ➔ Instrument ➔ Fix ➔ Regression-test.
* **Improve Codebase Architecture**
  * **Path**: `.ai_docs/skills/engineering/improve-codebase-architecture/SKILL.md`
  * **Trigger when**: Refactoring, consolidating modules, deepening shallow modules, architectural reviews, or improving system interfaces for testability.
* **Test-Driven Development (TDD)**
  * **Path**: `.ai_docs/skills/engineering/tdd/SKILL.md`
  * **Trigger when**: Building logic/features increment by increment, maintaining Red-Green-Refactor stability.
* **Grill With Docs**
  * **Path**: `.ai_docs/skills/engineering/grill-with-docs/SKILL.md`
  * **Trigger when**: Explicitly reconciling a plan with domain docs and code; inspect by default, and update `.ai_docs/CONTEXT.md` or ADRs only in apply mode.
* **Triage Issues**
  * **Path**: `.ai_docs/skills/engineering/triage/SKILL.md`
  * **Trigger when**: Reviewing, categorizing, or organizing user issues.
* **To Issues**
  * **Path**: `.ai_docs/skills/engineering/to-issues/SKILL.md`
  * **Trigger when**: Slicing plans or PRDs into atomic, actionable GitHub issues.
* **To PRD**
  * **Path**: `.ai_docs/skills/engineering/to-prd/SKILL.md`
  * **Trigger when**: Consolidating current request contexts into a GitHub-compatible PRD format.
* **Zoom Out**
  * **Path**: `.ai_docs/skills/engineering/zoom-out/SKILL.md`
  * **Trigger when**: Explicitly requesting a read-only, evidence-linked map of an unfamiliar code area.

### 2. Productivity Workflows (`.ai_docs/skills/productivity/`)

* **Caveman Mode**
  * **Path**: `.ai_docs/skills/productivity/caveman/SKILL.md`
  * **Trigger when**: Explicitly requesting caveman-style compression for the current response; not for generic brevity or meta-review.
* **Grill Me**
  * **Path**: `.ai_docs/skills/productivity/grill-me/SKILL.md`
  * **Trigger when**: Explicitly starting or continuing an interactive, question-by-question plan stress test.
* **Handoff Document**
  * **Path**: `.ai_docs/skills/productivity/handoff/SKILL.md`
  * **Trigger when**: Explicitly requesting a saved, verified transfer artifact for another session or agent.
* **Write a Skill**
  * **Path**: `.ai_docs/skills/productivity/write-a-skill/SKILL.md`
  * **Trigger when**: Explicitly creating or updating a skill in this repository's canonical catalog.

---

## Critical Directives for Any Agent

1. **NO GUESSWORKS**: Never write implementation details or configurations before loading the authoritative skill file mentioned above.
2. **CATALOG INTEGRITY**: This is a Markdown/Python skill catalog, not an application repository. Do not assume a product framework, runtime, or deployment target.
3. **SOURCE OF TRUTH**: Edit canonical skills under `.ai_docs/skills/`. Treat `.codex/skills/` and `.github/skills/` as generated adapters, preserve manifest lifecycle, and validate generated output after canonical changes.
