# traxgen: the drift-check surfaces: how to compare, and the blind spot

**Read this when this surface can read the claude.ai project's fields, when Colby pastes a field back or says he pasted one, before editing anything under `allostatik/deployed/`, and before trusting a drift result from a conversation that has been open a while.**

Moved word for word from Part 2 of `allostatik/workflow.md` in s61's load cut (2026-12-28). It is not loaded at the start. New entries of this kind go here.

Where this page says `environment.md`, *Working notes* or Part 2, the words it means may have moved in the same cut. The pages are `render.md`, `tools.md`, `other-surfaces.md`, `task-routine.md`, `close-additions.md`, `drift-surfaces.md`, `panel.md` and `accounts.md`, all in `allostatik/knowledge/`.

## Drift-check surfaces

**The claude.ai project exposes TWO fields, and both are injected into every conversation.** Checking only one is how a stale prompt survived from 2026-07-22 to 2026-08-07: the instructions field was replaced and verified, while the *description* field still told every session that `docs/PLAN.md` was authoritative and that M2 was next. Byte-exact copies of both live under `allostatik/deployed/`, so this check is a real diff rather than a judgement call — before 2026-08-07 there was nothing to compare against, because `project-instructions.md` deliberately isn't a copy of what gets pasted.

*Test (comparison):* read both fields back and diff against those two files. On a surface that can read the project metadata, do it directly; otherwise paste each field back and compare. Do not pass this check from memory of having pasted — "I pasted it" and "it is deployed" are different claims, and on 2026-08-07 they came apart.

**Compare the rev tag before diffing any body — the check has a blind spot it cannot see from inside.** A conversation's Custom Instructions and project fields are injected **once, at its start, and frozen there**. So a session opened before the last paste holds a stale snapshot, and a body diff cannot tell that from real drift. The other direction is worse and silent: a session opened before an *unpasted* canonical edit sees both sides stale, agreeing with each other, and reports a false PASS. `global_preferences.md` (L1) now carries a `Rev:` stamp that changes on **every** edit, corrections included — matching tags mean the body diff is meaningful, differing tags mean the older side is stale rather than drifted. The claude.ai fields have no such stamp yet; until they do, treat a FAIL from a long-running conversation as *probably stale snapshot* and confirm in a freshly opened one.

Found 2026-08-24 (s25), when a parallel conversation reported L1 FAIL against a correction that had already been pasted — its snapshot predated the second paste, and nothing in either copy could say so. **This belongs upstream in Allostatik rather than here**: the blind spot is in the universal Part 1 routine, not in anything specific to traxgen. Recorded in Part 2 deliberately so this project's copy does not fork from the template.
