# Design

## Decisions

- **D1. cc-home does not call Shortcut.** The Claude session reads the story through its own Shortcut tools. The app needs
  only the story number.
- **D2. The worktree and the session are named `sc-<number>`.** Session names can then be matched to stories.
- **D3. The user chooses the repository.** The app proposes the last one used, because a story does not name it.
