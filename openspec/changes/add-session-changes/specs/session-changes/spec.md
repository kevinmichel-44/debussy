## ADDED Requirements

### Requirement: Count the changes

The header of a session in a git repository SHALL show the number of changed files. In a branch, the count SHALL include its
commits since it left the main branch, and the work not committed. The count SHALL be updated when the session stops working.

#### Scenario: Branch with a commit

- **WHEN** a branch has one commit on two files, and a third file is changed
- **THEN** the header shows 3 files

#### Scenario: No change

- **WHEN** the folder has no change, or is not a git repository
- **THEN** the header shows no count

#### Scenario: Main branch not found

- **WHEN** the repository has no known main branch
- **THEN** the count holds the work not committed only, and the panel says so

### Requirement: Read the diff

A click on the count SHALL open a panel beside the terminal, with the files, the lines added and removed, and the diff of the
chosen file. Added and removed lines SHALL have a sign as well as a colour. The panel SHALL open and close by keyboard, and the
terminal SHALL keep its content.

#### Scenario: Large file

- **WHEN** a file has more than 2,000 changed lines
- **THEN** the panel shows the first 2,000 and says how many are left

#### Scenario: Binary file

- **WHEN** a picture changed
- **THEN** the panel names it and says that it has no text to show

#### Scenario: Two sessions in one folder

- **WHEN** two live sessions work in the same folder
- **THEN** the panel says that the changes can come from both

### Requirement: Never change the repository

The app SHALL only read the repository. It SHALL NOT take the lock of the index, run an external diff program, or show the content
of an ignored file.

#### Scenario: Claude commits during a read

- **WHEN** Claude runs `git commit` while the panel is read
- **THEN** the commit succeeds

### Requirement: Show the pull request of the session

The header SHALL show the open pull requests of the session with the state of their CI. A click SHALL open the pull request.

#### Scenario: Failed CI

- **WHEN** the lint job of the pull request 209 failed
- **THEN** the header shows "PR #209, failed: lint"
