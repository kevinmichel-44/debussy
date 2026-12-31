# Redesign the To do page

## Why

The To do page is a list of rows. The user must read it to know if something waits. When nothing waits, it is an empty page.

## What Changes

- Say the state in one sentence: "One session needs you", or "Nothing needs you".
- Draw the ribbons of the sessions from the sentence to their rows.
- Show the first question in one large card.
- Show the jobs of a CI as segments, and open the detail on demand.
- Open the app on this page.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `attention-queue`: sentence, ribbons, card, empty page.
- `pr-status`: segments, and detail on demand.

## Impact

- `app.py` and `lang.py`. No new data and no new network call.
- Needs `refresh-interface` and `add-activity-ribbons`.
- Rollback: revert, the list comes back.
