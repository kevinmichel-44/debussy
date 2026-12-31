## ADDED Requirements

### Requirement: Show the load

The app SHALL read the CPU and memory load of the computer every 2 seconds, and SHALL show a level: normal, high or critical.
The level SHALL have a word and a shape as well as a colour. The level SHALL rise after 10 seconds above a threshold and fall
after 30 seconds below it. CPU and memory SHALL each have a level. The app SHALL show the worst one with its cause. A reading
SHALL NOT block the window.

#### Scenario: Short peak

- **WHEN** the CPU load passes the high threshold for 4 seconds
- **THEN** the level stays normal

#### Scenario: Memory low, CPU free

- **WHEN** 9 % of the memory is available and the CPU is free
- **THEN** the level is high, with the cause "memory"

#### Scenario: Reading not available

- **WHEN** the system gives no load reading
- **THEN** the app says that the load is unknown, starts sessions at once and pauses nothing

### Requirement: Show the share of each session

The app SHALL show, for each live session, the CPU and memory used by its process and all the processes that it started. The CPU
SHALL be a share of the whole computer. The app SHALL present the memory as an estimate.

#### Scenario: Build in a session

- **WHEN** a session runs a build that uses 6 of 12 cores
- **THEN** that session shows about 50 % of the CPU

#### Scenario: Session of another terminal

- **WHEN** a session runs in another terminal
- **THEN** its share is shown, and the app never slows or pauses it

### Requirement: Rank the sessions

The app SHALL rank the sessions in three tiers: first those that are pinned or on screen, then those with an open pull request
whose CI failed, then the others. Inside a tier, the oldest session SHALL come first. The user SHALL be able to pin and unpin a
session by mouse and from the palette. A pin SHALL survive a restart of the app.

#### Scenario: Change of screen

- **WHEN** the user opens a session of the last tier
- **THEN** it moves to the first tier at once, and the session that it replaces returns to its own tier

#### Scenario: GitHub turned off

- **WHEN** the GitHub setting is off
- **THEN** no session is in the second tier

### Requirement: Share the CPU by rank

On Linux, when the setting is on, the app SHALL give each session of this window a CPU weight that follows its tier. The setting
SHALL be on by default. A session SHALL still use all the free CPU. No session SHALL get a higher weight than the other apps of
the user. The app SHALL change only a control group that holds one terminal of this window and not the app itself.

#### Scenario: Two builds at the same time

- **WHEN** the session on screen and a session of the last tier both need all the cores
- **THEN** the session on screen gets most of the CPU

#### Scenario: One build alone

- **WHEN** only a session of the last tier needs the CPU
- **THEN** it runs at full speed

#### Scenario: No control group

- **WHEN** the terminal has no control group of its own, or the system refuses the change
- **THEN** the session runs normally, and the settings say that the CPU cannot be shared

#### Scenario: Setting turned off

- **WHEN** the user turns the setting off
- **THEN** every session gets the default weight back

### Requirement: Hold new sessions under load

When the setting is on and the level is high or critical, the app SHALL hold each new or resumed Claude session. The setting
SHALL be on by default. A held session SHALL show in the list with its name, its folder and the reason. The user SHALL be able
to start it at once, pin it or remove it. A shell and a `claude` command of the Extensions page SHALL never be held.

#### Scenario: Launch under high load

- **WHEN** the user starts a session while 9 % of the memory is available
- **THEN** the session is held, with the reason "9 % of memory available"

#### Scenario: Start at once

- **WHEN** the user selects "Start now" on a held session
- **THEN** it starts, whatever the load

#### Scenario: Setting turned off

- **WHEN** the user turns the setting off while sessions are held
- **THEN** they start, one at a time

### Requirement: Start the held sessions in order

When the level returns to normal, the app SHALL start the held sessions one at a time: pinned first, then the oldest. It SHALL
wait 10 seconds between two starts, and SHALL stop if the level rises again. A held start SHALL NOT take the keyboard focus.

#### Scenario: Load rises again

- **WHEN** three sessions are held, one starts, and the level becomes high
- **THEN** the two others stay held

#### Scenario: Folder removed

- **WHEN** the folder of a held session no longer exists when it should start
- **THEN** the session is not started, its row shows the cause, and the next one starts

### Requirement: Keep the held sessions

The app SHALL keep the held sessions, with their first message, when the window closes or crashes. After a restart, it SHALL
list them and SHALL start none until the user asks for it.

#### Scenario: Window closed

- **WHEN** the user closes the window with two held sessions, then opens it again
- **THEN** both are in the list with their first message, and neither starts on its own

### Requirement: Put a session to sleep

The user SHALL be able to put an idle session of this window to sleep, by mouse and from the palette. The app SHALL end its
process and its MCP servers, and SHALL keep its row with the word "asleep". The app SHALL first say how much memory this frees,
that a message typed but not sent is lost, and that the next message can cost more. A session that works, waits for the user or
runs a command in the background SHALL NOT be put to sleep.

#### Scenario: Wake

- **WHEN** the user opens a session that is asleep
- **THEN** its conversation resumes in the same terminal at once, whatever the load

#### Scenario: Background command

- **WHEN** an idle session still runs a server in the background
- **THEN** the sleep action is not offered

#### Scenario: Process that does not end

- **WHEN** the process still runs 10 seconds after the request
- **THEN** the app does not force it, and says that the session stays awake

### Requirement: Free memory when it is low

When the memory level is high or critical, the app SHALL offer to put to sleep the sessions that have been idle for 15 minutes
and are not in the first tier. The offer SHALL list them by memory used, largest first, with the total. It SHALL also name the
session that uses the most memory, even if it works.

#### Scenario: Offer

- **WHEN** the memory level becomes high and three sessions have been idle for an hour
- **THEN** the app lists them with their memory, and none stops before the user accepts

#### Scenario: Unread result

- **WHEN** a session has a result that the user has not read
- **THEN** it is neither offered nor put to sleep automatically

#### Scenario: One session uses the memory

- **WHEN** the memory level is critical and a working session uses most of it
- **THEN** the app names that session and its memory, and does not stop it

### Requirement: Sleep automatically

When the setting for automatic sleep is on and the memory level is high or critical, the app SHALL put the offered sessions to
sleep without a question, largest first, one every 10 seconds, until the memory level is normal. The setting SHALL be off by
default.

#### Scenario: Automatic sleep

- **WHEN** the setting is on and the memory level returns to normal after one sleep
- **THEN** the other idle sessions stay awake

### Requirement: Pause commands under critical load

When the setting is on and the level is critical, the app SHALL pause the commands that a session of this window runs, starting
with the lowest rank, one session every 10 seconds. The setting SHALL be off by default. The app SHALL NOT pause the `claude`
process, an MCP server, a session of the first tier or a shell that the user opened.

#### Scenario: Critical load

- **WHEN** the level becomes critical and two sessions of the last tier run tests
- **THEN** the tests of the most recent session pause first, and its row says "paused" with the reason

#### Scenario: Only sessions of the first tier

- **WHEN** the level is critical and only the session on screen runs a command
- **THEN** nothing is paused

### Requirement: Resume paused commands

The app SHALL resume paused commands when the level is no longer critical, highest rank first, one session every 10 seconds. It
SHALL resume them at once after 60 seconds, when the user opens or pins the session, when the setting is turned off, and when
the window closes. It SHALL NOT pause the same session again for 2 minutes.

#### Scenario: Open a paused session

- **WHEN** the user opens a paused session
- **THEN** its commands resume at once

#### Scenario: Load stays critical

- **WHEN** a session is paused for 60 seconds and the level is still critical
- **THEN** its commands resume, and the app pauses the next session in rank if there is one

#### Scenario: Crash of the window

- **WHEN** the app is killed while a command is paused
- **THEN** the next start resumes it, unless its process number now belongs to another process

### Requirement: Explain each action

The app SHALL state the cause of each hold, each automatic sleep and each pause on the row of the session. It SHALL send one
notification at its first action or offer of a period of load, and none for the next ones. The settings
SHALL name each action that the system does not support.

#### Scenario: Five launches under load

- **WHEN** the user reopens five sessions while the level is high
- **THEN** one notification is sent, and five rows state the reason

#### Scenario: macOS

- **WHEN** the user opens the settings on macOS
- **THEN** the option that shares the CPU is disabled, and its text says that it needs Linux
