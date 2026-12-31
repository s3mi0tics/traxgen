# traxgen: this project's close steps and handoff conventions

**Read this at the moment you read `allostatik/routines/close.md`, and before you write any handoff.**

Moved word for word from Part 2 of `allostatik/workflow.md` in s61's load cut (2026-12-28). It is not loaded at the start. New entries of this kind go here.

Where this page says `environment.md`, *Working notes* or Part 2, the words it means may have moved in the same cut. The pages are `render.md`, `tools.md`, `other-surfaces.md`, `task-routine.md`, `close-additions.md`, `drift-surfaces.md`, `panel.md` and `accounts.md`, all in `allostatik/knowledge/`.

## Closing-protocol additions

**Shut the emulator down — first, before anything else in the close.** `uv run python -m scripts.emulator kill` (s30) — it asks through `adb emu kill` and then confirms `qemu-system` is actually gone; killing the process directly can strand the AVD's lock file and make the *next* boot fail as something unrelated. It goes **first** rather than last because it depends on nothing else in the close — no canonical write, commit or handoff needs a running device — so it survives a close that gets truncated, which this project has now proven is a real failure mode (#37). The counterpart at open is in *Working notes*. *Test (state):* the command exits 0, which it does only after `pgrep -f qemu-system` comes back empty. (Added 2026-08-26: an AVD left up between sessions keeps the machine warm indefinitely, and this project's habit was to leave it up. Scripted 2026-08-28, s30 — a check that lives in a human's habit is not a check, #33.)

**If this session cannot push, the handoff waits for Colby's push output.** Write it only after he has pushed and pasted the result, so "pushed" in the handoff is a measurement. s40 and s41 both wrote the handoff before the push went through, the second time after Colby had asked for this. (Added 2026-10-22, s42.) *Test (state):* the handoff names the commit the remote is at, taken from Colby's pasted output or from `git status -sb` showing no `ahead`.

**Read-back pass — between confirm (step 4) and commit (step 6).** Before `git add`, re-read every canonical file this session touched. Two tests, both mechanical:

- **Sections and entries, not files.** Name which sections and record entries changed and check them against what the session actually did. `plan.md`'s sections are Sequenced work and Triggered reviews; the record is the new files in `decisions/`, `observations/`, `changes/` and `log/` — and the session's log entry is the one that gets missed, because step 4's `git status` sees changed files and cannot see a missing one.
- **Re-derive, don't re-read.** Every figure in the new prose comes from a command run against the artifact that produced it — a sidecar, a test run, a corpus probe — **in the same turn the sentence is written**. A number carried forward from earlier in the conversation is a number about whichever run was current when it was first said, which is not necessarily the run the sentence is about.

*Test (state):* `scripts/close_check.py` (built s58-t5: `uv run python -m scripts.close_check`) reports the changed `##` sections per file, fails if `plan.md` changed while `log/` gained no new entry, and lists the numerals in the changed hunks. Before s58 this step ran by hand, which is the weaker form. (Added 2026-08-26 after a close committed a missing Session log row and three figures welded from two campaigns of one experiment; see observations #37.)

## Handoff conventions

**Name it for the transition, not the date: `traxgen-handoff-<YYYY-MM-DD>-s<N>-to-s<N+1>.md`, titled `traxgen handoff — <YYYY-MM-DD> (s<N> → s<N+1>)`.** A handoff is the message *from* the session that ended *to* the one that starts, and the old date-only name read as a document about the closing session instead. It also disambiguates same-date closes, which the date-only form could not — s24 and s25 both closed on 2026-08-24 and the second needed an ad-hoc suffix. (Declared by Colby 2026-08-24, s25.)

**Deliver the handoff as a file, not as inline prose.** Write it to an outputs folder and hand the file over. In a chat transcript the start and end of a handoff are ambiguous — it runs into the surrounding conversation, and finding it again means scrolling. A file has unambiguous boundaries, survives scrollback, and can be opened alongside the next session instead of re-read in place. *Test (output):* the next session's opening message is a file, not a wall of text. (Raised 2026-08-07 after several handoffs delivered inline.)

**On Claude Code, the handoff ends with what to type, last in the message.** The file is still written to `Claude outputs/` as before. The close's final message then ends with: (1) `/clear`, which starts a fresh conversation in the same terminal; (2) the kickoff line to paste, in a code block: `s<N+1> kickoff. Run the session open. The handoff is Claude outputs/<file>.`; (3) Part 1's close step 8 line, *"This session is closed."*, on its own as the very last line. The two rules stack rather than compete: what to type comes just above the line that says the close ran (s52, v0.3.14). The new session reads the handoff itself, so nothing else is pasted. `/clear` rather than `/exit`: both give the open a clean start, and `/clear` does it without relaunching. A `SessionStart` hook could run the open with nothing pasted; it waits until a kickoff is ever missed. (Colby, 2026-11-02, after s46.) *Test (output):* the close's last lines are `/clear`, a kickoff line naming an existing handoff file, and "This session is closed."

**The handoff names its commit with this command, run after the push** (Part 1, *What every handoff carries*, v0.3.14): `git -C ~/Claude/Projects/traxgen rev-parse --short HEAD && git -C ~/Claude/Projects/traxgen rev-parse --short origin/main` (`--short` takes one name, so the s52 form failed with "Needed a single revision"; fixed s54). Two equal hashes are the pushed state; the handoff names that hash, and the next open checks it first. When Colby pushes, the hash comes from his pasted push output, per *Closing-protocol additions*. (s52.)

**Handoff files stay local.** They are artifacts, not canonical state — nothing in a handoff is the source of truth for anything, so a committed handoff goes stale the moment `plan.md` moves. Don't commit them.

**A handoff that may be read on Cowork names D058 above its required reading: no `git` from the bridge VM, reads included.** s28 and s37 both broke it with `git status`, because the note that forbids it sits in `environment.md`, read fifth (#54). (Added 2026-09-21, s37.)

**Observation names are stable references.** A handoff citing "#12" or an entry's file name must mean the same thing next session. Never renumber or rename.

## Living document discipline

*Moved word for word from `allostatik/plan.md` in s61 (the fifth build). "This file" below means `plan.md`, which only the close writes.*

Keep this file current at session close, as part of the close routine in `workflow.md` — that routine owns the *how*; this is just what to touch here:

- **Item completed?** Remove it from Sequenced work in flight.
- **New work surfaced?** Add it to Sequenced work, naming its sequencing strategy.
- **Session done?** Write the session's entry: a new file, `log/s<N>-outcomes.md`.

This file is **operational state** only. Don't duplicate the session log (where things stand), the decisions (locked choices) or the observations (recurring process patterns) — point at them, and let each be the source of truth for its own domain.
