---
description: Add one or more flashcards to a deck
---

The user wants to add flashcards to deck "$ARGUMENTS" (if no deck name was given, ask which deck, or offer to create one with `/flashcards-new-deck` if none exist — check with `python3 scripts/srs.py list`).

For each card:
1. Ask the user for the question and answer. Also ask if they want an optional hint (a short nudge shown before the answer is revealed during quizzing) — this is optional, don't force it.
2. Add the card by piping JSON to the script (use a heredoc so quoting/multi-line text is safe):

```
python3 scripts/srs.py add "<deck>" <<'EOF'
{"question": "...", "answer": "...", "hint": "..."}
EOF
```

Omit `"hint"` entirely if the user didn't give one.

3. Confirm the card was added (the script prints the generated card id).
4. Ask if they want to add another card, or stop.

Keep this conversational — don't dump all the JSON/commands into the chat, just run them and report results in plain language.
