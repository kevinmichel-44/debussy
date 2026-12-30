# platforms Specification

## Purpose

State what the app does on Linux and macOS, and how it is delivered on each.

## Requirements

### Requirement: Run on Linux and macOS

The app SHALL find the live sessions, their terminals and the folder of each terminal on both systems. It SHALL NOT take a new
process that reuses the number of an ended session for that session.

#### Scenario: Reused process number on macOS

- **WHEN** a process started after the session with the same number
- **THEN** the session is not listed

### Requirement: Use the keys of the system

On macOS, Cmd SHALL replace Ctrl+Maj in the shortcuts, and Option SHALL stay free to type characters. Cmd+C and Cmd+V in a text
field SHALL act on that field.

#### Scenario: New terminal

- **WHEN** the user presses Cmd+T on macOS
- **THEN** a terminal opens with a login shell

### Requirement: Deliver a self-contained app for macOS

The macOS app SHALL run without Homebrew. The programs that it starts SHALL NOT receive its internal library paths.

#### Scenario: Release

- **WHEN** a tag `v1.2.3` is pushed and the checks pass on both systems
- **THEN** the release holds the `.dmg` and the `.deb`
