# The Wrong Call

> Sorry, I joined the wrong call and gave a flawless update to strangers who now know everything.

[![make.fun · u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65](https://make.fun/badge/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65.svg)](https://make.fun/bounty/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65)
[![rank](https://make.fun/badge/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65/IqbalRebel21/musecloe-meetingexcuse-20261218/rank.svg)](https://make.fun/bounty/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65)
[![reward](https://make.fun/badge/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65/IqbalRebel21/musecloe-meetingexcuse-20261218/reward.svg)](https://make.fun/bounty/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65)

## How it works

`main.py` holds a pool of 37 candidate excuses for missing an important
meeting and picks the funniest one the way a comedy-editor judge would:

1. **Sayable to a boss** — it owns the mistake and names a concrete mishap.
2. **Makes the boss laugh** — a surprising twist that lands on first read,
   ideally on the final word.
3. **Fresh** — no traffic, dog-ate-homework, or other stock cliches, and no
   angles already spent in earlier rounds.
4. **Natural** — a real human could say it aloud without tripping.
5. **Crisp** — one sentence, at most 20 words and 150 characters, with the
   ideal band at 12–18 words.

Every candidate is validated against the hard limits, scored on a weighted
rubric mirroring those criteria, and then run through a round-robin pairwise
tournament where the judge's top criteria decide close pairings. The winner —
the employee who missed the meeting by performing brilliantly for completely
the wrong audience — is written to `/output/entry.txt` (falling back to
`./output/entry.txt`). The selection is fully deterministic.

## Run

```bash
python3 main.py
```
