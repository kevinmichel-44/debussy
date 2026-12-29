# Design

## Decisions

- **D1. The link comes from the transcript.** Claude Code writes `pr-link` entries with the PR number, URL and repository.
  This was checked on local transcripts.
- **D2. Data comes from `gh`.** It already holds the login. One GraphQL call gives state, checks and review threads.
- **D3. Refresh every 60 seconds,** only for open pull requests of live sessions.
- **D4. No write.** Merge, comment and rerun stay in the session or on GitHub.

## Risks / Trade-offs

- [GitHub rate limit] → On an error, wait twice as long before the next call, up to 15 minutes.
