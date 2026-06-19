# Gesture Engine SDK — AI Copilot Instructions

You are acting as an expert AI developer in this repository. All your actions, decisions, and coding standards are governed by pre-defined, highly optimized operational skills kept inside the `.ai_docs` folder of this workspace.

Before initiating any task, you **must locate and read the corresponding skill file**. 

---

## Directing to SDK AI Skills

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
  * **Trigger when**: Challenging designs/plans against the domain model, updating `.ai_docs/CONTEXT.md` or ADR files.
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
  * **Trigger when**: Needing deep domain exploration over high-level overview.

### 2. Productivity Workflows (`.ai_docs/skills/productivity/`)

* **Caveman Mode**
  * **Path**: `.ai_docs/skills/productivity/caveman/SKILL.md`
  * **Trigger when**: Compress tokens/communication while keeping technical precision.
* **Grill Me**
  * **Path**: `.ai_docs/skills/productivity/grill-me/SKILL.md`
  * **Trigger when**: Relentless design grilling until every branch is clarified.
* **Handoff Document**
  * **Path**: `.ai_docs/skills/productivity/handoff/SKILL.md`
  * **Trigger when**: Generating context compilation for next-session transition.
* **Write a Skill**
  * **Path**: `.ai_docs/skills/productivity/write-a-skill/SKILL.md`
  * **Trigger when**: Scaffolding new workflows in `.ai_docs/skills/`.

---

## Critical Directives for Any Agent

1. **NO GUESSWORKS**: Never write implementation details or configurations before loading the authoritative skill file mentioned above.
2. **ENVIRONMENT RESPECT**: This is a multi-platform Flutter, Dart, Android Kotlin, and iOS Swift monorepo (orchestrated via Melos). Respect the exact target environments specified in each specialized skill.
3. **ARCHITECTURE SANCTITY**: Check ADRs and `.ai_docs/CONTEXT.md` before making design shifts.
