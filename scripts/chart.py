#!/usr/bin/env python3
"""Render an ASCII bar chart from flashcard results JSON.

Standard input structure (what `srs.py results` prints):

    {"days": [{"date": "2026-12-01", "reviews": 5, "accuracy": 80.0, "avg_ease": 2.4}, ...]}

Usage:
    python3 scripts/srs.py results <deck> | python3 scripts/chart.py
    python3 scripts/chart.py --file results.json
    python3 scripts/chart.py --file results.json --metric reviews
"""
import argparse
import json
import sys

BAR_WIDTH = 30
BLOCK = "█"
EMPTY = "░"


def render(days, metric, title):
    if not days:
        print("No review data yet.")
        return

    values = [d[metric] for d in days]
    max_val = max(values) if metric == "reviews" else 100.0
    max_val = max_val or 1  # avoid divide-by-zero if everything is 0

    print(title)
    print("-" * len(title))
    for d in days:
        v = d[metric]
        filled = round((v / max_val) * BAR_WIDTH) if max_val else 0
        filled = max(0, min(BAR_WIDTH, filled))
        bar = BLOCK * filled + EMPTY * (BAR_WIDTH - filled)
        if metric in ("accuracy", "hint_rate"):
            label = f"{v:5.1f}%"
        elif metric == "avg_ease":
            label = f"{v:5.2f}"
        else:
            label = f"{v:5}"
        print(f"{d['date']} |{bar}| {label}  ({d['reviews']} reviews)")

    avg = sum(values) / len(values)
    print()
    if metric == "accuracy":
        print(f"average accuracy: {avg:.1f}%  over {len(days)} day(s)")
    elif metric == "avg_ease":
        print(f"average ease: {avg:.2f}  over {len(days)} day(s)")
    elif metric == "hint_rate":
        print(f"average hint usage: {avg:.1f}%  over {len(days)} day(s)")
    else:
        print(f"average reviews/day: {avg:.1f}  over {len(days)} day(s)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--file", help="read JSON from this file instead of stdin")
    p.add_argument("--metric", choices=["accuracy", "reviews", "avg_ease", "hint_rate"], default="accuracy")
    args = p.parse_args()

    raw = open(args.file).read() if args.file else sys.stdin.read()
    data = json.loads(raw)
    days = data.get("days", [])
    title = f"{args.metric} results ({len(days)} day(s))"
    render(days, args.metric, title)


if __name__ == "__main__":
    main()
