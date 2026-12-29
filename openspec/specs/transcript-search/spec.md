# transcript-search Specification

## Purpose

Find a past conversation from a word that was said in it.

## Requirements

### Requirement: Search conversations

The app SHALL find the messages of the user or of Claude that contain all the words, in all local transcripts, without regard
to case or accents. It SHALL show the
title, the date, the folder and an extract, the most recent first.

#### Scenario: Word in tool output only

- **WHEN** the word appears only in the output of a tool
- **THEN** the session is not listed

#### Scenario: New input during a search

- **WHEN** the user changes the text during a search
- **THEN** the previous search stops and its results are not shown

### Requirement: Resume from a result

The app SHALL resume the session of the selected result, or focus it when it already runs in this window.

#### Scenario: Selected result

- **WHEN** the user presses Enter on a result of an ended session
- **THEN** the session resumes in its launch folder

### Requirement: Leave no trace

The app SHALL NOT write the searched text or the extracts to disk.

#### Scenario: After a search

- **WHEN** a search ends
- **THEN** no file of cc-home contains the text or the results
