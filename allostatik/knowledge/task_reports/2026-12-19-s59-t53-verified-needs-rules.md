# s59-t53 — a finish seen in the last frame is verified only when the rules say VALID (Colby's call 14)

**Status:** DONE

## Open (written before the work)

- **Goal:** Change `trail.label_run` so a trail seen to end in a goal in the last frame verifies only on a VALID track verdict, as an earlier-frame finish already must; otherwise the run falls through to the same labels a run the reader cannot tell gets. Count what moves over every run on disk.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`, `tests/test_deliver.py`, `tests/test_render_course_script.py`, `tests/test_eval_hidden_miss.py`, `tests/test_probe_hidden_miss.py`
- **Budget:** 45 minutes; no renders, no adb; the on-disk re-label scan (about 11 minutes) in the background.
- **Done check:**
  1. *Step:* `label_run`'s last-frame path asks for `rules.status is TrackStatus.VALID`; its docstring says so; tests: a last-frame finish on INVALID, UNMEASURED and no rules is not verified, on VALID it is.
  2. *True after:* verified always means the camera saw the finish and the rules say VALID; the control (graded by its hash, not `label_run`) is untouched; on disk the only labels that move are last-frame finishes the rules do not call VALID, and no deliver candidate moves (s59-t47 counted 0 of 253).
  3. *Miss cases:* a change that also moves earlier-frame or goal-hidden labels; the control or a planted check graded differently; a count taken from stored labels instead of re-running the code.
  4. *Reads:* `traxgen/trail.py` `label_run`; s59-t47's note and its scan script (`t47-scan.py`, scratchpad); the scan's output before and after.
  5. *Check:* affected tests pass; the scan's before/after tally lists every changed run, and 0 deliver candidates among them.

## Close

- **What happened:** `trail.label_run` verified a finish seen in the last frame without asking the rules. It now asks for a VALID track verdict there too, as an earlier-frame finish already had to have. A seen finish the rules do not call VALID falls through to the labels below it: rejected, with the rules' reason and the trail's.
- **What changed:** `traxgen/trail.py` (one condition and the docstring), `tests/test_trail.py` (one parametrized test: INVALID, UNMEASURED and no rules are not verified; VALID is).
- **Evidence:**
  - The new test fails on the old condition (3 failed) and passes on the new one (measured, the old line put back and restored).
  - Every run on disk with course bytes, re-read by today's code, old rule against new: 465 runs, 428 read, 37 with no frames after play. 28 move, all from verified to rejected, all on a course the rules call UNMEASURED: 20 `finish_frames` probe runs and 8 labelled-corpus runs, 17 codes. 0 deliver candidates move: 273 read, 253 verified, 15 unverified valid, 5 rejected, the same as before. Every verified run on disk now has a VALID verdict (282 of 282). This matches s59-t47's count of 28.
  - Affected tests: `2084 passed`. `ruff` clean. `task_check`: in scope.
  - The control is graded by its hash (`deliver.grade_control`), not by `label_run`, so it is untouched (read from the code).
  - Scan: `t53-scan.py` and `t53-scan.json` in the session scratchpad, not committed. It is s59-t47's scan with the old label derived beside the new one.
- **Decisions:** a seen finish on an UNMEASURED course reads rejected, not a new label: `label_run` already rejects every run the rules do not call VALID, and those 28 are measurement boards, never handed out.
- **For the record:** decisions.md: verified means the camera saw the trail end in a goal and the rules call the course VALID, in any frame, in plain view or under a level (Colby's calls 8 and 14, 2026-12-19; s59-t30, s59-t53). s59-t47's question is closed.
- **Next:** none.
