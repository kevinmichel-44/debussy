# terminal Specification

## Purpose

Run Claude sessions and shells in tabs and split panes, without losing running work by mistake.

## Requirements

### Requirement: Tabs and split panes

The app SHALL run Claude sessions and shells in tabs, and SHALL split a tab to the right or to the bottom.

#### Scenario: Close one pane of a split

- **WHEN** the user closes one pane of a split tab
- **THEN** the other pane takes its place and keeps running

### Requirement: Protect running sessions

The app SHALL ask before it closes a pane, a tab or the window that holds a running Claude session that would stop. It SHALL
close a pane attached to a background session without a question, and SHALL say that the session continues.

#### Scenario: Cancel

- **WHEN** the user cancels the question
- **THEN** nothing stops

#### Scenario: Background session

- **WHEN** the user closes a pane attached to a background session
- **THEN** the pane closes and the session stays in the list
