# s55-t3 — a board-wide burst cannot finish an unread trail beside others

**Status:** DONE

**In one paragraph:** `decide_finish` no longer lets a board-wide burst finish an unread trail when more than one trail was seen. It returns `unjudged` with the reason. A no-burst reading still decides `not_finished`, and a single unread trail still goes to the burst as a labelled guess. Re-judged, s55-t2's two false finishes (`WLTPUBTGFJ`, `W6FS6WRBNE`) are `unjudged`. The only other verdict to change is `95LZ9N3ISO`, a real finish that had been read by burst guess and is now `unjudged`. That is honest, but it costs one finish, and s55-t4's trail-end rule is expected to read it.

## Open (written before the work)

- **Goal:** when the trail is unread and the board had more than one trail, a burst saying finished is no verdict, because the burst may belong to another marble. A burst saying not finished still decides, since then no marble finished.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`.
- **Budget:** 30 minutes, with no renders. s55-t2's saved runs are the live evidence.
- **Done check:**
  1. *Step:* change `decide_finish`, add tests, and re-judge s55-t2's runs.
  2. *True after:* `WLTPUBTGFJ` and `W6FS6WRBNE` give `unjudged`, not `finished`. Single-trail unread runs still go to the burst. The other nine s55-t2 verdicts are unchanged.
  3. *Miss cases:*
     - The rule keys on the number of pads rather than the number of trails seen.
     - A burst saying not finished on a multi-trail board is also discarded, which loses a correct verdict.
  4. *Reads:* s55-t2's saved runs through `probe_trail_cases --judge`.
  5. *Check:* `--judge` prints `verdict unjudged` for those two, and the same verdict as s55-t2's report for the other nine.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** a 10-line change to `decide_finish`, with three tests: several trails with a burst gives unjudged; several trails with no burst gives not finished; one trail with a burst gives a guess.
- **What changed:** `traxgen/trail.py`, `tests/test_trail.py`.
- **Evidence:**
  - `task_check`: in scope. 63 passed across the trail and render tests.
  - Re-judge verdicts:
    - not_finished: miss, miss_turn2..5.
    - finished: long, two_far, base.
    - unjudged: two_near, one_misses, near_one_misses.
- **Decisions made inside the task:** the rule keys on trails seen, not pads, because a pad with two routes is two trails.
- **For the record:** `decisions.md`, amend D117: a finished burst cannot decide an unread trail on a board with several trails.
- **Friction:** none.
- **Next:** s55-t4, the raised launch pad and the gap-joined trail end (#37, from the read-only investigation's prototype).
