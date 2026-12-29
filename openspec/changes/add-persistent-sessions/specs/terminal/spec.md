## MODIFIED Requirements

### Requirement: Protect running sessions

The app SHALL ask before it closes a pane, a tab or the window that holds a running Claude session that would stop. It SHALL
close a pane attached to a background session without a question, and SHALL say that the session continues.

#### Scenario: Cancel

- **WHEN** the user cancels the question
- **THEN** nothing stops

#### Scenario: Background session

- **WHEN** the user closes a pane attached to a background session
- **THEN** the pane closes and the session stays in the list
