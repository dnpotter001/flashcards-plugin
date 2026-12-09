# flashcards

A git-native flashcard system for Claude Code. No accounts, no database, no server —
everything is plain markdown and JSON under a `.flashcards/` folder in your project.

## Commands

- `/flashcard-new-deck <name>` — create a deck
- `/flashcard-add <deck>` — add cards conversationally
- `/flashcard-quiz [deck]` — spaced-repetition quiz (again/hard/good/easy, with a % similarity check against your typed answer)
- `/flashcard-list` — list decks with total/due counts
- `/flashcard-results [deck]` — ASCII chart of accuracy, review volume, ease, or hint usage over time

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

- `scripts/srs.py` — SM-2 scheduling, no external dependencies. Per-card state lives in `.flashcards/state/<topic>.json`; every review is logged to `.flashcards/state/review_log.jsonl`.
- `scripts/chart.py` — renders `srs.py results` output as an ASCII chart: `srs.py results spanish | chart.py --metric accuracy|reviews|avg_ease|hint_rate`
