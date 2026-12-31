## ADDED Requirements

### Requirement: Answer from the card

For a session of this window that asks for a permission, the card SHALL offer to allow it once or to refuse it. For a question
with one choice, it SHALL offer the options. Every card SHALL offer to open the session. The app SHALL NOT offer to allow for
the whole session or for ever.

#### Scenario: Allow

- **WHEN** the user allows `git push origin fix-login` from the card
- **THEN** Claude Code runs this command, and the card says "Allowed" until the session works again

#### Scenario: Session of another terminal

- **WHEN** the session that waits runs in another terminal
- **THEN** the card gives its place and offers no answer

#### Scenario: Several choices

- **WHEN** the question accepts several choices or a free text
- **THEN** the card offers only to open the session

### Requirement: Never answer another question

Before it sends an answer, the app SHALL check that the session still waits, that the request is the one on the card, and that the
terminal shows its prompt. If a check fails, the app SHALL send nothing, SHALL say so and SHALL offer to open the session.

#### Scenario: Already answered

- **WHEN** the user answered in the terminal, then clicks "Allow" on a card not refreshed yet
- **THEN** nothing is sent, and the card is updated

#### Scenario: Prompt not recognised

- **WHEN** a new version of Claude Code shows its prompt in another way
- **THEN** nothing is sent, and the app offers to open the session

### Requirement: Avoid an answer by accident

A card SHALL ignore a click during the first second after it appears or changes. The focus SHALL NOT go to an answer on its own.
The app SHALL refuse to answer when the card cannot show the whole request.

#### Scenario: The card changes under the pointer

- **WHEN** a new question replaces the card just before the user clicks
- **THEN** nothing is sent

### Requirement: Turn direct answers off

The settings SHALL have an option for direct answers. When it is off, a card SHALL only offer to open the session.

#### Scenario: Option off

- **WHEN** the user turns the option off while a card is shown
- **THEN** its answers disappear at once
