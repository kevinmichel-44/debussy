# Add session templates

## Why

The same kinds of session start again and again: pull request review, incident, daily report. Each time, the user sets the
folder, model, effort and first prompt by hand.

## What Changes

- Save launch settings and a first prompt under a name.
- Start a session from a template, with fields to fill in.

## Capabilities

### New Capabilities

- `session-templates`: named launch settings.

### Modified Capabilities

None.

## Impact

New `templates` key in the configuration file. Without it, nothing changes.
Depends on `redesign-ui` for the palette.
