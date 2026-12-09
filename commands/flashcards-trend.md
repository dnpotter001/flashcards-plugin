---
description: Show spaced-repetition progress over time (accuracy, volume, ease) for a deck or all decks
---

Run:

```
python3 scripts/srs.py trend "$ARGUMENTS"
```

(`$ARGUMENTS` is the deck name, or leave empty for all decks combined.)

This returns a JSON array of daily buckets: `date`, `reviews`, `accuracy` (% graded "good"/"easy"), `avg_ease`. Present it as a compact table, oldest to newest, and call out the overall trend in one line (e.g. "accuracy climbing from 60% to 85% over the last 2 weeks" or "flat, mostly new cards so far"). Don't just dump the raw JSON.
