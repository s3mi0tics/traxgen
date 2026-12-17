# s59-t24 — night_tokens reads the transcripts of the account it runs under

**Status:** DONE

**In one paragraph:** `night_tokens` now finds the transcripts of the account it runs under: `$CLAUDE_CONFIG_DIR` when set, `~/.claude` otherwise. The `--project-dir` workaround plan.md names is no longer needed on the Max account.

## Open (written before the work)

- **Goal:** `scripts/night_tokens.py` always looks under `~/.claude/projects/`, but traxgen runs on the Max account since s59, whose transcripts are under `$CLAUDE_CONFIG_DIR` (`~/.claude-max`); default to `$CLAUDE_CONFIG_DIR` when it is set (plan.md *Named, not fixed*).
- **Scope:** `scripts/night_tokens.py`, `tests/test_night_tokens.py`
- **Budget:** 15 minutes; tests at `-n 1`.
- **Done check:**
  1. *Step:* `default_project_dir` uses `$CLAUDE_CONFIG_DIR`, else `~/.claude`; a test for each.
  2. *True after:* run in a `claude-max` terminal, the default finds this session's transcripts.
  3. *Miss cases:* the old account's default changes; `--project-dir` stops overriding.
  4. *Reads:* `environment.md`'s two-accounts note.
  5. *Check:* `tests/test_night_tokens.py` passes, and the default printed in this session names `~/.claude-max/projects/`.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** Run in this session, the default prints `/Users/colbykauk/.claude-max/projects/-Users-colbykauk-Claude-Projects-traxgen`.
- **What changed:** `scripts/night_tokens.py` (`default_project_dir`), `tests/test_night_tokens.py` (two tests).
- **Evidence:** `s59-t24: in scope`; `tests/test_night_tokens.py`: 7 passed; ruff clean after `--fix` sorted one import.
- **Decisions made inside the task:** None.
- **For the record:** Remove plan.md's *Named, not fixed* line on `night_tokens`' default, and the matching clause in `environment.md`'s two-accounts note.
- **Friction:** None.
- **Next:** None.
