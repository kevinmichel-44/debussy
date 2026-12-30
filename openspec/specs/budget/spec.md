# budget Specification

## Purpose

Record the estimated cost of Claude sessions, show the plan limits and warn when a budget is reached.

## Requirements

### Requirement: Record estimated cost

The app SHALL record the estimated cost of each session it starts, per day, without a change to the Claude settings.

#### Scenario: Resumed session

- **WHEN** a session with a past cost is resumed and has no record yet
- **THEN** its past cost is not counted for today

### Requirement: Show plan limits

The app SHALL show the 5-hour and 7-day usage with their reset time, and SHALL show no value after a reset.

#### Scenario: No data yet

- **WHEN** no session started here has reported its limits
- **THEN** the card shows a dash and says when the value will be known

### Requirement: Show the cost of each day

The home page SHALL show the cost of the last seven days as columns, with the daily budget as a line. Each column SHALL give its
day and its cost on hover, and to a screen reader.

#### Scenario: Budget far above the costs

- **WHEN** the daily budget is more than twice the highest day
- **THEN** the line is hidden, so that the columns stay readable

### Requirement: Alert on budget

The app SHALL notify once when the daily or the session budget is reached. It SHALL NOT stop the session.

#### Scenario: Budget at zero

- **WHEN** a budget is 0
- **THEN** no alert is sent for it
