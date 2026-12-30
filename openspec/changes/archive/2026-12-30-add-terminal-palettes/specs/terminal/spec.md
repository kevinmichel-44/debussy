## ADDED Requirements

### Requirement: Choose the terminal colours

The settings SHALL offer several colour palettes for the terminal, with a preview. A choice SHALL apply at once to every open
terminal, and to the next ones. It SHALL NOT change the rest of the window. The text SHALL have a contrast of at least 4.5:1
in each palette.

#### Scenario: Change the palette

- **WHEN** two terminals are open and the user chooses another palette
- **THEN** both terminals take its colours, their programs keep running, and the choice is kept after a restart

#### Scenario: Unknown palette

- **WHEN** `config.json` names a palette that does not exist
- **THEN** the terminal uses the default palette
