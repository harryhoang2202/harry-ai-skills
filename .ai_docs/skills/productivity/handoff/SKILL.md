---
name: handoff
description: >
  Compact the current conversation into a handoff document for another agent
  to pick up. Use when the session is ending, transferring to another agent,
  or when the user requests a handoff or context summary.
argument-hint: "What will the next session be used for?"
---

Write a handoff document summarising the current conversation so a fresh agent can continue the work. Save it under `.ai_docs/handoff/`, named `handoff-<timestamp>.md`. Create the directory lazily.

Include a "suggested skills" section in the document, which suggests skills that the agent should invoke.

Do not duplicate content already captured in other artifacts (PRDs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.

Redact any sensitive information, such as API keys, passwords, or personally identifiable information.

If the user passed arguments, treat them as a description of what the next session will focus on and tailor the doc accordingly.

## Output format

Use these sections:

- **Current state** — what has been done and what remains.
- **Key decisions** — decisions already made, with links to PRDs, ADRs, issues, or diffs instead of duplicated text.
- **Touched files** — only files relevant to the next agent.
- **Validation** — tests, commands, checks, and their latest result.
- **Risks / blockers** — anything the next agent must handle carefully.
- **Suggested skills** — the smallest set of skills likely needed next, with why.
