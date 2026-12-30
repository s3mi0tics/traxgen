# The third fresh reader: the fifth build

A fresh agent read the fourth build (`s61-trial-clean`) beside the first go at the fifth build (`s61-trial-5a`, commit `50c7dca`) on 2026-12-30. It was given one question: what worked before and works worse now? It was told the kinds of fault earlier rounds had found, and not what the lead thought of this build. It read only the two copies.

Its findings are below in its own order, each with the lead's answer. The rebuilt fifth copy is `s61-trial-5` at `bcf4bef`.

## Findings

1. **A helper in a worktree lost its route.** The cuts took every worktree line out of the start, and with them the only line that named ENV-6 of `knowledge/docs/s59-close-notes.md`. ENV-5 and ENV-6 hold what a helper needs: whose `traxgen` a command imports, that a worktree has no `screenshots/`, and which shell forms were refused.
   - **Taken.** One sentence with a moment now stands on the line that points at the s59 page: "Read its ENV-5 and ENV-6 before you work in a git worktree, or brief a helper agent that will." One line of housekeeping stays: remove a helper's worktree once its branch is committed.
   - **A correction to what the lead told Colby.** The lead said the out-of-date gotcha loaded while its correction did not. A line in view did say that ENV-6 corrects it. Only the correction itself was out of view.

2. **Moved text lost its script guard.** `plan.md` and `environment.md` are in `task_check`'s close-only list. The pages their text moved to are not, so a task that declares a page could edit Phase 1's definition.
   - **Not repaired in the copy.** It is a code change and belongs to the landing. The list of pages to add grows by `accounts.md` and `docs/plan-items-s61.md`.

3. **The render door has no route.** The cut container note was the only line that named `.devcontainer/README.md`, the door script and the second checkout. Other lines still say "the container" and "the render door".
   - **Taken, in another form.** Colby said on 2026-12-30 that he no longer needs the container. One line now says so, and says where the why (D090, D091) and the how (`.devcontainer/README.md`) are kept. Retiring the container for good is a plan item of its own.

4. **`accounts.md` said "moved word for word" while two bullets were dropped.** The `night_tokens` one is harmless. "Open at s58's close" was the only copy of the `/login` fix. And the pointer named no moment for the bullet about an exported key.
   - **Taken.** The login bullet now moves with the rest. The page's header says which bullet was cut and why, and that the login bullet was settled on 2026-12-30. The pointer and the page gain a moment: before a key or token is exported for Claude, or Claude is run headless.

5. **A cut sentence is still cited.** Allostatik's `routines/first-run.md` says the scaffolding stays "per its own header". The header sentence was cut (T1).
   - **Taken.** T1 is out of the build. The *Essentials bundle* section's two paragraphs stay cut; the real bundle is in `project-instructions.md`.

6. **Nothing at the start names `AGENTS.md` any more.** The cut section of `CLAUDE.md` was the only line that did, and `AGENTS.md` keeps its half.
   - **Taken.** D3 is out of the build.

7. **Small.**
   - The pointer still says "before you name, deliver or commit one", and the page no longer held the commit rule. **Taken:** S8 is out of the build. The page is not loaded at the start, so that cut saved nothing there.
   - "Three pages hold the rest of this file" was four. **Taken:** it says four, with a fourth bullet, and the pages' lists of each other name `accounts.md`.
   - `s59-close-notes.md` says worktrees are ignored only by `.git/info/exclude`. With the new `.gitignore` line that is no longer true. **Left for the landing**, in the same task as the `.gitignore` line.
   - "Remove them (`git worktree remove`)" had no standing copy. **Taken**, with finding 1.
   - `gh` "authenticated over SSH" has no standing copy. **Left cut.** It is Colby's to say yes or no to, by name (D6).

## Readers with nothing worse

Cowork: nothing. The claude.ai chat: nothing on the bundle in `project-instructions.md`; on the deployed field's older list, Phase 1's clauses and the plan's upkeep rules now fall outside the paste, which the proposed field text already covers.

## Checked by the reader and found harmless

The `.gitignore` line (`task_check` lists untracked files with `--exclude-standard`); the agent-shells gotcha (ENV-6 calls it out of date); the `deliver --help` text and the tolerance docstrings; the `night_tokens` flag; the monthly duplicate; the plan's *Session log* and *Cross-references*; *Related files*; the other Part 2 openings; the Playwright clause; `ctree`; Hammerspoon. Phase 1, the corpus, the plan's upkeep section and four account bullets match line for line. `check-entries.sh stamps` passes on both copies.

## What this cost and bought

One agent, about ten minutes. Of 23 cuts it sent three back and changed three more. Every one of those had passed the line check, and none is touched by a test situation.
