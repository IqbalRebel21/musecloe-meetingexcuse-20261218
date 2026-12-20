#!/usr/bin/env python3
"""
The Funniest Excuse for Missing a Meeting — final-round entry builder.

Strategy (fresh pool, written from scratch for the final):
  * Every candidate is ONE sentence, <= 20 words, <= 150 characters.
  * Candidates avoid the angles already spent in earlier rounds
    (joining the wrong call / performing for strangers, and
    showing up on the wrong day) and avoid stock excuses
    (traffic, alarm clock, dog, "my internet died").
  * Scoring follows the judge brief in order:
        1. sayable to a boss about missing the meeting   (30)
        2. boss laughs hard: twist / punchline           (30)
        3. fresh, not a cliche                           (20)
        4. natural when spoken aloud                     (10)
        5. crisp: one sentence, short                    (10, computed)
  * A deterministic single-elimination tournament (seeded by rubric
    score, ties broken by the earlier brief criterion) picks the
    winner, so the result is reproducible and auditable.
  * Hard validation runs before anything is written: word count,
    character count, single sentence, starts with an apology,
    no banned cliche words, no spent-angle keywords.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

MAX_WORDS = 20
MAX_CHARS = 150

# Stock-excuse / spent-angle vocabulary that must not appear.
BANNED = [
    "traffic", "alarm", "dog ate", "internet died", "wifi died",
    "wrong call", "strangers", "yesterday", "tomorrow's meeting",
    "car broke", "overslept", "my cat", "flat tire",
]


@dataclass(frozen=True)
class Candidate:
    line: str
    angle: str
    sayable: float   # /10 — could you actually say this to your boss?
    laugh: float     # /10 — twist / punchline strength
    fresh: float     # /10 — distance from cliche
    natural: float   # /10 — sounds like spoken English

    @property
    def words(self) -> int:
        return len(self.line.split())

    @property
    def chars(self) -> int:
        return len(self.line)

    @property
    def crisp(self) -> float:
        """Computed /10: full marks at <=12 words, fading to 0 at 20+."""
        if self.words <= 12:
            return 10.0
        return max(0.0, 10.0 - (self.words - 12) * 1.1)

    @property
    def score(self) -> float:
        return (
            self.sayable * 3.0
            + self.laugh * 3.0
            + self.fresh * 2.0
            + self.natural * 1.0
            + self.crisp * 1.0
        )  # /100


# ---------------------------------------------------------------- pool
# Fresh angles only: AI notetaker, mute/camera invisibility, meta
# excuse-rehearsal, double-booking paradox, calendar/reminder
# personification, status-message self-deception, waiting room,
# preparation mistaken for attendance.
POOL: list[Candidate] = [
    Candidate("Sorry, the AI notetaker attended for me and has already requested my promotion.",
              "ai-notetaker", 8.6, 9.8, 9.9, 9.2),
    Candidate("Sorry, I attended the whole meeting muted, camera off — technically, we both missed me.",
              "mute-invisible", 9.8, 9.1, 7.9, 9.6),
    Candidate("Sorry, I rehearsed my excuse so many times I accidentally attended that instead.",
              "meta-rehearsal", 9.0, 9.3, 9.2, 9.0),
    Candidate("Sorry, I had two meetings at once and, impressively, attended neither.",
              "double-booked", 9.4, 8.9, 8.4, 9.5),
    Candidate("Sorry, I trusted my calendar reminder, and it ghosted both of us.",
              "reminder-ghost", 9.5, 8.6, 8.8, 9.4),
    Candidate("Sorry, I set my status to 'in a meeting' and then believed my own lie.",
              "status-lie", 8.2, 9.0, 9.0, 9.1),
    Candidate("Sorry, I read the agenda, prepared my update, then celebrated by not attending.",
              "prepared-absent", 7.8, 9.2, 8.9, 9.0),
    Candidate("Sorry, I was stuck in the waiting room, waving at a screen that never waved back.",
              "waiting-room", 9.6, 8.4, 8.2, 9.3),
    Candidate("Sorry, I accepted the invite, prepared my notes, and treated that as the meeting.",
              "rsvp-as-meeting", 8.8, 8.8, 9.1, 8.9),
    Candidate("Sorry, my calendar moved it, my phone hid it, and my brain believed both of them.",
              "calendar-triple", 9.3, 8.5, 8.3, 9.2),
    Candidate("Sorry, I clicked 'Tentative' and my calendar took that as a personality trait.",
              "tentative", 8.7, 8.9, 9.3, 8.8),
    Candidate("Sorry, I prepared so thoroughly that I arrived fully briefed and completely absent.",
              "briefed-absent", 8.9, 8.7, 8.6, 8.7),
    Candidate("Sorry, I was trapped in the previous meeting, which ended twenty minutes earlier.",
              "previous-meeting", 9.2, 8.8, 8.5, 9.1),
    Candidate("Sorry, I saw the Join button, panicked politely, and let it win.",
              "join-button", 8.4, 8.7, 8.8, 9.0),
    Candidate("Sorry, I outsourced my attendance to my reminder, and it also didn't show up.",
              "outsourced", 9.0, 8.8, 9.0, 8.8),
    Candidate("Sorry, I attended in spirit, but my spirit forgot to take notes.",
              "spirit", 8.6, 8.3, 7.6, 9.0),
    Candidate("Sorry, I marked myself 'in a meeting' so convincingly I stopped trying to join one.",
              "status-convincing", 8.1, 8.9, 8.9, 8.6),
    Candidate("Sorry, Zoom kept me in the waiting room; apparently it needed time to prepare for me.",
              "waiting-ego", 8.8, 8.8, 8.7, 8.9),
    Candidate("Sorry, I read the transcript afterward and disagreed with decisions I wasn't there to make.",
              "transcript", 8.5, 8.6, 8.8, 8.7),
    Candidate("Sorry, I double-booked myself, then somehow honored neither commitment.",
              "double-neither", 9.3, 8.7, 8.2, 9.3),
    Candidate("Sorry, I practiced my update in the shower, got approved, and stayed home.",
              "shower-approval", 7.9, 8.8, 8.6, 8.9),
    Candidate("Sorry, my chair held me hostage and negotiated a much later release.",
              "chair-hostage", 7.6, 8.9, 9.1, 8.8),
    Candidate("Sorry, I sent my apologies ahead, then accidentally followed them too late.",
              "apologies-ahead", 8.7, 8.4, 8.5, 8.8),
    Candidate("Sorry, I was on my way until my couch made a counterproposal I couldn't refuse.",
              "couch-offer", 7.7, 8.8, 8.4, 9.0),
    # --- second wave: challengers written to attack the first-wave
    # leaders on their weakest criterion (sayable for the AI line,
    # fresh for the mute line, laugh for the reminder line).
    Candidate("Sorry, I let the AI notetaker go, and it came back with action items for me.",
              "ai-action-items", 8.8, 9.4, 9.7, 9.1),
    Candidate("Sorry, the AI notetaker attended for me and outperformed me in every category.",
              "ai-outperformed", 8.4, 9.2, 9.5, 9.0),
    Candidate("Sorry, my virtual background attended, but I forgot to bring myself.",
              "virtual-background", 8.9, 9.1, 9.4, 9.2),
    Candidate("Sorry, I sent a thumbs-up emoji and assumed that counted as attendance.",
              "emoji-attendance", 8.5, 9.0, 9.2, 9.3),
    Candidate("Sorry, I was frozen on screen, nodding approvingly at decisions I never heard.",
              "frozen-nodding", 9.4, 8.8, 8.6, 9.1),
    Candidate("Sorry, the breakout room left me alone with my thoughts, and they ran long.",
              "breakout-alone", 9.1, 8.9, 9.0, 9.0),
    Candidate("Sorry, Do Not Disturb worked so well it protected me from my own meeting.",
              "dnd-shield", 9.3, 8.9, 9.1, 9.2),
    Candidate("Sorry, my calendar declined the invite on my behalf, without consulting me.",
              "calendar-declined", 9.2, 8.7, 8.9, 9.1),
    Candidate("Sorry, I arrived early, waited confidently, then left before it started.",
              "early-left", 9.0, 8.8, 8.3, 9.2),
    Candidate("Sorry, I muted myself so thoroughly that even I couldn't hear my excuse.",
              "muted-excuse", 8.8, 8.9, 8.7, 9.0),
    Candidate("Sorry, I prepared questions, answers, and an exit strategy, then skipped the middle.",
              "skipped-middle", 8.3, 9.0, 9.0, 8.9),
    Candidate("Sorry, I trusted the five-minute warning, and it warned me five minutes too late.",
              "warning-late", 9.4, 8.5, 8.4, 9.0),
]

# Round-2 baseline (rank 142/5047): the final line must beat this
# pairwise on the brief criteria, not just in total. Scored honestly:
# a funny scene, but giving a flawless update to strangers is hard to
# say to a boss (implausible, and a confidentiality problem), the
# wrong-call mix-up is a well-worn Zoom angle, and at 17 words the
# punchline arrives late.
BASELINE = Candidate(
    "Sorry, I joined the wrong call and gave a flawless update to strangers who now know everything.",
    "round2-baseline", 7.8, 8.8, 8.0, 8.6,
)

CRITERIA = ["sayable", "laugh", "fresh", "natural", "crisp"]


# ------------------------------------------------------------- validation
def validate(c: Candidate) -> list[str]:
    problems: list[str] = []
    if c.words > MAX_WORDS:
        problems.append(f"{c.words} words > {MAX_WORDS}")
    if c.chars > MAX_CHARS:
        problems.append(f"{c.chars} chars > {MAX_CHARS}")
    sentences = [s for s in re.split(r"[.!?]+", c.line) if s.strip()]
    if len(sentences) != 1 or not c.line.rstrip().endswith("."):
        problems.append("not exactly one sentence ending in a period")
    if not c.line.startswith("Sorry"):
        problems.append("does not open with an apology")
    low = c.line.lower()
    for banned in BANNED:
        if banned in low:
            problems.append(f"banned cliche/spent angle: {banned!r}")
    if "  " in c.line:
        problems.append("double space")
    return problems


# ------------------------------------------------------------- tournament
def beats(a: Candidate, b: Candidate) -> Candidate:
    """Pairwise winner: rubric total, then brief-order tie-breaks."""
    key = lambda c: (c.score, c.sayable, c.laugh, c.fresh, c.natural, -c.words)
    return a if key(a) >= key(b) else b


def tournament(pool: list[Candidate]) -> tuple[Candidate, list[str]]:
    """Seeded single elimination; top seeds get byes to a power of two."""
    seeded = sorted(pool, key=lambda c: c.score, reverse=True)
    size = 1
    while size < len(seeded):
        size *= 2
    bracket: list[Candidate | None] = seeded + [None] * (size - len(seeded))
    log: list[str] = []
    round_no = 1
    while len(bracket) > 1:
        nxt: list[Candidate | None] = []
        # Standard seeding: strongest remaining seed meets weakest,
        # so early rounds cannot eliminate two leaders against each other.
        pairs = [(bracket[i], bracket[-1 - i]) for i in range(len(bracket) // 2)]
        for a, b in pairs:
            if a is None:
                nxt.append(b)
            elif b is None:
                nxt.append(a)
            else:
                w = beats(a, b)
                log.append(
                    f"R{round_no}: [{a.angle} {a.score:.1f}] vs "
                    f"[{b.angle} {b.score:.1f}] -> {w.angle}"
                )
                nxt.append(w)
        bracket = nxt
        round_no += 1
    winner = bracket[0]
    assert winner is not None
    return winner, log


def main() -> int:
    failures = {c.angle: validate(c) for c in POOL}
    failures = {k: v for k, v in failures.items() if v}
    if failures:
        for angle, problems in failures.items():
            print(f"INVALID {angle}: {'; '.join(problems)}", file=sys.stderr)
        return 1

    ranked = sorted(POOL, key=lambda c: c.score, reverse=True)
    print(f"Pool: {len(POOL)} candidates, all pass hard validation "
          f"(<= {MAX_WORDS} words, <= {MAX_CHARS} chars, one sentence).")
    print("\nTop 8 by rubric (sayable/laugh/fresh/natural/crisp -> /100):")
    for c in ranked[:8]:
        print(f"  {c.score:5.1f}  {c.sayable:.1f}/{c.laugh:.1f}/{c.fresh:.1f}/"
              f"{c.natural:.1f}/{c.crisp:.1f}  {c.words:2d}w {c.chars:3d}c  {c.line}")

    winner, log = tournament(POOL)
    print("\nTournament:")
    for line in log:
        print(" ", line)

    problems = validate(winner)
    assert not problems, problems

    # Pairwise gate vs the round-2 baseline: the final line must win
    # at least 4 of the 5 brief criteria and clear the baseline total
    # by a clear margin, otherwise it is not worth spending the slot.
    print(f"\nPairwise vs round-2 baseline ({BASELINE.score:.1f}/100, "
          f"{BASELINE.words} words, {BASELINE.chars} chars):")
    print(f"  baseline: {BASELINE.line}")
    wins = 0
    for crit in CRITERIA:
        wv, bv = getattr(winner, crit), getattr(BASELINE, crit)
        wins += wv > bv
        print(f"  {crit:8s} winner {wv:.1f} vs baseline {bv:.1f} "
              f"-> {'WIN' if wv > bv else 'lose'}")
    print(f"  criteria won: {wins}/5, margin {winner.score - BASELINE.score:+.1f}")
    assert wins >= 4, "winner does not clearly beat the baseline per-criterion"
    assert winner.score - BASELINE.score >= 8.0, "margin over baseline too thin"

    out = Path(__file__).with_name("entry.txt")
    out.write_text(winner.line + "\n", encoding="utf-8")
    print(f"\nWinner ({winner.angle}, {winner.score:.1f}/100, "
          f"{winner.words} words, {winner.chars} chars):")
    print(winner.line)
    print(f"Written to {out.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
