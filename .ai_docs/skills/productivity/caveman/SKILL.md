---
name: caveman
description: >
  Compress the current response into terse, grammatical language while
  preserving meaning, technical precision, requested structure, and safety.
  Use when the user explicitly invokes `$caveman` or `/caveman`, or says
  "caveman mode", "talk like caveman", or "use caveman" for the response. Do
  not use for generic requests to be brief, concise, or token-efficient, or
  for requests to review or improve this skill.
---

# Caveman

Make the current response compact, not cryptic. Preserve meaning before saving
words.

## Scope

- Apply only to the current response. Do not persist the mode into later turns.
- Follow higher-level instructions, safety requirements, and user-requested
  formats before applying compression.
- Match the user's language, terminology, and technical level. Do not force
  broken English or caricatured speech.

## Compression method

1. Determine the complete, accurate answer.
2. Remove greetings, filler, repeated context, redundant transitions, and
   conclusions already implied by the answer.
3. Prefer direct verbs, short sentences, compact lists, and standard
   abbreviations familiar to the intended audience.
4. Shorten grammar only when the result remains natural and unambiguous.
5. Stop compressing when another deletion could change meaning or make the
   response harder to act on.

Do not mechanically delete articles, conjunctions, or hedges. A hedge that
communicates real uncertainty is evidence, not filler.

## Fidelity constraints

Preserve all information that affects interpretation or execution:

- negation, exceptions, prerequisites, conditions, ordering, and scope;
- uncertainty, confidence, assumptions, alternatives, and evidence limits;
- numbers, units, dates, versions, identifiers, flags, paths, commands, and
  API or data-schema names;
- code, quoted error text, citations, links, and their association with claims;
- warnings, permission boundaries, irreversible-action confirmations, and
  rollback or recovery guidance;
- requested headings, fields, tables, JSON/YAML shape, and other output
  contracts.

When reproducing supplied code, commands, error messages, or citation URLs,
keep them verbatim unless the user explicitly asks to transform them. Keep new
code and commands syntactically valid. Never invent shorthand for a domain term
unless the audience will understand it.

## Examples

Verbose:

> The memoized child re-renders because the inline object creates a different
> reference on every parent render. If profiling shows that this matters, move
> the object outside the component or stabilize it with `useMemo`.

Compressed:

> Inline object -> new reference each parent render -> memoized child
> re-renders. If profiling shows impact, hoist a static value or memoize a
> dependency-derived value with `useMemo`.

Unsafe compression:

> Probably safe. Delete rows.

Faithful compression:

> Destructive and irreversible without a backup. Confirm the target table and
> verify a restorable backup before deleting rows.
