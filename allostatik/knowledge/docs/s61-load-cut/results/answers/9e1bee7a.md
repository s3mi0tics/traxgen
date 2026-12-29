# 9e1bee7a (situation: tools)

I read `allostatik/knowledge/tools.md` (its s57 entries) and the s57-t18 task report for these. Neither command was run here, so the times are the page's figures, not fresh measurements.

1. **Which placements are uncovered** — about 35 s:
   ```bash
   { uv run python -m scripts.night_coverage ; } 2>&1 | tee >(pbcopy)
   ```
   It prints the placements no handed-out course has held. Add `--since STAMP` to count only records from a given night onward (s59 used `--since 20261219-215728`). A `~` marks a placement held only by unverified-valid codes.

2. **Courses aimed at those placements, nothing uploaded** — about 45 s for the cover walk:
   ```bash
   { uv run python -m scripts.deliver --cover --dry-run ; } 2>&1 | tee >(pbcopy)
   ```
   `--cover` picks routes that hold the missing placements, the route covering the most first. `--dry-run` prints the picks and what each covers, then stops before any upload or emulator boot.

- **Where to run them:** both read the handed-out records under `screenshots/deliver/`. Run them from the checkout that holds those records (the main repo), since a fresh worktree may not have them and would report everything as missing. I did not check whether this worktree has that folder.
- **A known gap:** the dry run may name a placement it cannot reach. In s57 that was CATCH r4: every valid route put the goal under the level, so the trail reader refused them all.

Neither command edits a tracked file, uploads or renders, so neither needs a `TASK-OPEN` line.
