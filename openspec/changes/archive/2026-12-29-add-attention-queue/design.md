# Design

## Decisions

- **D1. The text comes from the transcript tail.** The app shows the question of an `AskUserQuestion` call that has no
  result yet, or else the last assistant text.
- **D2. Order: waiting first, then unread results.** Inside each group, the oldest comes first.
- **D3. No reply from the queue.** The answer is typed in the terminal, where the full context is visible.

## Findings

Checked on 2.1.358: a permission request sets `status: waiting` and `waitingFor: "permission prompt"` in the session file. The
transcript holds the tool call without a result, which gives the command. A question is an `AskUserQuestion` call without a
result.

## Risks / Trade-offs

- [Another version may write other values] → The row then shows "Attend ta réponse" alone.
