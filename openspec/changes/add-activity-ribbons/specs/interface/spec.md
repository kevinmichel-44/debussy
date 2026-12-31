## MODIFIED Requirements

### Requirement: Show work by motion

In the list, the ribbon of a session SHALL move while it works and SHALL be still when it is ready or waits for the user. The sign
of the status SHALL differ between a session that works, is ready, or waits. The app SHALL NOT redraw a ribbon that is still or
hidden.

#### Scenario: Work ends

- **WHEN** a working session becomes ready
- **THEN** its ribbon stops
