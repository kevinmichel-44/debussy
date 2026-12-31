# Refresh the interface

## Why

The banner and the icon of Debussy have a strong identity. The window does not: all texts have nearly the same size, every page
has the same weight, and nothing says what to look at first.

## What Changes

- Ship two typefaces, Epilogue for titles and DM Sans for the interface, with a clear scale.
- Replace the sidebar of pages by a narrow rail, always visible, with the plan limits at its foot.
- Show the session list on the Sessions page only, so that the other pages get the full width.
- Move the state of the current session from the bottom bar to a header above its terminal.
- Give each page one main action.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `interface`: pages, type, main action, header of a session.

## Impact

- `theme.py`, `app.py`, `widgets.py`, and two font families in the packages, both under the SIL Open Font License.
- The pictures in `mock/` show the target of the five changes: `refresh-interface`, `add-activity-ribbons`,
  `redesign-attention-page`, `add-direct-answers` and `add-session-changes`.
- The screenshots of the README change.
- Rollback: revert the commits. No stored data changes.
