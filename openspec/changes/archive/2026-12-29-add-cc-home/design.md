# Design

## Context

The tool must start fast, use little memory and need no installation on Ubuntu 24.04.

## Goals / Non-Goals

**Goals:** one window for sessions, budget and worktrees. No change to the Claude Code configuration.

**Non-Goals:** a hard spending cap, remote sessions, other coding agents, other operating systems.

## Decisions

- **D1. GTK 3 and VTE, not Electron or Tauri.** Both libraries come with the system, so there is nothing to build.
  VTE for GTK 4 is not installed by default.
- **D2. Read `~/.claude/sessions/*.json`, not `claude agents --json`.** A file read avoids one Node process every two
  seconds. The process start time guards against a reused pid.
- **D3. Record cost through a status line set with `--settings`.** The user status line still runs, with the same input.
  The global settings stay unchanged. The cost of sessions started elsewhere is unknown.
- **D4. Link a session to its pane through parent processes.** A session started by hand in a shell pane is found too.
- **D5. Remove worktrees without `--force`.** The state is checked again just before the removal.

## Risks / Trade-offs

- [Session files are an internal format] → Unknown status values are shown as they are. Unreadable files are skipped.
- [Closing the window stops its sessions] → Ask first, then offer to reopen them at the next start.
