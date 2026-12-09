---
description: Show spaced-repetition progress over time (accuracy, volume, ease) for a deck or all decks
---

Run:

```
python3 scripts/srs.py results "$ARGUMENTS" | python3 scripts/chart.py
```

(`$ARGUMENTS` is the deck name, or leave empty for all decks combined.)

This prints an ASCII bar chart of daily accuracy straight to the terminal — show that output to the user as-is (it's already formatted for the terminal, don't reformat it into a table). Then add one line calling out the overall trend (e.g. "accuracy climbing from 60% to 85% over the last 2 weeks" or "flat, mostly new cards so far").

If the user asks about review volume, ease, or how often they're needing hints, rerun with `--metric reviews`, `--metric avg_ease`, or `--metric hint_rate`.
