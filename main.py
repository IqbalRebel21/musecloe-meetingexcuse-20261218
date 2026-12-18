#!/usr/bin/env python3
"""The Funniest Excuse for Missing a Meeting -- make.fun one-liner entry.

Method (from ~/workspace/makefun-learn/tulisan-lucu.md):
  * Generate many candidates, kill the stock ones (traffic / alarm /
    calendar-didn't-sync / dog-ate-it never even make the list).
  * Stack two techniques per line: a fresh, specific office detail
    (wrong room, wrong call, rehearsing the apology, over-preparing)
    plus a second beat where the speaker confidently draws the wrong
    conclusion -- so the cost lands on the speaker, not on anyone else.
  * Punch word last, every word earning its place, 13-18 words.
  * Score every candidate on the judge's own order -- humor first,
    then originality, then sayability (could a real employee say this
    to their boss without being fired on the spot?) -- and run a full
    pairwise round-robin, mirroring the Swiss pairwise judging.
"""

import os
import re
import sys

MAX_WORDS = 20

# (line, humor, originality, sayability) -- scores 1..10, judged by hand
# against the rubric; the code below does the pairwise arithmetic.
CANDIDATES = [
    # Over-preparation + confident wrong conclusion; punch lands last.
    ("I was so prepared I showed up yesterday, found an empty room, "
     "and assumed you'd cancelled.", 9.4, 9.2, 9.3),
    # Wrong call + staying out of commitment; visual birthday-song reveal.
    ("I joined the wrong meeting, took excellent notes, and only "
     "realized during their birthday song.", 9.3, 9.1, 8.9),
    # Specific UI detail (Decline) + the guilty pleasure of the free hour.
    ("I opened the invite, clicked Decline by muscle memory, and spent "
     "the hour feeling oddly free.", 9.0, 9.0, 9.1),
    # Meta-honesty: the excuse itself ate the meeting.
    ("Honestly, I remembered at 3:04, then spent twenty minutes crafting "
     "this excuse instead of joining late.", 8.9, 8.8, 9.2),
    # Wrong room, too committed to leave -- social cowardice as the beat.
    ("I sat in Meeting Room B for an hour, nodding at strangers, too "
     "committed to leave.", 8.8, 8.7, 9.0),
    # Joining as Guest: confession with a specific, recognizable detail.
    ("I remembered halfway through, panicked, and joined as Guest hoping "
     "nobody would connect the dots.", 8.8, 8.9, 8.6),
    # Rehearsing the apology becomes the reason for absence (loop).
    ("I rehearsed my apology in the mirror so thoroughly that I missed "
     "the meeting apologizing.", 8.7, 9.0, 8.4),
    # Snoozing a reminder inside a dream.
    ("My calendar reminder popped up during my nap, and I snoozed it "
     "in my dream.", 8.6, 8.8, 8.8),
    # Prepared everyone's names, forgot the one thing with a time.
    ("I prepared so hard I memorized everyone's names, then forgot the "
     "one thing with a time.", 8.5, 8.4, 9.0),
    # Right building, right floor, last week's meeting.
    ("I was in the building, on the right floor, proudly attending the "
     "meeting from last week.", 8.5, 8.6, 8.9),
    # Reminder treated as a trailer for a later real meeting.
    ("Sorry, I treated the reminder like a trailer and assumed the real "
     "meeting came later.", 8.4, 8.7, 8.7),
    # Three alarms dismissed as yesterday's problem.
    ("I set three alarms for it, then confidently dismissed all three "
     "as yesterday's problem.", 8.3, 8.2, 8.8),
    # Remembering exactly at the end, filed under punctuality.
    ("I remembered exactly when it ended, which my brain apparently "
     "filed under punctuality.", 8.3, 8.6, 8.5),
    # Proudly early in the lobby of the wrong link.
    ("I waited in the lobby of the video call, proudly early, in the "
     "wrong link.", 8.2, 8.5, 9.0),
    # Q3 sync misread as next quarter.
    ("I thought Q3 sync meant next quarter, so I prepared for a meeting "
     "in three months.", 8.1, 8.4, 8.6),
    # Flawless shower rehearsal delivered to the shampoo.
    ("I rehearsed my update in the shower and delivered it flawlessly "
     "to the shampoo.", 8.2, 8.3, 8.7),
    # Hearing own name on the call and fleeing like a shoplifter.
    ("I joined the call, heard my own name, panicked, and left like "
     "I'd been caught shoplifting.", 8.4, 8.5, 8.0),
    # Muted brilliance presented to nobody.
    ("I joined on mute, presented brilliantly to nobody, and only "
     "noticed when the call ended.", 8.0, 8.1, 8.9),
]

# Judge's stated order: humor first, then originality, then sayability.
WEIGHTS = {"humor": 0.50, "originality": 0.30, "sayability": 0.20}


def word_count(line):
    return len(line.split())


def sentence_count(line):
    """Count sentence-ending punctuation marks (. ! ?)."""
    return len(re.findall(r"[.!?]+(?=\s|$)", line.strip()))


def check_gate(line):
    """Hard gate: one English sentence, at most 20 words, nothing more."""
    assert line == line.strip() and "\n" not in line, "must be one line"
    assert word_count(line) <= MAX_WORDS, f"over {MAX_WORDS} words: {line}"
    assert sentence_count(line) == 1, f"not one sentence: {line}"
    assert line.endswith((".", "!", "?")), "must end with punctuation"
    return True


def weighted_score(candidate):
    _line, humor, originality, sayability = candidate
    return (WEIGHTS["humor"] * humor
            + WEIGHTS["originality"] * originality
            + WEIGHTS["sayability"] * sayability)


def pairwise_tournament(candidates):
    """Full round-robin: every line faces every other line once.

    A pairing is decided dimension by dimension in the judge's order --
    humor first; only a humor tie falls through to originality, then to
    sayability. Returns (wins, weighted_score) per candidate index.
    """
    wins = [0] * len(candidates)
    for i, a in enumerate(candidates):
        for j, b in enumerate(candidates):
            if i == j:
                continue
            for dim in (1, 2, 3):  # humor, originality, sayability
                if a[dim] != b[dim]:
                    if a[dim] > b[dim]:
                        wins[i] += 1
                    break
            else:  # dead tie on all three: shorter line wins (economy)
                if word_count(a[0]) < word_count(b[0]):
                    wins[i] += 1
    return wins


def rank(candidates):
    wins = pairwise_tournament(candidates)
    order = sorted(
        range(len(candidates)),
        key=lambda i: (wins[i], weighted_score(candidates[i])),
        reverse=True,
    )
    return order, wins


def write_entry(line):
    """Write the winning line to /output/entry.txt, falling back locally."""
    for path in ("/output/entry.txt", os.path.join(os.getcwd(), "entry.txt")):
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(line + "\n")
            return path
        except OSError:
            continue
    raise OSError("could not write entry.txt anywhere")


def main():
    assert len(CANDIDATES) >= 16, "generate at least 16 candidates"
    for candidate in CANDIDATES:
        check_gate(candidate[0])

    order, wins = rank(CANDIDATES)

    print(f"{'#':>2}  {'wins':>4}  {'score':>5}  {'words':>5}  line")
    for place, i in enumerate(order, start=1):
        line = CANDIDATES[i][0]
        print(f"{place:>2}  {wins[i]:>4}  {weighted_score(CANDIDATES[i]):>5.2f}"
              f"  {word_count(line):>5}  {line}")

    winner = CANDIDATES[order[0]][0]
    runner_up = CANDIDATES[order[1]][0]
    check_gate(winner)
    assert 13 <= word_count(winner) <= 18, "winner should sit at 13-18 words"

    path = write_entry(winner)
    print()
    print(f"WINNER ({word_count(winner)} words, one sentence): {winner}")
    print(f"RUNNER-UP ({word_count(runner_up)} words): {runner_up}")
    print(f"Written to: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
