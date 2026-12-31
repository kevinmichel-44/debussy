# Add direct answers

## Why

The To do page shows what a session asks. To answer, the user opens the session, answers, and comes back. With five sessions, this
is most of the clicks.

## What Changes

- Allow or refuse a command from its card.
- Choose an option of a question from its card.
- Send nothing if the session does not ask the same thing any more.

## Capabilities

### New Capabilities

- `direct-answers`: answer a session without opening it.

### Modified Capabilities

None.

## Impact

- `app.py`, `terminal.py`, `core.py`. This is the first time that Debussy writes in the terminal of a session.
- Starts with a trial. If the trial fails, the card keeps "Open the session" only, and this change stops there.
- Needs `redesign-attention-page`. Rollback: revert, or turn the setting off.
