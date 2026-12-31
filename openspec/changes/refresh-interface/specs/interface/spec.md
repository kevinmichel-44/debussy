## ADDED Requirements

### Requirement: Use the typefaces of the app

Titles SHALL use Epilogue and the other texts of the interface DM Sans. The terminal, the commands and the paths SHALL use the
monospace font of the system. The app SHALL ship both typefaces with their licence, and SHALL NOT install them for other
programs. Sizes SHALL follow the text scale of the system.

#### Scenario: Font not loaded

- **WHEN** the system refuses a font file
- **THEN** the app starts with the font of the system, and no text is cut

#### Scenario: Large text

- **WHEN** the text scale of the system is 1.25 and the window is 1000 px wide
- **THEN** each title is complete, on more lines if needed

### Requirement: Show one main action

A page SHALL have at most one button in the accent colour besides "New session". A title SHALL state what the page or the
section holds, in sentence case, without a label above it.

#### Scenario: Two possible answers

- **WHEN** a card offers to allow or to refuse
- **THEN** only one of the two buttons has the accent colour

### Requirement: Show the state of the current session

The page of a session SHALL show, above its terminal, the title, the folder, the status, the model, the context and the cost. A
shell SHALL show its folder. This header SHALL take one line when the width allows it, and SHALL never cover the terminal.

#### Scenario: Split terminal

- **WHEN** the focus moves to the other pane of a split terminal
- **THEN** the header shows the session of that pane

## MODIFIED Requirements

### Requirement: Separate pages from terminals

A rail on the left SHALL list the pages, with an icon and a name for each: To do, Sessions, Home, Worktrees and Extensions. It
SHALL mark the current page and SHALL show the number of sessions to handle. At its foot, it SHALL show the 5-hour and 7-day
limits, the settings and the help. The rail SHALL stay visible on every page. The session list SHALL show on the Sessions page.

#### Scenario: Many terminals

- **WHEN** 15 terminals are open
- **THEN** every page is still visible in the rail

#### Scenario: Hidden sidebar

- **WHEN** the user hides the session list and a session needs an answer
- **THEN** the rail shows the number of sessions to handle, and each page is still reached by its shortcut

#### Scenario: Limit unknown

- **WHEN** no limit is known
- **THEN** the rail shows a dash, and Home says when the value will be known

### Requirement: Move between panes as in iTerm

Alt+1 to 9 SHALL open the row of that rank in the session list, from any page. In a split terminal, the panes without focus
SHALL be dimmed.

#### Scenario: No row of that rank

- **WHEN** the list has two rows and the user presses Alt+5
- **THEN** the program in the terminal receives the keys
