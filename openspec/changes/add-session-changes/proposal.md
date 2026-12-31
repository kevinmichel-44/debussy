# Add the changes of a session

## Why

Before a pull request, the user wants to read what the session changed. Today this needs another terminal or an editor.

## What Changes

- Show the number of changed files in the header of the session.
- Open a panel with the files and their diff, beside the terminal.
- Show the pull request of the session in the same header.

## Capabilities

### New Capabilities

- `session-changes`: files and diff of the folder of a session.

### Modified Capabilities

None.

## Impact

- New module `changes.py`, with tests. It reads with `git` only, and never changes the repository.
- Needs `refresh-interface`. Rollback: revert.
