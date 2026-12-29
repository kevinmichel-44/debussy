# Add cc-home

## Why

Claude Code sessions run in separate terminals. No single view shows their status, model, cost and context.
Git worktrees pile up: one repository has more than 70. The Electron alternative is too heavy.

## What Changes

- Add a desktop terminal with tabs and split panes, which runs Claude sessions and shells.
- Add a side list of every live session, with status, model, effort, context and cost.
- Add a home page with plan limits, estimated cost, budget alerts and past sessions to resume.
- Add a worktree page that opens, lists and safely removes worktrees.

## Capabilities

### New Capabilities

- `sessions`: live and past sessions, launch options, resume.
- `terminal`: tabs, split panes, search, links, close protection.
- `budget`: cost records, plan limits, alerts.
- `worktrees`: list, state, open, safe removal.

### Modified Capabilities

None.

## Impact

New standalone tool. It reads `~/.claude` and writes only in `~/.config/cc-home` and `~/.local/state/cc-home`.
Rollback: `./install.sh --uninstall`, then delete these two folders. A removed worktree can be created again from
its branch, but its git-ignored files are lost.
