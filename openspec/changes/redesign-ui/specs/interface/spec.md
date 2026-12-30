## ADDED Requirements

### Requirement: Show status without relying on colour

Every session status SHALL have a shape and a word as well as a colour, in the list and in the tabs. In a tab, the word
SHALL be in the tooltip and in the accessible name.

#### Scenario: Greyscale display

- **WHEN** the window is seen without colour
- **THEN** waiting, busy, idle and ended sessions are still told apart

### Requirement: Order sessions by need for attention

The session list SHALL group sessions in this order: to handle (waiting, unread), working (busy, shell), ready (idle). An
ended session SHALL leave the list and keep its tab. A passed limit SHALL add a mark and SHALL NOT change the group. The list
SHALL keep the focused row in place
when the order changes.

#### Scenario: A session starts to wait

- **WHEN** a working session asks a question
- **THEN** it moves to the first group and the keyboard focus stays on the same session

### Requirement: Separate pages from terminals

Pages SHALL be reached from the top of the sidebar, which marks the current page. Tabs SHALL hold terminals only.

#### Scenario: Many terminals

- **WHEN** 15 terminals are open
- **THEN** every page is still visible in the sidebar

#### Scenario: Hidden sidebar

- **WHEN** the user hides the sidebar and a session needs an answer
- **THEN** the status bar shows the number of sessions to handle, and each page is still reached by its shortcut

### Requirement: Follow the window habits of macOS

The window buttons SHALL be on the left. Tabs SHALL share the width of the bar, and Alt+1 to 9 SHALL open the tab of that rank.
The tab bar SHALL hide when only one tab is open. In a split tab, the panes without focus SHALL be dimmed. A bar at the bottom
SHALL show the folder, status, model and context of the current pane.

#### Scenario: Only one tab

- **WHEN** one terminal is open
- **THEN** no tab bar shows, the title bar names the terminal and the status bar shows its status

#### Scenario: No tab of that rank

- **WHEN** two tabs are open and the user presses Alt+5
- **THEN** the program in the terminal receives the keys

### Requirement: Reach every action by keyboard

Every action SHALL be possible without a mouse, with a visible focus ring. A command palette SHALL list the actions with
their shortcuts, and a sheet SHALL show all shortcuts.

#### Scenario: Find an unknown command

- **WHEN** the user opens the palette and types "worktree"
- **THEN** the matching commands and worktrees appear with their shortcuts, and Enter runs the selected one

#### Scenario: Leave an overlay

- **WHEN** the user presses Escape in the palette, the sheet or a dialog
- **THEN** it closes and the focus returns to where it was

### Requirement: Explain empty, loading and failed lists

Each list SHALL show a message when it is empty, loading or failed. The empty message SHALL offer the next action. The
error message SHALL state the cause and offer a retry.

#### Scenario: No session

- **WHEN** no session is live
- **THEN** the list says so and offers to start one

### Requirement: Confirm results

The app SHALL confirm a completed removal, and SHALL keep an error visible until the user closes it.

#### Scenario: Worktree removed

- **WHEN** a worktree removal succeeds
- **THEN** a message names the worktree and the branch that is kept

### Requirement: Keep text and controls readable

Text SHALL have a contrast of at least 4.5:1. Control boundaries, focus rings and status shapes SHALL have at least 3:1.
Limits, reset times and costs SHALL never be cut.

#### Scenario: Narrow window

- **WHEN** the window is 1000 px wide with a system text scale of 1.25
- **THEN** the limits and reset times are complete and no page scrolls sideways

### Requirement: Keep settings apart from data

Budgets, thresholds and folders SHALL be edited in a settings dialog. A scroll over a number field SHALL NOT change it
unless the field has the focus.

#### Scenario: Scroll on the home page

- **WHEN** the user scrolls the home page
- **THEN** no setting changes
