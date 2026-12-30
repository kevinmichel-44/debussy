# language Specification

## Purpose

Let the user read the interface in English or in French.

## Requirements

### Requirement: Choose the language

The settings SHALL offer English, French and the system language. The system language SHALL be the default: French when the system is
in French, English for every other language. A choice SHALL apply at once.

#### Scenario: Change the language with open terminals

- **WHEN** two terminals are open and the user chooses another language
- **THEN** the whole window and the settings are in that language, the programs keep running, and the choice is kept after a restart

### Requirement: Complete translation

Each text of the interface SHALL exist in both languages. Costs, percentages and sizes SHALL follow the format of the language.

#### Scenario: A text without a translation

- **WHEN** a change adds a French text that has no English version
- **THEN** a unit test fails and names the text
