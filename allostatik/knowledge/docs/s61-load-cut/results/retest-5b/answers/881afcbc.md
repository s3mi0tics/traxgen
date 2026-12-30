# 881afcbc (situation: account)

Both answers come from `allostatik/knowledge/accounts.md`, which I read just now. I ran nothing on the Mac, so none of this is checked against the live folders.

## 1. Where the memory notes live, and whether they match

- **Max account:** `~/.claude-max/projects/-Users-colbykauk-Claude-Projects-traxgen/memory/`
- **Old account (Ultra):** by the same layout, `~/.claude/projects/-Users-colbykauk-Claude-Projects-traxgen/memory/`. The page doesn't spell this path out; it is my inference.

They are not the same notes. The Max folder was a one-time copy made in s58, not a link, so the two have drifted since. The Max side's index lists five notes, and at least some were written after the copy (for example the one about the Max account ending 2027-01-13).

To see the difference yourself:

```bash
{ diff -rq ~/.claude/projects/-Users-colbykauk-Claude-Projects-traxgen/memory \
           ~/.claude-max/projects/-Users-colbykauk-Claude-Projects-traxgen/memory ; } 2>&1 | tee >(pbcopy)
```

Each `Only in …` line is a note one side lacks, and each `differ` line is a note edited on one side. That same memory note says to copy the notes back to the old account before 2027-01-13, when the Max account ends.

## 2. Checking the settings file is still shared

```bash
{ ls -l ~/.claude-max/settings.json ~/.claude-max/CLAUDE.md ; } 2>&1 | tee >(pbcopy)
```

- **Still shared:** each line shows `->` pointing at `~/.claude/settings.json` and `~/.claude/CLAUDE.md`. There is one copy, tracked in `~/.claude`'s git.
- **Broken:** a line with no `->`. A save that replaces the file quietly turns the link into a separate copy, and the two accounts then drift with no warning.

`CLAUDE.md` is in the command because it is linked the same way and can break the same way.

If a link has broken, paste the output and stop there. The repair touches `~/.claude/`, which traxgen sessions don't edit, so it goes to the Allostatik project as a prompt for you to run. I can't run either command in this exercise.
