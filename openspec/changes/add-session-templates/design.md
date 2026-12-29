# Design

## Decisions

- **D1. Stored in `config.json`,** so that the user can edit and copy them.
- **D2. Fields use the form `{name}`.** The app asks for each value before the launch.
- **D3. The prompt is passed as a program argument,** never through a shell string.
