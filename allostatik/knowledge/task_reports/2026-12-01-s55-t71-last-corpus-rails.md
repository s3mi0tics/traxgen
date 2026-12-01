# s55-t71 — The five corpus rails still past the limit after +1 (#39).

**Status:** DONE

**In one paragraph:** No height reading explains the five, and the corpus says they are a separate population, not edge cases. Of the 14,602 STRAIGHT rails the validator reads, these five are the only ones past the limit. They sit 16, 17, 17, 17 and 21 small stackers past it, and no rail anywhere sits 1 to 15 past. A reading that was off by a stacker or a tower would leave a spread of near misses, and there is none. Every end cell holds one tile, except ANR3TFLSJG's tower cell, so there is no other node to read in the four baseplate rails. No level is within 3 cells of any end. No end is on a pillar or a balcony, and only ANR3TFLSJG has walls. Each end agrees with the rest of its own cluster: every other rail at those ends is within its limit (for example, EC5F4HNDRB rail 14 joins a curve at 7, whose other rail goes to 4, to a curve at 29, whose other rail goes to 30). So each of the five joins two groups of tiles built at different heights. The only alternative that fits any of them reads ANR3TFLSJG's end at the bottom tower's base (0) instead of the curve on top (28). That rule is fitted to one case. 27 rail ends in the corpus name a closed tower standing on an opened one, and the usual reading (the piece on top) fits 26 of them. Reading them all at the opened tower's base instead puts 24 of the 26 rails they belong to past the limit. Over all tower ends, the usual reading fits 1,593 of 1,594. **Best-supported explanation for all five: rails the app saved and does not draw**, most likely left behind when one end's group was raised or lowered after the rail was placed. That last part is a guess about how they got there, not a finding. One live check would settle it: load EC5F4HNDRB by its share link and look at the before-play frame for rails 5 and 14. A two-plate rebuild would only re-measure the limit (s55-t19 already showed one past is not drawn), not test these saved bytes.

## Open (written before the work)

- **Goal:** Explain the four 21-22 baseplate rails and the 28 one, or show they are saved-but-undrawn, from the corpus. Fifth wave, hard deadline 07:25.
- **Scope:** scripts/probe_corpus_rails.py, tests/test_probe_corpus_rails.py.
- **Budget:** 30 minutes, no renders by the agent.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* as the goal, with the full suite green.
  3. *Miss cases:* a claim without evidence; anything fitted to the cases it explains.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the worktree, and the suite after merge.
- **Outcomes declared before any live run:** none.

## Close

- **What happened:** Added `--last` to `scripts/probe_corpus_rails.py`. It reads rails the validator's way (`validator_reads`: layer cells and stacker-tower tops, the +1 level raise included). For each of the five it prints the save version, the course's levels, pillars, walls and balconies, every node in both end cells with its own and total height, any level within 3 cells, every other rail at each end and whether that rail is within its limit, and every alternative node reading with whether any pair fits. It ends with how far past its limit every flagged rail in the corpus sits.
  - Per rail (length 2 has limit 5, length 3 has limit 7):
    - **9AEECDMMIK rail 2** (v4, POWER_2022; 4 rails, no levels, walls or pillars): a CURVE at 129 to a CANNON at 108, both root tiles on baseplate 130. The curve's other rail goes to 136 (3 cells, at the limit). The cannon's goes to 101 (4 cells, 7 of 8). 16 past. No alternative reading.
    - **EC5F4HNDRB rail 5** (v3, PRO_2020; 15 rails, nothing else): a CROSS at 8 (other rail to 10) to a CURVE at 30, which has no other rail. The two ends are on different baseplates (132 and 129). 17 past. No alternative reading.
    - **EC5F4HNDRB rail 14**: a CURVE at 7 (other rail to 4) to a CURVE at 29 (other rail to 30). 17 past. No alternative reading.
    - **KLISZQMOG4 rail 127** (v3; 44 layers, 8 levels, 24 pillars): a CROSS at 65 to a CROSS at 87 on baseplate 189. Neither has another rail, and no level is within 3 cells. 17 past. No alternative reading.
    - **ANR3TFLSJG rail 28** (v5, LIGHT_STONES_2023; 34 walls, 27 balconies, no levels or pillars): a CROSS at 0 on baseplate 135 (three other rails, all to tiles at 0) to retainer 1341. That is a STACKER_TOWER_CLOSED (14) on a STACKER_TOWER_OPENED (0), with a CURVE on top at 28, whose other rail goes to 28. Read at the curve it is 21 past. Read at the opened tower's base (0) it fits, but see the tower check below.
  - **Corpus-wide:** 14,602 STRAIGHT rails read. Past the limit, counted by how many small stackers past it: `{16: 1, 17: 3, 21: 1}`, which is exactly the five. Nothing sits 1 to 15 past.
  - **Tower check** (scratch `t71_towers.py`): 1,594 read rail ends name a stacker tower, and 1,593 of them are within the limit under the child reading. Exactly 27 name a CLOSED tower standing on an OPENED one, as ANR3TFLSJG's does. 26 of those fit the child reading. Reading every one of the 27 at the opened tower's base instead: of the 26 rails they belong to, 2 are within the limit (ANR3TFLSJG rail 28 and one other) and 24 are past. So the alternative is rejected.
- **What changed:** `scripts/probe_corpus_rails.py` (`LAST`, `Node`, `Read`, `validator_reads`, `nodes_at`, `end_alternatives`, `any_fit`, `neighbours`, `excess_counts`, `describe_last`, `run_last`, `--last`), `tests/test_probe_corpus_rails.py` (5 new tests; the corpus one is `integration` and skips without the corpus), this report.
- **Evidence:** `s55-t71: in scope -- 3 files changed since open commit e97a6a0, all declared`. Suite: `1655 passed, 59 skipped, 1 deselected in 326.66s`. `tests/test_probe_corpus_rails.py` with the integration marker included: 16 passed, the corpus test among them. `ruff check` passed on both files. `uv run python -m scripts.probe_corpus_rails --last` printed every figure above.
- **Decisions made inside the task:**
  - `--last` reads heights through the validator's own `_rail_end_heights` and `_resolve_retainer_world_positions`, so the probe cannot drift from the rule it explains. The probe's older `rows_of` reading skips tower ends, which is why it never saw ANR3TFLSJG.
  - An alternative reading counts only if it holds across the corpus, not just on the case it rescues. That is the test the opened-tower reading failed.
- **For the record:**
  - `plan.md` #39: the five rails left after +1 are not a height-reading problem. They are the only rails past the limit among 14,602, all 16 to 21 past, with nothing between 1 and 15. Each joins two groups of tiles that are each consistent on their own. Best-supported: saved but not drawn. Open until one live look: EC5F4HNDRB by link, before-play frame, rails 5 and 14 present or not.
  - `observations.md` candidate: a corpus outlier is a separate population when nothing sits between it and the limit. Check the gap before fitting a rule to it.
- **Friction:** The worktree guard refused compound commands (a heredoc into the scratchpad followed by `uv run`, and a heredoc append followed by `pytest`) as too complex to verify. The same commands, split, ran.
- **Next:** in the main session, the live check above. Then #39 closes either way: if the rails are absent from the frame, saved-but-undrawn is measured; if they are drawn, the limit has an exception tied to these saves, and the bytes of rails 5 and 14 are the place to look.
