# Add worktree cleanup

## Why

The configured folders hold more than 200 worktrees. Removal works one at a time. After a squash merge, the remote branch is
deleted, so its commits look unpushed and the removal is refused although the work is merged.

## What Changes

- Select several worktrees and remove them in one action.
- Show the size on disk.
- Recognise a merged pull request, and accept its commits as safe.

## Capabilities

### New Capabilities

- `worktree-cleanup`: bulk removal, size, merged state.

### Modified Capabilities

- `worktrees`: accept the commits of a merged pull request.

## Impact

Depends on `add-pr-status` for the merged state. With GitHub calls off, unpushed commits block the removal as before. Removal keeps the branch. Git-ignored files are lost for good.
