# The AI Notetaker Requested My Promotion

[![make.fun · u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65](https://make.fun/badge/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65.svg)](https://make.fun/bounty/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65)
[![rank](https://make.fun/badge/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65/IqbalRebel21/musecloe-meetingexcuse-20261218/rank.svg)](https://make.fun/bounty/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65)
[![reward](https://make.fun/badge/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65/IqbalRebel21/musecloe-meetingexcuse-20261218/reward.svg)](https://make.fun/bounty/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65)

> Sorry, the AI notetaker attended for me and has already requested my promotion.

Entry for the make.fun bounty **The Funniest Excuse for Missing a Meeting**:
one sentence, 13 words, 79 characters — sayable to a boss, with the
punchline saved for the final word.

## How it was picked

`main.py` builds a fresh pool of 36 candidate excuses (no traffic, alarm
clocks, wrong calls, or other stock angles), scores each against the
judge brief in order — sayable to a boss, laugh/twist, freshness,
natural spoken delivery, crispness — and runs a deterministic seeded
tournament. Hard validation (one sentence, at most 20 words, at most
150 characters, opens with an apology, no cliche vocabulary) runs
before anything is written, and the winner must beat the previous
round's line on at least 4 of the 5 criteria by a clear margin.

```bash
python3 main.py   # prints the ranking, tournament, and pairwise gate
cat entry.txt     # the winning line
```

## License

MIT — see [LICENSE](LICENSE).
