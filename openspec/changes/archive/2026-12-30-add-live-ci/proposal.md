# Add live CI

## Why

The queue shows the result of the CI, but it reads GitHub once a minute and does not show the progress. The user opens GitHub to
see which jobs still run.

## What Changes

- Read GitHub every 10 seconds while a CI runs, and every 60 seconds otherwise.
- Show the finished jobs out of the total, the running jobs with their duration, and the failed jobs. A click opens the log.
- Put the pull requests with a failed CI first, then those with a running CI.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `pr-status`: progress of the CI.

## Impact

One GitHub call costs 1 point of the 5,000 per hour, so 360 points per hour while a CI runs. No new setting: the existing one
turns GitHub off.
