#!/usr/bin/env python3
"""Flashcard storage + SM-2 spaced repetition scheduler.

All data lives under a project-local .flashcards/ folder (like .git), so it
travels with whatever project you're studying alongside. Each topic is a
single markdown file directly under .flashcards/:

    .flashcards/<topic>.md             human-readable cards for that topic
    .flashcards/state/<topic>.json     per-card SM-2 scheduling state
    .flashcards/state/review_log.jsonl  append-only review history

Deck markdown format:

    <!-- id: a1b2c3d4 -->
    Q: What is the capital of France?
    A: Paris

.flashcards/ is resolved from the current working directory if it already
exists there, so per-project flashcards take priority over the plugin's own
bundled ones; otherwise it defaults to being created in the cwd.
"""
import argparse
import datetime
import difflib
import json
import os
import re
import sys
import uuid

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CWD = os.getcwd()

CWD_FC = os.path.join(CWD, ".flashcards")
PLUGIN_FC = os.path.join(PLUGIN_ROOT, ".flashcards")

if os.path.isdir(CWD_FC):
    FC_ROOT = CWD_FC
elif os.path.isdir(PLUGIN_FC):
    FC_ROOT = PLUGIN_FC
else:
    FC_ROOT = CWD_FC

DECKS_DIR = FC_ROOT
STATE_DIR = os.path.join(FC_ROOT, "state")
LOG_PATH = os.path.join(STATE_DIR, "review_log.jsonl")

CARD_RE = re.compile(
    r"<!--\s*id:\s*(?P<id>[a-f0-9]+)\s*-->\s*\n"
    r"Q:\s*(?P<q>.*?)\n"
    r"(?:H:\s*(?P<h>.*?)\n)?"
    r"A:\s*(?P<a>.*?)(?=\n<!--\s*id:|\Z)",
    re.DOTALL,
)

GRADE_TO_QUALITY = {"again": 1, "hard": 3, "good": 4, "easy": 5}

today = lambda: datetime.date.today().isoformat()


def deck_path(deck):
    return os.path.join(DECKS_DIR, f"{deck}.md")


def state_path(deck):
    return os.path.join(STATE_DIR, f"{deck}.json")


def ensure_dirs():
    os.makedirs(DECKS_DIR, exist_ok=True)
    os.makedirs(STATE_DIR, exist_ok=True)


def load_state(deck):
    path = state_path(deck)
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)


def save_state(deck, state):
    with open(state_path(deck), "w") as f:
        json.dump(state, f, indent=2, sort_keys=True)


def parse_cards(deck):
    path = deck_path(deck)
    if not os.path.exists(path):
        print(f"error: no deck '{deck}' at {path}", file=sys.stderr)
        sys.exit(1)
    with open(path) as f:
        text = f.read()
    cards = []
    for m in CARD_RE.finditer(text):
        cards.append({
            "id": m["id"],
            "question": m["q"].strip(),
            "hint": m["h"].strip() if m["h"] else None,
            "answer": m["a"].strip(),
        })
    return cards


def list_decks():
    ensure_dirs()
    return sorted(
        fn[:-3] for fn in os.listdir(DECKS_DIR) if fn.endswith(".md")
    )


def cmd_new_deck(args):
    ensure_dirs()
    path = deck_path(args.deck)
    if os.path.exists(path):
        print(f"deck '{args.deck}' already exists")
        return
    with open(path, "w") as f:
        f.write(f"<!-- flashcards deck: {args.deck} -->\n")
    save_state(args.deck, {})
    print(f"created {path}")


def cmd_add(args):
    ensure_dirs()
    payload = json.load(sys.stdin)
    question = payload["question"].strip()
    answer = payload["answer"].strip()
    hint = (payload.get("hint") or "").strip()
    card_id = uuid.uuid4().hex[:8]
    path = deck_path(args.deck)
    if not os.path.exists(path):
        with open(path, "w") as f:
            f.write(f"<!-- flashcards deck: {args.deck} -->\n")
    with open(path, "a") as f:
        f.write(f"\n<!-- id: {card_id} -->\nQ: {question}\n")
        if hint:
            f.write(f"H: {hint}\n")
        f.write(f"A: {answer}\n")
    state = load_state(args.deck)
    state[card_id] = {
        "ease": 2.5,
        "interval": 0,
        "reps": 0,
        "due": today(),
        "last": None,
    }
    save_state(args.deck, state)
    print(json.dumps({"id": card_id, "question": question, "hint": hint or None, "answer": answer}))


def _due_cards(deck):
    cards = parse_cards(deck)
    state = load_state(deck)
    changed = False
    due = []
    t = today()
    for c in cards:
        s = state.get(c["id"])
        if s is None:
            s = {"ease": 2.5, "interval": 0, "reps": 0, "due": t, "last": None}
            state[c["id"]] = s
            changed = True
        if s["due"] <= t:
            due.append({**c, **s})
    if changed:
        save_state(deck, state)
    due.sort(key=lambda c: (c["due"], c["reps"]))
    return due


def cmd_due(args):
    decks = [args.deck] if args.deck else list_decks()
    out = []
    for d in decks:
        for c in _due_cards(d):
            out.append({"deck": d, **c})
    print(json.dumps(out, indent=2))


def cmd_cards(args):
    cards = parse_cards(args.deck)
    state = load_state(args.deck)
    t = today()
    out = [{**c, **state.get(c["id"], {"ease": 2.5, "interval": 0, "reps": 0, "due": t, "last": None})} for c in cards]
    print(json.dumps(out, indent=2))


def _append_log(entry):
    ensure_dirs()
    with open(LOG_PATH, "a") as f:
        f.write(json.dumps(entry) + "\n")


def cmd_review(args):
    if args.grade not in GRADE_TO_QUALITY:
        print(f"error: grade must be one of {list(GRADE_TO_QUALITY)}", file=sys.stderr)
        sys.exit(1)
    q = GRADE_TO_QUALITY[args.grade]
    state = load_state(args.deck)
    s = state.get(args.card_id, {"ease": 2.5, "interval": 0, "reps": 0, "due": today(), "last": None})

    ease = s["ease"]
    reps = s["reps"]
    interval = s["interval"]

    if q < 3:
        reps = 0
        interval = 1
    else:
        reps += 1
        if reps == 1:
            interval = 1
        elif reps == 2:
            interval = 6
        else:
            interval = round(interval * ease)
        ease = ease + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
        ease = max(ease, 1.3)

    due_date = (datetime.date.today() + datetime.timedelta(days=interval)).isoformat()
    new_state = {"ease": round(ease, 3), "interval": interval, "reps": reps, "due": due_date, "last": today()}
    state[args.card_id] = new_state
    save_state(args.deck, state)

    _append_log({
        "ts": datetime.datetime.now().isoformat(timespec="seconds"),
        "deck": args.deck,
        "card_id": args.card_id,
        "grade": args.grade,
        "quality": q,
        "interval": interval,
        "ease": new_state["ease"],
        "hint_used": bool(args.hint_used),
    })

    print(json.dumps({"id": args.card_id, **new_state}))


def _normalize(s):
    return re.sub(r"\s+", " ", s.strip().lower())


def cmd_check(args):
    """Compare a typed answer against the card's stored answer. Reads {"answer": "..."} from stdin."""
    cards = {c["id"]: c for c in parse_cards(args.deck)}
    card = cards.get(args.card_id)
    if card is None:
        print(f"error: no card {args.card_id} in deck {args.deck}", file=sys.stderr)
        sys.exit(1)
    payload = json.load(sys.stdin)
    user_answer = payload["answer"]
    ratio = difflib.SequenceMatcher(
        None, _normalize(user_answer), _normalize(card["answer"])
    ).ratio()
    similarity = round(ratio * 100, 1)
    if similarity >= 85:
        suggested_grade = "easy"
    elif similarity >= 60:
        suggested_grade = "good"
    elif similarity >= 30:
        suggested_grade = "hard"
    else:
        suggested_grade = "again"
    print(json.dumps({
        "similarity": similarity,
        "suggested_grade": suggested_grade,
        "correct_answer": card["answer"],
        "hint": card["hint"],
    }))


def cmd_list(args):
    decks = list_decks()
    out = []
    for d in decks:
        cards = parse_cards(d)
        due = _due_cards(d)
        out.append({"deck": d, "cards": len(cards), "due": len(due)})
    print(json.dumps(out, indent=2))


def cmd_results(args):
    if not os.path.exists(LOG_PATH):
        print(json.dumps({"days": []}))
        return
    entries = []
    with open(LOG_PATH) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            e = json.loads(line)
            if args.deck and e["deck"] != args.deck:
                continue
            entries.append(e)

    by_day = {}
    for e in entries:
        day = e["ts"][:10]
        b = by_day.setdefault(day, {"date": day, "reviews": 0, "correct": 0, "ease_sum": 0.0, "hints_used": 0})
        b["reviews"] += 1
        b["ease_sum"] += e["ease"]
        if e["quality"] >= 3:
            b["correct"] += 1
        if e.get("hint_used"):
            b["hints_used"] += 1

    days = sorted(by_day.values(), key=lambda b: b["date"])
    if args.days:
        days = days[-args.days:]
    for b in days:
        b["accuracy"] = round(100 * b["correct"] / b["reviews"], 1) if b["reviews"] else 0.0
        b["avg_ease"] = round(b["ease_sum"] / b["reviews"], 3) if b["reviews"] else 0.0
        b["hint_rate"] = round(100 * b["hints_used"] / b["reviews"], 1) if b["reviews"] else 0.0
        del b["ease_sum"]

    print(json.dumps({"days": days}, indent=2))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("new-deck")
    sp.add_argument("deck")
    sp.set_defaults(func=cmd_new_deck)

    sp = sub.add_parser("add", help="reads {\"question\":..,\"answer\":..} JSON from stdin")
    sp.add_argument("deck")
    sp.set_defaults(func=cmd_add)

    sp = sub.add_parser("cards")
    sp.add_argument("deck")
    sp.set_defaults(func=cmd_cards)

    sp = sub.add_parser("due")
    sp.add_argument("deck", nargs="?")
    sp.set_defaults(func=cmd_due)

    sp = sub.add_parser("review")
    sp.add_argument("deck")
    sp.add_argument("card_id")
    sp.add_argument("grade", choices=list(GRADE_TO_QUALITY))
    sp.add_argument("--hint-used", action="store_true", help="mark that the hint was shown before answering")
    sp.set_defaults(func=cmd_review)

    sp = sub.add_parser("check", help="reads {\"answer\":..} JSON from stdin, returns % similarity")
    sp.add_argument("deck")
    sp.add_argument("card_id")
    sp.set_defaults(func=cmd_check)

    sp = sub.add_parser("list")
    sp.set_defaults(func=cmd_list)

    sp = sub.add_parser("results")
    sp.add_argument("deck", nargs="?")
    sp.add_argument("--days", type=int, default=30)
    sp.set_defaults(func=cmd_results)

    args = p.parse_args()
    ensure_dirs()
    args.func(args)


if __name__ == "__main__":
    main()
