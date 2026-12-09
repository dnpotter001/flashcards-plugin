---
description: Run a spaced-repetition quiz session on a deck (or all decks)
---

Quiz the user on deck "$ARGUMENTS" (if empty, quiz across all decks due today).

1. Get due cards:

```
python3 scripts/srs.py due "<deck-or-empty>"
```

This returns JSON with `due`, `hint`, `last` already filtered to cards due today or overdue, sorted so the longest-overdue / newest cards come first. If the list is empty, tell the user there's nothing due right now (mention total card count via `/flashcards-list` if useful) and stop.

2. For each due card, one at a time:
   - Show only the question. Do not reveal the answer or hint yet.
   - Wait for the user to type their recall attempt. If they ask for a hint, show the card's `hint` field (if present), and remember that a hint was used for this card — it affects the review call below.
   - Check their answer against the correct one:

     ```
     python3 scripts/srs.py check "<deck>" "<card_id>" <<'EOF'
     {"answer": "<what the user typed>"}
     EOF
     ```

     This returns `similarity` (0-100%), a `suggested_grade`, and the `correct_answer`.
   - Reveal the correct answer and the similarity %. Use the suggested grade as a starting point, but ask the user to confirm or override their self-assessed grade: **again** (didn't know it), **hard**, **good**, or **easy**. The user's own judgment of whether they truly knew it should win over the text-similarity score — similarity is a hint, not a verdict (e.g. they may have gotten the right idea with different wording, or recalled it instantly but typed a typo).
   - Record the result, adding `--hint-used` if a hint was shown for this card:

     ```
     python3 scripts/srs.py review "<deck>" "<card_id>" <grade> --hint-used
     ```

3. After each card, continue to the next due card automatically. Let the user quit early at any point (e.g. "stop", "that's enough").
4. At the end of the session, summarize: cards reviewed, rough accuracy, and mention they can check `/flashcards-trend` to see progress over time.
