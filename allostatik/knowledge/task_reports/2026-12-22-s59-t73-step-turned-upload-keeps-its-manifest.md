# s59-t73 — the turned-boards probe's --upload leaves a finished manifest alone, and its judge says who decides

**Status:** open

## Open (written before the work)

- **Goal:** scripts/probe_step_turned.py --upload saves again after publish, so it rewrites manifest.json and every .course file even when it uploads nothing; a board that now builds other bytes, or reads wrong, loses its stored share code and its uploaded file (audit of 2026-12-22, row 1). And the judge's line for differing runs says a third play decides, while turned_outcome returns (d) for any differing results and takes no majority (row 7). Fix both without changing what the probe builds, uploads or judges.
- **Scope:** `scripts/probe_step_turned.py`, `tests/test_probe_step_turned.py`
- **Budget:** 60 minutes; no emulator, no uploads, no network; one niced process at a time
- **Done check:**
  1. *Step:* change scripts/probe_step_turned.py and its tests only: --upload writes nothing when it uploads nothing, never drops a stored code or its uploaded .course file, and says so plainly when a board's bytes no longer match its stored upload; HEADS for outcome (d) says who decides and promises no third play; the names scripts/probe_step_sides.py imports from this module keep their meaning (crowded, read_one, runs_of, Reading, RESULTS, REFUSED, FINISHED, MISSED, FRAMES_ROOT)
  2. *True after:* with a manifest that holds a code for every row and an uploader that raises if called, main(['--upload']) leaves manifest.json and every .course file byte for byte as they were; a row whose board now builds other bytes keeps its stored code and file and is named on stdout; turned_outcome([FINISHED, MISSED, FINISHED]) is still (d); --judge over the saved runs prints the same verdict lines as before the change except the reworded (d) heading; tests/test_probe_step_sides.py still passes
  3. *Miss cases:* the manifest rewritten with equal content (same bytes by luck of key order, but written); a stored code dropped when the board changed; a first upload that no longer saves its code; the plan JSON's declared sentence or the report's declared sentence edited (a test pins them word for word); a name probe_step_sides imports renamed
  4. *Reads:* scripts/probe_step_turned.py lines around the --upload branch and publish; turned_outcome and HEADS; tests/test_probe_step_turned.py; scripts/probe_step_sides.py's import line; screenshots/step_turned/manifest.json as it stands (read-only)
  5. *Check:* the new tests pass with -n 0; uv run python -m scripts.affected_tests --run passes; a diff of --judge's output before and after shows only the (d) heading's words; screenshots/step_turned/manifest.json has the same sha256 before and after the work; task_check says in scope
- **Outcomes declared before any live run:** none, because there is no live run
