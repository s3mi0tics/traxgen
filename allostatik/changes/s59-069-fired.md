entry: 069-a-tasks-scope-missed
what: fired
date: 2026-12-18
sitting: s59
detail: s59-t20's scope named `probe_plate_boundary.py` and not the test that drives it; s59-t38's scope was declared before `affected_tests` was run and missed `tests/test_tower_census.py`, which stopped the task; s59-t41's scope list came from a different source than its goal sentence, and only one probe judge was in both. Running `affected_tests` against a sketch before the `TASK-OPEN` line would have caught the second.
