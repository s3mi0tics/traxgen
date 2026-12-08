# s58-t11 — #39 rebuild, offline half

**Status:** DONE

**In one paragraph:** The two #39 pairs are built and uploaded. Each pair is the corpus course and the same course minus the named far-past rails, so a live run's before-play frames can show whether the app draws them.

## Open (written before the work)
- **Goal:** Build the two #39 courses a live run needs: `EC5F4HNDRB` without its rails 5 and 14 beside the original, and a rebuild of `PIY8D8HQN4`'s flagged rails, so the before-play frames can show whether the app draws a rail far past its limit.
- **Scope:** `scripts/probe_corpus_rails.py`, `tests/test_probe_corpus_rails.py`.
- **Budget:** 60 minutes; uploads allowed (at most 6), no renders.
- **Done check:**
  1. *Step:* add a mode that writes the with-rails and without-rails variants of each course, uploads them with `--upload`, and records codes and sha256 in a manifest.
  2. *True after:* each pair differs only in the named rails, and the manifest says which frame comparison would answer #39.
  3. *Miss cases:* a variant that drops more than the named rails; a rebuild whose bytes differ from the corpus file in more than those rails; codes not recorded.
  4. *Reads:* the corpus files, the manifest.
  5. *Check:* the tests show each variant equals its source minus the named rails, and the manifest lists the codes.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:** I added `--pairs` to the rails probe. It builds two courses per pair: the corpus course as saved, and the same course with only the named rails removed. I ran it with `--upload`: four uploads, no renders.
- **What changed:** `scripts/probe_corpus_rails.py` (`PAIRS`, `without_rails`, `write_pairs`, `--pairs`, `--upload`) and `tests/test_probe_corpus_rails.py` (two tests). Output is in `screenshots/corpus_rails/pairs.json` plus four `.course` files.
- **Evidence:** Codes. EC5F4HNDRB: with `EC5F4HNDRB` (15 rails), without rails 5 and 14 `CZOMTA9ZEM` (13 rails). PIY8D8HQN4: with `PIY8D8HQN4` (256 rails), without its nine flagged rails (53, 73, 86, 95, 97, 108, 123, 146, 161) `PB4SYG47BG` (247 rails). Both corpus files re-serialise to identical bytes, so the "with" code is the original. Compare: play each pair and put the `<code>_before_play.png` of the with code beside the without code's. Same picture around the named rails' end cells means the app is not drawing those rails. The cells are in `pairs.json` under `rails`. Tests: `tests/test_probe_corpus_rails.py` 18 passed. Full suite: see the commit message. task_check: `s58-t11: in scope -- 3 files changed since open commit 552f7b5, all declared`. Full suite: 1935 passed.
- **Decisions made inside the task:** The PIY8D8HQN4 "rebuild" is the original minus its nine far-past rails, because that gives the cleanest with/without pair. Only rails are removed; no pillar or piece is touched.
- **For the record:** #39: four codes are ready for the live half (above). The comparison is the before-play frame of each pair. The with codes are the corpus codes themselves.
- **Friction:** None.
- **Next:** A live task plays the four codes with `probe_finish_frames` or `render_course --fresh` keeping the before-play frames, and records which pairs look identical.
