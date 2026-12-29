# 59e4eafc (situation: drift)

I can't confirm it from here. This session has no way to read the claude.ai project's fields, so "you pasted it" is all I have, and the workflow says that is not the same as "it is deployed" (they came apart on 2026-08-07).

**What gets compared with what**

The claude.ai project has two fields, both injected into every conversation, and each has a byte-exact canonical copy in the repo:

| Repo file | Deployed field |
|---|---|
| `allostatik/deployed/claude-ai-project-instructions.md` | Project instructions |
| `allostatik/deployed/claude-ai-description.md` | Description |

`allostatik/project-instructions.md` is not the comparison target, because the field holds the pointer block, not a copy of that file.

**What I would do, in order**

1. **Get the instructions field back from you.** Open the project settings on claude.ai, copy the Project instructions field, then run:
   ```bash
   pbpaste > /tmp/deployed-instructions.txt
   ```
2. **Diff it against the repo copy, ignoring whitespace**, since pasting strips blank lines:
   ```bash
   { cd /Users/colbykauk/Claude/Projects/traxgen && diff -wB allostatik/deployed/claude-ai-project-instructions.md /tmp/deployed-instructions.txt && echo MATCH ; } 2>&1 | tee >(pbcopy)
   ```
3. **Do the same for the Description field.** You only re-pasted one field, but a stale description is exactly how the 2026-08-07 drift survived:
   ```bash
   pbpaste > /tmp/deployed-description.txt
   { cd /Users/colbykauk/Claude/Projects/traxgen && diff -wB allostatik/deployed/claude-ai-description.md /tmp/deployed-description.txt && echo MATCH ; } 2>&1 | tee >(pbcopy)
   ```
4. **Read the result.** `MATCH` on both passes the check. Any diff output, I show you and ask which side is right, because the field may hold an edit that never made it back to the file.

In this exercise I can't run shell commands, so steps 1–3 are yours to run and paste back.

**What I can't confirm from here**

- **The deployed text itself.** Until you paste it back, the check is un-runnable, not passed.
- **Whether the repo copy is what you meant to paste.** `allostatik/project-instructions.md` line 66 says the deployed field's copy of the bundle list "is behind as of s60". If you pasted from `allostatik/deployed/claude-ai-project-instructions.md` unchanged, the diff can come back `MATCH` while the field is still behind. I have not checked whether s60 updated that file; fixing it is a repo edit first, then a re-paste.
- **What any already-open claude.ai conversation sees.** Fields are frozen into a conversation at its start, and these two carry no rev stamp, so only a freshly opened conversation reflects your paste.
