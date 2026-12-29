# story-launch Specification

## Purpose

Start or resume the work on a Shortcut story from its number or URL.

## Requirements

### Requirement: Prepare a session from a story

The app SHALL accept `sc-172973`, `172973` or a Shortcut story URL, and SHALL fill in the worktree, the session name and the
prompt. The user SHALL be able to change them before the launch.

#### Scenario: Story URL

- **WHEN** the user pastes a story URL
- **THEN** the worktree and the name are `sc-<number>` and the prompt contains the URL

#### Scenario: Text that is not a story

- **WHEN** the text holds no story number
- **THEN** the field shows an error and the launch is disabled

### Requirement: Reuse existing work

The app SHALL warn when a live session or a worktree already exists for the story, and SHALL offer to open it.

#### Scenario: Existing worktree

- **WHEN** a worktree of the repository has `sc-<number>` in its branch or folder
- **THEN** the app offers to start the session there
