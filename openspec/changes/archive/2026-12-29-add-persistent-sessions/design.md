# Design

## Context

Tried on 2026-12-29 with Claude Code 2.1.358 (see Findings). The documentation says that agent view is a research preview, so its behaviour can change.

## Decisions

- **D1. Trial first.** Task 1 must answer the open questions. If one answer is bad, this change stops there.
- **D2. Use Claude Code's own service, not tmux.** It adds no dependency.

- **D3. Fall back to a normal pane.** `claude --bg` refuses a folder that is not trusted yet. The app then starts the session
  in the pane, where Claude Code asks for the trust, and says that it will stop with the window.

## Findings

- The status line runs in an attached session, and the app records its cost. It also runs while no terminal shows the
  session.
- With `worktree.bgIsolation: none` in `--settings`, a session edits files in place. The global settings do not change.
- A session can start without a first prompt. It waits, idle.
- After `kill -9` of cc-home during a command, the session finished it. The next start listed it and attached to it.
- A stopped session can be resumed with its conversation.

## Risks / Trade-offs

- [Forgotten sessions keep working and spending] → The list always shows them, with a stop action.
