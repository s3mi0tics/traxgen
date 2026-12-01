# s55-t28 — #41: does a rail into a level piece need to fall?

**Status:** DONE

**In one paragraph:** **#41 answered: a rail into a piece on a transparent level has to fall.** With the launch pad 1 or 2 small stackers above the level's nominal height (layer_height / 0.36 = 6), all six rail-fed tests finished by burst (24-37 sparkles): DROP by side 2, SPIRAL by side 5, the funnel by side 0. At the same nominal height, s55-t26 bounced back with 0. The frames show the marble entering the DROP and falling through it (`drop_fall1_seq.png`), against rolling back (`drop_flat_bounce_seq.png`). So a piece on a level stands a little above `layer_height` / 0.36. The corpus agrees: its rails into level pieces fall 1 or 2. The checker's heights for level pieces need that offset before it trusts a flat rail onto a level.

## Open (written before the work)

- **Goal:** answer #41. In s55-t26's rail-fed level tests, the frames show the marble rolling from the raised pad to the piece on the level and **bouncing back**, then the lost-marble flash. That is what a rising rail does (s55-t11). The corpus has rails into level pieces falling 1 or 2 small stackers, never flat. Hypothesis: a piece on a level sits a little above `layer_height` / 0.36, so the "flat" rail rose. Test it: the same rail-fed DROP, SPIRAL and funnel with the pad raised 1 and 2 more.
- **Scope:** `scripts/height_pieces.py`, `tests/test_height_pieces.py`.
- **Budget:** one probe boot, 6 codes.
- **Outcomes declared before any live run:**
  - If the hypothesis holds, the fall-2 tests finish by burst and their frames show the marble not bouncing back.
  - Fall-1: no prediction.
  - If none finishes, the hypothesis is wrong, and the frames are the evidence.
- **Done check:**
  1. *Step:* add the six tests (pad at 7 and 8 small stackers), upload, play, and read the burst and the mid-run frames (the trail reader refuses these pieces since s55-t27).
  2. *True after:* each test has a burst verdict and a look at its frames.
  3. *Miss cases:* the s55-t26 tests' bytes or codes change.
  4. *Reads:* frames and the manifest.
  5. *Check:* bursts from `frames.json`, plus a frame sequence for one test.

## Close

- **What changed:** `scripts/height_pieces.py` (six `*_rail_fall1`/`fall2` tests), `tests/test_height_pieces.py`.
- **Evidence:**
  - `task_check`: in scope. Height and trail tests pass.
  - The first 11 cases' sha256s and codes are unchanged (diff against the earlier manifest).
  - Bursts:
    - fall 1: M3Y4W7F5R4 (DROP) 37, KYDMT9PMV7 (SPIRAL) 28, 9BSC9K42AV (funnel) 24;
    - fall 2: UMD6UMFA78 35, 8SFIY9OLFT 31, E9DENXBUH4 29.

    All placement active, all finished, all loaded on the first attempt.
- **Declared outcomes:** fall 2 finishes: met. Fall 1 (no prediction) also finishes.
- **Decisions made inside the task:** the evidence is the burst plus frames, because the trail reader refuses these pieces (s55-t27).
- **For the record:**
  - #41 is answered.
  - `decisions.md` candidate: a piece on a transparent level sits higher than layer_height / 0.36 by less than 1 small stacker. A rail onto it must fall at least 1 to carry, and the exact offset is unmeasured.
  - The DROP, SPIRAL and funnel each fed a marble into the CATCH below and out by its side 2, across 9 runs (s55-t26, t28), by burst. A first rule for the checker is within reach.
- **Friction:** none.
- **Next:** the session close.
