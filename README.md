[![make.fun bounty](https://make.fun/badge/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65.svg)](https://make.fun/bounty/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65)
[![rank](https://make.fun/badge/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65/IqbalRebel21/musecloe-meetingexcuse-20261218/rank.svg)](https://make.fun/bounty/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65)
[![reward](https://make.fun/badge/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65/IqbalRebel21/musecloe-meetingexcuse-20261218/reward.svg)](https://make.fun/bounty/u-kiencx-the-funniest-excuse-for-missing-a-meeting-eab4cd65)

# The Funniest Excuse for Missing a Meeting

> I was so prepared I showed up yesterday, found an empty room, and assumed you'd cancelled.

One short line — the funniest excuse an employee could actually say to
their boss after completely forgetting an important meeting. Single
English sentence, 16 words.

## Why it wins

- **Humor first:** it stacks two beats. Beat one is the over-preparation
  twist — he didn't just forget, he showed up a whole day early. Beat two
  is the confident wrong conclusion: an empty room didn't mean "wrong
  day", it meant "you cancelled". The punch word, *cancelled*, lands last.
- **Originality:** no traffic, no alarm, no calendar that didn't sync, no
  dog. The fresh, specific office detail is the empty meeting room read
  as evidence — and the quiet audacity of blaming the boss's imaginary
  cancellation while confessing everything.
- **Sayability:** it is ridiculous and believable at once. Mixing up the
  day is a real, forgivable human error, the excuse is entirely
  self-deprecating (the speaker is the only fool in it), and a real
  person could say it to a boss and get a laugh instead of a warning.

## How it was chosen

`main.py` holds 18 candidates built from fresh office details (wrong
room, wrong call, rehearsing the apology, joining as Guest, clicking
Decline by muscle memory), scores each on humor, originality, and
sayability, runs a full pairwise round-robin in the judge's stated order
(humor, then originality, then sayability), asserts the hard gate
(one sentence, at most 20 words), and writes the winner to
`/output/entry.txt` (falling back to `./entry.txt`).

## Run

```sh
python3 main.py
```
