# s58-t3 — token meter from Claude Code transcripts

**Status:** DONE

**In one paragraph:** `scripts.night_tokens` now totals input, output, cache-write and cache-read tokens per model from the transcripts, subagents included, and a real 2-hour run printed its totals.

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

- **What happened:** I built a script that adds up the tokens in Claude Code's transcripts between two times, by model. It reads the main sessions and the subagent folders. It is read-only.
- **What changed:** `scripts/night_tokens.py`, `tests/test_night_tokens.py`, and fixtures in `tests/fixtures/transcripts/`.
- **Evidence:** 5 tests pass. The fixtures hold a subagent, a repeated message id, a line outside the window and a bad line. `task_check`: s58-t3: in scope -- 4 files changed since open commit 127e39d, all declared.
  Real run, last 2 hours (`--since 2h`): opus-5-5 input 282, output 134,211, cache-write 1,539,992, cache-read 27,208,251. sonnet-5-5 input 52, output 16,274, cache-write 468,102, cache-read 3,414,722. Total input 334, output 150,485, cache-write 2,008,094, cache-read 30,622,973. It read 118 transcripts and 157 messages, and skipped 0 lines.
- **Decisions made inside the task:** A message streamed on several lines counts once, at the line with the most output tokens. A line with no usage block is skipped and counted. `--since` takes an ISO time or `2h`/`90m`. Subagent transcripts are found by searching the folder for every .jsonl.
- **For the record:** Command: `uv run python -m scripts.night_tokens --since <time> [--until <time>] [--project-dir DIR]`. It gives token counts, not dollars. The default folder comes from the current directory, so run it from the main repo, not a worktree. A real 2-hour window is about 30M cache-read tokens and 150k output tokens (s58, partial night).
- **Friction:** None.
- **Next:** Use it at the end of the night with `--since` set to the night's start.
