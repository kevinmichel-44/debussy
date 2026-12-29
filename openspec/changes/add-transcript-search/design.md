# Design

## Decisions

- **D1. No index.** A case-insensitive `grep` over all 620 MB of transcripts took 0.6 seconds, with files in the system
  cache. The first search after a start can be slower. This time is for plain text: accents (D4) are not measured yet.
- **D2. Filter bytes first, then parse.** Only the lines that contain the text are read as JSON.
- **D3. Search what was said.** User and assistant text only. Tool output would hide the useful results.
- **D4. Accents.** Each letter of the search becomes a group of its accented forms (`e` matches `é`), as raw UTF-8 bytes.
- **D5. All words in one message.** `grep` looks for the longest word in four parallel processes. The app then checks the others.

## Findings

Measured on 127 transcripts with files in the system cache: 0.8 to 2 seconds for a full search, accents included. An empty
cache was not measured, because clearing it needs root. The list shows "Recherche dans les conversations…" during the wait.
