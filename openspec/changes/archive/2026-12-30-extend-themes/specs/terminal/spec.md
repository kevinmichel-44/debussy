## RENAMED Requirements

- FROM: `### Requirement: Choose the terminal colours`
- TO: `### Requirement: Choose a theme`

## MODIFIED Requirements

### Requirement: Choose a theme

The settings SHALL offer several themes, with a preview. A choice SHALL apply at once to the whole window, to every open
terminal and to the next ones. One theme SHALL be the default. The text of the window and of the terminal SHALL have a contrast of
at least 4.5:1 in each theme.

#### Scenario: Change the palette

- **WHEN** two terminals are open and the user chooses another theme
- **THEN** the window and both terminals take its colours, the programs keep running, and the choice is kept after a restart

#### Scenario: Unknown palette

- **WHEN** `config.json` names a theme that does not exist
- **THEN** the app uses the default theme
