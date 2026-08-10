# `.ai_docs/CONTEXT.md` Format

`CONTEXT.md` records durable domain language, actors, boundaries, and invariants.
It is neither an implementation spec nor a feature backlog.

## Structure

```md
# {Context Name}

{One or two sentences defining this context's domain responsibility and boundary.}

## Language

### {Canonical term}

{One or two sentences defining its business meaning, identity, or lifecycle.}

- **Relationships:** {Only confirmed relationships or cardinality; omit otherwise}
- **Legacy aliases:** {Terms found in older code or docs; omit otherwise}
- **External terms:** {Vendor, legal, or partner vocabulary; omit otherwise}
- **Avoid in this context:** {Ambiguous alternatives; omit otherwise}

## Actors

- **{Actor}:** {Domain responsibility; omit this section if none are material}

## Durable invariants

- {A confirmed business rule that remains true across features}

## Open ambiguities

- **{Term or rule}:** {Competing meanings, evidence, and required decision}
```

## Content rules

- Add canonical entries and invariants only after an authorized decision-maker
  confirms them. Keep unresolved candidates under `Open ambiguities`.
- Include a common industry term when its project-specific meaning or boundary
  matters. Exclude general programming vocabulary such as utility, timeout, or
  error type.
- Define domain identity, meaning, and stable behaviour. Do not record classes,
  tables, endpoints, queues, libraries, or other implementation mechanisms.
- Never infer ownership, cardinality, or an invariant from naming or schema
  alone. Record the evidence in the session ledger and confirm the domain fact.
- Preserve legal, vendor, partner, and legacy vocabulary as scoped aliases
  rather than erasing it. The same word may legitimately differ by context.
- Group terms when natural clusters improve navigation. Add examples or a short
  dialogue only when they resolve a real ambiguity; label hypothetical examples.
- Remove an ambiguity after its resolution is represented by canonical entries
  or invariants.

## Single- and multi-context repositories

A single-context repository normally uses one root `.ai_docs/CONTEXT.md`.

A multi-context repository uses `.ai_docs/CONTEXT-MAP.md` to list contexts and
domain-level relationships. Links are relative to the map itself:

```md
# Context Map

## Contexts

- [Ordering](../src/ordering/.ai_docs/CONTEXT.md) — owns order intent
- [Billing](../src/billing/.ai_docs/CONTEXT.md) — owns payment obligations
- [Fulfillment](../src/fulfillment/.ai_docs/CONTEXT.md) — owns delivery execution

## Domain relationships

- **Ordering → Fulfillment:** a confirmed Order becomes fulfillment work
- **Fulfillment → Billing:** a completed delivery creates a payment obligation
```

Record domain ownership and translation in the map. Put HTTP, events, queues,
shared types, and technology choices in ADRs only when they represent durable,
non-obvious decisions; otherwise leave them in code and technical documentation.

## Discovering topology

1. Read `.ai_docs/CONTEXT-MAP.md` when present and validate every link.
2. Search for existing `**/.ai_docs/CONTEXT.md` files even when no map exists.
3. If the map and filesystem disagree, treat the topology as unresolved.
4. A topic may span multiple contexts. Do not force it into one context.
5. Create a root context or map only in `apply` mode after the topology and
   destination are confirmed.
