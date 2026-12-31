# Design

## Context

Claude Code shows its question in the terminal. Debussy knows the question from the transcript and the session file. VTE can send
keys to the program in the terminal. Nobody has tried this with Claude Code in Debussy yet.

## Decisions

- **D1. Trial first.** Task 1 answers the open questions. One wrong answer sent during the trial stops the change.
- **D2. Three checks before the keys.** The session file still says "waiting". The transcript still holds the same request, by
  its id. The screen of the terminal shows the prompt. If one check fails, nothing is sent and the session opens.
- **D3. Only what is simple.** Allow once, refuse, and one choice among options. "Always allow", free text and several choices
  stay in the terminal.
- **D4. Only the terminals of this window.** A session of another terminal cannot receive keys. A background session gets them
  only while a terminal of Debussy shows it.
- **D5. No answer by accident.** A new card ignores clicks for one second. Allow is not the default of the Enter key. No
  shortcut answers from another page.

## Risks / Trade-offs

- [The keys reach another prompt] → D2. This risk decides the trial.
- [An update of Claude Code changes its prompt] → The third check fails, and the user answers in the terminal.
- [Quick answers become careless] → The card shows the whole command. It never groups several requests under one button.

## Open Questions

- **Q1.** Which keys allow, refuse and choose an option, and do they depend on the language or the theme of Claude Code?
- **Q2.** Can the text of the screen prove which prompt is shown?
- **Q3.** How long is the time between the last check and the key, and can the prompt change in between?
