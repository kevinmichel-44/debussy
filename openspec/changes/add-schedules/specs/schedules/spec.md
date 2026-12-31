## ADDED Requirements

### Requirement: Create a schedule

The user SHALL be able to create a schedule with a name, a folder, a first message and a time. The model, the effort, the
permission mode and a new worktree for each run SHALL be optional. The app SHALL offer to create it from a preset. It SHALL NOT
offer to skip all permissions. The user SHALL be able to edit, copy and remove a schedule.

#### Scenario: From a preset

- **WHEN** the user creates a schedule from the preset "Night CI"
- **THEN** the folder, the options and the message of the preset are filled in, and a later change of the preset does not change them

#### Scenario: Message with a field

- **WHEN** the message holds the field `{pr}`
- **THEN** the app refuses to save it, because nobody can fill the field at the time of the run

#### Scenario: Remove

- **WHEN** the user removes a schedule
- **THEN** its timer is removed, and the conversations of its runs are kept

### Requirement: Choose the time

The app SHALL accept every hour, every day, every weekday, every week, or a cron expression of five fields, in local time. It
SHALL show the next three runs before the user saves. It SHALL refuse an expression that it does not support, or with less than
one hour between two runs, and SHALL state the cause.

#### Scenario: Weekdays

- **WHEN** the user enters `30 8 * * 1-5` on a Friday at noon
- **THEN** the first run shown is Monday at 8:30

#### Scenario: Too often

- **WHEN** the user enters `*/5 * * * *`
- **THEN** the app refuses it and says that one hour is the minimum

### Requirement: Run without the window

A scheduled session SHALL start at its time while the user is logged in, whether the window is open or not. It SHALL run in the
background and SHALL NOT take the keyboard focus. When runs were missed because the computer was asleep or off, at most one
SHALL be made up for each schedule. On macOS, after a stop of the computer, the app SHALL offer that run and not start it.

#### Scenario: Window closed

- **WHEN** the time of a schedule comes while the window is closed
- **THEN** the session starts, and it is in the list when the user opens the window

#### Scenario: Three days off

- **WHEN** a daily schedule missed three runs because the computer was off
- **THEN** one run is made up on Linux, and one run is offered on macOS

### Requirement: Run now

The user SHALL be able to run a schedule at once, in the same way as at its time. After the creation of a schedule, the app SHALL
propose such a run. A run started by hand SHALL ignore the budget and the usage limits.

#### Scenario: Folder not trusted

- **WHEN** a run fails because Claude Code does not trust the folder yet
- **THEN** the app states the cause and offers to open a session there, where the user can give the trust

### Requirement: Skip a run

The app SHALL skip a run when the previous session of the schedule still works or waits for the user, when the daily budget is
reached, or when a known usage limit is at 90 % or more. It SHALL record the cause. When the previous session is idle, the app
SHALL stop it before the new run and SHALL keep its conversation.

#### Scenario: Previous run waits

- **WHEN** the session of yesterday still waits for a permission
- **THEN** the run of today is skipped, and To do still shows the session of yesterday

#### Scenario: Limit unknown

- **WHEN** no usage limit is known
- **THEN** the run starts

### Requirement: Show the result

A scheduled session SHALL have a mark and the name of its schedule in the list. When it waits, or when its result is not read, it
SHALL be in To do, even if it ended while the window was closed. While the window is open, the app SHALL send one notification
when the session ends or waits.

#### Scenario: Run of the night

- **WHEN** a run ended at 3:00 and the user opens the window at 9:00
- **THEN** To do shows its last answer, and opening it removes it from To do

### Requirement: Show the history

A page SHALL list the schedules with their next run, their last result and their cost over seven days. For each schedule, it SHALL
show the last 50 runs with their time, and their result: started, skipped or failed, with the cause. The user SHALL be able to
open the conversation of a run.

#### Scenario: Skipped run

- **WHEN** the daily budget stopped a run
- **THEN** the history shows "skipped" with the budget as the cause

#### Scenario: No schedule

- **WHEN** no schedule exists
- **THEN** the page says so and offers to create one

### Requirement: Pause schedules

The user SHALL be able to pause and restart one schedule, or all of them with one action. A paused schedule SHALL start no
session on its own, and SHALL make up no run after the restart. The app SHALL pause a schedule after three failed starts in a
row and SHALL say so.

#### Scenario: Pause all

- **WHEN** the user pauses all the schedules and closes the window
- **THEN** no scheduled session starts, and those that already run continue

#### Scenario: Skips are not failures

- **WHEN** three runs in a row are skipped because of the budget
- **THEN** the schedule stays active

### Requirement: Keep the timers right

At each start, the app SHALL compare the timers of the system with its schedules, and SHALL repair those that differ. It SHALL
change only the timers that it created. When the app is no longer installed, a timer SHALL start nothing. When the system
refuses a timer, the app SHALL state the cause and SHALL NOT show the schedule as active.

#### Scenario: App moved

- **WHEN** the app now runs from another folder
- **THEN** the timers call the app in its new folder after the next start

#### Scenario: No systemd

- **WHEN** the Linux system has no systemd for the user
- **THEN** the page says that schedules need it, and the rest of the app works
