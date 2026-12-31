## 1. Trial

- [ ] 1.1 On Linux, start `claude --bg` from a systemd user timer, with the window closed, and check that the session survives (Q1, Q2)
- [ ] 1.2 The same on macOS with a LaunchAgent, with a sleep during the scheduled time (Q1, Q2)
- [ ] 1.3 Run in a folder without trust, and record the error (Q3)
- [ ] 1.4 Check that the cost of a session without a terminal is recorded (Q4)
- [ ] 1.5 Record the results in design.md, and decide with the user: continue or stop

## 2. Data

- [ ] 2.1 Cron expression: parse, refuse, next runs, change of the clock in March and October, with tests
- [ ] 2.2 Conversion to `OnCalendar` and `StartCalendarInterval`, with tests that compare the next runs with those of the parser
- [ ] 2.3 Command `run-schedule`: lock, guards, stop of the previous session, start, history, with tests
- [ ] 2.4 Create, repair and remove the timers of each system, with tests in a temporary folder

## 3. Interface

- [ ] 3.1 Page "Schedules" with its history, in English and French
- [ ] 3.2 Dialog with the time, the next three runs and the presets
- [ ] 3.3 Run now, pause, pause all, by mouse and from the palette
- [ ] 3.4 Mark in the list, unread results in To do after a restart, notifications

## 4. Delivery

- [ ] 4.1 Remove the timers in `install.sh --uninstall`, and check that a removed `.deb` or `.app` starts nothing
- [ ] 4.2 Update the README, which says that no background service runs, and `openspec/config.yaml`

## 5. Validation

- [ ] 5.1 Run a daily schedule for a week, with one night asleep and one night off
- [ ] 5.2 Run the unit tests and the `linux` and `mac` jobs
