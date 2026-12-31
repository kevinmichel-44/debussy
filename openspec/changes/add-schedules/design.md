# Design

## Context

Debussy has no background service, and its sessions stop with the window unless they run with `claude --bg`. A schedule must work
with the window closed. Claude Code has its own schedules: `/loop` lives inside one session, and those of the Desktop app need
that app open. Nothing in this design was run on the target computers yet: see Open Questions.

## Goals / Non-Goals

**Goals:** a run starts on time without the window, its result is easy to find, and a forgotten schedule cannot spend without
limit.

**Non-Goals:** runs while the user is logged out or the computer is off, a wake of the computer, runs in the cloud, triggers other
than time, chains of schedules, a shared file of schedules for a team.

## Decisions

- **D1. The system keeps the time.** One systemd user timer on Linux and one LaunchAgent on macOS for each schedule. A timer inside
  the window was rejected: it stops with the window. A line in `crontab` was rejected: it skips a run missed during sleep.
- **D2. One path for all runs.** The timer calls `run-schedule <id>`. "Run now" calls the same command, so a test proves the real
  path. The command reads the schedule from `config.json`, so the timer holds the id only, never the message.
- **D3. Always in the background.** The command starts the session with `claude --bg` and ends. The systemd service uses
  `KillMode=process`, because the default would kill the session with the command.
- **D4. Cron syntax, small subset.** Five fields with `*`, numbers, lists, ranges and steps. The forms for hour, day, weekday and
  week write the same expression. A day of the month together with a day of the week is refused: cron reads it as "or", systemd as
  "and".
- **D5. One hour between runs at least.** Each run starts a new session and spends usage. `/loop` covers short intervals.
- **D6. One missed run at most.** Linux uses `Persistent=true`. macOS starts a run missed during sleep, but not one missed while
  the computer was off. The app then offers it at the next start.
- **D7. Skip, never stack.** A new run is skipped while the session of the previous run works or waits. If it is idle, Debussy stops
  it first and keeps its conversation, so that finished runs do not keep memory.
- **D8. Nobody is there to say yes.** A session that needs a permission waits, and To do shows it. The user can choose the
  permission mode of the schedule, but Debussy does not offer `bypassPermissions`: a scheduled session can read text written by
  other people.
- **D9. Guards before the start.** The command reads the daily budget and the last known usage limits. `--max-budget-usd` works only
  with `--print`, so Debussy cannot cap the cost of one run.
- **D10. One file for each schedule.** `run-schedule` writes only `~/.local/state/debussy/schedules/<id>.json`: the last 50 runs. The
  window writes `config.json`. Two processes never write the same file, except two runs of one schedule, which take a lock.

## Risks / Trade-offs

- [`claude --bg` is a research preview and can change] → A failed start is recorded and shown. It is never retried on its own.
- [The timers stay after the app is removed] → The service runs only if the app file exists. `install.sh --uninstall` removes them.
- [The app moves to another folder] → At each start, the app compares the timers with the schedules and repairs them.
- [The usage limits are old when no session ran lately] → A limit whose window has reset is ignored, as on the home page.
- [A schedule keeps failing] → After three failures in a row, it pauses and says so.
- [Worktrees pile up] → The Worktrees page already removes those that are clean and merged.

## Open Questions

- **Q1.** Does a `claude --bg` session survive the end of the systemd service, and of the LaunchAgent?
- **Q2.** Does `claude --bg` find the login, the `PATH` and the keychain when no terminal started it?
- **Q3.** What does a run do in a folder that Claude Code does not trust yet? The persistent sessions show that `--bg` refuses it.
- **Q4.** Do the status line and the cost work for a session that nobody attached?
