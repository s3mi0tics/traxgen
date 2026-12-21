# The overnight night of 2026-12-19 to 20 (s59-t56)

Written 2026-12-20. Every figure below was read from the night records on the day this was
written, by the commands named at the end. Each claim says whether it is measured, inferred
or a guess.

## In short

- The hand-out rounds worked. 25 rounds played, 85 courses handed out, every one verified
  (measured). No boot died, every round read mains power at 100%, and the grader passed its
  own checks in all 25 rounds (measured).
- **The night said nothing about the step-down rule.** Not one of the 176 courses the rounds
  played was a course that rule made possible (measured). The rule's test was the separate
  step sample (s59-t60, s59-t64), not this night.
- **Four finished courses were rejected by a misreading.** In the levels rounds, four courses
  with one launch pad were labelled "seen to miss: 1 of 2 trails end outside a goal". One
  marble cannot end in two places (inferred: the reader split one trail in two where it
  passes the drop piece). None was handed out, so the error is the cautious way round. This
  is the reader fault s59-t63 is fixing; the four codes went to that task.
- The night was not one run. I stopped it three times to play measurement boards, and the
  usage limit cost about three hours in the middle. It ended at 06:13 when Colby came back,
  not at the 07:00 window.

## What ran

One plan, `scripts/night_plans/s59-overnight.json`, repeating: cover, levels, rails, plain,
with-climb, palette. It ran as four night records, each from a worktree pinned to one commit.

| Night record | Clock | Rounds played | Handed out | Uploads | Why it ended |
|---|---|---|---|---|---|
| `20261219-215728` | 21:57 to 22:37 | 4 | 16 | 32 | I stopped it before round 5 to play the twins boards |
| `20261220-021158` | 02:11 to 02:33 | 2 | 8 | 16 | I stopped it before round 3 to play the step sample |
| `20261220-030310` | 03:03 to 03:12 | 1 | 4 | 8 | I stopped it before round 2 to play the two-marble boards |
| `20261220-033440` | 03:34 to 06:13 | 18 | 57 | 120 | I stopped it before round 19 when Colby came back |
| Total | | 25 | 85 | 176 | |

Nothing ran from about 23:15 to 02:11: the usage limit stopped the session, and the night
needs the session to start it again (measured from the decision trail,
`s59-overnight-decisions.tsv`, rows 22:45 and 02:13).

The three measurement plans played between these records (46, 36 and 24 plays, all loaded)
are not part of this note. Their results are in `s59-hidden-goal-twins.md`, the s59-t60 and
s59-t64 reports, and `s59-second-marble.md`.

## Against the outcomes declared before the night

The task declared seven outcomes, (a) to (g), before any round played.

- **(a) Expected: mostly met, with two differences.**
  - Met (measured): every round played, met its declared minimum, and passed its grader
    checks ("deliver exit 0, grader ok", 25 of 25). Every round, the four interrupted ones
    included, recorded `AC` at 100%.
  - Different: the window did not end the night. Four interrupts did, each sent at a round
    boundary, before the next round booted.
  - Not tested: "hand-outs that hold a raised pad beside a lower piece's closed side are seen
    to finish". There were none to see. See the next section.
- **(b) to (f): none fired** (measured). No grader alarm, no missed minimum, no dead boot, no
  planted check that failed to load, no battery stop.
- **(g) A step-rule hand-out seen to miss: could not fire**, for the same reason.

## The step-down rule in hand-outs: none

Each of the 176 played courses went through two checkers: main's, and main's as it stood just
before the step-down rule merged (commit `0cff52d`). Both call all 176 VALID (measured). So
no played course, and no handed-out course, exists because of that rule.

Why (inferred): the rule changes 70,904 of the search's 4,654,469 courses, 56,036 of them to
VALID (s59-t60's count). That is about 1 course in 83. If the rounds drew evenly from the
search, 176 draws would hold about 2 such courses, and none at all about 1 time in 8. The
rounds do not draw evenly (cover rounds aim at missing placements), so this is a rough guide
and not a surprise either way.

What it means: a night of ordinary rounds is a poor test of a rule that touches 1 course in
83. The step sample was the right tool, and it is what found the rule wrong on generated
courses (s59-t64).

## The six played courses that were not labelled verified

170 of the 176 played courses were labelled verified. The other six, all in the long record
`20261220-033440` (measured):

| Code | Round | Label | What the reader said | The burst |
|---|---|---|---|---|
| `K2VFHAFPEO` | 2 levels | rejected | 1 of 2 trails end outside a goal | finished, 6 sparkles |
| `3OF3VHZCM5` | 14 levels | rejected | 1 of 2 trails end outside a goal | finished, 31 sparkles |
| `MH33G5AEOQ` | 14 levels | rejected | 1 of 2 trails end outside a goal | finished, 29 sparkles |
| `UYKOZ983K9` | 14 levels | rejected | 1 of 2 trails end outside a goal | finished, 30 sparkles |
| `6357KV53OY` | 14 levels | unverified valid, goal hidden | the goal is drawn under a level, so the last frame cannot tell | finished, 30 sparkles |
| `IN6J2AGRD9` | 18 palette | unverified valid | the trail reaches a goal rail against its catching direction | finished, 33 sparkles |

None of the six was handed out: the rounds had enough verified courses without them.

**The four rejected ones.** Each has one launch pad and one drop piece on a level (three a
DROP, one a SPIRAL). The reader found two trail ends for the one pad: one 11 to 24 pixels
from the goal, the other 105 to 218 pixels away (measured, from each row's `ends`). In
`MH33G5AEOQ`'s last frame there is one trail, broken where it passes the drop piece, and it
ends on the goal rail (by eye, one frame). So these four most likely finished and were
rejected by the reader (inferred). That is 4 of the 40 courses the levels rounds played.

This is the same fault the twins found on a turned level (`s59-hidden-goal-twins.md`), now
seen on boards that were not turned. s59-t63 was asked to put all four through its fixed
reader and report each label before and after.

**The two unverified ones.** Both labels are the rules working as Colby set them on
2026-12-19: a finish seen under a level goes in the bucket (s59-t30), and a goal rail reached
from the wrong side is a guess by the burst, not a seen finish.

## What the night showed about earlier defects

- **Rounds no longer replay earlier picks** (measured). The 176 played courses are 176
  different courses, and the 85 handed out are 85 different courses, across all four records.
  s58-t68 had found 5 of 22 hand-outs repeated.
- **Rails rounds place rails** (measured). 23 of the 32 courses the rails rounds played hold
  one or two rails. The plan sets `--max-rails 2` and no minimum, so a course with no rail is
  allowed. s58-t68 had found none placed.
- **Every candidate loaded on its first try** (measured): 176 of 176. In all 25 boots the
  control rendered with no error and both planted misses were played and rejected; the
  records do not count tries for those three. This is the first long run since the launch
  settle (s59-t48).
- **Coverage.** The 85 handed-out courses hold 84 of the 95 wanted placements; 11 are
  missing (measured, `night_coverage --since 20261219-215728`). Missing: CATCH turned 5;
  DROP turned 3 and 5, and at a rail end; THREEWAY turned 3; SPIRAL turned 1, and at a rail
  end; CANNON raised; SWITCH_RIGHT at a rail end, and raised; THREE_ENTRANCE_FUNNEL at a rail
  end.
- **Memory.** Swap read between 972 and 1,877 MB before each boot, against a line of 10,240
  (measured). Rounds took 6.0 to 12.4 minutes, median 9.3.

## The 85 handed-out codes

All verified: each one's trail was seen to end in a goal, on a course the rules call VALID.

| Night record | Round | Codes |
|---|---|---|
| `20261219-215728` | 1 cover | WGFMTKKNQZ YSWZNO3ZPC SWGL3YHAHA 2557UMZV2V |
| `20261219-215728` | 2 levels | NF3QMPC6FZ MJOYYLNMKZ 3UNPGL3GD9 YR55HFT2AX |
| `20261219-215728` | 3 rails | O6D3O4REMB K6RA9BV6LQ 4AAV8K954E J83PGFIMZA |
| `20261219-215728` | 4 plain | VSNKPH6JTD Q2HQS4VWYQ CS3U2SL9WX L4VHYDGRC8 |
| `20261220-021158` | 1 cover | 62JTSQZ7TF Q3LUMC5X5E 5VHIYEDSVK KI56ZILL2R |
| `20261220-021158` | 2 levels | LXWLLE3EUQ EJF7FV4RKM LDSTLQASB6 C4ATDCL6V2 |
| `20261220-030310` | 1 cover | 5BT8CA3OQJ JQL9L6IIGN XWBZENHI8R UFLQMC7U9V |
| `20261220-033440` | 1 cover | MZ5FVPD2HT E7NEW7N53E OP3H4EV3KS 3YMJK5COT7 |
| `20261220-033440` | 2 levels | QQYY8GHWOM XOMHKZQVIQ 9QZQBYXKEY EDEHRICJX6 |
| `20261220-033440` | 3 rails | JASP7JGXRP DQ6253PHFQ IQOG3EFQ5H PGPPGJ7UUV |
| `20261220-033440` | 4 plain | GTNNS2AJP4 LMT5XBDV64 3T8T5NRIH2 OA8FUXBDMM |
| `20261220-033440` | 5 with-climb | K9WGXN8XIV LQYADS3E84 |
| `20261220-033440` | 6 palette | 54EWE9MZER |
| `20261220-033440` | 7 cover | FSAXH76AOH 7O4XUJ95VL 3J6TFHIXV8 PEGG99CW9F |
| `20261220-033440` | 8 levels | 97DEQTSCWT DY8ZTS3ZLL Y8SMGVNLV6 5V8R3AE3J7 |
| `20261220-033440` | 9 rails | 3ANXM6FMV8 VO4KLZMHA5 JRDQJTKIA5 9JOHWKOH9T |
| `20261220-033440` | 10 plain | DNYAHKEXNZ Q9Y3XXM2GY EDTBTBDZ2U KZYQTBIGEW |
| `20261220-033440` | 11 with-climb | 3QODB6OCIV SGCA5P4W33 |
| `20261220-033440` | 12 palette | NV2Y9ZXPCH |
| `20261220-033440` | 13 cover | MFPXVTG55Y TWUDEKY9JV U2YNYHF59N 7UQEEHD9ZD |
| `20261220-033440` | 14 levels | KDPDBNZ8R4 CHRRCBKYKN 952C5ZBL2R SS9IKZ3AD9 |
| `20261220-033440` | 15 rails | VZ2G7T783N PHKF8ER4KL 6SJ6B38AS9 DFBGBZ6A6D |
| `20261220-033440` | 16 plain | 9I7KQEM85J B6YXB8PYZG IX23J2NRLO 2SWWS3SRJF |
| `20261220-033440` | 17 with-climb | FECNJFL4SG ZVOWTULVNR |
| `20261220-033440` | 18 palette | NWLPEX5MX2 |

## `night_report`, quoted

Run 2026-12-20 on each record, `uv run python -m scripts.night_report screenshots/night/<record>`.
The code lists and the token tables are left out; the round lines and totals are whole.

```
night 20261219-215728: 2026-12-19T21:57:28 to 2026-12-19T22:37:29
  round 1 cover: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 10 min; power AC 100%
  round 2 levels: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 9 min; power AC 100%
  round 3 rails: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 12 min; power AC 100%
  round 4 plain: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 9 min; power AC 100%
  round 5 with-climb: interrupted, 0 handed out (0 verified), declared 2: not judged; 0 uploads, 0 min; power AC 100%
codes: 16 (16 verified, 0 unverified valid)
uploads: 32 (cap 750)
boots: 4 (0 dead)
stopped: interrupted: round 5

night 20261220-021158: 2026-12-20T02:11:58 to 2026-12-20T02:33:01
  round 1 cover: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 10 min; power AC 100%
  round 2 levels: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 11 min; power AC 100%
  round 3 rails: interrupted, 0 handed out (0 verified), declared 4: not judged; 0 uploads, 0 min; power AC 100%
codes: 8 (8 verified, 0 unverified valid)
uploads: 16 (cap 750)
boots: 2 (0 dead)
stopped: interrupted: round 3

night 20261220-030310: 2026-12-20T03:03:10 to 2026-12-20T03:12:47
  round 1 cover: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 10 min; power AC 100%
  round 2 levels: interrupted, 0 handed out (0 verified), declared 4: not judged; 0 uploads, 0 min; power AC 100%
codes: 4 (4 verified, 0 unverified valid)
uploads: 8 (cap 750)
boots: 1 (0 dead)
stopped: interrupted: round 2

night 20261220-033440: 2026-12-20T03:34:40 to 2026-12-20T06:13:25
  round 1 cover: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 10 min; power AC 100%
  round 2 levels: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 9 min; power AC 100%
  round 3 rails: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 11 min; power AC 100%
  round 4 plain: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 9 min; power AC 100%
  round 5 with-climb: played, 2 handed out (2 verified), declared 2: met; 4 uploads, 6 min; power AC 100%
  round 6 palette: played, 1 handed out (1 verified), declared 1: met; 4 uploads, 7 min; power AC 100%
  round 7 cover: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 10 min; power AC 100%
  round 8 levels: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 9 min; power AC 100%
  round 9 rails: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 12 min; power AC 100%
  round 10 plain: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 9 min; power AC 100%
  round 11 with-climb: played, 2 handed out (2 verified), declared 2: met; 4 uploads, 6 min; power AC 100%
  round 12 palette: played, 1 handed out (1 verified), declared 1: met; 4 uploads, 6 min; power AC 100%
  round 13 cover: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 11 min; power AC 100%
  round 14 levels: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 9 min; power AC 100%
  round 15 rails: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 11 min; power AC 100%
  round 16 plain: played, 4 handed out (4 verified), declared 4: met; 8 uploads, 9 min; power AC 100%
  round 17 with-climb: played, 2 handed out (2 verified), declared 2: met; 4 uploads, 7 min; power AC 100%
  round 18 palette: played, 1 handed out (1 verified), declared 1: met; 4 uploads, 6 min; power AC 100%
  round 19 cover: interrupted, 0 handed out (0 verified), declared 4: not judged; 0 uploads, 0 min; power AC 100%
codes: 57 (57 verified, 0 unverified valid)
uploads: 120 (cap 750)
boots: 18 (0 dead)
stopped: interrupted: round 19
```

Each record's own `coverage:` line counts only that record's codes, so the four lines do not
add up. The figure for all 85 together is the one above, 11 of 95 missing.

## How the counts were made

- The report: `uv run python -m scripts.night_report screenshots/night/<record>`, four times.
- Coverage of all 85: `uv run python -m scripts.night_coverage --since 20261219-215728`.
- The step-rule count and the label table: a scratch script that reads every played row's own
  `.course` file from its round's deliver folder, checks it with `traxgen.track_graph` from
  main and with the same file as commit `0cff52d` holds it (loaded beside main's from
  `git show 0cff52d:traxgen/track_graph.py`), and takes "handed out" from each
  `deliver.json`'s top-level `delivered` list. It is the method `scripts/probe_step_sample.py
  --sample` uses on the search. The script itself was not kept: it lived in the session's
  scratch folder.
- One thing to know when reading `deliver.json` by hand: a row's own `delivered: true` means
  its label may be handed out, not that it was. A round hands out at most `--count`, verified
  first, and that list is the file's top-level `delivered`. Counting rows gives 172; the
  courses handed out were 85.
