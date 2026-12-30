# pr-status Specification

## Purpose

Show the CI and review state of the pull requests that each session works on.

## Requirements

### Requirement: Show the pull requests of a session

The app SHALL show, for each session, its pull requests with state, CI result, number of unresolved review threads and a
link to GitHub.

#### Scenario: CI fails

- **WHEN** a check of an open pull request fails
- **THEN** the session shows a failed CI with the name of the check

#### Scenario: Several pull requests

- **WHEN** a session is linked to several pull requests
- **THEN** open ones come first and merged ones are grouped

### Requirement: Notify the end of the CI

The app SHALL notify once when the CI of a pull request passes or fails.

#### Scenario: New push

- **WHEN** a new commit starts the CI again
- **THEN** the end of the new run is notified too

### Requirement: Control network use

The app SHALL offer a setting that turns GitHub calls off, and SHALL show the age of the data when a call fails.

#### Scenario: Setting off

- **WHEN** the setting is off
- **THEN** the app starts no `gh` process and still shows the links

#### Scenario: GitHub unreachable

- **WHEN** a call fails
- **THEN** the last known state stays visible with its age and the error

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
