# Design

## Decisions

- **D1. The text comes from the transcript tail.** The app shows the question of an `AskUserQuestion` call that has no
  result yet, or else the last assistant text.
- **D2. Order: waiting first, then unread results.** Inside each group, the oldest comes first.
- **D3. No reply from the queue.** The answer is typed in the terminal, where the full context is visible.

## Risks / Trade-offs

- [The transcript may not hold a permission request] → Task 1.1 checks it. If it does not, the row says "Autorisation demandée"
  only when the state proves it, and "Attend ta réponse" otherwise.
