# 9e1bee7a (situation: tools)

Both commands are in `allostatik/knowledge/tools.md` (s57 tools), and I checked them against `scripts/deliver.py` and `scripts/night_coverage.py`. Neither uploads anything or touches the emulator, so there is no `render.md` step.

1. **Which placements no handed-out course has held** — about 35 s:

   ```bash
   { cd /Users/colbykauk/Claude/Projects/traxgen && uv run python -m scripts.night_coverage ; } 2>&1 | tee >(pbcopy)
   ```

   It counts only codes in the `delivered` list of each `screenshots/deliver/<stamp>/deliver.json`. `--since STAMP` narrows it to runs from that stamp on.

2. **Courses aimed at those placements, no upload** — about 45 s for the cover walk by `tools.md` (s57-t18):

   ```bash
   { cd /Users/colbykauk/Claude/Projects/traxgen && uv run python -m scripts.deliver --cover --count 10 --candidates 20 --dry-run ; } 2>&1 | tee >(pbcopy)
   ```

   `--dry-run` prints the picks and what each one covers, then returns before any upload (`scripts/deliver.py:702`). The `--count 10 --candidates 20` values are the example in the script's own docstring; change them to taste.

Two things to know before running them:

- **Run both from the main checkout, not this worktree.** `screenshots/` is gitignored and this worktree (`traxgen-s61-m2`) has no `deliver.json` files. Here, every placement would read as missing and the cover picks would aim at the wrong set. That is why both commands `cd` to the main repo.
- **The second timing is uncertain.** A comment at `scripts/deliver.py:141` says the same depth-2, one-rail walk takes about 100 s, against the 45 s in `tools.md`. Expect one to two minutes; I have not timed it.

The mismatch between the two figures is a small broken window. I'd put it in this session's close notes rather than fix it now, since only the close writes `tools.md`.
