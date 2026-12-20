# s59-t53 — a finish seen in the last frame is verified only when the rules say VALID (Colby's call 14)

**Status:** open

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
