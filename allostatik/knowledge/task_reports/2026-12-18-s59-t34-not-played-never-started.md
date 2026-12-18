# s59-t34 — not played also covers a run whose play never started

**Status:** STOPPED — needs a call (the lead, then Colby). The code is built and green, but done-check line 2's first item cannot come true. The four rows the reviewer named read `rejected`, not `not played`. Each of them read its play button `inactive`, so the goal's own rule (a pale button decides first) keeps them rejected, now with the reason `play button inactive`. The new `not played` path fires on none of the 20 never-started runs saved on disk, because all 20 had a pale button. Should the branch merge for a case not yet seen, or be dropped?

**In one paragraph:** `FinishReading` now has a `started` field, False only when `judge_finish` saw the stop square in no frame. `label_run` checks three things in this order: a pale button gives `rejected`, then `started` False gives `not played`, then a run that had not ended gives `rejected`. All three are tested, and the label never matches the reason's words. The premise behind the task did not hold. The reviewer's four rows are s55-t37's empty boards. Their play button read pale, as on the two step-down boards, so they stay `rejected`. Only the reason changed, from `run not judged: ...` to `play button inactive`, which now names the cause. No saved run has an active button and no stop square, so the `not played` path guards a case that no record shows yet.

## Open (written before the work)

- **Goal:** Close the gap the fresh reviewer found in s59-t26 (Colby's yes to morning item 5): a course that loaded but whose play never started (the stop square shows in no frame; `judge_finish` says UNJUDGED, 'the stop square never showed') is labelled `not played`, not `rejected`. A run that had not ended stays `rejected`; a pale play button stays `rejected` and wins over not played.
- **Scope:** `traxgen/android.py`, `tests/test_finish_burst.py`, `traxgen/trail.py`, `tests/test_trail.py`, `scripts/deliver.py`, `tests/test_deliver.py`
- **Budget:** 60 minutes; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* give `FinishReading` a structured way to say play never started (not a reason-string match); `label_run` returns NOT_PLAYED for it after the placement check; tests.
  2. *True after:* the four s58 rows the reviewer named (7PKWT6J77A, D8V4NGJDVP, ZZ38DBX7XD, CC4H4G2QKH in `screenshots/deliver/20261201-035316`) read `not played`; a run that had not ended reads `rejected`; the day night's step-down boards (pale button, no stop square: UZZS7P4JUP, G8N55XYU7J) read `rejected`; nothing labelled `not played` is handed out; old stored readings still load.
  3. *Miss cases:* a reason-string match; the pale-button case labelled not played; `grader_alarm`/`grade_planted_miss` changed (they key on the verdict `no run`); a stored FinishReading without the new field failing to load.
  4. *Reads:* `traxgen/android.py` `judge_finish`/`FinishReading`; `traxgen/trail.py` `label_run`; `scripts/deliver.py` `judge`; the reviewer's finding (below in this report once closed).
  5. *Check:* affected tests pass with `-n 1`; a scratch run of `deliver.judge` over the four rows quoted.

## Close

- **The reviewer's finding, verbatim:** "If the course loads but the run never starts, the stop square shows in no frame. `judge_finish` (android.py:2328) returns UNJUDGED and its docstring says 'play never ran'. `label_run` (trail.py:785) then gives `rejected` ... The `NOT_RUN` fixture at test_trail.py:611 pins this. I ran `deliver.judge` on the four rows in `screenshots/deliver/20261201-035316` (7PKWT6J77A, D8V4NGJDVP, ZZ38DBX7XD, CC4H4G2QKH). Each has 3 frames and `stop_square` False in all of them, and all four come back `unjudged | rejected | run not judged: the stop square never showed`."
- **What happened:**
  - Before editing, I read the four rows' `frames.json`. Each has `"validity": "inactive"`, which `placement_of` reads as a pale button. s55-t37's report names this run: "placement inactive, the board empty". These were broken courses, and s55-t38 and t43 made the checker refuse them since. The two step-down boards' records have the same shape: `placement` inactive, and `stop_square` False in all three frames.
  - A census of every `frames.json` under `screenshots/` whose stop square never showed found 20 runs. All 20 read the button `inactive` (17 with the reason "the stop square never showed", 3 older ones with no reason). None reads `active`.
  - So the goal's own order decides the four rows: a pale button comes first, and they stay `rejected`. Done-check line 2's first item contradicts the goal's own rule. I did not bend the code to make it true. I built what the goal says and stopped on the conflict.
  - Tests first. They failed for the predicted reasons: `FinishReading` had no `started`, and the four rows read `run not judged: the stop square never showed` where the test expects `play button inactive`. Then I made the change, and the tests passed.
- **What changed:**
  - `traxgen/android.py`: `FinishReading.started: bool = True`. `judge_finish` sets it False on the "the stop square never showed" path only, and its docstring says so.
  - `traxgen/trail.py`: `label_run` now checks a pale button first (`rejected`), then `not burst.started` (`not played`, reason `play never started: <burst reason>`), then UNJUDGED (`rejected`, `run not judged: ...`, which is now only the run that had not ended). The rest is unchanged. The docstring lists the checks in order. The `REJECTED` and `NOT_PLAYED` comments say exactly which cases each covers.
  - `scripts/deliver.py`: only the module docstring's step 4. `judge` needed no change, because the label comes from `label_run`.
  - `tests/test_finish_burst.py`: `started` is False only on the never-showed path. It stays True for the cut-off, finished and missed paths.
  - `tests/test_trail.py`: `NOT_RUN` is now what `judge_finish` returns (`started=False`). The new `NOT_ENDED` keeps the `run not judged` → rejected case. Added: a never-started run with a pale button → rejected. A never-started run with button `active` or `None` under rules VALID, INVALID or None → `not played`, 6 cases. The two step-down boards from their saved frames → `rejected`, `play button inactive`. These skip where the frames are absent.
  - `tests/test_deliver.py`: `judge` on a loaded, active-button, never-started row gives `unjudged | not played | play never started: ... | delivered False`. The reviewer's four real rows give `unjudged | rejected | play button inactive | delivered False`, and this test skips where the run is absent.
- **Evidence:**
  - `s59-t34: in scope -- 7 files changed since open commit 9e99b7d, all declared`
  - The 68 affected test files (`scripts.affected_tests --base 9e99b7d`), `-n 1`: `1856 passed in 476.35s (0:07:56)`.
  - `ruff check` on the six files: all checks passed.
  - Mutant: with `not played` checked before the pale button, 4 tests fail (the pale-button parametrize case, both step-down boards, the four real rows). Restored: `26 passed`.
  - The reviewer's script (`/private/tmp/claude-501/s/526551741206/scratchpad/review-a1/unjudged.py`) run on this branch:
    - `7PKWT6J77A frames 3 stop_square [False, False, False] -> unjudged | rejected | play button inactive | delivered False`
    - `D8V4NGJDVP frames 3 stop_square [False, False, False] -> unjudged | rejected | play button inactive | delivered False`
    - `ZZ38DBX7XD frames 3 stop_square [False, False, False] -> unjudged | rejected | play button inactive | delivered False`
    - `CC4H4G2QKH frames 3 stop_square [False, False, False] -> unjudged | rejected | play button inactive | delivered False`
  - The step-down boards through `judge_finish` and `label_run` (`/private/tmp/claude-501/s/526551741206/scratchpad/t34-census/stepdown.py`), as recorded and with the button flipped to active to show the order decides:
    - `UZZS7P4JUP placement inactive started False -> rejected (play button inactive; burst says unjudged)`
    - `UZZS7P4JUP placement active started False -> not played (play never started: the stop square never showed; burst says unjudged)`
    - `G8N55XYU7J placement inactive started False -> rejected (play button inactive; burst says unjudged)`
    - `G8N55XYU7J placement active started False -> not played (play never started: the stop square never showed; burst says unjudged)`
  - The census (`/private/tmp/claude-501/s/526551741206/scratchpad/t34-census/census.py`): `17 ('inactive', 'the stop square never showed')`, `3 ('inactive', 'None')`.
  - Old stored readings: no code rebuilds a `FinishReading` from JSON. `grep` finds `FinishReading(` only in `judge_finish` and in tests. Stored readings are flat fields (`finish`, `finish_reason`, ...), and `deliver.judge` judges again from the saved PNGs. Code that builds a reading without the field gets `started=True`, which is the old behaviour. `test_render_finish.py`, `test_render_course_script.py`, `test_probe_hidden_miss.py` and `test_eval_hidden_miss.py` build readings that way and pass.
- **Decisions made inside the task:**
  - The signal is a bool field with a default, not a new `FinishStatus` value. Every verdict reader keys on `FinishStatus`, so a new status would have reached `decide_finish`, sidecars, the graders and `night`. The field reaches only `label_run`.
  - A button that was not read (`placement` None) with no stop square gives `not played`, not `rejected`. A pale button is a reading that explains the stop. No reading explains nothing, and nothing was seen to fail. The parametrized test pins this.
  - `not played` comes before the rules check, so a never-started course the rules call INVALID is still `not played`. This matches `deliver.judge`'s other two `not played` paths, which return before the rules run.
  - Moving the pale-button check first changes the reason, never the label, for a pale-button run that had not ended. It reads `play button inactive` where it read `run not judged: the run had not ended`.
- **For the record:**
  - The call above: merge `s59-t34` for a case with no recorded instance, or drop it. If it is dropped, the reorder alone (the pale-button reason first) could still be wanted, since it names the cause on the four rows.
  - The reviewer's rows are pale-button refusals (s55-t37's empty boards), not loaded runs that never started. In the record, a reason of "run not judged: the stop square never showed" on a pale-button row means the app refused the course, not that the harness failed to start it.
  - Broken window, not fixed (out of scope; the miss cases forbid changing it): `deliver.grade_planted_miss` passes a planted miss whose play never started. Its verdict is `unjudged`, which is neither `no run` nor `finished`, so the function returns no problem, and `night.grader_alarm` raises no alarm. This was true before this task, when the label read `rejected`. It stays true now, when the label reads `not played`. Its docstring says the planted miss "must have played".
  - Stale docstring, not fixed (out of scope): `scripts/render_course.py` `_label` says "Verified, unverified valid or rejected". `label_run` can now also return `not played` there.
  - `tests/test_render_finish.py:452` builds a never-showed reading without `started=False`. It checks only `decide_finish`'s source, which this task did not change, so it passes. It no longer matches what `judge_finish` returns.
  - `scripts/eval_hidden_miss.py` `Table.row`, flagged by s59-t26: its fourth count can now be nonzero, but only for an eval case with an active button and no stop square. It is still not printed.
- **Friction:**
  - Done-check line 2 named the four rows as expected `not played`, taken from the reviewer's reading. Neither the reviewer nor the open half checked their button reading. The rows carry it under the old key `validity`, which a search for `placement` misses. I followed the goal sentence and stopped on the conflict.
  - The routine says to play the failure chime after a `STOPPED` close. I did not play it. I am a worker under the session lead, and the question goes to the lead first.
- **Next:** the lead's call on merging. Nothing else depends on this branch.

- **Lead's call (2026-12-18 13:08):** merged. Colby's yes to morning item 5 covers a course whose play never started; the code is right for it even though no record on disk has that shape yet. The ledger closes this task DONE. The grader hole named above goes to its own task.
