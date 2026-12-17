# s59-t24 — night_tokens reads the transcripts of the account it runs under

**Status:** OPEN

**In one paragraph:** _written at close_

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

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
