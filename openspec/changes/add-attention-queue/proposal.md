# Add attention queue

## Why

Several sessions run at the same time. The list says that one waits, but not what it asks. The user opens each tab to find out.

## What Changes

- Add a page that lists the sessions to handle, with the question or the end of the last answer.
- Include sessions of other terminals while they wait.
- Make the existing Ctrl+Maj+J shortcut follow the queue order.

## Capabilities

### New Capabilities

- `attention-queue`: sessions that need the user, with the reason.

### Modified Capabilities

None.

## Impact

Reads the transcripts that cc-home already reads. No network call.
Depends on `redesign-ui` for the navigation, where it adds the "À traiter" entry.
