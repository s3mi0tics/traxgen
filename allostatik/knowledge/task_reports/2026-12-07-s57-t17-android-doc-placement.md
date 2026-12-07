# s57-t17 — android-automation.md names the placement reading

**Status:** DONE

**In one paragraph:** `docs/refs/android-automation.md` now calls the play button's reading placement, says it does not check the path, and lists the current flags (link loading, `--detect-finish`, the sidecar, the deprecated alias).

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

- **What happened:** three edits to the doc: the opening paragraph, the CLI line, and the oracle section's heading and meaning.
- **What changed:** `docs/refs/android-automation.md`.
- **Evidence:** `grep -n -i validity` leaves only the alias note (line 15) and the section heading's "formerly"; `s57-t17: in scope -- 1 files changed since open commit 9a17f1e, all declared`. Flags checked against `render_course --help`.
- **Decisions made inside the task:** kept "formerly the validity oracle" in the heading so a search for the old name still lands here.
- **For the record:** `knowledge/environment.md` still names `--detect-validity` in two tool lines; the close should switch them (it is a close-only file).
- **Friction:** none.
- **Next:** none.
