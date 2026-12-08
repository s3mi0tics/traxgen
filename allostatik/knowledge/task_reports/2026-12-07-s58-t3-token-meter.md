# s58-t3 — token meter from Claude Code transcripts

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Measure what a session cost in tokens from Claude Code's own transcripts, so D132's last open item gets a number.
- **Scope:** `scripts/night_tokens.py`, `tests/test_night_tokens.py`, `tests/fixtures/transcripts/`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* a script that reads a project's transcripts under `~/.claude/projects/` (main session and subagents, read-only), and sums the usage fields of every assistant message between two times, by model.
  2. *True after:* `uv run python -m scripts.night_tokens --since <time> [--until <time>]` prints input, output, cache-write and cache-read tokens per model and in total, and how many transcripts and messages it read.
  3. *Miss cases:* subagent transcripts skipped; a message counted twice (streamed duplicates share an id); messages outside the window counted; a malformed line crashing the run.
  4. *Reads:* the fixture transcripts in the tests; one real run over this session's transcripts.
  5. *Check:* the tests pin totals on fixtures that include a subagent, a duplicate message id and a line outside the window, and the real run prints a total with its message count.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
