# s59-t12 — integration: a deliver test's fake readings miss the planted level miss

**Status:** DONE

**In one paragraph:** A test fixture, not the grader, broke when s59-t1 and s59-t3 met: the test's fake readings were written for two grader codes, and every boot now plays three, so its hidden-goal reading went to the planted level miss and the grader correctly refused the boot. One added fake reading fixes it.

## Open (written before the work)

- **Goal:** After merging s59-t1 and s59-t3, `test_a_course_whose_goal_is_hidden_is_stored_in_the_goal_hidden_bucket` hands its hidden-goal fake reading to the planted level miss `9SJW2ZA42P`, because each boot now plays three grader codes; give the level miss its own fake reading.
- **Scope:** `tests/test_deliver.py`
- **Budget:** 15 minutes, no renders.
- **Done check:**
  1. *Step:* add the planted level miss's reading to the test's iterator, after the ground miss's.
  2. *True after:* the test passes on main, and the grader files' tests all pass together.
  3. *Miss cases:* the grader code changed to make the test pass; the reading given to the wrong code.
  4. *Reads:* `tests/test_deliver.py`, s59-t1's merge note on trail fakes.
  5. *Check:* `pytest -n 2` on the seven grader test files reports no failure.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** The test gave `9SJW2ZA42P` the reading meant for the first candidate. With `check_course` faked to VALID, option 3 labelled the planted miss unverified valid and the grader failed its own check, which is the grader working as it should.
- **What changed:** `tests/test_deliver.py`, one line.
- **Evidence:** `s59-t12: in scope`; `tests/test_deliver.py`: 46 passed.
- **Decisions made inside the task:** None.
- **For the record:** Nothing beyond s59-t1's merge note (trail fakes need one reading per grader code).
- **Friction:** None.
- **Next:** Merge s59-t11.
