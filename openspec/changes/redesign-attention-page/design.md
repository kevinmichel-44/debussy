# Design

## Decisions

- **D1. The sentence is the interface.** It counts the sessions to handle. The line under it counts the others by status. Both
  use plain words, so they also serve as the text for a screen reader.
- **D2. Five ribbons at most.** More would not be readable. The sessions to handle come first, then the working ones. A line
  under them gives the number of the others and opens the Sessions page.
- **D3. One card.** The oldest question has the card, on the light tone of the theme. The next ones are rows under it. Two large
  cards would compete.
- **D4. The whole command is shown.** The user decides from this card, so a cut command would be dangerous. A long one scrolls
  inside the card.
- **D5. Nothing waits: a reward.** The ribbons take their full colours and the full width. No advice, no illustration, no
  figure.
- **D6. Segments for the CI.** One segment for each job: low and green when it passed, tall when it failed, medium when it runs.
  The height carries the state without the colour. The text beside gives the failed job or the progress.

## Risks / Trade-offs

- [A CI with 60 jobs makes tiny segments] → Above 24 jobs, the segments become a bar with three parts.
- [Small window] → Under 900 px, the ribbons hide and the rows stay under the sentence.
- [The page changes while the user reads] → The card keeps its place until its question is answered or gone.
