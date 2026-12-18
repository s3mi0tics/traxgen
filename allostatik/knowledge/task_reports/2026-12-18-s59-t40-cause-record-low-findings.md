# s59-t40 — the second reviewer's three low findings on the cause record

**Status:** DONE

**In one paragraph:** The night no longer counts a candidate whose play never started as one that played. So a boot where the level miss would not load and no candidate's play started is a dead boot again, and dead boots like it reach Colby's swap wait instead of stopping the night as two checks not loaded. A planted check the judge would hand out is a grader alarm again, even when its run was not judged: deliver checks the hand-out before "not judged", and the night uses the same rule, `deliver.did_not_run`. A deliver exit 5 whose deliver.json is missing or does not parse is a grader alarm, so the night stops instead of reading on. The comment on `NOT_RUN` no longer claims the planted courses cannot meet a burst over several trails: the level miss can. The five s59-t37 sequences give the same exits as before.

## Open (written before the work)

- **Goal:** Fix three low findings from s59-t37's second review, each inside Colby's approved rule (morning answers 4): (1) a candidate whose play never started (`not played`) does not count as 'a candidate played' when deciding a round is check-not-loaded (`scripts/night.py` ~658); (2) `deliver.grade_planted_miss` checks the label and `delivered` before returning 'not judged' for an unjudged verdict, so a planted check that would be handed out is always an alarm, and its wrong comment (~331-335) about the level miss's trail ends is corrected; (3) a deliver exit 5 (grader alarm) whose deliver.json can't be read is an alarm, not an error round ('unsure is a stop').
- **Scope:** `scripts/night.py`, `tests/test_night.py`, `scripts/deliver.py`, `tests/test_deliver.py`
- **Budget:** 60 minutes; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* one test per finding, each failing on main first; the fixes; the reviewer's scratch cases re-run.
  2. *True after:* `[D, boot with only not-played candidates and a tutorial level miss, D, same]` with swap high takes the swap wait (no exit 7 before it); an unjudged + unverified-valid + delivered planted miss is a grader alarm; exit 5 with a corrupt deliver.json stops the night as an alarm; the five sequences from s59-t37 still give 4, 7, 7, 0, 7.
  3. *Miss cases:* a played round reclassified; `grader_alarm` changing for a check that ran and judged right; a fix wider than the three findings.
  4. *Reads:* the second reviewer's findings (verbatim in this report's Close); scratch scripts `review-t37-*`; `scripts/night.py`, `scripts/deliver.py`.
  5. *Check:* affected tests pass with `-n 1`.

## Close

**The second reviewer's findings on s59-t37, verbatim (as the lead passed them on):**

> "1. A candidate whose play never started counts as 'a candidate played' (`scripts/night.py:658`, which only tests `!= \"no run\"`). I built a boot where the level miss hit the build tutorial and all 8 candidates came back `unjudged`/`not played`. It reads as check not loaded. `[D, that boot, D, that boot]` with high swap exits 7 with no swap wait, though nothing played in any boot. That goes against the owner's wording. Fix: also require `label != \"not played\"`."
>
> "2. A planted check that never ran is no longer an alarm, even when it would be handed out (`scripts/deliver.py:352`). A planted miss labelled unverified valid is a grader failure, but `grade_planted_miss` now returns 'not judged' for `unjudged` before it looks at the label. With a made-up `unjudged` + unverified-valid + delivered verdict, the base code raises an alarm; the new code does not, and the round becomes check not loaded. It cannot happen today: the track checker calls both planted courses INVALID ... Fix: check the label and `delivered` first. Also, the comment at `deliver.py:331-335` is wrong. The level miss has a CATCH, so its trail reading has two ends, and the 'burst over several trails' case applies to it."
>
> "3. Exit 5 with an unreadable `deliver.json` is read as an error, and the night goes on. `[that round, P, P]` exits 0; the base code crashed the runner, which at least stopped the night. ... 'unsure is a stop' says this should be an alarm."

- **What happened:** I reproduced all three first, through the real `night.main` and `deliver.grade_planted_miss` on 0c55d76 (scratch `t40/test_t40_repro.py`). Finding 1: `[D, that boot, D, that boot]` with swap high gave exit 7 and no swap wait. Finding 2: the grade said "not judged" and `grader_alarm` said False. Finding 3: `[exit 5 corrupt, P, P]` gave exit 0, with rounds error, played, played. The five s59-t37 sequences gave 4, 7, 7, 0, 7. Then I wrote the tests and saw them fail for the reasons the findings name, and made three fixes. (1) `checks_not_loaded` counts a candidate as played only when its verdict is not `no run` and its label is not `not played`. (2) `grade_planted_miss` checks the label and the hand-out before "not judged". The reorder alone would not have changed the night's outcome, because `grader_alarm` keyed on the verdict by itself and would still have read the round as a check not loaded. So one predicate, `deliver.did_not_run`, now says what "did not run" means for both modules: a `NOT_RUN` verdict that is not delivered and not labelled unverified valid. `grader_alarm` and `checks_not_loaded` both call it. (3) `read_deliver` reads exit 5 with no readable deliver.json as a grader alarm, before the dead-boot and error rules. No render, no adb, no upload, no live `scripts.night`.
- **What changed:** `scripts/deliver.py` (`did_not_run`, `grade_planted_miss`'s order and docstring, the `NOT_RUN` comment); `scripts/night.py` (imports, `grader_alarm`, `CheckNotRun`'s docstring, `checks_not_loaded`, `read_deliver`, the module docstring's stop rules and check-not-loaded paragraph); `tests/test_night.py`; `tests/test_deliver.py`. Two tests were rewritten. `test_a_corrupt_deliver_json_is_read_as_none_never_a_crash` pinned exit 5 as an error. It is now `test_exit_5_with_no_readable_deliver_json_stops_the_night_as_an_alarm` (corrupt and missing), plus `test_another_exit_with_a_corrupt_deliver_json_is_an_error_never_a_crash` (exit 1), which keeps the never-a-crash half. `test_a_planted_check_that_was_not_judged_is_never_an_alarm` is now `test_an_unjudged_planted_check_is_no_alarm_unless_it_would_be_handed_out`. `level_miss_would_not_load` takes a `row` for the candidates' verdict and label.
- **Evidence:**
  - Red first, the new tests on 0c55d76's code: `7 failed, 2 passed`. The 2 are pair cases that hold on both: a candidate whose run had not ended counts as played, and exit 1 with a corrupt deliver.json is an error. The assertion diffs were the predicted ones: `assert 7 == 4`, `'check not loaded' != 'dead boot'`, `assert 0 == 5` (corrupt and missing), and `'planted miss 9SJW2ZA42P not judged: ...' != 'planted miss 9SJW2ZA42P labelled unverified valid (cannot tell)'`.
  - s59-t37's five sequences and the two night-level findings, through `night.main` with the test fakes (`t40/test_t40_repro.py` in the session scratchpad):

    | Sequence | 0c55d76 | now |
    |---|---|---|
    | `[D,D,C]x4`, swap high | exit 4 | exit 4 after round 4 and the swap wait |
    | `[D,C]x6` | exit 7 | exit 7 after round 4 |
    | `D x3, (C,D)x4, D`, one wait (swap low) | exit 7 | exit 7 after round 6 |
    | `C,P,C` | exit 0 | exit 0, plan finished |
    | `C,D,C` | exit 7 | exit 7 after round 3 |
    | `[D, that boot, D, that boot]`, swap high | exit 7, no wait | exit 4: dead rounds 1, 2, 3, then the swap wait |
    | `[exit 5 corrupt, P, P]` | exit 0 | exit 5 after round 1, grader alarm |

  - The reviewer's attack file (`review-t37-seq.py`), pointed at this worktree: `408 passed, 2 failed`. The 2 are the tests that pinned the escapes (`test_attack_unjudged_candidates_count_as_played`, now `['dead boot']`; `test_attack_exit5_unreadable_manifest_does_not_stop`, now exit 5). Its 400 fuzzed sequences against its own oracle all pass.
  - The reviewer's grader probe (`review-t37-mask.py`): base and new both give `['planted miss 9SJW2ZA42P labelled unverified valid (cannot tell)'] alarm: True`. Its reachability check still says both planted courses are INVALID, so today an unjudged verdict can carry only `not played` or `rejected`.
  - Six mutants, each breaking one new rule (a not-played candidate counts as played; `did_not_run` ignores `delivered`; it ignores the label; the grade checks not-run before the hand-out; exit 5 unreadable is an error again; every unreadable exit is an alarm): 6 killed (`t40/run_mutants.py`).
  - Affected tests (`affected_tests --base 0c55d76`, 9 files, `-n 1`): `333 passed in 89.43s`.
  - `ruff check` on the four changed files: all checks passed.
  - `s59-t40: in scope -- 5 files changed since open commit 0c55d76, all declared`
- **Decisions made inside the task:**
  - Finding 2 is fixed in both modules, not only in deliver. The reviewer's fix (check the label and `delivered` first) changes the problem text, and the night decides the round from the verdict, so the round would still have read check not loaded. `deliver.did_not_run` holds the rule once. It mirrors the grade's own two hand-out problems: labelled unverified valid, or delivered.
  - `did_not_run` checks the label as well as `delivered`. The judge sets `delivered` from the label, so the two agree today. A record where they disagree is unsure, and unsure is a stop.
  - The burst-over-several-trails case stays in `NOT_RUN`. That run played, so calling it "did not run" is loose. But moving it would reclassify a check, which is wider than the three findings. The comment now says which runs `NOT_RUN` covers and no longer claims the planted courses cannot meet this case. It is named in Next.
  - Exit 5 with no readable deliver.json is an alarm whether the file is corrupt or missing. deliver writes deliver.json before it returns exit 5, so either way something went wrong after the grader failed. The rule sits before the dead-boot rule. Other exits read as before.
  - A candidate row with no label (an older manifest) still counts as played, as before. A row that is `unjudged` but `rejected` (play started and had not ended) counts as played, and a pair test holds that.
  - One commit, not failing test then fix: the task routine commits a task's files together. The red-first run is quoted above.
- **For the record:**
  - decisions: s59-t40 refines s59-t37 (morning item 4). A round is `check not loaded` only if a candidate played after the check, meaning it loaded and its play started (label not `not played`). A planted check the judge would hand out is a grader alarm whatever its verdict (`deliver.did_not_run`). A deliver exit 5 with no readable deliver.json is a grader alarm.
  - observations: the reviewer's finding 2 named a fix in deliver only. The night re-derived "did not run" from the verdict on its own, so that fix alone would not have changed the round. Half of one rule lived in each module. It lives in one place now.
  - plan item 20: the second reviewer's three low findings on the cause record are fixed (s59-t40).
- **Friction:** The reviewer's scratch scripts are files (`review-t37-seq.py`, `review-t37-mask.py`, ...), not folders. They run from the worktree as `uv run --directory <worktree> python -m pytest -c pyproject.toml --rootdir . -n 0 <path>`, and the mask probe as `PYTHONPATH=<worktree> uv run --directory <worktree> python <path>`. That env-prefixed command ran without being refused.
- **Next:**
  - s59-t1's other rule, "the grader passed and none of its candidates played" (`read_deliver`), still tests only `verdict == "no run"`. A passing-grader boot where every candidate's play never started reads `played` with `met` False, so it counts toward missed twice instead of the swap wait. This was not changed here: it would reclassify a played round, which is one of this task's miss cases. It needs its own task, and probably Colby's yes, since it moves rounds between his two stop rules.
  - The level miss's burst-over-two-trails `unjudged` is a run that played, yet the night reads it as `check not loaded`. Whether it should be a pass, an alarm or a check not loaded is a call for Colby (morning item 4's wording covers a check that "won't load").
