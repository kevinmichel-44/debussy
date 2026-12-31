# Design

## Decisions

- **D1. Closed by default.** The panel takes width from the terminal. The header shows the count, and a click opens the panel.
- **D2. Compare with the start of the branch.** In a branch, the panel shows what the branch adds to the main one, with the work
  not committed. On the main branch, it shows the work not committed. This is what a reviewer sees.
- **D3. The folder, not the author.** Git does not say who changed a file. Two sessions in one folder share the same changes.
  The panel says so.
- **D4. Read only.** No button to stage, undo or commit: Claude and the terminal do it. `git` runs without optional locks, so
  that it never blocks a command of Claude.
- **D5. Refresh with the status.** The count is read again when a session stops working, and every 10 seconds while the panel is
  open.

## Risks / Trade-offs

- [A very large diff blocks the window] → Read in the background. Above 2,000 lines, a file shows its start and says so.
- [A program set as external diff or filter runs] → The app turns off external diff programs and text conversion.
- [A secret appears in the diff] → The panel shows only what `git` follows or lists as new. Ignored files are left out.
