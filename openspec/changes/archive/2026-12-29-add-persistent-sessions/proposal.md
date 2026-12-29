# Add persistent sessions

## Why

When the window closes, its sessions stop. A crash of the desktop session stops the work in progress too.

## What Changes

- Offer to run sessions in the background service of Claude Code, and attach a pane to them.
- Closing a pane or the window then leaves the session running.

## Capabilities

### New Capabilities

- `persistent-sessions`: sessions that outlive the window.

### Modified Capabilities

- `terminal`: a background session does not stop when its pane closes.

## Impact

Uses `claude --bg`, `attach` and `stop`. Off by default. A later change can turn it on by default. Rollback: turn the setting off. The
sessions stay listed by `claude agents`.
