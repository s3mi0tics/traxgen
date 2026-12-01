# s55-t39 — #39: why do 8 app-saved corpus courses hold rails past their drop limit?

**Status:** DONE

**In one paragraph:** The 10 flagged rails in the 8 courses are two different things. **Six of them (one each in 2JCPSXVBWQ, 6RLIRZ87RW, JLC8D7D7SJ, KLISZQMOG4, O9XUC98I8I, Q39WQRO8WX) fall from a tile on a baseplate onto a tile on a transparent level, each exactly one past its limit, and they are explained if a tile on a level stands one small stacker higher than `traxgen.heights` says** (`round(layer_height / 0.36)` + 1). That reading clears all six and flags no other rail among the corpus' 11,169 readable STRAIGHT rails. The corpus pins the offset from both sides. The six rails falling onto a level need it to be at least 1. 47 rails falling from a level onto a baseplate sit at limit - 1 today, so it can be at most 1. Under +1, rails in both directions top out exactly at the limit, as baseplate-to-baseplate (168 at the limit) and level-to-level (55) rails already do. Today's reading leaves the two directions lopsided: one past the limit one way, never reaching it the other. It also fits s55-t28, where a 'flat' rail onto a level bounced back like a climbing one. No rounding variant does the same: unrounded, measured from the baseplate's -0.2, or +0.5. **The other four (9AEECDMMIK, EC5F4HNDRB twice, KLISZQMOG4) are short rails between two tiles on baseplates 21 or 22 small stackers apart.** Both ends are root tiles with no tower and no level under them, so no height reading changes them. The best-supported explanation is rails the app saved and does not draw; that is not measured. A repro course for the live check is written (below); it needs a play by the main session.

## Open (written before the work)

- **Goal:** Offline over the corpus: find what those rails attach to and how their heights are read; build a minimal course reproducing one for a live check (played by the main session). Run in parallel with s55-t39 to t45 after Colby's "use it all" (05:30), each task in its own worktree with a disjoint scope; only the main session writes the ledger and the shared record.
- **Scope:** scripts/probe_corpus_rails.py, tests/test_probe_corpus_rails.py.
- **Budget:** 60 minutes, no renders by the agent.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* An explanation for each of the 8 courses, with evidence, and a course file built for one live check.
  3. *Miss cases:* A guess stated as a finding; heights read differently from `traxgen.heights`.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the task's worktree before merge, plus the full suite after merge.
- **Outcomes declared before any live run:** none by the agent; the main session declares before its render.

## Close

- **What happened:** Wrote `scripts/probe_corpus_rails.py`. It reads every STRAIGHT rail in the corpus whose two ends resolve to one tile each. That is 640 courses parsed, 11,169 rails, and 937 of them join a level to a baseplate. For every flagged rail it prints both ends: layer kind, raw `layer_height`, tile chain with each `height_in_small_stacker`, `exit_y`, port height, and save version (v3 or v4). It then scores seven readings of a level's height, prints the window of level offsets k that the level-to-baseplate rails allow, and lists how close rails come to their limit under today's reading and under +1. `--repro` writes the live check.
  - Scores (rails flagged / of today's 10 cleared / newly flagged / courses):
    - current: 10 / 0 / 0 / 8
    - level+0.5: 10 / 0 / 0 / 8
    - **level+1: 4 / 6 / 0 / 3**
    - level+2: 51 / 6 / 47 / 39
    - level-1: 14 / 0 / 4 / 12
    - from the baseplate's -0.2, `(lh + 0.2) / 0.36`: 9 / 1 / 0 / 7
    - unrounded `lh / 0.36`: 10 / 0 / 0 / 8
  - The window: `+1.00 <= k <= +1.00`. The low bound is set by the 6 rails falling onto a level. The high bound is set by 47 rails falling from a level to a baseplate.
  - Near the limit, rails joining a level to a baseplate, under today's reading:
    - falling onto a level: 4 at the limit, 6 one past it;
    - falling onto a baseplate: none at the limit, 47 at one under it.
  - Under +1, both directions reach the limit exactly (6 and 47 rails at it) and none goes past.
  - The four 21-22 rails:
    - 9AEECDMMIK rail 2: CURVE at 129 to CANNON at 108.
    - EC5F4HNDRB rail 5: CROSS at 8 to CURVE at 30. Rail 14: CURVE at 7 to CURVE at 29.
    - KLISZQMOG4 rail 127: CROSS at 65 to CROSS at 87.
    - Every end is a root tile on a baseplate. No course has walls.
    - Each tile's other rails are consistent with its own height. For example, EC5F4HNDRB's CURVE at 29 has a rail to a tile at 30, and its CROSS at 8 has one to a tile at 10. So each of the four rails joins two clusters that sit at different heights. KLISZQMOG4's two crosses touch no other rail.
- **Repro (for the main session to upload and play):** `screenshots/corpus_rails/repro.course` in the main checkout, sha256 `cfe24bc9...7595`, with `repro.json` holding the note. It holds:
  - a STARTER on the baseplate at world (-1,4), 12 small stackers up;
  - a short STRAIGHT rail travelling in world direction 2;
  - a GOAL_BASIN on the edge of a LARGE_LAYER at layer_height 2.16, centred at (-3,2), on route_search's three pillars.

  `traxgen.heights` calls the drop 6, one past the limit; level+1 calls it 5, at the limit. The validator flags only RAIL_DROP_LIMIT on it. A control, `repro_drop5.course` (sha256 `1cf6c749...f091`), drops one less; it passes the validator, and the checker calls it VALID.
  - Rail drawn and the marble finishes in the basin: level tiles stand at +1. The six corpus rails are drawn, and `heights.py` should add 1 on LARGE and SMALL layers.
  - Rail not drawn: the offset is under 1, and those six rails are saved but not drawn.
  - Rail drawn and the marble misses: the drawing still says +1; the miss is about a basin on a level.
  - Control fails: the shape is wrong, and the repro says nothing.
- **What changed:** `scripts/probe_corpus_rails.py`, `tests/test_probe_corpus_rails.py` (11 tests; the corpus one is `integration` and skips without the corpus), this report.
- **Evidence:** `s55-t39: in scope -- 3 files changed since open commit 249efc9, all declared`. Suite: `1563 passed, 53 skipped, 1 deselected in 277.58s`. `ruff check` passed on both files.
- **Decisions made inside the task:**
  - "Height" is the validator's own reading, and a test pins it: the probe's `current` equals `traxgen.heights` tile for tile on a course with a level and a raised pad.
  - Rails whose end cell holds more than one tile are skipped, as the validator skips them.
  - The repro uses a GOAL_BASIN on the level rather than a drop and catch, so a finish reads on one piece the rail limit was measured into (s55-t11).
  - The control file is written beside the repro, because one extra file makes a failed repro readable.
- **For the record:**
  - `plan.md` #39: answered offline for six of the ten rails, pending the repro. Those six are explained by a level's tiles standing 1 above `round(layer_height / 0.36)`: 0 new flags among 11,169 rails, and a corpus window of exactly k = 1. The four 21-22 rails are not explained by any height reading.
  - `decisions.md` candidate, after the live check: level tiles stand at `round(layer_height / 0.36) + 1`. This would replace s55-t28's candidate "higher by less than 1". t28's results fit +1: the pad "1 above" was then flat, and flat carries on baseplates (s55-t11 L2d0). If the repro confirms, `traxgen/heights.py`, the validator and `track_graph`'s level heights change together. So do route_search's `LEVEL_RAIL_FALLS` (1, 2), which would read as falls 0 and 1.
  - Observation: 2JCPSXVBWQ has a LARGE_LAYER at layer_height 0.0, a level lying on the baseplate. Under +1 its tiles stand at 1.
- **Friction:** The harness refused compound shell commands as too complex to verify from inside the worktree: heredocs into worktree files, `time ( ... )`, and `;`-chains. Scratch scripts in the scratchpad, run as one plain command, worked.
- **Next:** the main session uploads `repro.course` and `repro_drop5.course`, plays both in one boot, and reads the rail from the before-play frame and the finish by trail or burst. Declare the outcomes above before it runs.
