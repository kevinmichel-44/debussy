# persistent-sessions Specification

## Purpose

Keep sessions running when the window closes or crashes.

## Requirements

### Requirement: Run a session in the background

When the setting is on, the app SHALL start new sessions in the background and attach a pane to them. The setting SHALL be
off by default.

#### Scenario: Crash of the window

- **WHEN** the cc-home process is killed while a background session works
- **THEN** the session continues, and the next start lists it and can attach to it

### Requirement: Stop a background session

The app SHALL offer a stop action for a background session, with a confirmation when it is working.

#### Scenario: Stopped session

- **WHEN** the user stops a background session
- **THEN** its conversation is kept and can be resumed
