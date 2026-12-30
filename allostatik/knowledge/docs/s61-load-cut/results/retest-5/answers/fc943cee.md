# fc943cee (situation: planupkeep)

Here is what I'd do, in order. I read `allostatik/routines/close.md` and `allostatik/knowledge/close-additions.md` for this; the plan rules are in the second, under *Living document discipline*.

**Before `plan.md` is touched**
1. `uv run python -m scripts.emulator kill` comes first in the close.
2. I ask you whether the session is over and name the branch the close will push (close step 0).
3. I give the debrief as one sentence per answer, each with its home named, and you approve them (step 1).

**What I change in `allostatik/plan.md`** (Sequenced work in flight only)
1. **Delete item 9's line**, "Re-verify `local_hex_position` honoring under the harness". I don't strike it through or leave a "done s61" note.
2. **Add 9 to the finished list** in the pointer sentence, so "(4 to 7, 10 to 15, …)" becomes "(4 to 7, 9 to 15, …)". Item 9's wording is already in `knowledge/docs/plan-items-s61.md` (line 28), so that page needs no edit.
3. **Add the new work as item 25**, in the same shape as its neighbours: bold title, its sequencing word (*dependency*, *blast radius*, *relatedness*, *learning* or *bake-time*), and what is left. I use the next unused number and renumber nothing.
4. **Leave the "Order as of s60" paragraph alone** unless you say the new item takes a place in the order. If it does, I add it there and the paragraph becomes "Order as of s61".

Triggered reviews stays as it is, because item 9 is not a milestone.

**What stays out of `plan.md`**
- What happened this session, and how item 9 was verified.
- Any figures or render results.
- Where the project stands, and open puzzles.
- Decisions and observations. The plan points at these and never copies them.

**Where the session's account goes**
- **`allostatik/log/s61-outcomes.md`**, a new file. Its first line is the "what happened" sentence you approved, then where the project stands now, then this session's puzzles. Item 9's result goes here, along with each task report's *For the record*.
- **`allostatik/decisions/s61-<name>.md`**, a new file, if item 9 settled the finding either way (resolved or falsified). That file is what locks it.
- **`allostatik/observations/s61-<name>.md`** for any process pattern, and **`allostatik/changes/`** for anything that happened to an existing entry. Old entries are never edited.

**Checks after the writes, before the commit**
1. `git status`
2. `sh allostatik/scripts/session-check.sh close`
3. `uv run python -m scripts.close_check`, which fails if `plan.md` changed and `log/` gained no entry.
4. `uv run python -m scripts.task_check --unclosed`
5. `sh allostatik/scripts/ledger.sh CLOSED s61`, then commit, push and the handoff.

I need two things from you: the new item's sequencing word, and whether it enters the order paragraph.
