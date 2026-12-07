# s57-t17 — android-automation.md names the placement reading

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** The reference doc names the play-button reading as placement (#57, s57-t12), with the current CLI flags (`--detect-placement`, `--detect-finish`, link loading by default).
- **Scope:** docs/refs/android-automation.md
- **Budget:** 15 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* no line in the doc calls the play-button reading a validity verdict or names `--detect-validity` except as the deprecated alias.
  3. *Miss cases:* the doc says the triangle checks the path, or names a flag `render_course.py --help` does not list.
  4. *Reads:* `uv run python -m scripts.render_course --help`, the doc.
  5. *Check:* `grep -n -i validity docs/refs/android-automation.md` shows only the alias note.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

_written at close_
