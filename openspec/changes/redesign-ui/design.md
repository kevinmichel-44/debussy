# Design

## Context

cc-home is used all day, by keyboard, beside running terminals. The terminal needs the space. The rest must be read at a glance.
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

**D1. Layout.** The rail holds the pages, the list holds the sessions, and tabs hold terminals only.

```
+------------------------------------------------------------------------------+
| [+ Session] [+ Shell]        Ctrl+Maj+P  Rechercher…       5 h 10 %  7 j 0 % |
+----+----------------------+--------------------------------------------------+
| A  | A TRAITER (2)        | [? prefect key ×] [> Accès AWS ×]                |
| H  | ? prefect key    3 m |                                                  |
| W  |   Opus 5.6 · 256k    |   terminal                                       |
| S  | ! gitleaks      12 m |                                                  |
|    | EN COURS (1)         |                                                  |
|    | > Accès AWS          |                                                  |
| ?  | PRÊTES (2)           |                                                  |
+----+----------------------+--------------------------------------------------+
```

Rail: Accueil, Worktrees and Terminaux at the top, Réglages and Aide at the bottom. `add-attention-queue` adds À traiter at the top. Each entry has an icon, a name and a shortcut.
The list hides with Ctrl+Maj+B to give the terminal the full width.

**D2. Status signs.** Shape, colour and word together. Icons come from the system symbolic set, never emoji.

| State | Shape | Token | Word |
|---|---|---|---|
| waiting | question mark | `warn` | Attend ta réponse |
| unread result | filled square | `link` | À lire |
| busy, shell | play triangle | `ring` | Travaille |
| idle | hollow circle | `ok` | Prête |
| over budget or context | exclamation mark | `danger` | Limite dépassée |
| ended | dash | `mfg` | Terminée |

**D3. Tokens.** One table in the code. Contrast is measured on the page background `#0b0f2a`.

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

**D6. Motion.** Only fades of 150 ms or less. None when GNOME animations are off.

**D7. Command palette.** One field lists commands, live sessions, past sessions and worktrees. It teaches the shortcut
of each command. It replaces no shortcut.

## Risks / Trade-offs

- [Moved pages break habits] → Existing shortcuts keep their action.
- [Ctrl+Maj+P or B may be used by a program in the terminal] → The app takes only Ctrl+Maj combinations.
