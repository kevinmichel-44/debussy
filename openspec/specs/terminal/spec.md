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

### Requirement: Choose the terminal colours

The settings SHALL offer several colour palettes for the terminal, with a preview. A choice SHALL apply at once to every open
terminal, and to the next ones. It SHALL NOT change the rest of the window. The text SHALL have a contrast of at least 4.5:1
in each palette.

#### Scenario: Change the palette

- **WHEN** two terminals are open and the user chooses another palette
- **THEN** both terminals take its colours, their programs keep running, and the choice is kept after a restart

#### Scenario: Unknown palette

- **WHEN** `config.json` names a palette that does not exist
- **THEN** the terminal uses the Padam palette
