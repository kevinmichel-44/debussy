# Design

## Context

Claude itself mostly waits for the network. The load is expected to come from what it starts: builds, tests, MCP servers.
Trial 1.1 checks this.

VTE can move each child process into its own systemd user scope, `vte-spawn-<id>.scope`. Debussy uses the default spawn flags,
so each pane should already have its own control group. Nothing in this design was run on the target computers yet: see Open
Questions.

## Goals / Non-Goals

**Goals:** the session on screen stays fast, the computer stays usable, and the user always sees why a session waits.

**Non-Goals:** a limit on memory per session, a fixed number of sessions, control of sessions in other terminals, slower
sessions on macOS, a manual order of all sessions.

## Decisions

- **D1. Weights, not limits.** `CPUWeight` shares the CPU only when programs compete for it. A low weight costs nothing on an
  idle computer, so Debussy sets it from the priority alone and needs no threshold. `nice` was rejected: a user without root
  usually cannot raise the priority again. `CPUQuota` was rejected: it wastes free CPU.
- **D2. Use the scope that VTE creates.** Debussy reads the scope in `/proc/<pid>/cgroup` and calls `SetUnitProperties` on the
  user's systemd over D-Bus, with `runtime` true. Nothing stays after a restart.
- **D3. Three tiers.** The list shows sessions by need for attention, so a manual order would conflict with it. A pin does the
  same job with one click.

  | Tier | Sessions | Weight |
  |---|---|---|
  | 1 | Pinned, or on screen | 100 |
  | 2 | An open pull request has a failed CI | 50 |
  | 3 | The others | 20 |

  100 is the systemd default, so Debussy never takes CPU from the other apps of the user. Inside a tier, the oldest session
  comes first.
- **D4. Measure the wait, not the use.** A CPU at 100 % is healthy if nothing waits. Linux gives the share of time lost in
  `/proc/pressure`. macOS has no equivalent: Debussy uses the load average per core and the memory pressure level.

  | Level | Linux | macOS |
  |---|---|---|
  | High | CPU `some avg10` ≥ 40, or available memory < 15 % | load per core ≥ 1.5, or memory warning |
  | Critical | CPU `some avg10` ≥ 80, or memory `some avg10` ≥ 20, or available memory < 7 % | load per core ≥ 3, or memory critical |

  These are starting values, to calibrate in 6.1. Without `/proc/pressure`, Linux uses the load average with the macOS values,
  and the available memory.
- **D5. Rise fast, fall slowly.** One reading every 2 seconds. A level rises after 5 readings in a row and falls after 15. Short
  peaks change nothing.
- **D6. Start one session at a time.** After each held start, Debussy waits 10 seconds and reads the load again.
- **D7. Pause commands, never Claude.** `SIGSTOP` on `claude` could cut its connection, and freezing the scope would stop it too.
  Debussy pauses only the process trees of the commands that a session runs, not its MCP servers.
- **D8. A pause is short.** A command can have a time limit in Claude Code, and that time probably runs during a pause. A pause
  lasts 60 seconds at most, and the session cannot be paused again for 2 minutes.
- **D9. Write before the signal.** `paused.json` holds the pid and start time of each process before `SIGSTOP`. After a crash,
  the next start resumes those that still match.

- **D10. CPU and memory have separate levels.** The level shown is the worst of the two, with its cause. High or critical on either
  one holds the launches. Only low memory offers sleep, because sleep frees little CPU.
- **D11. Free memory by sleep.** A pause keeps the memory, so only the end of a process gives it back. Debussy ends an idle
  session, which also ends its MCP servers, and keeps its row. Claude Code can resume the conversation, and Debussy already does so
  for an ended session.
- **D12. No memory limit per group.** `MemoryMax` makes the kernel kill processes. `MemoryHigh` slows the whole group, so Claude
  too. `MemoryLow` protects a group only if its parent groups have the same protection, which needs root.
- **D13. Ask first.** Debussy cannot see a message typed but not sent, and sleep loses it. Automatic sleep is therefore off by
  default.

## Risks / Trade-offs

- [Sleep loses a typed message or the permissions given for the session] → Automatic sleep off by default, 15 minutes idle at
  least, and the question says what is lost.
- [The first message after a wake costs more, because the prompt cache can be gone] → The question says so.

- [A paused command reaches its time limit and fails] → Pause off by default, 60 seconds at most, trial 1.3.
- [An MCP server is taken for a command] → Trial 1.3 finds a sure rule. Without one, the pause is not built.
- [A pause does not free memory] → It only stops the growth. Sleep frees memory, and the hold avoids new use.
- [The weight of a wrong group changes] → Debussy changes only a `vte-spawn-*.scope` that does not hold its own process.
- [Memory is counted twice between processes] → The share is shown as an estimate.
- [A held session is forgotten] → It stays in the list with its reason and a start button.

## Open Questions

- **Q1.** Does each pane have its own `vte-spawn` scope with the VTE of Ubuntu and Debian, and does the user's systemd accept
  `CPUWeight` on it?
- **Q2.** Which process holds the commands of a `claude --bg` session? If all background sessions share one group, they get no
  weight.
- **Q3.** How to tell a command from an MCP server among the children of `claude`? Does the time limit run during a pause?
- **Q4.** On macOS, does `taskpolicy` slow a process tree and restore it? If so, a later change can add it.
- **Q5.** How much memory does an idle session use with its MCP servers? Does it end cleanly, and what does a resume lose?
