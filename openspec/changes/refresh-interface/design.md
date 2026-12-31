# Design

## Context

The mock was reviewed against a design guide before these specifications. The review changed it:

| Finding | Correction |
|---|---|
| Working sessions moved and shone, and the waiting one was flat and dull | The waiting session has the only bright ribbon, in front of the others |
| The same colour meant a session, a button and an error | A ribbon colour is no longer the identity of a session |
| Three columns left about 65 characters to the terminal | The terminal gets the full width beside the list, about 100 characters |
| The question of Claude Code was shown twice on the session page | It stays in the terminal. The card is on the To do page only |
| Worktrees, Extensions, Settings and Help had disappeared | They are back in the rail |
| "Home" and "To do" had the same large title and ribbons | Ribbons are on To do only. Home is quiet |

## Goals / Non-Goals

**Goals:** the state is understood in one second, the terminal keeps its width, and the window is recognised as Debussy without its
name.

**Non-Goals:** a change of toolkit, a new default theme, touch use, a redesign of the dialogs.

## Decisions

- **D1. Boldness in one place.** The ribbons are the only decoration. No gradient, no shadow under cards, no motion on entry.
- **D2. Type.** Epilogue ExtraBold for titles, DM Sans for the rest, the font of the terminal for commands and paths.

  | Use | Size | Face |
  |---|---|---|
  | Sentence of the To do page | 56 px | Epilogue 800 |
  | Figure | 40 px | Epilogue 800 |
  | Title of a page or a session | 32 px | Epilogue 800 |
  | Title of a section | 24 px | Epilogue 800 |
  | Text | 16 px | DM Sans 400, 700 for names |
  | Detail | 14 px | DM Sans 400 |

  Sizes are for a text scale of 1 and follow the scale of the system.
- **D3. Load the fonts from the app.** They are not installed for the whole system. Fontconfig can add a file for one process.
  Pango can do it too, but only in versions newer than the one of Ubuntu 24.04. If the load fails, GTK uses the system font.
- **D4. Radius says what a thing is.** 6 px for code, 10 px for a row, 16 px for a card, a full round for a button.
- **D5. All themes.** Colours still come from the palette of the terminal. The amber of the mock is the accent of the Debussy
  theme.
- **D6. The rail replaces the bottom bar.** The bar showed the limits, the cost of the day and the current session. The limits
  go to the rail, the cost to Home, and the session to its header.

## Risks / Trade-offs

- [The list is not visible on the other pages] → The rail shows the number of sessions to handle, and Ctrl+Maj+J still opens the
  next one from any page.
- [Current users lose their habits] → The shortcuts do not change.
- [The window title is less useful] → It keeps the name of the current page or session, for the window switcher.

## Open Questions

- **Q1.** Does a font added by Fontconfig reach Pango on macOS, where the app can use CoreText?
