# extensions Specification

## Purpose

List and manage the user's Claude Code plugins and MCP servers.

## Requirements

### Requirement: List MCP servers

The app SHALL list the MCP servers with their state, and SHALL put those that need the user first. It SHALL NOT show or keep
the arguments or the URL parameters of a server, because they can hold a secret. It SHALL NOT read the list before the user opens
the page.

#### Scenario: Server that needs a login

- **WHEN** a server needs authentication and the user selects Connecter
- **THEN** a terminal runs `claude mcp login` for it, and the list is read again when the command ends

### Requirement: Add and remove an MCP server

The app SHALL add a server from a name and an https address or a command. It SHALL remove only a server that the user added,
after confirmation.

#### Scenario: Server of a plugin

- **WHEN** a plugin provides the server
- **THEN** no Supprimer button is shown

### Requirement: Manage plugins

The app SHALL list each plugin once, and SHALL turn it on or off for the user. A plugin set by the organization, by Claude or
by a project only SHALL NOT be changeable. A failed command SHALL be shown, and the list SHALL show the real state.

#### Scenario: Turn off a plugin

- **WHEN** the user turns off a plugin
- **THEN** the change applies to the next sessions, and its MCP servers leave the list

#### Scenario: Update

- **WHEN** the user selects Mettre à jour and one plugin fails
- **THEN** the other plugins are updated, and the message names the failure

### Requirement: Token cost of plugins

On demand, the app SHALL show the tokens that each active plugin adds to every session, the total, and the highest first.

#### Scenario: Costs known

- **WHEN** the user selects Coût
- **THEN** the plugins are sorted by cost
