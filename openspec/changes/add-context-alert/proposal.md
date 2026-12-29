# Add context alert

## Why

A session with a large context costs more and nears its automatic compaction. Some sessions pass 340,000 tokens without a warning.

## What Changes

- Show the context use of each session, and mark it when it passes the threshold.
- Notify once when a session passes the threshold.

## Capabilities

### New Capabilities

- `context-alert`: context use and threshold.

### Modified Capabilities

None.

## Impact

Uses data that cc-home already reads. No action is taken on the session.
Depends on `redesign-ui` for the settings dialog.
