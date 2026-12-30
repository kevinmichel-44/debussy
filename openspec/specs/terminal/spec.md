# terminal Specification

## Purpose

Run Claude sessions and shells in terminals and split panes, without losing running work by mistake.

## Requirements

### Requirement: Terminals and split panes

The app SHALL run Claude sessions and shells in terminals, and SHALL split a terminal to the right or to the bottom.

#### Scenario: Close one pane of a split

- **WHEN** the user closes one pane of a split terminal
- **THEN** the other pane takes its place and keeps running

### Requirement: Protect running sessions

The app SHALL ask before it closes a pane or the window that holds a running Claude session that would stop. It SHALL
close a pane attached to a background session without a question, and SHALL say that the session continues.

#### Scenario: Cancel

- **WHEN** the user cancels the question
- **THEN** nothing stops

#### Scenario: Background session

- **WHEN** the user closes a pane attached to a background session
- **THEN** the pane closes and the session stays in the list

### Requirement: Choose a theme

The settings SHALL offer several themes, with a preview. A choice SHALL apply at once to the whole window, to every open
terminal and to the next ones. The default SHALL be the Debussy theme, with the colours of the logo. At least two themes SHALL
be light. The text of the window and of the terminal SHALL have a contrast of at least 4.5:1 in each theme.

#### Scenario: Change the palette

- **WHEN** two terminals are open and the user chooses another theme
- **THEN** the window and both terminals take its colours, the programs keep running, and the choice is kept after a restart

#### Scenario: Unknown palette

- **WHEN** `config.json` names a theme that does not exist
- **THEN** the app uses the default theme
