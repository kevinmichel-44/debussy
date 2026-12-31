## 1. Trial

- [ ] 1.1 On Linux, find the scope of two panes, set `CPUWeight` 20 and 100, run a build in both and compare their CPU (Q1)
- [ ] 1.2 Start two `claude --bg` sessions and record the control group of their commands (Q2)
- [ ] 1.3 Tell a command from an MCP server, then pause a command for 60 seconds, resume it,
  and check its result and its time limit (Q3)
- [ ] 1.4 On macOS, read the load, the memory pressure and the CPU time of a process tree, and try `taskpolicy` (Q4)
- [ ] 1.5 Record the results in design.md, and decide with the user which parts to build

## 2. Load and shares

- [ ] 2.1 Readings of each system in `system.py`, with a fallback and tests on saved samples
- [ ] 2.2 Levels with a slow fall in `load.py`, tested with a fake clock
- [ ] 2.3 CPU and memory of each session from one scan of the processes, in the background
- [ ] 2.4 Load in the status bar and shares in the list, in English and French
- [ ] 2.5 Measure the cost with 10 sessions: less than 1 % of one core

## 3. Priority and held sessions

- [ ] 3.1 Tiers and pins, with tests
- [ ] 3.2 CPU weights over D-Bus, never on the group of the app, with tests
- [ ] 3.3 One entry point for new, preset, story, resumed and reopened sessions, which starts or holds them
- [ ] 3.4 Held sessions: order, one start at a time, `held.json`, restart, with tests
- [ ] 3.5 Group "On hold" in the list, with start, pin and remove, by mouse and from the palette
- [ ] 3.6 Section "Performance" in the settings

## 4. Pause, only if 1.3 is conclusive

- [ ] 4.1 Choice of the commands to pause, with tests that exclude `claude`, MCP servers and the first tier
- [ ] 4.2 Pause and resume, `paused.json` written before the signal, check of the start time, with tests
- [ ] 4.3 Kill the window during a pause and check that the command resumes at the next start

## 5. Validation

- [ ] 5.1 Use it for a working day, then adjust the thresholds of D4
- [ ] 5.2 Run three builds at the same time and check that the session on screen and the desktop stay responsive
- [ ] 5.3 Run the unit tests and the `linux` and `mac` jobs, then update the README
