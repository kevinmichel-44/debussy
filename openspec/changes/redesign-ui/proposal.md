# Redesign ui

## Why

The first interface works, but a review against the ui-ux-pro-max checklist found ten faults (design.md, Review). The main
ones: a status shown by colour alone, controls below 3:1 contrast, cut text on the limit cards, and shortcuts that nothing
in the window reveals.

## What Changes

- Order the side list by need for attention, and give each status a shape and a word.
- Put the pages in a fixed navigation, and every open terminal in one list.
- Add a settings dialog. It takes the budgets from the home page, and the folders that only `config.json` holds today.
- Add a command palette and a shortcut sheet.
- Define empty, loading, error and success states for every list.
- Replace raw colours with one token table, and fix the contrast faults.

## Capabilities

### New Capabilities

- `interface`: layout, status signs, states, keyboard, tokens.

### Modified Capabilities

None.

## Impact

Splits `app.py` into `app.py`, `terminal.py`, `dialogs.py`, `widgets.py` and `theme.py`, and adds a contrast test in `test_app.py`. The data layer, the recorded costs and the configuration keys stay the same. Rollback: revert the commit.
