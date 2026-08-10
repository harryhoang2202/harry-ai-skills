---
name: grill-with-docs
description: >
  Stress-test a plan interactively against project terminology, ADRs, tests,
  and implemented behaviour while tracking decisions and documentation drift.
  Use when the user explicitly wants to reconcile a plan with repository docs
  or propose/apply updates to .ai_docs. For a generic plan interview, use
  grill-me; do not use for one-shot critique or meta-review of this skill.
---

# Grill with Docs

Reconcile proposed intent, documented intent, and implemented behaviour. Do not
treat any one source as automatically authoritative.

## Choose a mode

- **inspect** — default. Read and discuss; do not write files.
- **propose** — return proposed documentation changes; do not write files.
- **apply** — write documentation only when the user explicitly requests it.

Never infer write permission from words such as "review", "check", or
"stress-test". If the requested mode is unclear, continue in `inspect`.

## Preflight

1. Read repository instructions and inspect existing changes to documentation
   files that may be touched.
2. Discover the documentation topology. Read `.ai_docs/CONTEXT-MAP.md` when it
   exists and find every relevant `**/.ai_docs/CONTEXT.md`; the absence of a map
   does not prove that the repository has one context.
3. Validate map paths against the filesystem. If the map is stale or routing is
   ambiguous, surface the conflict before proposing a destination.
4. Select every context touched by the topic. Read system ADRs, the selected
   contexts' ADRs, relevant tests, and the code that implements current
   behaviour.
5. Preserve existing documentation conventions unless the user explicitly asks
   to migrate them.

## Maintain two ledgers

For each material claim, record its source and classify it as:

- `user-confirmed` — intended domain behaviour or terminology confirmed by an
  authorized decision-maker.
- `documented` — stated by existing context docs or an accepted ADR.
- `implemented` — observed in code, tests, or runtime configuration.
- `hypothesis` — plausible but not established.
- `drift` — documented intent and implementation disagree.

Maintain a decision ledger with `confirmed`, `open`, `deferred`, and
`out-of-scope` states. Code describes implemented behaviour; it does not decide
what the domain ought to mean. Label invented scenarios as hypothetical.

## Interview

Ask exactly one unresolved, high-impact question per turn and wait for the
answer. Resolve repository-discoverable facts through read-only exploration
instead of asking the user.

Give a recommendation only when evidence supports one. Include its main
assumption, trade-off, and confidence; otherwise recommend a decision process or
safe experiment rather than inventing a product decision.

Support `skip`, `defer`, `use recommendation`, `wrap up`, and `stop`. Do not
repeat an answered question under different wording.

Stop when the relevant terminology, ownership, invariants, boundaries,
contradictions, and durable decisions are confirmed or explicitly deferred, and
no high-impact unknown blocks the next step.

## Propose or apply documentation

Read [CONTEXT-FORMAT.md](./CONTEXT-FORMAT.md) before proposing or changing a
context document. Persist only confirmed domain language and durable domain
facts as canonical. Record an unresolved conflict only under `Open ambiguities`,
with its evidence and unresolved status; keep implementation mechanisms out.

Read [ADR-FORMAT.md](./ADR-FORMAT.md) before proposing or creating an ADR. Route
one-context decisions to that context's `.ai_docs/adr/`; route cross-context or
system-wide decisions and constraints to the root `.ai_docs/adr/`.

Only the coordinating agent writes documentation. Subagents return evidence and
proposals. In `apply` mode:

1. Confirm that each proposed term or decision is approved.
2. Re-read every target immediately before editing.
3. Stop on overlapping changes; never overwrite or silently merge them.
4. Create files lazily and never replace an existing ADR.

## Finish

Return a compact summary containing:

- Confirmed and deferred decisions.
- Remaining open questions.
- Documentation/implementation drift.
- Proposed or changed files and ADR status.
- Validation run and anything not validated.

After writing, re-read changed sections, check duplicate terms, context-map
links, ADR IDs and references, then run `git diff --check` and the repository's
documentation lint when available. Never claim a check passed unless it ran.
