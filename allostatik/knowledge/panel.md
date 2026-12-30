# traxgen: the adversarial panel

**Read this before you start a panel, or any review by fresh agents.**

Moved word for word from Part 2 of `allostatik/workflow.md` (*Working notes*) in s61's load cut (2026-12-28). It is not loaded at the start. New entries of this kind go here.

Where this page says `environment.md`, *Working notes* or Part 2, the words it means may have moved in the same cut. The pages are `render.md`, `tools.md`, `other-surfaces.md`, `task-routine.md`, `close-additions.md`, `drift-surfaces.md`, `panel.md` and `accounts.md`, all in `allostatik/knowledge/`.

## From *Working notes*

- **The adversarial panel is standing procedure here, and it is the session's largest single cost.** Run it on work that is finished, green, self-reviewed, and about to be committed — that is exactly the state in which it has paid, four sessions running (observations #19). Scope it to the diff, never the repo. Skip it for doc-only edits, mechanical refactors the suite already covers, and anything a clean revert undoes. Three lenses is the shape that has worked: epistemics (is every checkable sentence true?), mutation (what coincidence do the fixtures share, and what mutation exploits it?), and design (what does this change let a caller do that was previously impossible, and is the code that *consumes* it graded?). *Measured 2026-08-24 (s25):* one panel was ~4.5M effective tokens, **~21% of the whole session** — twice the instructions-and-tools line, and second only to re-reading the conversation itself — and it found a false ERROR in code that was already green and self-reviewed. Both facts are true; the second does not excuse ignoring the first. See the global preferences' *fresh adversarial reviewer* bullet for the general rule. **The mutation lens runs on its own worktree, or last** (s33, #44): three lenses in parallel on one clone had the mutation lens editing `graph.py` under the other two, and both of them spent effort on phantom failures before finishing.
