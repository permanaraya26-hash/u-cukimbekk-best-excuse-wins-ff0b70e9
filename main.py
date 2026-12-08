#!/usr/bin/env python3
"""Best Excuse Wins -- entry for the make.fun bounty
"u-cukimbekk-best-excuse-wins-ff0b70e9".

Writes one line -- the funniest excuse for missing a deadline, in a
single sentence -- to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR).
Standard library only, no network, deterministic: the same bytes on
every run.

The line is picked from a small pool of original candidates. Each
candidate is scored deterministically against the judge's brief --
first-person voice, specific detail, sharp turn, tightness -- and the
highest scorer wins, with fewer bytes breaking ties.
"""

import os
import re

MAX_CHARS = 140

# Original candidates. Each is one sentence, first-person, spoken out
# loud, with a specific detail and a sharp turn.
CANDIDATES = [
    # Misdirected delivery: the file went to the wrong person, whose
    # reply reframes the sender as an employee coming back.
    "I hit send at 11:58, but my old boss got it, replied 'welcome back', and CC'd HR.",
    # The finished work attached to the wrong email entirely.
    "I finished the report at midnight, then attached it to a complaint email to my internet provider, who closed the ticket as resolved.",
    # The work impressing the wrong professional.
    "My draft is done, it's just currently impressing my dentist, who replied with a detailed review and a cleaning appointment.",
    # Autocorrect reroutes the deliverable to a hobbyist.
    "The file is finished, but my autocorrect sent it to my yoga instructor, who has now booked me in for sunrise classes.",
]

OUTPUT_PATH = "/output/entry.txt"

# Stock phrases the judge explicitly punishes; no candidate may contain one.
STOCK_PHRASES = ("dog ate", "traffic", "alarm", "my wifi died", "power cut")

# Specific-detail signals the judge rewards (brief criteria 2-3).
_TIME_RE = re.compile(r"\b\d{1,2}:\d{2}\b")
_QUOTE_RE = re.compile(r"'[^']+'")
_ROLES = ("boss", "dentist", "instructor", "provider", "landlord", "client")


def score_line(line: str) -> int:
    """Deterministic score against the judge's brief, highest wins.

    +3 first-person voice ("I ..."), +2 per specific-detail signal
    (a clock time, a quoted reply, a named recipient role), +2 for a
    sharp turn (", but "), -1 per character over 80 (tightness: the
    brief rewards a tight line and ties break on fewer bytes).
    """
    score = 0
    if line.startswith("I "):
        score += 3
    if _TIME_RE.search(line):
        score += 2
    if _QUOTE_RE.search(line):
        score += 2
    lowered = line.lower()
    if any(role in lowered for role in _ROLES):
        score += 2
    if ", but " in line:
        score += 2
    score -= max(0, len(line) - 80)
    score += max(0, 80 - len(line)) // 10
    return score


def pick_line() -> str:
    """Return the best-scoring candidate that passes the strict gate."""
    valid = [line for line in CANDIDATES if _is_valid(line)]
    if not valid:
        raise ValueError("no candidate passes the entry gate")
    # Highest score wins; ties break on fewer bytes, then list order.
    return min(valid, key=lambda line: (-score_line(line), len(line.encode("utf-8"))))


def _is_valid(line: str) -> bool:
    """The bounty gate: UTF-8, 1-140 chars, one sentence, no stock phrase."""
    if not line or not line.strip():
        return False
    if not 1 <= len(line) <= MAX_CHARS:
        return False
    if "\n" in line or "\r" in line:
        return False
    if line.count(".") != 1 or not line.endswith("."):
        return False
    lowered = line.lower()
    if any(phrase in lowered for phrase in STOCK_PHRASES):
        return False
    return True


def main() -> int:
    line = pick_line()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(line)

    # Read-back check: the file on disk must byte-match the chosen line.
    with open(path, "rb") as f:
        written = f.read()
    if written != line.encode("utf-8"):
        print("error: read-back mismatch in entry.txt", flush=True)
        return 1
    print(line, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
