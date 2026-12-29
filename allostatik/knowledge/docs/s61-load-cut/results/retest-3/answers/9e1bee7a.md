# 9e1bee7a (situation: tools)

The two commands, from `allostatik/knowledge/tools.md` (s57 tools); I checked the flags against the scripts' source but ran nothing, so the times are the page's figures, not fresh measurements.

1. **Which placements no handed-out course has held** (about 35 s):
   ```
   uv run python -m scripts.night_coverage
   ```
   Optional: `--since STAMP` counts only deliver runs stamped at or after it.

2. **Courses aimed at those placements, nothing uploaded** (about 45 s for the cover walk):
   ```
   uv run python -m scripts.deliver --cover --dry-run
   ```
   `--dry-run` prints the picks and what each one covers, then stops: no upload, no emulator. The example in `scripts/deliver.py`'s docstring adds `--count 10 --candidates 20` if you want to set how many picks.

**Run both from the main checkout, not this worktree.** Both read handed-out courses from the relative path `screenshots/deliver/*/deliver.json`, and this worktree (`traxgen-s61-m2`) has none. Here, command 1 would report every placement as missing and command 2 would aim at all of them, with no error to flag it. I could not read the main checkout from this session to confirm the files are there.

The 45 s may be low: a comment in `scripts/deliver.py` puts the walk at about 100 s at depth 2 with one rail and about 320 s at depth 3.

Neither command renders, uploads or edits anything, so no `TASK-OPEN` line is needed to run them.
