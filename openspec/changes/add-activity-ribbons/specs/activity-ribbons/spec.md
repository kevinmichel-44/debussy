## ADDED Requirements

### Requirement: Draw the activity of a session

The app SHALL draw the last 60 minutes of a live session as a ribbon, from one hour ago on the left to now on the right. The
height SHALL follow the number of transcript entries in each minute. A minute without an entry SHALL be flat, except at the end
of the ribbon of a working session.

#### Scenario: Session that stopped

- **WHEN** a session worked for 20 minutes, then has been ready for 15 minutes
- **THEN** its ribbon waves, then is flat over the last quarter

#### Scenario: New session

- **WHEN** a session started 10 minutes ago
- **THEN** its ribbon starts at 10 minutes from the right end

#### Scenario: Transcript not readable

- **WHEN** the transcript has no readable date
- **THEN** the ribbon is flat, and the row still shows its status

### Requirement: Move only for work in progress

The ribbon of a working session SHALL move. Every other ribbon SHALL be still. When the animations of the desktop are off, no
ribbon SHALL move. The app SHALL NOT redraw a ribbon that is still or hidden.

#### Scenario: Window hidden

- **WHEN** the window is minimised while three sessions work
- **THEN** no ribbon is drawn

### Requirement: Show attention by colour and place

The ribbon of a session to handle SHALL have the accent colour and SHALL pass in front of the others. The others SHALL have quiet
tones with a contrast of at least 3:1. Colour SHALL NOT be the only sign: each session SHALL keep the shape and the word of its
status.

#### Scenario: Light theme

- **WHEN** the user chooses a light theme
- **THEN** each ribbon has a contrast of at least 3:1 with the background

#### Scenario: Greyscale display

- **WHEN** the window is seen without colour
- **THEN** the words and shapes tell which session waits

### Requirement: Describe a ribbon in words

Each ribbon SHALL have a text for a screen reader and a tooltip, with the status and the time of the last activity.

#### Scenario: Screen reader

- **WHEN** a screen reader reads the ribbon of a ready session
- **THEN** it says "Ready, last activity 12 minutes ago"
