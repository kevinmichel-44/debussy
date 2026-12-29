# attention-queue Specification

## Purpose

List the sessions that need the user, most urgent first, with what they wait for.

## Requirements

### Requirement: List the sessions to handle

The app SHALL list the sessions that wait for the user, then those of this window with an unread result. In each group the
oldest SHALL come first. A session of another terminal SHALL appear only while it waits. Each row SHALL show the name, the
wait time and up to three lines of the question or of the last answer.

#### Scenario: Question with options

- **WHEN** a session waits on a question with options
- **THEN** the row shows the question and its options

#### Scenario: Text not found

- **WHEN** the transcript holds no question and no answer
- **THEN** the row shows the status alone, without an invented reason

### Requirement: Go to the next session

Ctrl+Maj+J SHALL open the first session of the queue that runs in this window. When the queue holds none, it SHALL open the
next ready session, as it does today.

#### Scenario: Session read

- **WHEN** the user opens a session with an unread result
- **THEN** it leaves the queue

#### Scenario: Still waiting

- **WHEN** the user opens a waiting session and leaves without an answer
- **THEN** it stays in the queue
