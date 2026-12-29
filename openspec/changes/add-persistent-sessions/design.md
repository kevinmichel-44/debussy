# Design

## Context

Not tried yet. The documentation says that agent view is a research preview, so its behaviour can change.

## Decisions

- **D1. Trial first.** Task 1 must answer the open questions. If one answer is bad, this change stops there.
- **D2. Use Claude Code's own service, not tmux.** It adds no dependency.

## Open Questions

- Does the recorded status line still run in an attached session, so that costs are kept?
- Does a background session move into a new worktree when it edits files, and does `worktree.bgIsolation` control it for one
  session only, without a change to the global settings?
- Can a session start in the background without a first prompt?

## Risks / Trade-offs

- [Forgotten sessions keep working and spending] → The list always shows them, with a stop action.
