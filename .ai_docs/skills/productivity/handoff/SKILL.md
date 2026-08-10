---
name: handoff
description: >
  Create a durable, verified Markdown handoff artifact for transferring active
  work to another agent or future session. Use when the user explicitly asks
  to write or save a handoff artifact for that transfer. Do not use for
  meta-review of this skill, ordinary status updates, generic chat summaries,
  or recaps that should remain in chat.
---

# Create a handoff artifact

Write one continuation artifact that lets a fresh agent resume from workspace
evidence rather than conversation memory. If the user did not explicitly ask
for a saved transfer artifact, answer in chat and do not write a file.

Treat the user's requested next-session focus as the handoff scope. Do not
expand that scope merely to make the document more comprehensive.

## Protect the working tree

- Limit writes to lazily creating `.ai_docs/handoff/` when absent and creating
  at most one new handoff artifact inside it.
- Treat every pre-existing staged, unstaged, and untracked change as
  user-owned unless there is direct evidence otherwise.
- Do not clean, stash, stage, commit, revert, reformat, or edit existing work.
- Use workspace-relative paths, which are repository-relative when Git is
  available. Avoid absolute paths that expose personal directory names.
- Only the coordinating agent creates the artifact. Subagents may gather
  read-only evidence or return drafts, but must not write competing handoffs.

## Establish repository truth

Before drafting, inspect the workspace and record an evidence cutoff in UTC:

1. Detect whether the workspace is a Git worktree. When it is, inspect status,
   the current branch or detached-HEAD state, and resolve the full HEAD commit.
   If HEAD has no commit yet, record `unborn HEAD (no commit)` instead of
   treating resolution failure as a blocker. When the workspace is not a Git
   worktree, record `not a Git worktree` and do not invent branch, commit, or
   working-tree state.
2. In a Git worktree, inspect relevant staged and unstaged diffs and relevant
   untracked files without changing them. Outside Git, inspect the relevant
   workspace files and explicitly mark staged, unstaged, and commit state as
   unavailable.
3. Locate existing PRDs, plans, ADRs, issues, prior handoffs, commits, and other
   artifacts that already capture the work. Reference them instead of copying
   their contents.
4. Inspect the files and tests relevant to the transfer. Verify that referenced
   paths and artifacts exist.
5. Verify validation claims against results available in the current
   environment. Run safe, proportionate checks when useful; otherwise state
   exactly what was not run and why.

Immediately before publishing the artifact, refresh the applicable Git state or
non-Git workspace evidence. If state changed materially while drafting,
re-render the candidate handoff.

Distinguish every material statement by provenance:

- **Observed**: verified from the workspace, command output, or current tool
  result.
- **Reported**: stated in the conversation but not independently verified.
- **Inferred**: a conclusion derived from named evidence.
- **Unknown**: information that could not be established.

Never present reported or inferred information as observed fact. Do not claim
a test passed merely because the conversation says it did.

## Avoid duplicate artifacts and content

Search existing handoffs before creating another. If an existing handoff has
the same focus and still matches the verified Git or non-Git workspace identity,
state, decisions, and validation evidence, validate it read-only and return its
path instead of creating a duplicate. Otherwise create a new artifact and link
to or supersede relevant existing material. Summarize only the delta needed for
continuation; do not reproduce PRDs, plans, ADRs, issues, commits, diffs, logs,
or test output already stored elsewhere.

## Exclude sensitive data

Before drafting, scan the selected source material for secrets and unnecessary
personally identifiable information without echoing matched values. Do not read
credential stores or unrelated environment files. Treat credentials, API keys,
tokens, cookies, passwords, private keys, private endpoints, personal contact
details, and user identifiers as sensitive.

Reference the safe location or describe the category when the next agent needs
to know that sensitive configuration exists. Never copy the value. Replace any
necessary mention with a specific placeholder such as `[REDACTED API TOKEN]`.

Render the complete candidate bytes before publishing. Include in its
**Validation** section the source-scan method, time, result, and limitations,
then the pre-publish candidate-scan method, time, result, and limitations,
without disclosing matched values. Scan the exact rendered candidate, including
those records. If either the content or recorded result changes, re-render and
scan again. Publish only candidate bytes whose recorded pre-publish result
matches the final scan.

Do not put the artifact's own digest, exclusive-publish result, or post-publish
scan result inside the artifact; those depend on the final published bytes and
belong in the chat report.

## Publish without overwrite

Create `.ai_docs/handoff/` lazily. Name a new artifact:

`handoff-<YYYYMMDDTHHMMSSZ>-<nonce>.md`

Use the current UTC time and a fresh, unpredictable nonce such as eight
lowercase hexadecimal characters. Compute the exact byte count and SHA-256
digest of the clean candidate. Publish those exact bytes with an
exclusive/no-clobber operation that fails if the path exists. If a collision
occurs, leave the pre-existing path untouched, generate a new nonce, and retry.
Never overwrite, append to, redact, remove, or otherwise modify a pre-existing
handoff.

After publishing, verify that the new file's byte count and digest match the
candidate, then scan the published file for sensitive data and unnecessary PII.
If integrity verification fails or the post-publish scan finds a hit, remove
only the artifact successfully created by this run, report failure, and do not
return a handoff path. Never modify or remove a pre-existing collision target.

## Required document structure

Use these sections:

1. **Metadata**
   - Artifact ID and related or superseded handoff path, or `None`
   - Creation time and evidence cutoff in UTC
   - Workspace name and VCS state: branch, detached HEAD, unborn HEAD, or
     `not a Git worktree`; full HEAD commit or `None`
   - Intended recipient and requested continuation focus
   - Concise Git working-tree or non-Git workspace-state summary
2. **Scope**
   - In scope and explicitly out of scope
3. **Current state**
   - What is complete, in progress, and remaining, with provenance labels
4. **Decisions**
   - Decisions and rationale, each linked to its source artifact or evidence
5. **Touched files**
   - Only transfer-relevant files; identify staged, unstaged, and untracked
     state when Git provides it, otherwise mark version-control state unavailable
6. **Validation**
   - Exact command or check, exit status, concise exact result, observation
     time, and anything not run
   - The intended exclusive/no-clobber publish method; report its actual result,
     exact byte count, and SHA-256 digest in chat
   - Separate results for the source-material scan and the exact pre-publish
     candidate scan
7. **Risks / blockers**
   - Concrete hazards, unresolved dependencies, and dirty-tree concerns
8. **Next actions**
   - Ordered, independently actionable steps with completion evidence
9. **Suggested skills**
   - The smallest set of existing, verified skills useful for the next actions,
     with one-line reasons; write `None` when no skill is needed
10. **Provenance / unknowns**
    - Evidence sources, reported or inferred claims, conflicts, and remaining
      unknowns

Use relative Markdown links for workspace artifacts and verify their targets.
For external artifacts, include a stable URL only when already available and
safe to disclose.

## Validate and report

After exclusive publication and before returning:

- Verify the filename format, uniqueness, file existence, and non-empty content.
- Verify every required section appears once.
- Resolve every local Markdown link from the handoff file's directory.
- Verify the published byte count and SHA-256 digest against the exact candidate
  bytes.
- Run the post-publish sensitive-data and PII scan. On any hit, remove only the
  newly created unsafe artifact and fail; never edit or remove a pre-existing
  handoff.
- Re-check applicable Git or non-Git workspace state and report concurrent or
  unexpected changes; do not modify them.
- Confirm observed claims still match the final workspace snapshot.

Return the workspace-relative handoff path and a concise chat report containing
the exclusive-publish result, candidate and published byte count and SHA-256
digest, post-publish scan result, and other validation results. Do not paste the
full handoff into chat. When reusing a pre-existing handoff, report read-only
validation instead and do not claim that publication occurred.
