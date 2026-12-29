# Design

## Decisions
- **D0. Default values.** 80 % is the red level of the user's own status line. 300,000 tokens is a starting value: the largest
  live sessions held 256,000 to 344,000 tokens on 2026-12-29. Adjust it after use.

- **D1. Use the percentage when the status line gives it.** This is the case for sessions started in cc-home.
- **D2. Use a token threshold for the others.** The transcript gives tokens but not the window size. The app does not guess it.
- **D3. The app suggests `/compact` and never sends it.** Compaction loses detail, so the user decides.
