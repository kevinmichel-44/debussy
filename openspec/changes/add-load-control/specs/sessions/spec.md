## MODIFIED Requirements

### Requirement: Start a session

The app SHALL start a session with a chosen folder, and optionally a model, an effort, a name and a new worktree. When the load
control holds the session, the app SHALL say so at once and SHALL keep every choice for the start.

#### Scenario: Default options

- **WHEN** the user changes nothing in the dialog
- **THEN** Claude starts with the user's own defaults

#### Scenario: Held session

- **WHEN** the user starts a session with a new worktree while the load is high
- **THEN** a message says that the session waits, and the worktree is created only at the start

### Requirement: Resume a session

The app SHALL list recent sessions, filter them by title or folder, and resume one in its launch folder. The load control can
hold a resumed session, but not one that wakes from sleep.

#### Scenario: Reopen the last sessions

- **WHEN** the app starts after a run that had open sessions
- **THEN** the home page offers to reopen them and starts nothing on its own

#### Scenario: Resume twice

- **WHEN** the user resumes a session that is already held
- **THEN** the app selects its row and does not add a second one
