# worktrees Specification

## Purpose

List, open and safely remove the git worktrees of the user's repositories.

## Requirements

### Requirement: List worktrees

The app SHALL list the worktrees of each repository found under the configured folders, with branch, age and state.

#### Scenario: Open a worktree

- **WHEN** the user selects Session or Shell on a worktree
- **THEN** it opens in that folder

### Requirement: Remove a worktree safely

The app SHALL remove a worktree only after confirmation, and SHALL keep its branch. It SHALL refuse when the worktree is
the main one, is locked, has uncommitted files, or is the current folder of a process. It SHALL refuse when the worktree has
unpushed commits, unless its HEAD is the head commit of a merged pull request.

#### Scenario: Unpushed commit

- **WHEN** the worktree has a commit that neither a remote branch nor a merged pull request contains
- **THEN** the removal is refused with the reason

#### Scenario: Squash merge

- **WHEN** the pull request is merged, its remote branch is deleted, and HEAD is the head commit of that pull request
- **THEN** the worktree is shown as merged and can be removed

#### Scenario: Ignored files

- **WHEN** the worktree holds git-ignored files
- **THEN** the confirmation lists them and says that they are lost
