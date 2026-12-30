<p align="center"><img src="icons/512.png" width="128" alt="Debussy logo"></p>

<h1 align="center">Debussy</h1>

A light desktop terminal for [Claude Code](https://claude.com/claude-code). All your sessions, their cost, their pull requests and
your worktrees are in one window.

![A session at work, with the list of sessions on the left](docs/terminal.png)

It uses the system Python, GTK 3 and VTE, the engine of GNOME Terminal. There is no Electron and no background service.
The interface is in English or French. The screenshots show demo data.

## Install

Debussy needs the `claude` command. The `gh` command is optional and gives the state of pull requests.

Download the [latest release](https://github.com/kevinmichel-44/debussy/releases/latest).

- **macOS 15 or later, Apple chip:** open the `.dmg` and drag Debussy to Applications. The app is not signed by an Apple account.
  Allow it once: `xattr -dr com.apple.quarantine /Applications/Debussy.app`.
- **Ubuntu and Debian:** `sudo apt install ./debussy_*_all.deb`.

From source, on Linux:

```bash
./install.sh              # adds the debussy command and a menu entry
./install.sh --uninstall
```

## Features

### See what needs you

Sessions are sorted by urgency: waiting for an answer, at work, ready. The circles around the logo turn while a session works. The
**To do** page shows what each session asks, and follows the CI of its pull requests live.

![Sessions that wait for an answer, and the CI of their pull requests](docs/queue.png)

### Follow your budget

The home page shows your 5-hour and 7-day limits and your cost per day. You can set alerts on cost and context. From there you can also
search your past conversations and resume one.

![Limits, cost and past sessions](docs/home.png)

### Clean up worktrees

Select the worktrees that are clean and merged, and remove them together. Branches are kept.

![Worktrees of a repository](docs/worktrees.png)

### Manage plugins and MCP servers

Turn plugins on or off, update them, and see how many tokens each one adds to a session. Add, connect or remove MCP servers.

![MCP servers and their state](docs/extensions.png)

### And also

- Start a session from a saved prompt or a Shortcut story.
- Choose one of ten themes, two of them light. The theme applies to the whole window.
- Choose the language in the settings: English, French, or the language of your system.
- Keep sessions alive after you close the window. This setting is off by default.

## Shortcuts

| Linux | macOS | Action |
|---|---|---|
| Ctrl+Shift+P | Cmd+P | Find a command, a session or a worktree |
| Ctrl+Shift+J | Cmd+J | Open the next session that needs you |
| Alt+1 to 9 | Cmd+1 to 9 | Open a session of the list |
| Ctrl+Shift+B | Cmd+B | Show or hide the list |
| F1 | F1 | Show all shortcuts |

## Good to know

- Closing the window stops its sessions, unless you keep them alive. The home page offers to reopen them.
- Cost is an estimate from Claude Code, recorded only for sessions started in Debussy. Alerts never stop a session.
- A session open in another terminal is listed, but you must quit it there before you resume it here.
- Debussy reads internal files of Claude Code. A new version of Claude Code can change them.
- Network: Debussy reads pull requests with `gh`, which you can turn off. The Extensions page runs `claude` commands that contact
  your MCP servers and plugin catalogues.

Settings are in `~/.config/debussy/config.json`. Recorded costs are in `~/.local/state/debussy/`.

## Development

```bash
/usr/bin/python3 -m unittest
```

Specifications are in `openspec/`. Changes go through a pull request, which must pass the `linux` and `mac` jobs. To publish a
release, push a tag such as `v1.2.3`: GitHub Actions builds, tests and publishes the `.deb` and the `.dmg`.

## Licence

The code is under the [MIT licence](LICENSE). It does not cover the Claude symbol.

The interface icons come from [Lucide](https://lucide.dev), under the ISC and MIT licences. The application icon uses the Claude
symbol, a trademark of Anthropic. Debussy is an independent project: Anthropic does not sponsor, endorse or maintain it.
