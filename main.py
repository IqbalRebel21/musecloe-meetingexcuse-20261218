#!/usr/bin/env python3
"""
Funniest excuse for missing a meeting — one-liner selector.

The judge is a comedy editor. Criteria, in order:
  1. Sayable to a boss about missing a meeting.
  2. Makes the boss laugh hard; a surprising twist lands on first read.
  3. Fresh / original — no dog-ate-homework or traffic cliches.
  4. Natural for a real human to say without tripping.
  5. One crisp sentence, <= 20 words, no preamble.

This program holds a pool of candidate excuses, scores each one against a
rubric that mirrors those criteria, validates the hard limits, and writes
the winning line to /output/entry.txt (falling back to ./output/entry.txt).
Fully deterministic: same pool, same winner, every run.
"""

import os
import re
import sys

MAX_WORDS = 20
MAX_CHARS = 150

# ---------------------------------------------------------------------------
# Candidate pool.
# Each entry: (line, sayable, laugh, fresh, natural)
# Scores are 0-10 per judge criterion 1-4; criterion 5 (crispness) is
# computed from word count so shorter, punchier lines score higher.
# ---------------------------------------------------------------------------
CANDIDATES = [
    # Re-evaluated winner: "flawless" sharpens the joke — he did not just
    # miss the meeting, he performed brilliantly for the wrong audience,
    # and "everything" lands the security-disaster twist on the last word.
    ("Sorry, I joined the wrong call and gave a flawless update to strangers who now know everything.", 9, 10, 9, 9),
    ("Sorry, I joined the wrong call and presented our roadmap to strangers who applauded politely.", 9, 9, 9, 9),
    ("Sorry, my calendar reminded me so confidently that I assumed it had attended the meeting for me.", 9, 8, 9, 9),
    ("Sorry, I typed one wrong digit and spent an hour looking punctual in an empty meeting room.", 9, 8, 8, 9),
    ("Sorry, I waited in the right room on the wrong day and took excellent notes on silence.", 9, 8, 9, 9),
    ("My calendar moved the meeting to 3 a.m., and I respectfully assumed it was a test.", 8, 8, 9, 9),
    ("Sorry, I rehearsed my update to my mirror and it nodded, so I thought we were done.", 8, 8, 9, 8),
    ("The meeting link opened a cooking tutorial, and by the time I noticed, I had made soup.", 7, 8, 9, 8),
    ("Sorry, my headphones connected to my neighbour's call and I silently attended their divorce mediation.", 6, 9, 9, 7),
    ("I set the reminder for PM instead of AM and spent the morning feeling unusually free.", 9, 7, 7, 9),
    ("Sorry, I followed the meeting invite's map pin to a bakery and waited there, professionally.", 7, 8, 9, 8),
    ("My smart speaker announced the meeting to the whole house, and everyone assumed someone else went.", 7, 7, 9, 8),
    ("My fridge held an emergency meeting about leftovers, and as the only adult home, I had to chair it.", 7, 8, 9, 8),
    ("I was ready at nine, but my alarm snoozed me back with such authority that I obeyed.", 8, 7, 8, 8),
    ("My toddler scheduled a performance review of my parenting, and walking out felt career-limiting.", 7, 9, 9, 8),
    ("I dressed for the meeting, sat down to wait, and my couch promoted me to unconscious.", 8, 8, 8, 9),
    ("My phone updated overnight and confidently moved the meeting to a timezone I do not live in.", 9, 7, 8, 9),
    ("I was in a meeting, just the one my calendar invented for last Tuesday, alone and nodding.", 7, 8, 9, 7),
    ("Sorry, I practiced my update so perfectly in the shower my brain marked the meeting attended.", 8, 8, 9, 8),
    ("My cat sat on my laptop and somehow that counted, to me, as joining remotely.", 7, 7, 7, 8),
    ("I set three alarms; they formed a union and negotiated a later start.", 7, 8, 9, 8),
    ("The invite said optional, and my survival instinct took that personally.", 6, 8, 8, 9),
    ("I opened the invite, saw synergy three times, and my body filed for emergency leave.", 6, 8, 8, 8),
    ("Sorry, my smartwatch congratulated me for standing, and I mistook that for professional progress.", 8, 8, 9, 8),
    ("I was waiting outside the wrong room, looking punctual for a meeting that never knew me.", 9, 7, 8, 9),
    ("My car would not start, so I negotiated with it until we both agreed to stay home.", 7, 7, 7, 8),
    ("My calendar sent the reminder to my spam folder, where it apparently felt at home.", 8, 7, 8, 9),
    ("My dog hid my shoe, then looked so guilty I stayed to hear his confession.", 6, 8, 7, 8),
    ("I got dressed, made coffee, opened my laptop, then my brain clocked out without telling me.", 8, 7, 7, 9),
    ("The elevator stopped between floors and held the only meeting I could not leave.", 7, 7, 8, 9),
    ("Sorry, I was trapped in a reply-all thread that escalated into a hostage situation.", 7, 8, 8, 8),
    ("My houseplant needed emergency repotting, and honestly it showed more urgency than the agenda.", 5, 8, 8, 8),
    ("I joined from my phone, muted myself, and my pocket delivered the entire presentation silently.", 8, 8, 8, 8),
    ("Sorry, I rehearsed being on time so hard yesterday that today felt like a sequel.", 7, 6, 8, 8),
    ("My washing machine started beeping in morse code and I felt legally obligated to translate.", 5, 7, 9, 7),
    ("I put the meeting in my calendar as a birthday, so I just sent it good wishes.", 7, 8, 9, 8),
    ("Sorry, my neighbour's kid sold me lemonade and the business meeting ran long.", 6, 7, 8, 8),
]

# Judge criteria are ordered, so earlier criteria weigh more.
WEIGHTS = {
    "sayable": 0.30,   # criterion 1: sayable to a boss
    "laugh": 0.30,     # criterion 2: boss laughs, twist lands
    "fresh": 0.20,     # criterion 3: original, no cliches
    "natural": 0.10,   # criterion 4: natural to say aloud
    "crisp": 0.10,     # criterion 5: one crisp sentence
}

CLICHE_MARKERS = ("traffic", "dog ate", "alarm did not go off", "car broke down")

# Angles already used in earlier rounds are banned outright so this
# iteration cannot accidentally resubmit a spent joke.
BANNED_THEMES = ("showed up yesterday", "too prepared", "so prepared")


def word_count(line):
    return len(line.split())


def is_one_sentence(line):
    """Exactly one sentence: a single terminal . ! or ? and none inside."""
    stripped = line.strip()
    if not stripped or stripped[-1] not in ".!?":
        return False
    body = stripped[:-1]
    return not re.search(r"[.!?]\s", body)


def validate(line):
    """Return a list of hard-limit violations (empty means valid)."""
    problems = []
    if word_count(line) > MAX_WORDS:
        problems.append("over %d words" % MAX_WORDS)
    if len(line) > MAX_CHARS:
        problems.append("over %d chars" % MAX_CHARS)
    if not is_one_sentence(line):
        problems.append("not exactly one sentence")
    lowered = line.lower()
    for marker in CLICHE_MARKERS:
        if marker in lowered:
            problems.append("cliche: %s" % marker)
    for theme in BANNED_THEMES:
        if theme in lowered:
            problems.append("banned earlier theme: %s" % theme)
    # Criterion 1 guardrail: an excuse a boss could actually hear usually
    # owns the mistake or names a concrete mishap; pure absurdity with no
    # anchor ("aliens", "time travel") reads as unsayable and is rejected.
    for unsayable in ("aliens", "time travel", "parallel universe", "hypnosis"):
        if unsayable in lowered:
            problems.append("not sayable to a boss: %s" % unsayable)
    return problems


def crispness(line):
    """Criterion 5: ideal band is 12-18 words; penalise outside it."""
    words = word_count(line)
    if 12 <= words <= 18:
        return 10.0
    if words < 12:
        return max(0.0, 10.0 - (12 - words) * 0.8)
    return max(0.0, 10.0 - (words - 18) * 1.5)


def punchline_bonus(line):
    """Reward lines whose final word carries the twist."""
    final_word = re.sub(r"[^A-Za-z]", "", line.split()[-1]).lower()
    strong_endings = {"everything", "unconscious", "personally", "silently",
                      "confession", "sequel", "translate", "wishes"}
    return 0.5 if final_word in strong_endings else 0.0


def breakdown(candidate):
    """Per-criterion scores mirroring the judge's ordered criteria."""
    line, sayable, laugh, fresh, natural = candidate
    return {
        "sayable": float(sayable),
        "laugh": float(laugh),
        "fresh": float(fresh),
        "natural": float(natural),
        "crisp": crispness(line),
    }


def score(candidate):
    parts = breakdown(candidate)
    total = sum(WEIGHTS[name] * value for name, value in parts.items())
    return total + punchline_bonus(candidate[0])


def beats(left, right):
    """Pairwise verdict: criteria are compared in the judge's order.

    A candidate that is clearly more sayable (criterion 1) or clearly
    funnier (criterion 2) wins the pairing even if its weighted total is
    close; only when the top criteria are effectively tied does the
    weighted total decide. This stops a merely tidy line from outscoring
    the one that actually makes the boss laugh.
    """
    a, b = breakdown(left), breakdown(right)
    for criterion in ("sayable", "laugh", "fresh", "natural", "crisp"):
        if a[criterion] - b[criterion] >= 2:
            return True
        if b[criterion] - a[criterion] >= 2:
            return False
    if score(left) != score(right):
        return score(left) > score(right)
    # Deterministic tie-break: shorter line, then alphabetical.
    return (len(left[0]), left[0]) < (len(right[0]), right[0])


def pick_winner(candidates):
    """Round-robin pairwise tournament over every valid candidate."""
    valid = [c for c in candidates if not validate(c[0])]
    if not valid:
        raise ValueError("no candidate passes validation")
    wins = {id(c): 0 for c in valid}
    for i, left in enumerate(valid):
        for right in valid[i + 1:]:
            if beats(left, right):
                wins[id(left)] += 1
            else:
                wins[id(right)] += 1
    return sorted(
        valid,
        key=lambda c: (-wins[id(c)], -score(c), len(c[0]), c[0]),
    )[0]


def write_output(line):
    """Write to /output/entry.txt, falling back to ./output/entry.txt."""
    for base in ("/output", os.path.join(os.getcwd(), "output")):
        try:
            os.makedirs(base, exist_ok=True)
            path = os.path.join(base, "entry.txt")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(line + "\n")
            return path
        except OSError:
            continue
    raise OSError("could not write entry.txt anywhere")


def main():
    valid = [c for c in CANDIDATES if not validate(c[0])]
    winner = pick_winner(CANDIDATES)
    line = winner[0]
    problems = validate(line)
    if problems:
        print("winner failed validation: %s" % ", ".join(problems), file=sys.stderr)
        return 1
    # Self-checks: the entry contract, verified before anything is written.
    assert word_count(line) <= MAX_WORDS, "winner over word limit"
    assert len(line) <= MAX_CHARS, "winner over char limit"
    assert is_one_sentence(line), "winner is not one sentence"
    assert pick_winner(CANDIDATES) == winner, "selection is not deterministic"
    path = write_output(line)
    ranked = sorted(valid, key=lambda c: -score(c))
    print(line)
    print("words=%d chars=%d score=%.2f pool=%d valid=%d -> %s"
          % (word_count(line), len(line), score(winner),
             len(CANDIDATES), len(valid), path))
    print("runner-up: %s (%.2f)" % (ranked[1][0], score(ranked[1])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
