# s58-t15 — live: the six level misses and the #39 rail pairs

**Status:** DONE

**In one paragraph:** All six of s58-t4's level misses played and were rejected, each seen to miss by its trail, so the grader can now be checked against a level course known to miss. `9SJW2ZA42P` (drop into a turned catch) is the pick to pin as deliver's planted level miss, on a branch for Colby. For #39, `EC5F4HNDRB` with and without its rails 5 and 14 differ before play only along those two rails: the app draws rails that sit 16 to 29 small stackers past the validator's limit. The `PIY8D8HQN4` pair could not be read: the course is larger than the camera's frame and a tooltip and moving powered pieces change the whole picture.

## Open (written before the work)

- **Goal:** Play s58-t4's six level misses and s58-t11's four #39 codes in one boot, judge the misses, and read the #39 pairs' before-play frames.
- **Scope:** nothing beyond the ledger and this report; frames land under `screenshots/` (gitignored). Runs from its own worktree at the open commit, so merges onto main cannot change its code mid-run.
- **Budget:** 2 boots, 40 minutes.
- **Done check:**
  1. *Step:* `uv run python -m scripts.probe_finish_frames --link 9SJW2ZA42P CW3BIWSK74 NZUU3NTSFF VPV5546NC4 YPMGLTUFEB OFCZ3TSZ3I EC5F4HNDRB CZOMTA9ZEM PIY8D8HQN4 PB4SYG47BG`, then `uv run python -m scripts.probe_level_miss --judge`, then the before-play frames of each #39 pair side by side.
  2. *True after:* each level miss has a graded verdict, one is named as the planted level miss to pin (on a branch), and #39 has a reading.
  3. *Miss cases:* a level miss graded finished and still pinned; a pair compared on a frame taken after play; a load that failed counted as a reading.
  4. *Reads:* each code's `frames.json` and `before.png` under `screenshots/finish_frames/`, `probe_level_miss --judge`'s output, `screenshots/corpus_rails/pairs.json`.
  5. *Check:* the judge prints a verdict for all six and none is finished, and both #39 pairs have a before-play frame on disk for each side.
- **Outcomes declared before any live run:** none of the six level misses is graded finished, and at least four read "not finished" by trail (s58-t4's expectations; `YPMGLTUFEB` is expected unread, the burst deciding). For #39: if each pair's before-play frames match around the named rails' cells, the app saves those rails and does not draw them; if they differ, the app draws a rail far past its limit and the validator's limit is wrong for those rails.

## Close

- **What happened:** one boot, 10 codes by link, 22:58 to about 23:40, first load clean. Level misses: `9SJW2ZA42P`, `CW3BIWSK74`, `NZUU3NTSFF`, `VPV5546NC4`, `YPMGLTUFEB`, `OFCZ3TSZ3I` all placement active, burst 0 sparkles; `probe_level_miss --judge`: each `ok as a planted miss`, verdict not finished by trail (1 of 1 trails end outside a goal), label rejected. `YPMGLTUFEB` was expected unread with the burst deciding; the trail read it. #39: `EC5F4HNDRB` finished (glow burst), `CZOMTA9ZEM` finished (28 sparkles); before-play frames differ in 4,589 px, all in two rail-shaped strokes between the tall towers (box x 1000-1316, y 107-669). `PIY8D8HQN4` unjudged after 62 frames and `PB4SYG47BG` finished; their before frames differ in 108,729 px across the frame (tooltip, animated power pieces, camera zoomed in on a 256-rail course).
- **What changed:** this report only; frames under `screenshots/finish_frames/<code>/` (EC5F4HNDRB's in `run_1/`), the judge's output in `screenshots/night/s58-t15.log`.
- **Evidence:** `s58-t15: in scope -- 1 files changed since open commit 59eb4c5, all declared`; probe exit 0, judge exit 0; diff script `/private/tmp/.../p39/diff.py` (numpy, before.png pairs).
- **Decisions made inside the task:** pick `9SJW2ZA42P` as the planted level miss: the trail reads its miss, it is a plain drop into a turned catch, and its goal is in view. Call the PIY pair inconclusive rather than read rails off a frame dominated by other changes.
- **For the record:** declared outcomes met for the misses (none finished; 6 of 6 not finished by trail). #39: the app draws `EC5F4HNDRB`'s rails 5 and 14 though the validator flags them as 16+ past the STRAIGHT limit, so RAIL_DROP_LIMIT is wrong for some rails (rails between tall stacker towers, s57-t9's population), while s55-t11 and t19 measured that rails one or two past are not drawn. Open: what the app's limit measures for these rails. The pinning of `9SJW2ZA42P` into deliver's grader is grader work and waits for Colby (D132).
- **Friction:** none.
- **Next:** a branch that adds `9SJW2ZA42P` to deliver's per-boot grader, unmerged; a measurement of what the app's rail limit is for tower-to-tower rails.
