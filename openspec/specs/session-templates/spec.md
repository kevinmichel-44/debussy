# session-templates Specification

## Purpose

Launch a recurring kind of session from a saved folder, model and first message.

## Requirements

### Requirement: Keep the launch dialog short

The launch dialog SHALL show the story, the folder and the first message. The other fields SHALL be in a closed section whose
title names each value that is not the default. The preset field SHALL appear once a preset exists.

#### Scenario: Story fills hidden fields

- **WHEN** the user types a story number
- **THEN** the title of the closed section shows the name and the worktree that the story sets

### Requirement: Save a template

The app SHALL save a name, folder, model, effort, worktree choice and first prompt, and SHALL allow edit and removal.

#### Scenario: Save from the launch dialog

- **WHEN** the user fills in the launch dialog and selects "Save as preset…"
- **THEN** the template appears in the launch dialog and in the palette

### Requirement: Start from a template

The app SHALL ask for the fields of the prompt, show the final prompt, and then start the session.

#### Scenario: Prompt with a field

- **WHEN** the prompt is "Relis la PR {pr}"
- **THEN** the app asks for `pr` before the launch

#### Scenario: Special characters

- **WHEN** a value contains quotes, `$` or a leading dash
- **THEN** Claude receives it unchanged as text

#### Scenario: Missing folder

- **WHEN** the folder of the template no longer exists
- **THEN** the app says so and asks for another one
