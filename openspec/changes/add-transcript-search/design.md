# Design

## Decisions

- **D1. No index.** A case-insensitive `grep` over all 620 MB of transcripts took 0.6 seconds, with files in the system
  cache. The first search after a start can be slower. This time is for plain text: accents (D4) are not measured yet.
- **D2. Filter bytes first, then parse.** Only the lines that contain the text are read as JSON.
- **D3. Search what was said.** User and assistant text only. Tool output would hide the useful results.
- **D4. Accents.** Each letter of the search becomes a class of its accented forms (`e` matches `é`), in raw UTF-8 and in JSON
  escapes. Task 1.2 measures it. Above 3 seconds, the app shows results as they come.
