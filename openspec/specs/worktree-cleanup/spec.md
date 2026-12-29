# worktree-cleanup Specification

## Purpose

Remove many finished worktrees at once, without the loss of work that is not saved elsewhere.

## Requirements

### Requirement: Remove several worktrees

The app SHALL let the user select several removable worktrees and remove them after one confirmation that names each of them,
the space to free and the git-ignored files to lose.

#### Scenario: One removal fails

- **WHEN** one of five selected worktrees is no longer safe to remove
- **THEN** it is kept, the four others are removed, and the report gives the reason

### Requirement: Show the size

The app SHALL compute the size of the listed worktrees on demand, without blocking the window.

#### Scenario: Leave during the computation

- **WHEN** the user selects another repository during the computation
- **THEN** the computation stops
