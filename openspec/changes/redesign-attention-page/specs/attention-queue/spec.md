## ADDED Requirements

### Requirement: Say the state in one sentence

The page SHALL open with a sentence that gives the number of sessions to handle, and a line that counts the others by status. The
app SHALL open on this page.

#### Scenario: One session waits

- **WHEN** one session waits, two work and one is ready
- **THEN** the page says "One session needs you" and "Two are working, one is ready"

#### Scenario: No session

- **WHEN** no session is live
- **THEN** the page says so and offers to start one or to resume a past one

### Requirement: Draw the sessions as ribbons

Beside the sentence, the page SHALL draw the ribbons of up to five sessions, each to a row with its name, status and cost. The
sessions to handle SHALL come first. The page SHALL give the number of the others. A click on a row SHALL open the session.

#### Scenario: Eight sessions

- **WHEN** eight sessions are live and two of them wait
- **THEN** the two come first, three others follow, and a line says "3 other sessions"

#### Scenario: Narrow window

- **WHEN** the window is less than 900 px wide
- **THEN** the ribbons are hidden, and the rows stay

### Requirement: Reward an empty queue

When sessions are live and none needs the user, the page SHALL say "Nothing needs you" and SHALL draw their ribbons in full
colour, over the full width. It SHALL still show the open pull requests.

#### Scenario: Last question answered

- **WHEN** the user answers the only question
- **THEN** the page changes to the empty queue within 3 seconds

## MODIFIED Requirements

### Requirement: List the sessions to handle

The app SHALL list the sessions that wait for the user, then those of this window with an unread result. In each group the
oldest SHALL come first. A session of another terminal SHALL appear only while it waits. The first one SHALL have a card with its
name, its wait time and its whole question or command. The next ones SHALL be rows with up to three lines of text.

#### Scenario: Question with options

- **WHEN** a session waits on a question with options
- **THEN** the card shows the question and its options

#### Scenario: Text not found

- **WHEN** the transcript holds no question and no answer
- **THEN** the card shows the status alone, without an invented reason

#### Scenario: Long command

- **WHEN** a session asks to run a command of 40 lines
- **THEN** the card shows all of it with a scroll, and says how many lines it has
