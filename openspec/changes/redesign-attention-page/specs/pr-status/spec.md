## ADDED Requirements

### Requirement: Show jobs as segments

Each pull request SHALL show one segment for each job. Passed, failed, running and waiting jobs SHALL have different heights as
well as colours. A text SHALL give the name of the failed jobs, or the number of finished jobs. Above 24 jobs, one bar SHALL
replace the segments.

#### Scenario: Greyscale display

- **WHEN** the window is seen without colour and one of 12 jobs failed
- **THEN** its segment is the tallest, and the text names the job

## MODIFIED Requirements

### Requirement: Follow a running CI

While a job of an open pull request runs or is queued, the app SHALL read its state every 10 seconds, and SHALL show the number
of finished jobs. When the user opens the row, it SHALL show the running jobs with their duration and the failed jobs, and a
click on a job SHALL open its log. Skipped jobs SHALL NOT count. Without a running CI, the app SHALL read GitHub at most once a
minute.

#### Scenario: A job fails before the end

- **WHEN** one job fails while others still run
- **THEN** the row names the failed job, and the pull request moves to the top of the list

#### Scenario: Check that waits for a person

- **WHEN** the only unfinished check waits for an approval
- **THEN** the app keeps the slow pace
