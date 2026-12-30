# Design

## Context

Debussy is used all day, by keyboard, beside running terminals. The terminal needs the space. The rest must be read at a glance.
Method: the ui-ux-pro-max skill, dials density 9, motion 2, variance 3, then its accessibility and feedback rules.
The skill also proposed its own palette and JetBrains Mono for all text. Both are rejected: the Padam Mobility Design System
sets the colours, and a proportional font keeps the terminal distinct from the interface.

## Review

| # | Fault in the first interface | Evidence | Rule |
|---|---|---|---|
| 1 | The tab status is a coloured dot with no word or shape | tab bar | Colour is not the only sign |
| 2 | Disabled buttons and field borders use `#4b5384` | 2.4:1 to 2.7:1 | 3:1 for control boundaries |
| 3 | The reset time is cut on both limit cards | "relevé à l'ins…" at 1410 px | Key data is not cut |
| 4 | The limit bar is one pixel high | home page | Data must be readable |
| 5 | Each session uses three lines and no order of need | side list | Priority first |
| 6 | Budget fields sit above the sessions and take the first focus | home page | Settings apart from data |
| 7 | Shortcuts exist only in the README | whole window | Keyboard paths are discoverable |
| 8 | Lists are blank while they load or when empty | worktree page | Empty and loading states |
| 9 | A removed worktree disappears without a message | worktree page | Confirm success |
| 10 | The text selection is Ubuntu orange, the close button has no accessible name | fields, tabs | Tokens, names |

## Goals / Non-Goals

**Goals:** status readable in one second, every action by keyboard, WCAG 2.2 AA contrast.

**Non-Goals:** a light theme, touch use, animation beyond state changes, a change of toolkit.

## Decisions

**D1. Layout.** The user asked for a window close to iTerm, then for the window buttons of the system. One sidebar holds the pages, then everything that is open.
There are no tabs: they repeated the list, with less detail, and the two selections could differ.

```
+------------------------------------------------------------------------------+
| o o o  [=]                 prefect key                          [?] [>_] [+] |
+----------------------+-------------------------------------------------------+
| À traiter          2 |                                                       |
| Accueil              |                                                       |
| Worktrees            |                                                       |
| À TRAITER (2)        |   terminal                                            |
| ? prefect key  3 m x |                                                       |
|   Opus 5.6 · 256k    |                                                       |
| SHELLS (1)           |                                                       |
| > ~/src/padam      x |                                                       |
| Réglages  Aide       |                                                       |
+----------------------+-------------------------------------------------------+
| ? ~/src/padam · Attend ta réponse · Opus 5.6 · ctx 40 %       5 h : 10 %  2 $ |
+------------------------------------------------------------------------------+
```

- Window buttons are round and on the left. Their sign shows on hover.
- After the live sessions, the list shows the starting sessions, the shells, then the ended sessions whose terminal is open.
- The selected row is the terminal on screen. No row is selected on the other pages.
- The close button of a row shows on hover and on the selected row. A session that runs in another terminal has none.
- Alt+1 to 9 opens the row of that rank. Ctrl+Page up and down follow the order of the list.
- In a split terminal, each pane has its row, and the panes without focus are dimmed. No border.
- The status bar shows the current pane on the left, and the limits and the cost of the day on the right.
- The palette has no title bar.
- The sidebar hides with Ctrl+Maj+B. The status bar then shows the number of sessions to handle.
- Colours are those of the Padam Mobility Design System by default. The user can choose another theme in the settings.
- Shortcuts stay on Ctrl+Maj. GNOME takes many Super combinations, so Super cannot stand for Cmd.

**D2. Status signs.** Shape, colour and word together. Icons come from the system symbolic set, never emoji.

In the session list and in the queue, the sign is the emblem of the app: the Claude symbol with three rings.

| State | Emblem | Small sign | Token | Word |
|---|---|---|---|---|
| waiting | yellow rings, slow halo, badge with a question mark | question mark | `warn` | Attend ta réponse |
| unread result | still dimmed rings, badge with a square | filled square | `link` | À lire |
| busy, shell | rings that turn, one turn in 6 seconds | play triangle | `ring` | Travaille |
| idle | still dimmed rings | hollow circle | `ok` | Prête |
| over budget or context | same as the state, with an exclamation mark beside the name | exclamation mark | `danger` | Limite dépassée |
| ended | grey symbol without rings | dash | `mfg` | Terminée |

The small sign stays in the palette and in the status bar, where the emblem is too small to read.

**D3. Tokens.** One table in the code, for the Padam theme. The other themes derive the same tokens from their terminal colours, and
each text token is made lighter until it reaches 4.5:1 on every surface. Contrast is measured on the page background `#0b0f2a`.

| Token | Value | Contrast | Use |
|---|---|---|---|
| `fg` | `#eceef7` | 16.3 | text |
| `mfg` | `#a4aac8` | 8.2 | secondary text, disabled text, field borders |
| `ring` | `#40c5ee` | 9.4 | focus ring, busy |
| `link` | `#90e5ff` | 13.3 | links, unread |
| `ok` / `warn` / `danger` | `#3cd37c` / `#fcbc06` / `#ff8fa9` | 9.7 / 11.1 / 8.7 | states |
| `primary` | `#156ffb` | 4.2 | fills and selected tab line, never text |
| `select` | `#0c5bd8` | white on it: 6.0 | background of selected text |
| `border` | `#252b52` | decorative | separators only |

**D4. Density.** Spacing 4, 8, 12, 16, 24 px. A session row has two lines. Controls are at least 28 px high.
Text is at least 12 px and follows the system text scale.

**D5. Messages.** Success shows in a bar at the bottom for 5 seconds. An error stays until the user closes it.
A dialog appears only before a loss.

**D6. Motion.** Fades of 150 ms or less, and the emblem of a session that works or waits, at 12 images per second. No emblem moves
when it is not on screen. None when GNOME animations are off: a badge with a play triangle then marks a working session.

**D7. Command palette.** One field lists commands, live sessions, past sessions and worktrees. It teaches the shortcut
of each command. It replaces no shortcut.

## Risks / Trade-offs

- [Moved pages break habits] → Existing shortcuts keep their action.
- [Ctrl+Maj+P or B may be used by a program in the terminal] → The app takes only Ctrl+Maj combinations, and Alt+1 to 9 for the
  rows that exist. gnome-terminal does the same for its tabs.
