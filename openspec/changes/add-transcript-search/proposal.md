# Add transcript search

## Why

Past work is hard to find. The home page searches titles and folders only, and a title rarely holds the word that the user remembers.

## What Changes

- Search the text of all past conversations.
- Show the matching extract, and resume the session from the result.

## Capabilities

### New Capabilities

- `transcript-search`: full-text search in local transcripts.

### Modified Capabilities

None.

## Impact

Read-only and local. Conversations can hold sensitive text: the search writes no index and no copy.
Depends on `redesign-ui` for the palette.
