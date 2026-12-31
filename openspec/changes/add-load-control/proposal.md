# Add load control

## Why

Several sessions run builds and tests at the same time. The computer slows down, and the session that the user looks at slows
down with the others. Idle sessions also keep their memory, with their MCP servers. Debussy knows which session matters most,
but it does nothing with it.

## What Changes

- Show the load of the computer, and the share of each session.
- Give each session a priority: pinned or on screen, then failed CI, then the others.
- Give less CPU to the sessions with a low priority, on Linux.
- Hold new sessions while the load is high, and start them in order when it falls.
- Put idle sessions to sleep to free memory: the process ends, the conversation stays, and opening the row resumes it. Debussy
  offers it when memory is low. It does it alone only if the user turns that on.
- Pause the commands of low-priority sessions when the load is critical. Off by default.

## Capabilities

### New Capabilities

- `load-control`: load, priority, held launches, sleep and pauses.

### Modified Capabilities

- `sessions`: a new or resumed session can wait for the load to fall.

## Impact

- New module `load.py`, with tests. `system.py` gets the readings of each system.
- Four settings: `load_priority` (on), `load_hold` (on), `load_sleep` (off) and `load_pause` (off).
- Two files in `~/.local/state/debussy/`: `held.json` and `paused.json`.
- No new dependency, no root access, no network call, no write in `~/.claude`.
- Rollback: turn the four settings off. The load stays visible and Debussy acts only when the user asks for it.
