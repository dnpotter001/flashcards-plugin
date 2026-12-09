# flashcards

A git-native flashcard system for Claude Code. No accounts, no database, no server —
everything is plain markdown and JSON files you can read, edit by hand, diff, and version
with git.

## Layout

All flashcard data lives under a `.flashcards/` folder (like `.git`) in whichever
project directory you run the commands from. Each topic is one markdown file
directly inside `.flashcards/`:

```
.flashcards/<topic>.md               human-readable cards for that topic (question / optional hint / answer)
.flashcards/state/<topic>.json       per-card SM-2 scheduling state (ease, interval, due date)
.flashcards/state/review_log.jsonl   append-only log of every review, for trend tracking
scripts/srs.py                       parsing + SM-2 scheduler, no external dependencies
commands/                            Claude Code slash commands that drive scripts/srs.py
```

Run the commands from the project you want flashcards attached to — `.flashcards/`
is created there, so each project keeps its own decks and progress.

## Card format

```
<!-- id: a1b2c3d4 -->
Q: What is the capital of France?
H: City of Light
A: Paris
```

The `H:` hint line is optional.

## Commands

- `/flashcards-new-deck <name>` — create a deck
- `/flashcards-add <deck>` — add cards conversationally
- `/flashcards-quiz [deck]` — run a spaced-repetition quiz session (grades: again/hard/good/easy, with a % similarity check against your typed answer)
- `/flashcards-list` — list decks with total/due counts
- `/flashcards-trend [deck]` — see accuracy and review volume over time

## Scheduling

Uses SM-2 (the classic Anki algorithm). Grading a card as "again" resets its interval;
"hard"/"good"/"easy" grow the interval and adjust the ease factor.
