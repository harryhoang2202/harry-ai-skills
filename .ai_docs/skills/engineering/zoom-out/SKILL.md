---
name: zoom-out
description: >
  Build a read-only, evidence-linked map of an explicitly named code area,
  including ownership, callers, dependencies, interfaces, and flows. Use when
  the user explicitly invokes zoom-out to understand how a module, file, symbol,
  or flow fits into the larger system. Do not use for debugging, refactoring,
  implementation, local code explanation, or meta-review of this skill.
---

# Zoom Out

Create an orientation map, not a diagnosis or design proposal. Remain read-only:
do not modify files, install dependencies, start services, or expose secret
values.

## Resolve the target

Use the explicit module, path, symbol, current selection, or recent conversation
context as the seed. If none identifies one target unambiguously, ask one concise
question.

## Explore a bounded area

1. Read repository instructions, relevant docs and ADRs, then the nearest domain
   glossary. Follow `.ai_docs/CONTEXT-MAP.md` to the relevant `CONTEXT.md` when
   present, or use the project's equivalent documentation.
2. If no glossary exists, use terms from code verbatim, mark them provisional,
   and do not invent or write glossary entries. If code and glossary disagree,
   show the mapping without deciding which is correct.
3. Trace first-party code from the seed: entry points, inbound callers, outbound
   dependencies, registrations/routes/DI/events/jobs, public interfaces, and
   material data transformations. Verify against source, call sites, tests, and
   configuration.
4. Stop at external/system boundaries and branches that do not affect the seed.
   Skip vendor, generated, cache, and build output unless they are necessary to
   establish a relationship.
5. Do not claim the caller map is exhaustive. Disclose gaps caused by dynamic
   dispatch, reflection, code generation, runtime registration, or unavailable
   services.
6. Mark material claims as `[verified]`, `[inferred]`, or `[unknown]` and attach
   repository-relative `path:line` evidence. Resolve repository-discoverable
   questions before asking the user.

## Return

- **Scope** — seed, scanned boundaries, exclusions, and glossary/docs used.
- **Domain summary** — what this area does and where it fits.
- **Module map** — module or concept, ownership, public interface,
  callers/dependencies, evidence, and confidence status.
- **Main flows** — show control flow and data flow separately.
- **Read first** — ordered public interfaces with a reason for each.
- **Gaps** — unknowns, assumptions, contradictions, and completeness limits.

If the user also requests a fix, diagnosis, architecture proposal, or
documentation update, keep the orientation map as a distinct first phase and
then transition to the corresponding workflow. `zoom-out` itself makes no
changes.
