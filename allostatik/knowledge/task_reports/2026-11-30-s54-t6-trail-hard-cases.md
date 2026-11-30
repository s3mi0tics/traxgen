# s54-t6 — the trail reader on harder cases

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** s53's order step (2). Five courses on the standard square stress what the trail reader (D117) can and cannot read, and each is rendered and judged against an outcome declared here. The first case is a negative control, because no live run has yet shown the trail reader say "not finished".
- **Scope:** `scripts/probe_trail_cases.py` (new), `tests/test_probe_trail_cases.py` (new). The courses and the manifest go to `screenshots/trail_cases/`, which is gitignored.
- **Budget:** one delegated build (pstack Feature: one owner in its own worktree, reviewed by me), then 5 `--fresh` renders, one at a time, with swap checked before each and none above 5 GB.
- **The cases, and the outcome declared for each:**
  1. `miss`: s54-t5's `s-1` route (`63XPQEQE6K`) with only its GOAL_RAIL turned to a rotation the checker calls INVALID. Expect: play button active; the trail ends outside the goal; `finish: not finished (by trail: 1 of 1 trails end outside a goal)`.
  2. `long`: the first course `generate --search --max-pieces 5` hands out (five middle pieces). Expect: finished by trail.
  3. `two_far`: two VALID one-pad routes on disjoint cells, pads at least four cells apart, each with its own goal. Expect: `2 of 2 trails end in a goal`.
  4. `two_near`: two VALID one-pad routes whose pads are exactly two cells apart, the routes leaving in different directions. No outcome declared: s52-t4 says pads closer than about two cells can claim each other's trails, and this case measures where that limit is. The ground truth is the burst plus my own reading of the last frame.
  5. `one_misses`: case 3 with one goal turned as in case 1. Expect: `not finished (by trail: 1 of 2 trails end outside a goal)`.
- **Done check:**
  1. *Step:* build the five courses (offline tests), upload, render each with `--detect-finish --course`.
  2. *True after:* we know whether the trail reader says not finished on a real miss, reads two trails on one board, and where the near-pad limit sits.
  3. *Miss cases:*
     - The miss case's trail is never read, because no trail was found and the burst decides instead.
     - A case is rendered from bytes other than the built file's.
     - A failed render is counted as a verdict.
  4. *Reads:* each render's `finish:`, trail-end and burst lines; each course's sha256 against the manifest; the last frame of the cases with no declared outcome.
  5. *Check:* every declared outcome is compared line by line with what the render printed, and a mismatch is reported as a mismatch.
- **Outcomes declared before any live run:** as listed under the cases.
