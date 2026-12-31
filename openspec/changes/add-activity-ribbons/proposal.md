# Add activity ribbons

## Why

The logo shows ribbons that weave. In the window, a small sign turns while a session works. It says that a session works, but not
for how long, nor when it stopped.

## What Changes

- Draw the last hour of each session as a ribbon: it waves when the session was active, and is flat when it was not.
- Use the ribbons in the session list, in place of the turning sign.
- Give the bright colour to the session that needs the user, and quiet colours to the others.

## Capabilities

### New Capabilities

- `activity-ribbons`: the activity of a session as a drawing.

### Modified Capabilities

- `interface`: motion in the list.

## Impact

- New module `ribbon.py`, drawn with Cairo, and a reading of the activity in `core.py`, with tests.
- `emblem.py` stays for the icon of the app and the first load.
- No new dependency and no new file read: the activity comes from the transcripts that the app already reads.
- Needs `refresh-interface`. Rollback: revert, the turning signs come back.
