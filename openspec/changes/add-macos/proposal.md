# Run on macOS

## Why

The app reads `/proc`, so it starts on Linux only. The user wants it on a Mac, from a GitHub release.

## What Changes

- Read processes with libproc on macOS.
- Use Cmd for the shortcuts, the notifications of macOS, and a login shell.
- Build a self-contained `cc-home.app`. A tag builds, checks and publishes the `.dmg` and the `.deb`.

## Capabilities

### New Capabilities

- `platforms`: what the app does on each system, and how it is delivered.

### Modified Capabilities

None.

## Impact

The `.dmg` needs an Apple chip and macOS 15, because Homebrew builds GTK and VTE for these only. It has no Apple signature, so the
user must allow it once.
