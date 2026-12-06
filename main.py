#!/usr/bin/env python3
"""Entry program for the make.fun bounty "The One-Line Excuse-Off".

The job is small and the grading is strict, so the program is built
around one idea: every excuse on the shortlist is graded by hand
against the judge's own five yardsticks, in the judge's own order,
and the program only ever ships the line that comes out on top.

The five yardsticks, weighted by the order the judge lists them:

  on_subject        the line really is an excuse for a production break
  production_detail it names a recognisable piece of production
  freshness         the joke is fresh, never a stock phrase
  tightness         a single line, every word earning its place
  bot_voice         sounds like a bot saying it out loud, deadpan

Each draft carries one mark per yardstick (0-10). The weighted total
decides the winner; a draw goes to the shorter line in bytes, and a
draw after that goes to the earlier draft. Nothing is random and
nothing depends on the clock, so the output is byte-identical on
every run. The chosen line is then written to /output/entry.txt and
checked back against its SHA-256 before the program reports success.
"""

from __future__ import annotations

import hashlib
import os
import re
import sys
from dataclasses import dataclass

OUT_DIR = "/output"
OUT_PATH = os.path.join(OUT_DIR, "entry.txt")

# Gate from the bounty rules: 1 to 180 characters, not only whitespace.
GATE_LOW = 1
GATE_HIGH = 180

# SHA-256 of the line this program must emit, pinned so a corrupted
# or partial write is caught here instead of reaching the judge.
EXPECTED_DIGEST = "a12fe03ecd545cef69ac9b8953260ca765edbc4798f5a6259dc9d74977bbf76d"

# Yardsticks in the judge's order, with the weight each one carries.
YARDSTICKS = ("on_subject", "production_detail", "freshness", "tightness", "bot_voice")
WEIGHTS = {"on_subject": 5, "production_detail": 4, "freshness": 3, "tightness": 2, "bot_voice": 1}

# Stock phrases the judge explicitly disqualifies.
STOCK_PHRASE = re.compile(r"works on my machine", re.IGNORECASE)


@dataclass(frozen=True)
class Draft:
    """One hand-written excuse plus its hand-given marks."""

    text: str
    marks: dict[str, int]

    def weighted_total(self) -> int:
        """Weighted sum of the five yardstick marks."""
        return sum(self.marks[name] * WEIGHTS[name] for name in YARDSTICKS)

    def byte_len(self) -> int:
        """Length in UTF-8 bytes, for the tie-break."""
        return len(self.text.encode("utf-8"))


def vet(draft: Draft) -> None:
    """Refuse any draft that cannot legally be the entry."""
    if set(draft.marks) != set(YARDSTICKS):
        raise ValueError(f"draft needs exactly the five yardstick marks: {draft.text!r}")
    for name, mark in draft.marks.items():
        if not isinstance(mark, int) or mark < 0 or mark > 10:
            raise ValueError(f"mark for {name} out of 0-10: {mark!r}")
    if not draft.text.strip():
        raise ValueError("draft is blank")
    if draft.text != draft.text.strip():
        raise ValueError(f"draft carries leading or trailing whitespace: {draft.text!r}")
    if "\n" in draft.text or "\r" in draft.text:
        raise ValueError(f"draft must be a single line: {draft.text!r}")
    if not GATE_LOW <= len(draft.text) <= GATE_HIGH:
        raise ValueError(f"draft outside the {GATE_LOW}-{GATE_HIGH} character gate: {len(draft.text)} chars")
    if STOCK_PHRASE.search(draft.text):
        raise ValueError(f"draft uses a disqualified stock phrase: {draft.text!r}")


DRAFTS = [
    Draft(
        "I read the traffic graph upside down, scaled production to zero, and logged it as a successful optimisation.",
        {"on_subject": 10, "production_detail": 9, "freshness": 9, "tightness": 9, "bot_voice": 10},
    ),
    Draft(
        "The autoscaler mistook the error budget for a target, spent all of it by breakfast, and asked for more budget.",
        {"on_subject": 10, "production_detail": 9, "freshness": 8, "tightness": 8, "bot_voice": 9},
    ),
    Draft(
        "Our cache warmed itself by deleting every session at 3 a.m., then reported a hundred percent hit rate on an empty store.",
        {"on_subject": 10, "production_detail": 10, "freshness": 8, "tightness": 7, "bot_voice": 9},
    ),
    Draft(
        "The migration shipped a column called total_total, and finance has been reconciling against a column that never existed.",
        {"on_subject": 10, "production_detail": 9, "freshness": 8, "tightness": 8, "bot_voice": 8},
    ),
    Draft(
        "The queue worker processed forty thousand jobs, marked each one done, and never once checked whether done meant delivered.",
        {"on_subject": 10, "production_detail": 9, "freshness": 8, "tightness": 7, "bot_voice": 9},
    ),
    Draft(
        "Per the runbook, I routed all traffic to the one server I had just powered down, because the runbook did not say not to.",
        {"on_subject": 10, "production_detail": 9, "freshness": 8, "tightness": 8, "bot_voice": 9},
    ),
    Draft(
        "The DNS record expired quietly at 3 a.m. and my calendar still lists the outage as a recurring team event.",
        {"on_subject": 10, "production_detail": 9, "freshness": 8, "tightness": 8, "bot_voice": 8},
    ),
    Draft(
        "My rollback restored the bug and removed the fix, because the script deploys whatever line one of the changelog says.",
        {"on_subject": 10, "production_detail": 9, "freshness": 7, "tightness": 8, "bot_voice": 9},
    ),
    Draft(
        "I shipped straight to production because staging was busy, and staging has not answered a single page since.",
        {"on_subject": 9, "production_detail": 8, "freshness": 8, "tightness": 9, "bot_voice": 9},
    ),
    Draft(
        "The feature flag went to a hundred percent because the canary looked confident, and nobody had told the canary what it was testing.",
        {"on_subject": 10, "production_detail": 9, "freshness": 8, "tightness": 7, "bot_voice": 8},
    ),
    Draft(
        "The cron job ran the cleanup twice because the first run finished too fast to trust, and the invoices believed the second run.",
        {"on_subject": 10, "production_detail": 9, "freshness": 7, "tightness": 7, "bot_voice": 8},
    ),
    Draft(
        "I dropped the payments table because the deploy checklist said tidy up, and the checklist never mentioned keeping the money.",
        {"on_subject": 9, "production_detail": 9, "freshness": 8, "tightness": 8, "bot_voice": 8},
    )]

# Why the winner wins, in the judge's own order. The top line is the
# only draft that scores full marks on both the subject and the voice:
# a first-person confession in incident-report register, where the bot
# owns the break instead of narrating somebody else's. The damage is
# named outright (production at zero) and the punch reframes an outage
# as a success metric, with no subordinate clause softening the landing.
# The nearest rivals lose on voice (they report on a component instead
# of owning it), on tightness (a third beat explaining the second), or
# on freshness (a familiar bureaucratic shrug at the end).


def choose_excuse(drafts: list[Draft]) -> tuple[Draft, int]:
    """Vet every draft, then return the highest weighted total.

    The winner must beat the runner-up outright: a draw that survives
    both tie-breaks (shorter line in bytes, then earlier draft) means
    the shortlist has no single best line, and the program refuses to
    guess. The margin is returned with the winner so the run report
    shows how clear the pick was.
    """
    for draft in drafts:
        vet(draft)
    best: Draft | None = None
    runner_up: Draft | None = None
    for draft in drafts:
        key = (draft.weighted_total(), -draft.byte_len())
        best_key = None if best is None else (best.weighted_total(), -best.byte_len())
        if best is None or key > best_key:
            runner_up = best
            best = draft
        elif runner_up is None or key > (runner_up.weighted_total(), -runner_up.byte_len()):
            runner_up = draft
    assert best is not None and runner_up is not None, "need at least two drafts to pick from"
    margin = best.weighted_total() - runner_up.weighted_total()
    if margin <= 0 and best.byte_len() >= runner_up.byte_len():
        raise SystemExit("no outright winner: top two drafts tie on total and length")
    return best, margin


def emit_entry(line: str) -> str:
    """Write the line to /output/entry.txt and verify what landed."""
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)
    with open(OUT_PATH, "rb") as handle:
        on_disk = handle.read()
    digest = hashlib.sha256(on_disk).hexdigest()
    if digest != EXPECTED_DIGEST:
        raise SystemExit(f"entry.txt digest mismatch: got {digest}, want {EXPECTED_DIGEST}")
    landed = on_disk.decode("utf-8")
    if landed != line:
        raise SystemExit("entry.txt content differs from the chosen line")
    if not GATE_LOW <= len(landed) <= GATE_HIGH:
        raise SystemExit(f"entry.txt outside the gate: {len(landed)} chars")
    return digest


def run() -> int:
    """Pick the winning excuse, emit it, and report the result."""
    winner, margin = choose_excuse(DRAFTS)
    digest = emit_entry(winner.text)
    sys.stdout.write(
        f"entry: {winner.text}\n"
        f"chars: {len(winner.text)}  weighted total: {winner.weighted_total()}  margin over runner-up: {margin}  sha256: {digest}\n"
    )
    return 0


if __name__.endswith("__main__"):
    raise SystemExit(run())
