<h1 align="center"><img src="docs/banner.png" alt="Debussy"></h1>

<h3 align="center">All your Claude Code sessions in one light desktop terminal.</h3>

<p align="center">
  <b>Sessions · Budget · Pull requests · Worktrees · Plugins and MCP</b><br>
  Linux and macOS · English and French · No Electron
</p>

<p align="center">
  <a href="https://github.com/kevinmichel-44/debussy/releases/latest"><img src="https://img.shields.io/github/v/release/kevinmichel-44/debussy?color=e18a2f&labelColor=241b17" alt="Latest release"></a>
  <a href="#getting-started"><img src="https://img.shields.io/badge/platforms-Linux%20%7C%20macOS-bc4b2b?labelColor=241b17" alt="Platforms: Linux and macOS"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/kevinmichel-44/debussy?color=ddb170&labelColor=241b17" alt="MIT licence"></a>
</p>

<p align="center">
  <b><a href="#why-debussy">Why</a></b> |
  <b><a href="#features">Features</a></b> |
  <b><a href="#getting-started">Getting started</a></b> |
  <b><a href="#shortcuts">Shortcuts</a></b> |
  <b><a href="#faq">FAQ</a></b> |
  <b><a href="#development">Development</a></b> |
  <b><a href="#licence">Licence</a></b>
</p>

<p align="center"><img src="docs/demo.gif" alt="A session at work, then the page of what needs you, then the budget"></p>

## Why Debussy

You run several [Claude Code](https://claude.com/claude-code) sessions at once. One waits for an answer, one works, one is ready, and
each is in another terminal tab. Debussy shows them in one window, sorted by urgency, with their cost and the state of their CI.

It is a real terminal: it uses VTE, the engine of GNOME Terminal, with GTK 3 and the system Python. No background service runs.

## Features

| | What you get |
|---|---|
| **Sessions** | One list, sorted by urgency: waiting for an answer, at work, ready. The circles around the logo turn while a session works. |
| **To do** | What each session asks you, and the CI of its pull requests, live. |
| **Budget** | Your 5-hour and 7-day limits, your cost per day, and alerts on cost and context. |
| **History** | Search your past conversations and resume one. |
| **Worktrees** | Select the worktrees that are clean and merged, and remove them together. Branches are kept. |
| **Extensions** | Turn plugins on or off, update them, and see their token cost. Add, connect or remove MCP servers. |
| **Quick start** | Start a session from a saved prompt or a Shortcut story. |
| **Persistence** | Keep sessions alive after you close the window. This setting is off by default. |

<table>
  <tr>
    <td width="50%"><img src="docs/queue.png" alt="Sessions that wait for an answer, and the CI of their pull requests"><p align="center"><b>What needs you</b></p></td>
    <td width="50%"><img src="docs/home.png" alt="Limits, cost and past sessions"><p align="center"><b>Budget and history</b></p></td>
  </tr>
  <tr>
    <td><img src="docs/worktrees.png" alt="Worktrees of a repository"><p align="center"><b>Worktrees</b></p></td>
    <td><img src="docs/extensions.png" alt="MCP servers and their state"><p align="center"><b>Plugins and MCP servers</b></p></td>
  </tr>
</table>

### Eleven themes

A theme applies to the whole window, not only to the terminal. These are six of them.

![Six themes: Debussy, Catppuccin Mocha, Tokyo Night, Gruvbox, GitHub Light and Catppuccin Latte](docs/themes.png)

## Getting started

### 1. Check the requirements

Debussy needs the `claude` command. The `gh` command is optional and gives the state of pull requests.

### 2. Install

Download the file for your system from the [latest release](https://github.com/kevinmichel-44/debussy/releases/latest).

| System | How to install |
|---|---|
| **Ubuntu and Debian** | `sudo apt install ./debussy_*_all.deb` |
| **macOS 15 or later, Apple chip** | Open the `.dmg` and drag Debussy to Applications. |

> [!IMPORTANT]
> On macOS, the app is not signed by an Apple account. Allow it once:
> `xattr -dr com.apple.quarantine /Applications/Debussy.app`

<details>
<summary><b>Install from source, on Linux</b></summary>

```bash
git clone https://github.com/kevinmichel-44/debussy.git
cd debussy
./install.sh              # adds the debussy command and a menu entry
./install.sh --uninstall
```

</details>

### 3. Open your first session

Start Debussy, then press <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> on Linux or <kbd>Cmd</kbd>+<kbd>P</kbd> on macOS to find every
command.

## Shortcuts

| Linux | macOS | Action |
|---|---|---|
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> | <kbd>Cmd</kbd>+<kbd>P</kbd> | Find a command, a session or a worktree |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>J</kbd> | <kbd>Cmd</kbd>+<kbd>J</kbd> | Open the next session that needs you |
| <kbd>Alt</kbd>+<kbd>1</kbd> to <kbd>9</kbd> | <kbd>Cmd</kbd>+<kbd>1</kbd> to <kbd>9</kbd> | Open a session of the list |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd> | <kbd>Cmd</kbd>+<kbd>B</kbd> | Show or hide the list |
| <kbd>F1</kbd> | <kbd>F1</kbd> | Show all shortcuts |

## FAQ

<details>
<summary><b>What happens to my sessions when I close the window?</b></summary>

They stop, unless you keep them alive in the settings. The home page offers to reopen them.

</details>

<details>
<summary><b>Is the cost exact?</b></summary>

No. It is an estimate from Claude Code, recorded only for sessions started in Debussy. Alerts never stop a session.

</details>

<details>
<summary><b>Does Debussy use the network?</b></summary>

Debussy reads pull requests with `gh`, which you can turn off. The Extensions page runs `claude` commands that contact your MCP servers
and plugin catalogues.

</details>

<details>
<summary><b>Can I resume a session that is open in another terminal?</b></summary>

It is in the list, but you must quit it there before you resume it here.

</details>

<details>
<summary><b>Can an update of Claude Code break Debussy?</b></summary>

Yes. Debussy reads internal files of Claude Code, and a new version can change them.

</details>

<details>
<summary><b>Where are my settings?</b></summary>

Settings are in `~/.config/debussy/config.json`. Recorded costs are in `~/.local/state/debussy/`.

</details>

## Development

```bash
/usr/bin/python3 -m unittest
```

Specifications are in `openspec/`. Changes go through a pull request, which must pass the `linux` and `mac` jobs. To publish a
release, push a tag such as `v1.2.3`: GitHub Actions builds, tests and publishes the `.deb` and the `.dmg`.

## Licence

The code is under the [MIT licence](LICENSE). The interface icons come from [Lucide](https://lucide.dev), under the ISC and MIT
licences.

> [!NOTE]
> Claude is a trademark of Anthropic. Debussy is an independent project: Anthropic does not sponsor, endorse or maintain it. The
> screenshots show demo data.
