# Add load control

## Why

Several sessions run builds and tests at the same time. The computer slows down, and the session that the user looks at slows
down with the others. Debussy knows which session matters most, but it does nothing with it.

## What Changes

- Show the load of the computer, and the share of each session.
- Give each session a priority: pinned or on screen, then failed CI, then the others.
- Give less CPU to the sessions with a low priority, on Linux.
- Hold new sessions while the load is high, and start them in order when it falls.
- Pause the commands of low-priority sessions when the load is critical. Off by default.

## Capabilities

### New Capabilities

- `load-control`: load, priority, held launches and pauses.

### Modified Capabilities

- `sessions`: a new or resumed session can wait for the load to fall.

## Impact

- New module `load.py`, with tests. `system.py` gets the readings of each system.
- Three settings: `load_priority` (on), `load_hold` (on) and `load_pause` (off).
- Two files in `~/.local/state/debussy/`: `held.json` and `paused.json`.
- No new dependency, no root access, no network call, no write in `~/.claude`.
- Rollback: turn the three settings off. The load stays visible and Debussy acts on nothing.
