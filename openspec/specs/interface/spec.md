# interface Specification

## Purpose

Let the user see what needs attention and reach every action, by mouse or by keyboard.

## Requirements

### Requirement: Show status without relying on colour

Every session status SHALL have a shape and a word as well as a colour, in the list and in the status bar. In the list, the word
is the title of the group, or a word on the row when the group holds two statuses.

#### Scenario: Greyscale display

- **WHEN** the window is seen without colour
- **THEN** waiting, busy, idle and ended sessions are still told apart

#### Scenario: Animations turned off

- **WHEN** GNOME animations are off
- **THEN** no status moves, and working, ready and waiting sessions are still told apart

### Requirement: Show work by motion

In the list, the sign of a session SHALL turn while it works, SHALL be still when it is ready, and SHALL look different when it
waits for the user. The app SHALL NOT redraw a sign that is still or hidden.

#### Scenario: Work ends

- **WHEN** a working session becomes ready
- **THEN** its rings stop

### Requirement: Order sessions by need for attention

The session list SHALL group sessions in this order: to handle (waiting, unread), working (busy, shell), ready (idle). An
ended session SHALL move to the last group while its terminal is open. A passed limit SHALL add a mark and SHALL NOT change the
group. The list SHALL keep the focused row in place when the order changes.

#### Scenario: A session starts to wait

- **WHEN** a working session asks a question
- **THEN** it moves to the first group and the keyboard focus stays on the same session

### Requirement: Show every open terminal in one list

The list SHALL show the live sessions, then the starting sessions, the shells and the ended sessions whose terminal is still
open. The selected row SHALL be the terminal on screen, however the user reached it. Each row whose terminal is in this window
SHALL have a button that closes it, with the same question as the shortcut.

#### Scenario: Reach a terminal without the list

- **WHEN** the user goes to another terminal with a shortcut, the palette or a click in a split pane
- **THEN** the row of that terminal becomes the selected row

#### Scenario: Session of another terminal

- **WHEN** the user clicks a session that runs in another terminal
- **THEN** a message says how to open it here, and the selection returns to the terminal on screen

#### Scenario: Close from the list

- **WHEN** the user closes a row that is not the terminal on screen
- **THEN** the terminal on screen stays and keeps the focus

### Requirement: Tell sessions apart in the list

A row SHALL show the title, the age, the folder, the context and the cost of the session. The close button SHALL take no width
from the title. The palette SHALL list the sessions in the order of the list.

#### Scenario: Two sessions with a similar title

- **WHEN** two sessions have titles that start with the same words
- **THEN** the folder on each row tells them apart

### Requirement: Separate pages from terminals

Pages SHALL be reached from the top of the sidebar, which marks the current page.

#### Scenario: Many terminals

- **WHEN** 15 terminals are open
- **THEN** every page is still visible in the sidebar

#### Scenario: Hidden sidebar

- **WHEN** the user hides the sidebar and a session needs an answer
- **THEN** the status bar shows the number of sessions to handle, and each page is still reached by its shortcut

### Requirement: Use one set of line icons

The pages, the settings, the help and the title bar SHALL use line icons of one set, in the text colour of the theme. Each page
icon SHALL have its name beside it, and each icon-only button SHALL have a tooltip and an accessible name.

#### Scenario: Change to a light theme

- **WHEN** the user chooses a light theme
- **THEN** the icons take the text colour of that theme

### Requirement: Use the window buttons of the system

The window buttons SHALL have the look, the order and the side that the desktop sets. On macOS only, they SHALL be the round
red, yellow and green buttons on the left.

#### Scenario: Buttons on the right

- **WHEN** the desktop puts minimize, maximize and close on the right
- **THEN** Debussy shows them there, with the icons of the desktop theme

### Requirement: Move between panes as in iTerm

Alt+1 to 9 SHALL open the row of that rank in the list. In a split terminal, the panes
without focus SHALL be dimmed. A bar at the bottom SHALL show the folder, status, model and context of the current pane.

#### Scenario: No row of that rank

- **WHEN** the list has two rows and the user presses Alt+5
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

The app SHALL confirm a completed removal, and SHALL keep an error visible until the user closes it. A message SHALL NOT resize
the terminal. A button that deletes or stops something SHALL NOT look like a button that starts something.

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

Appearance, alerts and session options SHALL be edited in a settings dialog, one section for each. A scroll over a number field SHALL NOT change it
unless the field has the focus.

#### Scenario: Scroll on the home page

- **WHEN** the user scrolls the home page
- **THEN** no setting changes
