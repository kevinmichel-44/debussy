# Design

## Decisions

- **D1. A drawing that tells the truth.** The height comes from the number of transcript entries in each minute, over 60
  minutes. The left end is one hour ago, the right end is now. A session younger than one hour starts later on the line.
- **D2. A soft scale.** One entry already shows, and many entries do not go out of the drawing. The height follows the logarithm
  of the count, smoothed over three minutes.
- **D3. Movement means work in progress.** Only the ribbon of a working session moves. The phase moves, the height does not, so
  the data stays readable.
- **D4. Colour means attention.** The ribbon of a session to handle has the accent colour. The others have quiet tones of the
  theme, at 3:1 or more on the background. The colour does not identify a session: its name does.
- **D5. One timer.** All ribbons share one clock, as the signs do today. It stops when no visible ribbon moves.
- **D6. Weave.** Each ribbon has an edge in the colour of the background, so that crossings stay readable. The one to handle is
  in front.

## Risks / Trade-offs

- [Movement costs CPU] → Measured in 3.1 before the change is accepted. Above the limit, lower the rate, then draw still
  ribbons.
- [A transcript can be large] → The app reads the new part only, and keeps the counts of each minute in memory.
- [A long command writes nothing in the transcript] → A session with the status "working" never has a flat end.
- [Movement distracts] → It follows the animation setting of the desktop.
