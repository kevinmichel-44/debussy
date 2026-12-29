# sessions Specification

## Purpose

Show every Claude session of the user, start new ones, resume past ones and signal those that need attention.

## Requirements

### Requirement: List live sessions

The app SHALL list every live Claude session of the user, in this window or in another terminal, with its name, status,
model, effort and context size. It SHALL refresh the list every two seconds.

#### Scenario: Dead session file

- **WHEN** a session file names a process that ended or whose pid was reused
- **THEN** the session is not listed

#### Scenario: Session in another terminal

- **WHEN** the user selects an interactive session that runs in another terminal
- **THEN** the app explains how to move it and does not start a second copy

### Requirement: Start a session

The app SHALL start a session with a chosen folder, and optionally a model, an effort, a name and a new worktree.

#### Scenario: Default options

- **WHEN** the user changes nothing in the dialog
- **THEN** Claude starts with the user's own defaults

### Requirement: Resume a session

The app SHALL list recent sessions, filter them by title or folder, and resume one in its launch folder.

#### Scenario: Reopen the last sessions

- **WHEN** the app starts after a run that had open sessions
- **THEN** the home page offers to reopen them and starts nothing on its own

### Requirement: Signal a session that needs attention

The app SHALL mark a session as unread and send a desktop notification when it stops working out of view.

#### Scenario: Claude asks a question

- **WHEN** a session goes from `busy` to `waiting` and is not the visible one
- **THEN** its dot changes and a notification names the session
