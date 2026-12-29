# Add story launch

## Why

Work often starts from a Shortcut story. The user then creates the worktree, names the session and writes the first prompt by hand.

## What Changes

- Accept a story number or URL in the launch dialog.
- Prepare the worktree, the session name and the first prompt from it.

## Capabilities

### New Capabilities

- `story-launch`: session prepared from a Shortcut story.

### Modified Capabilities

None.

## Impact

Depends on `add-session-templates` for the prompt. No Shortcut call from cc-home, so no token to store.
