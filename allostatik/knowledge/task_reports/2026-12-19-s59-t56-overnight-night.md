# s59-t56 — a live night on today's merges: the step-down rule in hand-outs, the bucket rules, the battery reading

**Status:** DONE

**In one paragraph:** The overnight plan played 25 hand-out rounds across four night records and handed out 85 courses, every one verified, with no dead boot, no grader alarm and mains power read at every round (measured). The night did not test the step-down rule: none of the 176 courses it played exists because of that rule (measured), so that part of the declared outcome was never put to the test; the separate step sample did that job. Four one-pad level courses that most likely finished were rejected because the reader split one trail in two (inferred); none was handed out, and the four went to s59-t63. The night ended by four interrupts of mine, not by its window, and the usage limit cost about three hours in the middle.

## Open (written before the work)

- **Goal:** Run `scripts.night` overnight on mains power from a worktree pinned to main, on a repeating plan of deliver rounds (cover, levels, rails, plain, with-climb, palette), so every merge of 2026-12-19 meets the live app: the step-down rule (s59-t45), a seen finish under a level in the bucket (s59-t30), verified needs VALID (s59-t53), the switch-circle check (s59-t51), the power reading and battery stop (s59-t50), the launch settle (s59-t48). Then read the night: its report, and how many hand-outs hold a raised pad beside a lower piece and how each played.
- **Scope:** `scripts/night_plans/s59-overnight.json`, `allostatik/knowledge/docs/s59-overnight-night.md`
- **Budget:** the night's window, to 07:00 on 2026-12-20; up to 750 uploads (D132); no CPU-heavy work beside the emulator.
- **Done check:**
  1. *Step:* the plan file; the night started from a pinned worktree after `pmset -g batt` reads AC and the full suite passes on the pinned commit; after it ends, `night_report` and a count of the hand-outs the step-down rule made possible, each with its label.
  2. *True after:* the night's record says how it ended and why; every hand-out is verified or carries the bucket mark; each round's power reading is in night.json; the note lists the step-rule hand-outs and whether each was seen to finish.
  3. *Miss cases:* a night left running on battery; a stop read as a pass; step-rule hand-outs counted from the plan's intent instead of from each handed-out course's own bytes; a grader alarm restarted past.
  4. *Reads:* night.json, each round's deliver.json and frames; `scripts.night_report`; `traxgen.track_graph` for the pad step in each handed-out course.
  5. *Check:* `night_report` quoted; the count's command named in the note.
- **Outcomes declared before any live run:** (a) Expected: the window ends the night (exit 0); every deliver round plays, meets its minimum and passes its grader checks; each round records `AC` power; hand-outs that hold a raised pad beside a lower piece's closed side are seen to finish (verified), or are in the bucket for a hidden goal. (b) A grader alarm (exit 5): the control rendered wrong or a planted miss would be handed out; the night stays stopped, the round's frames are read offline, and nothing is restarted until the cause is named. (c) A round's minimum missed twice (exit 6): one of today's stricter labels (s59-t30, t53) or the search under the new rules no longer fills that round; the round and the rejected labels are listed. (d) Three dead boots that an hour's swap wait does not clear (exit 4): each has its recorded cause; the causes are tallied against s59-t31's census. (e) Two planted checks that did not load (exit 7): the codes and screens are listed. (f) On battery before a boot (exit 8): the charger is off; the night stays stopped. (g) A step-rule hand-out seen to miss (rejected, 'seen to miss', never handed out): the rule's closed-side half is wrong for that piece or height; the code and shape go to Colby with the frames, and the rule is not changed tonight.

## Close

- **What happened:**
  - The plan `s59-overnight.json` ran from a pinned worktree as four night records: `20261219-215728` (4 rounds), `20261220-021158` (2), `20261220-030310` (1) and `20261220-033440` (18). I stopped the first three at a round boundary to play the twins boards, the step sample and the two-marble boards, and the last at 06:13 when Colby came back. Nothing ran from about 23:15 to 02:11, when the usage limit had stopped the session.
  - Read the four records on 2026-12-20: `night_report` on each, `night_coverage` over all 85 codes, and a scratch script that put each played course's own bytes through main's checker and the checker as commit `0cff52d` holds it.
  - Wrote `allostatik/knowledge/docs/s59-overnight-night.md`: the totals, each declared outcome against what happened, the six played courses not labelled verified, the 85 codes, and `night_report` quoted.
- **What changed:** `scripts/night_plans/s59-overnight.json` (committed at the start, c03fdbe) and `allostatik/knowledge/docs/s59-overnight-night.md`. No code.
- **Evidence:**
  - `night_report`, four records: 25 rounds played, each "declared: met"; 85 codes, 85 verified; 176 uploads of a 750 cap; 25 boots, 0 dead; power AC 100% on all 29 round lines; each record "stopped: interrupted".
  - Both checkers call all 176 played courses VALID, so 0 played and 0 handed out are VALID only since the step-down rule (measured).
  - Labels of the 176 played courses: 170 verified, 4 rejected, 1 unverified valid with the goal hidden, 1 unverified valid. Handed out: 85, all verified.
  - 176 different courses played and 85 different courses handed out (by sha256); 23 of 32 rails-round courses hold a rail; 176 of 176 candidates loaded on the first try.
  - Coverage of the 85: 11 of 95 placements missing.
  - `task_check`: in scope, 2 files changed since open commit 13e17e0, all declared.
- **Declared outcomes against what happened:** (a) met for the rounds, the grader and the power reading; not met on "the window ends the night" (my interrupts did); not tested on step-rule hand-outs (there were none). (b) to (f) did not fire. (g) could not fire.
- **Decisions made inside the task:**
  - Interrupted the repeating plan three times to play measurement plans, each at a round boundary. A measurement of a rule Colby had just merged was worth more than four more hand-outs.
  - Counted "handed out" from each `deliver.json`'s top-level `delivered` list, not from the rows' own `delivered` flag, which means "may be handed out" and gives 172.
  - Did not commit the two counting scripts: the scope is the plan and the note. The note names the method and the committed probe that uses the same one.
  - Did not look for step-rule courses by any means other than the two checkers on each course's own bytes, as the done check's miss case asks.
- **For the record:**
  - A proof night ran on 2026-12-19 to 20 (order item 5): 25 rounds, 85 handed out, all verified, 0 dead boots, the grader's own checks passed in every boot. Note: `knowledge/docs/s59-overnight-night.md`.
  - s58-t68's first two defects do not show in this night: no course was played or handed out twice, and rails rounds place rails (23 of 32 candidates).
  - Ordinary hand-out rounds are a poor test of a rule that changes about 1 search course in 83; a rule change needs its own sample of the courses it changes (as s59-t60 built). Candidate observation.
  - The trail reader splits one trail in two at a drop piece on a level and rejects a finished course: 4 of the 40 courses the levels rounds played (inferred from two trail ends for one pad; one confirmed by eye). The cautious direction, but it costs hand-outs. s59-t63 owns the fix.
  - In `deliver.json` a row's `delivered: true` means its label may be handed out; the hand-outs are the top-level `delivered` list. The two share one name, which misled the first count in this task. Named, not fixed.
  - Coverage after the night's 85: 11 of 95 placements missing, listed in the note.
- **Friction:** the task's scope held only the plan and the note, so the counting scripts had nowhere to live; the note describes the method instead. A count that a close's done check names ("the count's command named in the note") wants a committed home, which means declaring it in scope at the open.
- **Next:** none for this task. s59-t63 reports the four rejected level courses before and after its reader fix.
