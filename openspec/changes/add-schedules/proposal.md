# Add scheduled sessions

## Why

Some work comes back every day or every week: read the failed CI of the night, review dependencies, prepare a summary. The user
must open Debussy and start each session by hand.

## What Changes

- Start a session from a schedule: every hour, day, weekday or week, or a cron expression.
- Run it even when the window is closed, while the user is logged in.
- Skip a run when the previous one is not finished, or when a budget or usage limit is reached.
- Show each result in To do, with a history of the runs.
- Pause one schedule, or all of them.

## Capabilities

### New Capabilities

- `schedules`: sessions that start at a chosen time.

### Modified Capabilities

None.

## Impact

- New module `schedules.py`, with tests, and a new page "Schedules".
- New command `run-schedule <id>`, next to `statusline`.
- Timers of the system: `~/.config/systemd/user/debussy-*` on Linux, `~/Library/LaunchAgents/io.github.debussy.*` on macOS.
- Uses `claude --bg`, like the persistent sessions, even when that setting is off.
- No new dependency, no root access, no daemon of Debussy, no write in `~/.claude`.
- Rollback: remove the schedules in the app, which removes the timers. The conversations are kept.
