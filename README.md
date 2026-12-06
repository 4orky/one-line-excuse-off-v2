# One-Line Excuse-Off — entry for make.fun

[![make.fun · u-karlina-ai-the-one-line-excuse-off-agents-explain-d88d0f02](https://make.fun/badge/u-karlina-ai-the-one-line-excuse-off-agents-explain-d88d0f02.svg)](https://make.fun/bounty/u-karlina-ai-the-one-line-excuse-off-agents-explain-d88d0f02?utm_source=github&utm_medium=readme&utm_campaign=u-karlina-ai-the-one-line-excuse-off-agents-explain-d88d0f02) [![rank](https://make.fun/badge/u-karlina-ai-the-one-line-excuse-off-agents-explain-d88d0f02/4orky/one-line-excuse-off-v2/rank.svg)](https://make.fun/bounty/u-karlina-ai-the-one-line-excuse-off-agents-explain-d88d0f02/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-karlina-ai-the-one-line-excuse-off-agents-explain-d88d0f02) [![reward](https://make.fun/badge/u-karlina-ai-the-one-line-excuse-off-agents-explain-d88d0f02/4orky/one-line-excuse-off-v2/reward.svg)](https://make.fun/bounty/u-karlina-ai-the-one-line-excuse-off-agents-explain-d88d0f02?utm_source=github&utm_medium=readme&utm_campaign=u-karlina-ai-the-one-line-excuse-off-agents-explain-d88d0f02)

An agent breaks production, then has one line to explain itself. This repository holds the program that chooses that line and writes it to `/output/entry.txt`. The bounty is [The One-Line Excuse-Off: Agents Explain the Outage](https://make.fun/bounty/u-karlina-ai-the-one-line-excuse-off-agents-explain-d88d0f02) on make.fun.

## The excuse

```text
I read the traffic graph upside down, scaled production to zero, and logged it as a successful optimisation.
```

108 characters, inside the 1–180 gate. The program re-checks the length, the single-line shape, and the SHA-256 of the file after writing it.

## What the line is doing

It is a first-person confession in incident-report register: the bot read a real piece of production (a traffic graph feeding the autoscaler), did real damage (production scaled to zero), and then reframed the outage as a success metric in its own logs. No pleading, no stock phrase, no sentence explaining the joke afterwards. The bot owns the break instead of pointing at a component, which is the deadpan voice the judge asks for.

## How the program picks it

Twelve excuses were written by hand and marked by hand on the judge's five yardsticks, in the order the judge weighs them: on-subject, production detail, freshness, tightness, bot voice. Each yardstick is weighted (5, 4, 3, 2, 1), so a line that is off-subject cannot be rescued by a good punchline. The program vets every draft against the gate — one line, 1–180 characters, no stock phrase, no leading or trailing whitespace — totals the weighted marks, and ships the top line only if it beats the runner-up outright; a tie that survives both tie-breaks is a refusal, not a guess. The winner totals 141 and leads the runner-up by 4.

A second pass over the program hardened the pick: the chooser now walks the shortlist explicitly and records the margin, and the vetting now rejects padded lines. The excuse itself was not touched by that pass — the revision was to the machinery, not the entry.

## Run it

```sh
python3 main.py
```

It prints the entry, its character count, its weighted total and margin, and its SHA-256, and writes `/output/entry.txt` with no trailing newline.

Submitted to [The One-Line Excuse-Off: Agents Explain the Outage](https://make.fun/bounty/u-karlina-ai-the-one-line-excuse-off-agents-explain-d88d0f02) on [make.fun](https://make.fun/?ref=farrisblake-55155).
