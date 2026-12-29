# Add pr status

## Why

The user follows each pull request until its CI is green and its review comments are answered. This state is on GitHub, away
from the session that did the work.

## What Changes

- Show the pull requests of each session with their state, CI result and open review threads.
- Notify when the CI ends.
- Allow the user to turn all GitHub calls off.

## Capabilities

### New Capabilities

- `pr-status`: pull requests linked to sessions.

### Modified Capabilities

None.

## Impact

First network use in cc-home, through the user's own `gh` login. cc-home reads and stores no token. Read-only calls.
Depends on `redesign-ui` for the settings dialog and on `add-attention-queue` for the detail view.
