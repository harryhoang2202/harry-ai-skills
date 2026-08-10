# ADR Format

Use ADRs for decisions with durable consequences, non-obvious rationale,
cross-team impact, or security, compliance, contractual, and operational
constraints. Skip routine, obvious, or cheaply reversible implementation choices.

Do not create an ADR without explicit write authorization. Do not mark a
decision as accepted unless an authorized decision-maker confirms it.

## Routing

- Context-specific decision → `<context>/.ai_docs/adr/`.
- Cross-context or system-wide decision/constraint → root `.ai_docs/adr/`.

Reference an ADR by its repository-relative path, not a bare number, because
different contexts may use the same legacy sequence number.

## Identity and creation

New ADRs use:

```text
YYYYMMDDTHHMMSSZ-<8-hex-nonce>-slug.md
```

The UTC timestamp and nonce keep IDs unique across agents and branches. Sanitize
the slug to lowercase ASCII letters, digits, and hyphens. Check that the target
does not exist, create without overwriting, and retry with a new nonce on
collision. Existing sequential ADRs remain valid and must not be renamed or have
their numbers reused.

Only the coordinating agent creates ADRs; subagents return evidence and drafts.

## Template

```md
---
id: {YYYYMMDDTHHMMSSZ-8hex}
date: {YYYY-MM-DD}
status: {proposed | accepted}
scope: {system | context-name}
supersedes: []
superseded_by: null
---

# {Decision title}

## Context

{Problem, constraints, and relevant evidence.}

## Decision

{What was decided.}

## Rationale

{Why this option was selected.}

## Consequences

{Material benefits, costs, risks, and follow-up work.}

## Considered options

{Optional; include only rejected alternatives worth remembering.}
```

Allowed status values are `proposed`, `accepted`, `deprecated`, and
`superseded`. Use `proposed` for an explicitly recorded candidate decision and
`accepted` only after the decision itself is explicitly confirmed.

To replace a decision, create a new ADR, set the old ADR to `superseded`, and
link both directions using `supersedes` and `superseded_by`. Never rewrite
historical rationale to make it agree with the replacement.

## What qualifies

Strong signals include:

- Architectural shape, module ownership, and context boundaries.
- Integration or consistency patterns between contexts.
- Technology choices with material migration cost or lock-in.
- Deliberate deviations from the obvious path.
- Non-obvious rejected alternatives likely to be proposed again.
- Constraints invisible in code, including compliance, security, contracts,
  latency obligations, and operational limits.

Trade-offs and difficulty of reversal are signals, not mandatory conditions.
Record a durable constraint when future readers need its context even if no
viable alternative existed.

## Validation

- Re-read the target ADR directory immediately before creation.
- Confirm the ID and filename are unique and the slug is safe.
- Validate status and supersession references in both directions.
- Never include secrets, credentials, or raw customer data.
- Run repository documentation lint when available and report checks not run.
