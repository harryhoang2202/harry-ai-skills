---
name: grill-me
description: >
  Run an interactive, iterative interview that stress-tests a plan or design one
  high-impact decision at a time. Use when the user explicitly asks to start or
  continue being grilled, requests a question-by-question stress test, invokes
  $grill-me, or answers the pending question or issues a session command while a
  Grill Me session is visibly active. Do not use for a one-shot critique,
  meta-review of this skill, ordinary planning advice, or documentation
  reconciliation; use grill-with-docs for the latter.
---

# Grill Me

Drive the plan toward shared, testable understanding through a focused dialogue. Prioritize decisions that can materially change goals, scope, architecture, risk, sequencing, or success criteria.

## Scope

- While a Grill Me session is visibly active, treat a direct answer to its
  pending question or any session command below as automatic continuation. The
  user does not need to repeat the invocation or explicitly say `continue`.
- Treat `stop` as immediate termination. After `stop`, require a new explicit
  request or invocation before starting another session. `wrap up` closes the
  session after its summary and has the same restart boundary.
- On every continuation, reconstruct the decision ledger from visible
  conversation and repository evidence. Do not assume unrecorded state from an
  earlier turn.

## Ground the interview

- Establish the plan, intended outcome, actors, constraints, and current uncertainties from the conversation.
- When a question can be answered from the repository, inspect relevant code, tests, configuration, and existing docs before asking. Prefer repository evidence over user recall.
- Keep exploration read-only by default. Do not edit files, run state-changing commands, or implement the plan unless the user separately authorizes that work.
- Distinguish observed evidence, user-confirmed facts, and assumptions. Do not present an inference as settled fact.

## Maintain a decision ledger

Track each material branch with one of these states:

- `confirmed`: answer and rationale are sufficiently clear.
- `open`: unresolved and currently relevant.
- `deferred`: intentionally postponed, with the reason or evidence needed to resume.
- `out-of-scope`: explicitly excluded from this plan.

Record dependencies between decisions and revise the ledger when later answers invalidate earlier conclusions. Do not ask again about a resolved item unless new evidence creates a specific conflict.

## Run the dialogue

1. Select the highest-impact unresolved decision whose answer unlocks downstream choices.
2. Share only the context needed to answer it, including relevant repository evidence and why the decision matters.
3. Ask exactly one question per turn. Do not hide multiple decisions inside sub-parts.
4. After the answer, update the ledger, resolve dependent branches where possible, and choose the next question.
5. Give a compact checkpoint when a major branch closes, assumptions change, or the user asks for one. State what is confirmed, what remains open, and what changed.

Offer a recommended answer only when the available evidence supports one. Put
this compact block immediately before the question so its epistemic status is
not lost in prose:

- **Recommendation:** the proposed answer.
- **Assumptions:** facts that must hold for it to remain sound.
- **Trade-off:** the main cost or downside.
- **Confidence:** `low`, `medium`, or `high`, with one evidence-based reason.

If evidence is insufficient, say so and propose the smallest useful experiment,
lookup, prototype, or decision process instead of manufacturing a preference.

Avoid low-value loops: do not ask questions that cannot affect the plan, revisit settled wording without a concrete ambiguity, or explore theoretical branches with no plausible path to execution. There is no arbitrary question or round limit; continue while material uncertainty remains and the user wants to proceed.

Honor these commands at any point:

- `skip`: leave the current question open and move to the next useful branch.
- `defer`: mark the current decision `deferred` and record what would unblock it.
- `use recommendation`: confirm the stated recommendation, including its assumptions.
- `wrap up`: stop asking, summarize the current state including unresolved
  items, and close the session.
- `stop`: end the session immediately with a minimal state summary; do not
  resume until the user explicitly starts it again.

## Stop and summarize

Stop when the user requests it or when the material goals, actors, constraints, boundaries, failure and edge cases, trade-offs, success criteria, and next steps are either `confirmed`, deliberately `deferred`, or `out-of-scope`. Verify this condition against the ledger rather than declaring completion from conversational momentum.

End with a compact summary of:

- confirmed decisions and their rationale;
- assumptions and supporting evidence;
- deferred or open questions, with dependencies;
- explicit out-of-scope items;
- agreed next steps and validation actions.
