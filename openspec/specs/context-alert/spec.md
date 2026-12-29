# context-alert Specification

## Purpose

Warn when the context of a session becomes large, before it costs too much.

## Requirements

### Requirement: Show context use

The app SHALL show the context of each session as a percentage when the window size is known, and in tokens otherwise.

#### Scenario: Session of another terminal

- **WHEN** the window size is unknown
- **THEN** the app shows tokens and no percentage

### Requirement: Alert on a large context

The app SHALL notify once when a session passes its threshold: 80 % or 300,000 tokens by default. Both SHALL be editable,
and 0 SHALL turn the alert off.

#### Scenario: After a compaction

- **WHEN** the context falls below the threshold and passes it again
- **THEN** the app notifies again

#### Scenario: No automatic action

- **WHEN** the threshold is passed
- **THEN** the app sends nothing to the session
