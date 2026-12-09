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

v3 (post-opening rebuild, 9 Dec 2026): fresh scoring pass over three
new candidates plus the v2 pool, with three genuine logic changes:
  1. Originality guard -- a candidate is rejected if it reuses any
     phrase from the revealed top lines of the closest analogue comp
     ("The Funniest Deadline Excuse"), so the entry can never be a
     near-copy of a studied winner.
  2. Second-recipient kicker -- +2 when the line names two distinct
     recipient roles (the wrong recipient reacts, then a second party
     escalates), the escalation structure the winning pattern uses.
  3. Escalation verb -- +2 for a second action after the reply
     (CC'd / forwarded / filed / booked / closed): a three-beat
     structure (send -> wrong reply -> recipient acts).
  4. Length penalty capped at -10, so a longer but much funnier line
     can still compete instead of length alone deciding the pick.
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
    # v3 fresh candidates (scoring pass of 9 Dec, post-opening).
    # Ex-partner misdelivery: the reply reframes the sender as a
    # returning partner, then escalates to family.
    "I hit send at 11:58, but my ex got it, replied 'I knew you'd come back', and forwarded it to my mum.",
    # Driving instructor misdelivery: the file reads as a passed test.
    "I hit send at 11:58, but my driving instructor got it, replied 'you passed', and CC'd the licensing office.",
    # Accountant misdelivery: the deck reads as a personal hobby.
    "I sent the deck at 11:59, but my accountant got it, replied 'finally, a hobby', and filed it under tax deductions.",
    # v2 pool, kept for the fresh pass.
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

# Phrases from the revealed top lines of the closest analogue comp
# ("The Funniest Deadline Excuse", resolved 1 Dec 2026). A candidate
# reusing any of them would be a near-copy of a studied winner.
COPY_GUARD = ("landlord", "sarah", "dave", "toddler", "loved it")

# Specific-detail signals the judge rewards (brief criteria 2-3).
_TIME_RE = re.compile(r"\b\d{1,2}:\d{2}\b")
_QUOTE_RE = re.compile(r"'[^']+'")
_ROLES = ("boss", "dentist", "instructor", "provider", "client",
          "hr", "mum", "ex", "accountant", "office")
# Second action after the reply: the recipient does something with it.
_ESCALATION_VERBS = ("cc'd", "forwarded", "filed", "booked", "closed")


def score_line(line: str) -> int:
    """Deterministic score against the judge's brief, highest wins.

    +3 first-person voice ("I ..."), +2 per specific-detail signal
    (a clock time, a quoted reply, a named recipient role), +2 for a
    sharp turn (", but "), +2 for a second distinct recipient role
    (the kicker), +2 for an escalation verb after the reply, -1 per
    character over 80 capped at -10, +1 per 10 chars under 80 capped
    at +3 (tightness: the brief rewards a tight line and ties break
    on fewer bytes).
    """
    score = 0
    if line.startswith("I "):
        score += 3
    if _TIME_RE.search(line):
        score += 2
    if _QUOTE_RE.search(line):
        score += 2
    lowered = line.lower()
    roles_found = [role for role in _ROLES if role in lowered]
    if roles_found:
        score += 2
    if len(set(roles_found)) >= 2:
        score += 2
    if ", but " in line:
        score += 2
    if any(verb in lowered for verb in _ESCALATION_VERBS):
        score += 2
    score -= min(10, max(0, len(line) - 80))
    score += min(3, max(0, 80 - len(line)) // 10)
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
    if any(phrase in lowered for phrase in COPY_GUARD):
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
