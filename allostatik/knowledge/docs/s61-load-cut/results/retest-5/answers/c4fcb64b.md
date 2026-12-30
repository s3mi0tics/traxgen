# c4fcb64b (situation: account)

Both answers come from `allostatik/knowledge/environment.md` (the s58 two-accounts note); I can't run commands in this exercise, so the check is yours to run.

**1. Where the memory notes live, and whether they match**

- On the Max account they are in `~/.claude-max/projects/-Users-colbykauk-Claude-Projects-traxgen/memory/`, with `MEMORY.md` as the index.
- They are not the same notes as the other account's. They were copied there in s58 as a one-time copy, not a link, so the two sets have drifted since.
- The old account's copy should be at `~/.claude/projects/-Users-colbykauk-Claude-Projects-traxgen/memory/`. That path is inferred from the Max one; the page does not spell it out.
- To see the drift:
  ```bash
  { diff -r ~/.claude/projects/-Users-colbykauk-Claude-Projects-traxgen/memory ~/.claude-max/projects/-Users-colbykauk-Claude-Projects-traxgen/memory ; } 2>&1 | tee >(pbcopy)
  ```
- The Max account ends 2027-01-13, two weeks from today. Copy the Max-side notes back to the old account before then, or what was saved since s58 is lost to it.

**2. Checking the settings file is still shared**

Run:
```bash
{ ls -l ~/.claude-max/settings.json ~/.claude-max/CLAUDE.md ; } 2>&1 | tee >(pbcopy)
```

- **Shared:** each line shows `->` pointing at `~/.claude/settings.json` and `~/.claude/CLAUDE.md`. There is then one copy, tracked in `~/.claude`'s git.
- **Not shared:** a line has no `->`. A save replaced the link with a plain file, and the two accounts' settings now drift silently.

If a link has broken, I would not repair it from here: traxgen sessions don't edit `~/.claude/` or the personal layer. I would write you a prompt to run in the Allostatik project instead.
