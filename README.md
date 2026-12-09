# flashcards-plugin

- Write flashcards as markdown or add them to a deck with `/flashcard-add <deck>`
- Stored as plain markdown in `.flashcards/` folder in your project.
- Test yourself with spaced repetition.

## Commands

- `/flashcard-new-deck <name>` - create a deck
- `/flashcard-add <deck>` - add cards
- `/flashcard-quiz [deck]` - spaced-repetition quiz
- `/flashcard-list` - list decks with counts
- `/flashcard-results [deck]` - View results over time

## Card format

Each topic is a markdown file: `.flashcards/<topic>.md`

```
<!-- id: a1b2c3d4 -->
Q: What is the capital of France?
H: City of Light
A: Paris
```

The `H:` hint line is optional.

## Under the hood

- `scripts/srs.py` - Anki-style (SM-2) spaced repetition scheduling, no external dependencies. Per-card state lives in `.flashcards/state/<topic>.json`; every review is logged to `.flashcards/state/review_log.jsonl`.
- `scripts/chart.py` - renders `srs.py results` output as an ASCII chart: `srs.py results spanish | chart.py --metric accuracy|reviews|avg_ease|hint_rate`
