## ADDED Requirements

### Requirement: Follow a running CI

While a job of an open pull request runs or is queued, the app SHALL read its state every 10 seconds, and SHALL show the number
of finished jobs, the running jobs with their duration, and the failed jobs. Skipped jobs SHALL NOT count. A click on a job
SHALL open its log. Without a running CI, the app SHALL read GitHub at most once a minute.

#### Scenario: A job fails before the end

- **WHEN** one job fails while others still run
- **THEN** the failed job shows first, and the pull request moves to the top of the list

#### Scenario: Check that waits for a person

- **WHEN** the only unfinished check waits for an approval
- **THEN** the app keeps the slow pace
