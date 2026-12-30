# Add terminal palettes

## Why

The user wants to choose the colours of the terminal, as with the colour presets of iTerm.

## What Changes

- Add a palette choice with a preview to the settings. It applies at once to every open terminal.
- Keep Padam as the default. The rest of the window keeps the Padam Mobility Design System.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `terminal`: choice of the terminal colours.

## Impact

One new key, `palette`, in `config.json`. An older version ignores it. No light palette: the window is dark.
