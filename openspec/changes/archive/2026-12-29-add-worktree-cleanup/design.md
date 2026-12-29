# Design

## Decisions

- **D1. Merged means an exact match.** The PR is merged and its head commit is the HEAD of the worktree. One more local
  commit makes the worktree unsafe again.
- **D2. Each worktree is checked again just before its removal.** One failure does not stop the others.
- **D3. The size is computed on demand,** one worktree at a time, because it reads the whole folder.

## Risks / Trade-offs

- [A long list hides a mistake] → The confirmation names every worktree and its lost files.
