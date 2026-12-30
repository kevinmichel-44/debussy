# Extend themes to the window

## Why

A palette changes the terminal only. The rest of the window keeps its blue, so the two parts do not match.

## What Changes

- Apply the chosen theme to the whole window. The default theme does not change.
- Derive the window colours from the terminal colours, with a contrast check for each theme.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `terminal`: the choice of colours covers the window.

## Impact

The `palette` key of `config.json` keeps its name and its values. The rings of the emblem keep their colours, as in the icon.
