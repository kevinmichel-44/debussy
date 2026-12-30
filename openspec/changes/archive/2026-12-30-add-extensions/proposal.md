# Add a page for plugins and MCP servers

## Why

The user manages plugins and MCP servers with commands. No view shows which servers need a login, or what a plugin costs.

## What Changes

- Add an Extensions page with two tabs: MCP servers and plugins.
- Read and change them with the `claude mcp` and `claude plugin` commands only.

## Capabilities

### New Capabilities

- `extensions`: list and manage plugins and MCP servers.

### Modified Capabilities

None.

## Impact

`claude mcp list` starts the local servers and contacts the others. It runs at the first opening of the page, after a change, and
on demand. Plugin installation stays in the plugin manager of Claude, which shows the source and asks for confirmation.
