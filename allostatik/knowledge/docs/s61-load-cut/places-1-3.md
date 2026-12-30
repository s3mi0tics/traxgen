# Places 1 to 3, asked rule by rule

Built by `places_report.py` from the fourth-build copy (s61-t2). Every quote below was taken from the copy's file by the script, so the words are the file's own.

**Nothing here is tested and nothing is changed.** s61-t1 put almost every part in the fourth place (a page behind a pointer). This page asks the first three places of what stayed in view: can it be cut, can the tool refuse the wrong move, can a script do it. Each answer is a candidate from reading. A cut goes only on Colby's yes to that one, by name. s61-t3 took a second look at each one, and its verdict stands under each candidate; `fifth-build.md` lists what the fifth copy does.

## The size of it

- The five start files on the copy, as loaded: 67,816 bytes.
- Of that, Allostatik's stamped text (Part 1 and `CLAUDE.md`'s block): 25,016 bytes. Not this project's to cut.
- This project's own text in view: 42,800 bytes.

| Group | Candidates | Bytes that could leave the start |
|---|---|---|
| The job is already done elsewhere, and the words stayed | 8 | 1,380 |
| Cut: written for whoever sets a project up | 8 | 2,765 |
| Cut: said twice, or its moment is not the start | 8 | 2,387 |
| Cut: the story inside a rule that stays | 4 | 900 |
| Only on your word: may be out of date | 4 | 975 |
| Fire: the tool refuses the wrong move | 3 | 0 |
| Run: a script does it and reports back | 5 | 1,089 |
| Moves the first pass missed (place 4) | 6 | 5,194 |
| **All groups** | **46** | **14,249** |

That is 14,249 of 42,800 bytes, about 33% of this project's own text in view. The last row counts each byte once: two candidates (S2 and Q2) sit inside a third (M2), so the rows above add up to a little more. A candidate is left out of the totals when its words would stay (a hook that backs a rule), when it is not loaded at the start, or when it is a question about text another candidate already counts. The one script that replaces text in view (R1) is counted in full, though one line would stay behind.


## The job is already done elsewhere, and the words stayed

Each line below says something a script, git or a later fix has made untrue or unneeded. I checked each against the code or the file it names.


### S1. The `night_tokens` flag, in the plan

- **File:** `allostatik/plan.md`
- **Size:** 170 bytes
- **Why:** The script already picks the Max account's folder by itself. `default_project_dir` reads `$CLAUDE_CONFIG_DIR` (`scripts/night_tokens.py`, lines 38 to 44, s59), and this session's shell has it set to the `.claude-max` folder. From a plain terminal, where that variable is not set, the script still reads the old account's folder; the accounts page says so in its header.
- **Second look (s61-t3):** cut in the fifth build.
- **What does its job afterwards:** The script, inside a `claude-max` session; the accounts page's header for a plain terminal.
- **Its words:**

````text
- `scripts/night_tokens.py` defaults to `~/.claude/projects/...`; on the Max account pass `--project-dir ~/.claude-max/projects/-Users-colbykauk-Claude-Projects-traxgen`.
````


### S2. The `night_tokens` flag, in the environment file

- **File:** `allostatik/knowledge/environment.md`
- **Size:** 162 bytes
- **Why:** The same fact as S1, said a second time.
- **Second look (s61-t3):** cut in the fifth build.
- **What does its job afterwards:** The script.
- **Its words:**

````text
  - `scripts.night_tokens` needs `--project-dir ~/.claude-max/projects/-Users-colbykauk-Claude-Projects-traxgen` on the new account (plan.md, *Named, not fixed*).
````


### S3. The frame-stability docstrings

- **File:** `allostatik/plan.md`
- **Size:** 93 bytes
- **Why:** s59-t15 fixed them (commit `20c6dc1`). The one "unmeasured" left in the file, at line 246, is about how many quiet pairs the wait needs, not about the tolerance.
- **Second look (s61-t3):** cut in the fifth build.
- **What does its job afterwards:** Nothing is needed.
- **Its words:**

````text
- `tests/test_frame_stability.py`'s docstrings still call the tolerance unmeasured (s58-t12).
````


### S4. The `deliver --help` text for `--levels`

- **File:** `allostatik/plan.md`
- **Size:** 139 bytes
- **Why:** s59-t15 fixed this too. The help now reads "handed out verified, or unverified valid when the trail reader cannot tell" (`scripts/deliver.py`, line 640).
- **Second look (s61-t3):** cut in the fifth build.
- **What does its job afterwards:** Nothing is needed.
- **Its words:**

````text
- `deliver --help` still says `--levels` courses go out only when finished by trail (s58-t35); under D134 they can go out unverified valid.
````


### S5. "The next trims are..."

- **File:** `allostatik/plan.md`
- **Size:** 178 bytes
- **Why:** It names the cut this session tested. Once rows C to I land, it is done.
- **Second look (s61-t3):** cut in the fifth build.
- **What does its job afterwards:** s61's log entry.
- **Its words:**

````text
s58's close moved this file's old order lines (s40 to s57) to `log.md`'s s58 entry; the next trims are `environment.md`'s dated tool lists and `workflow.md` Part 2's dated notes.
````


### S6. The gotcha about agent shells

- **File:** `allostatik/knowledge/environment.md`
- **Size:** 310 bytes
- **Why:** `knowledge/docs/s59-close-notes.md`, ENV-6, says this gotcha is out of date: joined commands, pipes, redirects and heredocs ran in seven s59 tasks, and only a `cd ... &&` chain was refused, once. The line in view still says the opposite, and the note that corrects it is not loaded.
- **Second look (s61-t3):** cut in the fifth build. The fresh reader found the cut took away the only line that named ENV-6, which a helper in a worktree needs. The second build puts one sentence with a moment in its place.
- **What does its job afterwards:** ENV-6. If you want one line in view, it should be the corrected one.
- **Its words:**

````text
- **Agent worktrees refuse compound shell commands** (s57, in most task reports): heredocs that write a file and run it, `cd ... && ...`, `time` wrappers and shell-variable paths come back "too complex to verify". Write the file with the Write or Edit tool, then run it in its own Bash call, paths spelled out.
````


### S7. Agent worktrees and `task_check`

- **File:** `allostatik/knowledge/environment.md`
- **Size:** 328 bytes
- **Why:** Git can do this by itself with one line, `.claude/worktrees/`, in the committed `.gitignore`. Today that line sits only in this checkout's `.git/info/exclude`, which a new clone does not get, so the rule has to be remembered. (This is a "fire": the tool does it.)
- **Second look (s61-t3):** cut in the fifth build. One short line stays in its place: remove a helper's worktree once its branch is committed.
- **What does its job afterwards:** `.gitignore`. "Remove them once their branches are committed" is housekeeping the ignore line does not do; it could stay as one short line.
- **Its words:**

````text
- Agents in worktrees: add `.claude/worktrees/` to `.git/info/exclude` so `task_check` ignores them.
- Workflow and `isolation: worktree` agents put their worktrees under `.claude/worktrees/` inside the repo, where `task_check` counts them as changed files. Remove them (`git worktree remove`) once their branches are committed.
````


### S8. "Handoff files stay local" (on the close page, not in view)

- **File:** `allostatik/knowledge/close-additions.md`
- **Size:** 212 bytes (not counted in the totals)
- **Why:** `.gitignore` line 61 already ignores `Claude outputs/`, so git will not add a handoff unless forced.
- **Second look (s61-t3):** left as it is. The fresh reader found the pointer in view still says "before you name, deliver or commit one". The page is not loaded at the start, so this cut saved nothing there.
- **What does its job afterwards:** `.gitignore`.
- **Its words:**

````text
**Handoff files stay local.** They are artifacts, not canonical state — nothing in a handoff is the source of truth for anything, so a committed handoff goes stale the moment `plan.md` moves. Don't commit them.
````


## Cut: written for whoever sets a project up

This text came with the template. It tells the person filling in a section what belongs there. A session reads it at every start and does nothing with it. **Not checked:** whether an Allostatik upgrade expects this text to be there. Part 2 is outside the stamped region (the stamp ends at line 111), so the text is this project's, but ask Allostatik before it goes.


### T1. Part 2's opening sentence

- **File:** `allostatik/workflow.md`
- **Size:** 197 bytes
- **Why:** Addressed to the person setting the project up.
- **Second look (s61-t3):** left as it is. The fresh reader found that Allostatik's own `routines/first-run.md` cites this sentence ("per its own header").
- **What does its job afterwards:** Nothing.
- **Its words:**

````text
Fill these in for your project. Keep the `<TOKEN>` placeholders and commented scaffolding even after you fill a section in — they show the next adopter (and your next project) what belongs there.
````


### T2. *Canonical files*: both paragraphs

- **File:** `allostatik/workflow.md`
- **Size:** 459 bytes
- **Why:** The section declares nothing for traxgen. Both paragraphs say what one could declare.
- **Second look (s61-t3):** cut in the fifth build. The upgrade contract writes only inside the stamped regions, and `routines/about.md` says the Part 2 sections are the project's. The headings and the template's comments stay.
- **What does its job afterwards:** Nothing; Part 1's close names the files.
- **Its words:**

````text
The close's *update canonical state* step (Part 1) routes each kind of change to the file that owns it. The universal four — `plan.md`, `decisions.md`, `observations.md`, `vision.md` — are named in that step; don't restate them here.

Use this section to declare anything *project-specific* about that roster: extra files this project treats as canonical state, or a note if you've dropped or renamed one of the four (a drop is a `decisions.md` skip row).
````


### T3. *Drift-check surfaces*: "Add a row..."

- **File:** `allostatik/workflow.md`
- **Size:** 351 bytes
- **Why:** It says how to add rows. The rows themselves stay.
- **Second look (s61-t3):** cut in the fifth build. The upgrade contract writes only inside the stamped regions, and `routines/about.md` says the Part 2 sections are the project's. The headings and the template's comments stay.
- **What does its job afterwards:** The two tables.
- **Its words:**

````text
Add a row for any other surface where a canonical file is deployed and could drift. **A surface can appear more than once** — if you merge layers into a single deployed field (e.g. L3 environment into Custom Instructions alongside L1), list each canonical file as its own row pointing at that shared surface, so the drift-check compares all of them:
````


### T4. *Closing-protocol additions*: the opening paragraph

- **File:** `allostatik/workflow.md`
- **Size:** 305 bytes
- **Why:** It says what to list in the section.
- **Second look (s61-t3):** cut in the fifth build. The upgrade contract writes only inside the stamped regions, and `routines/about.md` says the Part 2 sections are the project's. The headings and the template's comments stay.
- **What does its job afterwards:** The pointer to the close page, which stays.
- **Its words:**

````text
The universal close (Part 1) runs the standard steps — from the reflective pass through committing and naming the session. List here any close steps that exist **only for this project**; they run in addition to those, not instead of them. (To turn *off* a universal step, use a `decisions.md` skip row.)
````


### T5. *Handoff conventions*: the opening paragraph

- **File:** `allostatik/workflow.md`
- **Size:** 285 bytes
- **Why:** It says what to add in the section.
- **Second look (s61-t3):** cut in the fifth build. The upgrade contract writes only inside the stamped regions, and `routines/about.md` says the Part 2 sections are the project's. The headings and the template's comments stay.
- **What does its job afterwards:** The pointer to the close page, which stays.
- **Its words:**

````text
The *Writing the handoff* routine (Part 1) holds the universal shape — next-session goals, required reading, a pointer to the close routine, blocking carries up top, and sizing the handoff to how mature your layers are. Add here any conventions specific to *this* project's handoffs.
````


### T6. *Essentials bundle (optional)*: both paragraphs

- **File:** `allostatik/workflow.md`
- **Size:** 519 bytes
- **Why:** It says Claude Code does not need the section, and to leave the template as it is. The real bundle is in `project-instructions.md`.
- **Second look (s61-t3):** cut in the fifth build. The upgrade contract writes only inside the stamped regions, and `routines/about.md` says the Part 2 sections are the project's. The headings and the template's comments stay.
- **What does its job afterwards:** The bundle in `project-instructions.md`.
- **Its words:**

````text
Paste-loaded setups — where Claude can't read your files directly and you paste them in at session start — need a quick way to gather the canonical files into one paste. This section holds that command. **Direct-read setups (MCP, Cursor, Claude Code) don't need it** — leave the template below as-is.

If you do need it, the command concatenates your canonical files and pipes the result to the clipboard. The clipboard pipe differs by OS, so all three variants are inlined below — pick the one for your system.
````


### T7. *Working notes*: the opening paragraph

- **File:** `allostatik/workflow.md`
- **Size:** 272 bytes
- **Why:** It says what kind of note goes in the section.
- **Second look (s61-t3):** cut in the fifth build. The upgrade contract writes only inside the stamped regions, and `routines/about.md` says the Part 2 sections are the project's. The headings and the template's comments stay.
- **What does its job afterwards:** Nothing.
- **Its words:**

````text
Operational notes specific to how work runs in this project — conventions, quirks, and gotchas Claude should know while working. This is the *operational* half of the project's notes; identity, purpose, mode, and domain context live in `project-instructions.md` instead.
````


### T8. *Related files*

- **File:** `allostatik/workflow.md`
- **Size:** 377 bytes
- **Why:** A list of files. Two of them, `decisions.md` and `observations.md`, no longer exist here: the record is in folders.
- **Second look (s61-t3):** cut in the fifth build. The upgrade contract writes only inside the stamped regions, and `routines/about.md` says the Part 2 sections are the project's. The headings and the template's comments stay.
- **What does its job afterwards:** `CLAUDE.md` and Part 1 name the files a session needs.
- **Its words:**

````text
## Related files

- `global_preferences.md` (L1) — the principles the Part 1 routines operationalize.
- `project-instructions.md` — this project's identity, purpose, mode, and domain context (the counterpart to this file's working notes).
- The canonical state files — `plan.md`, `decisions.md`, `observations.md`, `vision.md` — that the close reads from and writes to.
````


## Cut: said twice, or its moment is not the start


### D1. The plan's *Living document discipline*

- **File:** `allostatik/plan.md`
- **Size:** 664 bytes
- **Why:** Its moment is the close, and `routines/close.md` step 2 already says it ("work in flight and what comes next, with no per-session status → `plan.md`"; "When `plan.md` carries finished narrative... move it out"). Loaded at every start, it did not do its job either: "Item completed? Remove it" stood above 14 finished items.
- **Second look (s61-t3):** moved in the fifth build. One clause has no other home: "naming its sequencing strategy". So it moves, word for word, to the close page, and is not cut.
- **What does its job afterwards:** `routines/close.md`, step 2, read at the close.
- **Its words:**

````text
## Living document discipline

Keep this file current at session close, as part of the close routine in `workflow.md` — that routine owns the *how*; this is just what to touch here:

- **Item completed?** Remove it from Sequenced work in flight.
- **New work surfaced?** Add it to Sequenced work, naming its sequencing strategy.
- **Session done?** Write the session's entry: a new file, `log/s<N>-outcomes.md`.

This file is **operational state** only. Don't duplicate the session log (where things stand), the decisions (locked choices) or the observations (recurring process patterns) — point at them, and let each be the source of truth for its own domain.
````


### D2. The plan's *Session log* line and *Cross-references*

- **File:** `allostatik/plan.md`
- **Size:** 975 bytes
- **Why:** A list of where files are. `CLAUDE.md`, `project-instructions.md` and Part 1 name the same files, and all of them load together with the plan.
- **Second look (s61-t3):** cut in the fifth build.
- **What does its job afterwards:** `CLAUDE.md` (the archived `docs/PLAN.md`, `vision.md`), `project-instructions.md` (`knowledge/`, `docs/refs/`), Part 1 (the record's folders).
- **Its words:**

````text
## Session log

Session log → `allostatik/log/`, one file per entry (moved out of this file s31; one file per entry since s59).

## Cross-references

- `project-instructions.md` — identity, purpose, mode, and domain context (Layer 2).
- `workflow.md` — the session routines (open, drift-check, close, capture, handoff).
- `log/` — the session log, one file per entry; the close writes one per session and the next open reads the newest.
- `decisions/` — locked choices, with the reasoning behind them, one file each.
- `observations/` — recurring process patterns, one file each; what happens to an entry later is a file in `changes/`.
- `vision.md` — the project's longer-arc direction.
- `knowledge/` — project-scope reference material (Layer 3).
- `docs/refs/` (repo) — the project's committed reference corpus, indexed by its README.
- Archived: `docs/PLAN.md` — the pre-Allostatik living document; historical detail beyond what the files above carry.
````


### D3. `CLAUDE.md`: *Why this file is thin*

- **File:** `CLAUDE.md`
- **Size:** 259 bytes
- **Why:** It explains why the file is short. No step depends on it.
- **Second look (s61-t3):** left as it is. The fresh reader found it is the only line at the start that names `AGENTS.md`, the twin of `CLAUDE.md` that Cursor reads. Without it nothing says the two go together.
- **What does its job afterwards:** Nothing.
- **Its words:**

````text
## Why this file is thin

This is one execution-surface adapter over a shared core. Claude Code auto-loads
this `CLAUDE.md`; the root `AGENTS.md` is the same pointer for Cursor and other
agents; both point at the same canonical files rather than copying them.
````


### D4. The `ctree` gotcha

- **File:** `allostatik/knowledge/environment.md`
- **Size:** 91 bytes
- **Why:** `project-instructions.md` says the same under *Other files available on request*. It is for a chat that cannot list files; Claude Code can.
- **Second look (s61-t3):** cut in the fifth build.
- **What does its job afterwards:** The line in `project-instructions.md`.
- **Its words:**

````text
- `ctree` outputs the project structure — ask for it rather than reconstructing the tree.
````


### D5. `uv run` builds a `.venv` in a fresh worktree

- **File:** `allostatik/knowledge/environment.md`
- **Size:** 101 bytes
- **Why:** The line itself says the thing is harmless.
- **Second look (s61-t3):** cut in the fifth build.
- **What does its job afterwards:** Nothing.
- **Its words:**

````text
- **`uv run` in a fresh worktree builds its own `.venv` there first** (gitignored, harmless; s57-t2).
````


### D6. `gh` is installed

- **File:** `allostatik/knowledge/environment.md`
- **Size:** 140 bytes
- **Why:** A session can find `gh` with one command at the moment it wants it. Small.
- **Second look (s61-t3):** cut in the fifth build.
- **What does its job afterwards:** Nothing.
- **Its words:**

````text
- `gh` CLI is installed and authenticated over SSH — GitHub operations (PRs, issues, releases) can go through `gh` rather than the web UI.
````


### D7. Hammerspoon is installed

- **File:** `allostatik/knowledge/environment.md`
- **Size:** 94 bytes
- **Why:** "If a workflow ever wants it" names no moment. Small.
- **Second look (s61-t3):** cut in the fifth build.
- **What does its job afterwards:** Nothing.
- **Its words:**

````text
- Hammerspoon is installed, so macOS-side automation is available if a workflow ever wants it.
````


### D8. The plan's first "monthly" line

- **File:** `allostatik/plan.md`
- **Size:** 63 bytes
- **Why:** The last line of the same list says it again, with the version.
- **Second look (s61-t3):** cut in the fifth build.
- **What does its job afterwards:** The line that starts "Monthly → check Allostatik's `CHANGELOG.md`".
- **Its words:**

````text
- monthly → check the tool's CHANGELOG.md for a newer release
````


## Cut: the story inside a rule that stays

The rule stays in view. The part quoted here tells how the rule came about. **Not checked:** that the record holds each story. Where it does not, this is a move to the rule's page, not a cut.


### H1. First Cowork note: how the rule came about

- **File:** `allostatik/workflow.md`
- **Size:** 345 bytes
- **Why:** The rule before it ("D058 forbids every `git` command from the bridge VM, reads included") and the check after it both stay. Taking this out needs one comma turned into a full stop.
- **Second look (s61-t3):** left as it is. On a second look this is the part that says why the rule is in view ("step 1 runs before step 4"). The playbook asks a copy kept on purpose to say so.
- **What does its job afterwards:** The rule's own sentences, which stay.
- **Its words:**

````text
 and the s32 open broke it seven times before the record had been read -- the capability check ran first, and the rule lived in a file the open had not reached yet. With the record now loaded through the index at step 4 (step 3 until v0.3.14, s52), D058's title is one grep away, but the ordering hazard is structural: step 1 runs before step 4.
````


### H2. Second Cowork note: how the rule came about

- **File:** `allostatik/workflow.md`
- **Size:** 276 bytes
- **Why:** It also names `environment.md` for a note that the move puts in `other-surfaces.md`.
- **Second look (s61-t3):** left as it is. The same: "This line exists so the rule sits in the file the open does load" is the marker the playbook asks for.
- **What does its job afterwards:** The rule's own sentences, which stay.
- **Its words:**

````text
`environment.md`'s fifth-bridge note measured that in s28; s33 paid it on its first `Read` of `graph.py`, because that note lives in a file the open does not require. This line exists so the rule sits in the file the open *does* load, the same reason the D058 note above does.
````


### H3. Personal-layer note: the time it was broken

- **File:** `allostatik/workflow.md`
- **Size:** 120 bytes
- **Second look (s61-t3):** left as it is. The record does not hold this story, and it is 121 bytes.
- **What does its job afterwards:** The rule and its test, which stay.
- **Its words:**

````text
A claude.ai cloud chat broke this once in 2026-10, when Colby changed line 5 of `~/.claude/CLAUDE.md` at its suggestion.
````


### H4. Session naming: the back-numbering

- **File:** `allostatik/workflow.md`
- **Size:** 159 bytes
- **Why:** `ledger.sh next` prints the session's number, so nobody has to work it out.
- **Second look (s61-t3):** left as it is. The record does not hold this story. "Sessions number cumulatively" is also a rule, not only a story.
- **What does its job afterwards:** `ledger.sh next`.
- **Its words:**

````text
Sessions number cumulatively across this project's conversations — Colby back-numbered every prior conversation on 2026-08-11, making that day's session s20.
````


## Only on your word: may be out of date

I cannot tell from here whether these still hold. Each is a question for you.


### Q1. The Playwright note: one clause

- **File:** `allostatik/project-instructions.md`
- **Size:** 66 bytes
- **Why:** Colby, 2026-12-30: "Im not in the course anymore. but you can still take playwrights concepts". So this clause goes, and the rest of the note stays as it is, with the sentence that says its concepts are fair game.
- **Second look (s61-t3):** trimmed in the fifth build.
- **What does its job afterwards:** The rest of the note.
- **Its words:**

````text
Being mid-course is not a reason to reach for browser automation: 
````


### Q2. "Open at s58's close"

- **File:** `allostatik/knowledge/environment.md`
- **Size:** 279 bytes
- **Why:** This session runs from the Max folder with pstack loaded, so the plugin half is settled. Colby, 2026-12-30: "I am signed into the max account on this session"; his `/status` showed a Claude Max login.
- **Second look (s61-t3):** moved in the fifth build. Moved with the accounts note, not cut: the fresh reader found it is the only copy of the `/login` fix, which matters again when the Max month ends (2027-01-13).
- **What does its job afterwards:** Nothing is needed.
- **Its words:**

````text
  - **Open at s58's close:** the `claude-max` folder was still signed in with the old email, because `/login`'s browser page used the browser's own claude.ai account; the fix is `/login` with the link pasted into a private window. pstack's plugin install there was not confirmed.
````


### Q3. "The work now runs in a container"

- **File:** `allostatik/knowledge/environment.md`
- **Size:** 630 bytes
- **Why:** The same file says further down that Claude Code on this Mac renders in-session (s41). Colby, 2026-12-30: "I don think I need the container anymore. too complicated to try and run the emulator". Retiring it for good is more than this note: decisions D090 and D091, `.devcontainer/`, `scripts/render_door.py`, three deny rules and two folders on the Mac. That is a plan item of its own.
- **Second look (s61-t3):** trimmed in the fifth build. Replaced by one line that says the container is no longer used and where its why and how are kept. The fresh reader found other lines still name "the container" and "the render door".
- **What does its job afterwards:** D090 and D091 hold the why; `.devcontainer/README.md` holds the how.
- **Its words:**

````text
- **The work now runs in a container, and renders cross a drop folder.** `.devcontainer/` (D091) and `scripts/render_door.py` (D090); the how-to-run is `.devcontainer/README.md`. The Mac needs `~/traxgen-door` and a second checkout at `~/Claude/Projects/traxgen-render` that only a human updates, and the watcher runs there in its own terminal. Build notes that cost time to learn: the devcontainers Ubuntu base image carries **no Node**, and `@anthropic-ai/claude-code` declares `engines.node >= 22.0.0` while Ubuntu 24.04's own repo has 18 -- so Node comes from NodeSource and each layer prints the version of what it installed.
````


### Q4. The two long Cowork notes

- **File:** `allostatik/workflow.md`
- **Size:** 1,602 bytes (not counted in the totals)
- **Why:** No log entry after s39's (2026-10) mentions Cowork. Do you still open traxgen there? They are in view because a pointer comes too late on Cowork. If Cowork is no longer used, they could go behind the one line that already points at `other-surfaces.md`.
- **Second look (s61-t3):** left as it is. Colby, 2026-12-30: "I will likely not open traxgen in cowork anymore but I still want that option." Both notes stay in view.
- **What does its job afterwards:** `other-surfaces.md`, and the one line that points at it.
- **Its words:**

````text
- **On Cowork, the open's capability check is a file listing, never `git status`.** D058 forbids every `git` command from the bridge VM, reads included, and the s32 open broke it seven times before the record had been read -- the capability check ran first, and the rule lived in a file the open had not reached yet. With the record now loaded through the index at step 4 (step 3 until v0.3.14, s52), D058's title is one grep away, but the ordering hazard is structural: step 1 runs before step 4. Open step 3, *Start clean*, runs `session-check.sh open`, which runs `state-check.sh`; both are git: on Cowork it is a `STEP-BLOCKED` line, never a run. So the check on this surface is `ls "$HOME/mnt/traxgen/allostatik"`, and git state comes from a command handed to the Mac (or a cloud clone of origin for reads). *Test (state):* no `git` in the session's `device_bash` calls; `.git/index.lock` absent on the Mac at close. (Added 2026-09-02, s32.)
````

````text
- **On Cowork, read the cloud clone with `sed`/`grep` through Bash, never the `Read` tool.** The `Read` tool injects `CLAUDE.md` and its `@`-imports -- the whole canonical set, ~150KB -- into context on its first use inside the clone, and re-reads it every turn after. `environment.md`'s fifth-bridge note measured that in s28; s33 paid it on its first `Read` of `graph.py`, because that note lives in a file the open does not require. This line exists so the rule sits in the file the open *does* load, the same reason the D058 note above does. *Test (state):* no `Read` call on a path under the clone in the session's transcript. (Added 2026-09-09, s33.)
````


## Fire: the tool refuses the wrong move

These save few bytes. What they buy is a rule that holds without being remembered. The playbook warns about hooks made in a hurry, so each would be tried in a throwaway copy first.


### F1. A hook that refuses an edit no open task covers

- **File:** `allostatik/workflow.md`
- **Size:** 208 bytes (not counted in the totals)
- **Why:** The hook would run before each edit, read the ledger, and refuse a file outside every open task's scope, and a close-only file outside a close. Its message would name the rule and the page. It has to let through the ledger, the task reports, files outside the repo and the close's own writes. It does not see a file written by a shell command, and a helper in a worktree reads that worktree's ledger. `task_check` already catches the same faults afterwards, at the task's close; the hook would catch them before.
- **Second look (s61-t3):** not in the fifth build. A task of its own, tried in a throwaway copy first.
- **What does its job afterwards:** The words stay. The hook backs them.
- **Its words:**

````text
Nothing is edited until the task's `TASK-OPEN` line is in the ledger and committed. Only the session close writes `plan.md`, the record's four folders, `knowledge/environment.md` and `knowledge/resources.md`.
````


### F2. Deny rules for the personal layer

- **File:** `allostatik/workflow.md`
- **Size:** 81 bytes (not counted in the totals)
- **Why:** Three `Edit(...)` deny lines in `.claude/settings.json`. **Not checked:** whether a deny on `~/.claude/` also covers an edit made through the `~/.claude-max` links. It must not block this project's own memory notes, which sit under `~/.claude-max/projects/`. It would not stop a shell command, and it cannot stop a chat from suggesting the edit to you, which is how the rule was broken. I would not build this one.
- **Second look (s61-t3):** left as it is. Not worth building: it does not reach the way the rule was broken.
- **What does its job afterwards:** The words stay.
- **Its words:**

````text
Never edit them from here, even for a one-line change and even with write access.
````


### F3. The three render-door deny rules that never match

- **File:** `allostatik/plan.md`
- **Size:** 250 bytes (not counted in the totals)
- **Why:** Already in the plan. These are a "fire" that does not fire: Claude Code checks `Edit(...)`, not `Write(...)`. The repair is three words in the settings file.
- **Second look (s61-t3):** not in the fifth build. With the container retired, the three rules can simply go. Colby's call.
- **What does its job afterwards:** Your call, as the plan says.
- **Its words:**

````text
- `.claude/settings.json`'s three `Write(/traxgen-door/...)` deny rules never match: Claude Code enforces `Edit(...)` for file writes (its `/status` diagnostics, 2026-12-15). They guard the render door (D090, D091), so the fix is Colby's call (#109).
````


## Run: a script does it and reports back


### R1. One script for the paste bundle

- **File:** `allostatik/project-instructions.md`
- **Size:** 848 bytes
- **Why:** The list of files to paste lives in two places, here and in the claude.ai field, and the two have drifted ("The deployed field's copy of this list is behind as of s60"). A script would hold the list once. Each place keeps one line that runs it. The claude.ai field cannot open a file, but it only has to tell you which command to run.
- **Second look (s61-t3):** not in the fifth build. A task of its own.
- **What does its job afterwards:** The script, and one line in each place.
- **Its words:**

````text
{
  cd /Users/colbykauk/Claude/Projects/traxgen && \
  for f in \
    allostatik/project-instructions.md \
    allostatik/plan.md \
    allostatik/workflow.md \
    allostatik/routines/close.md \
    allostatik/routines/stamps.md \
    allostatik/knowledge/docs/plan-items-s61.md \
    allostatik/knowledge/panel.md \
    allostatik/knowledge/task-routine.md \
    allostatik/knowledge/close-additions.md \
    allostatik/knowledge/drift-surfaces.md \
    allostatik/vision.md \
    allostatik/session-ledger.md ; do
    echo "===== FILE: $f ====="
    cat "$f"
    echo ""
  done
  echo "===== the record index, built; to read an entry, ask for it by its folder and name ====="
  sh allostatik/scripts/build-index.sh
  echo "===== the newest log entry ====="
  cat "$(ls allostatik/log/s*-outcomes.md | sort -V | tail -n 1)"
} 2>&1 | tee >(pbcopy)
````


### R2. A script that compares a claude.ai field with its saved copy

- **File:** `allostatik/knowledge/drift-surfaces.md`
- **Size:** 3,083 bytes (not counted in the totals)
- **Why:** You copy the field in the browser, and the session runs a script that reads the clipboard and compares it with the file under `allostatik/deployed/`, ignoring whitespace. Drift-check 1 has been "un-runnable" on Claude Code at every open, and the instructions field has been known wrong since 2026-12-21. Nothing leaves the start; most of this page's how-to would go.
- **Second look (s61-t3):** not in the fifth build. A task of its own.
- **What does its job afterwards:** The script.
- **Its words:** the whole page; see the file.

### R3. A script that prints the handoff's exact forms

- **File:** `allostatik/knowledge/close-additions.md`
- **Size:** 2,087 bytes (not counted in the totals)
- **Why:** Three conventions are exact forms: the file name and title, the commit command, and the closing lines. The commit command was written wrong once (s52) and fixed (s54). A script would print all three with the session number from the ledger, and the `/rename` line you asked for on 2026-12-30. Nothing leaves the start; the close page gets shorter.
- **Second look (s61-t3):** not in the fifth build. A task of its own.
- **What does its job afterwards:** The script.
- **Its words:**

````text
**Name it for the transition, not the date: `traxgen-handoff-<YYYY-MM-DD>-s<N>-to-s<N+1>.md`, titled `traxgen handoff — <YYYY-MM-DD> (s<N> → s<N+1>)`.** A handoff is the message *from* the session that ended *to* the one that starts, and the old date-only name read as a document about the closing session instead. It also disambiguates same-date closes, which the date-only form could not — s24 and s25 both closed on 2026-08-24 and the second needed an ad-hoc suffix. (Declared by Colby 2026-08-24, s25.)
````

````text
**On Claude Code, the handoff ends with what to type, last in the message.** The file is still written to `Claude outputs/` as before. The close's final message then ends with: (1) `/clear`, which starts a fresh conversation in the same terminal; (2) the kickoff line to paste, in a code block: `s<N+1> kickoff. Run the session open. The handoff is Claude outputs/<file>.`; (3) Part 1's close step 8 line, *"This session is closed."*, on its own as the very last line. The two rules stack rather than compete: what to type comes just above the line that says the close ran (s52, v0.3.14). The new session reads the handoff itself, so nothing else is pasted. `/clear` rather than `/exit`: both give the open a clean start, and `/clear` does it without relaunching. A `SessionStart` hook could run the open with nothing pasted; it waits until a kickoff is ever missed. (Colby, 2026-11-02, after s46.) *Test (output):* the close's last lines are `/clear`, a kickoff line naming an existing handoff file, and "This session is closed."
````

````text
**The handoff names its commit with this command, run after the push** (Part 1, *What every handoff carries*, v0.3.14): `git -C ~/Claude/Projects/traxgen rev-parse --short HEAD && git -C ~/Claude/Projects/traxgen rev-parse --short origin/main` (`--short` takes one name, so the s52 form failed with "Needed a single revision"; fixed s54). Two equal hashes are the pushed state; the handoff names that hash, and the next open checks it first. When Colby pushes, the hash comes from his pasted push output, per *Closing-protocol additions*. (s52.)
````


### R4. `task_check` names the affected tests

- **File:** `allostatik/knowledge/environment.md`
- **Size:** 241 bytes
- **Why:** "Run it before calling a change done" is a thing to remember. `task_check` runs at every task's close, and could print the affected tests there.
- **Second look (s61-t3):** not in the fifth build. A task of its own.
- **What does its job afterwards:** `task_check`'s output, plus the limit about modules run by name.
- **Its words:**

````text
- `uv run python -m scripts.affected_tests [--base REF] [--run]`: the tests of every file that imports what changed; run it before calling a change done (s58-t39). It does not see a module run by name in a subprocess (`python -m scripts.x`).
````


### R5. "Monthly" is not an event a session can see

- **File:** `allostatik/plan.md`
- **Size:** 200 bytes (not counted in the totals)
- **Why:** A session has no clock, so nothing tells it a month has gone by. A script at the open could compare the installed version with the newest release and print one line. It needs the network.
- **Second look (s61-t3):** not in the fifth build. A task of its own.
- **What does its job afterwards:** The script's line at the open.
- **Its words:**

````text
- Monthly → check Allostatik's `CHANGELOG.md` for a release newer than v0.6.0 (was v0.5.0 until s60; an upgrade is the `UPGRADING.md` walk under Part 1's *Upgrade contract* (placed 2026-08-27, s29).
````


## Moves the first pass missed (place 4)

Not places 1 to 3. Going rule by rule turned up parts that have a clear moment and were never put in a row. Each would move word for word, like rows A to I.


### M1. The plan's Phase 1 definition and its closing notes

- **File:** `allostatik/plan.md`
- **Size:** 1,878 bytes
- **Why:** Phase 1 closed in s32. Moment: a question about Phase 1 or what "done" meant.
- **Second look (s61-t3):** moved in the fifth build.
- **What does its job afterwards:** `knowledge/docs/plan-items-s61.md`, and one line that says Phase 1 is closed.
- **Its words:**

````text
`python -m traxgen generate --set vertical-starter` produces a `.course` binary that: (1) is accepted by the share-code upload endpoint, (2) loads in the official app via that code without errors, (3) uses only PRO Vertical Starter-Set (26832) pieces, (4) has a valid ball path from a starter to a goal, (5) fits on the set's 4 baseplates. Phase 1 closure is measured against this.

**Explicit v1 non-goals:** interesting tracks, variety, physics simulation, aesthetics, race mode, perpetual mode. Phase 1 proves the pipeline works end-to-end — nothing more.

**PHASE 1 CLOSED 2026-09-07 (s32).** On the command as written: `python -m traxgen generate --set vertical-starter` -> 177 bytes -> upload endpoint -> `KN6F459ZR3` -> rendered `active` by `render_course.py --fresh` on a cold boot with the main menu recognised before the first tap. Clauses (1)-(5) measured; (3) and (5) are true of `generate_minimal()` by construction. Closed rather than the DoD amended, per D070: moving the finish line to match a queue just shown to be pointed elsewhere would be the drift. **Phase 2's target is the generator** -- see Sequenced work.

**s42 (2026-10-22): clause (4) measured.** `KN6F459ZR3` finished by the app's finish burst, live by link (peak 1,115 vs threshold 30; s42-t5, D093). The closure stands on a measurement now, not on the play button.

**s41 (2026-10-08 to 18): by eye, `KN6F459ZR3`'s trail runs from the launch pad onto its goal rail and stops on it** (s41-t1). A read of one frame, not the check; clause (4) stays unmeasured until item 19's detector says so.

**s40 (2026-10-08): clause (4) was never measured.** It was read from the play button's triangle, which checks placement, not the path (*What is true now*). The closure stands until item 19's finish check runs on `KN6F459ZR3`; a reading that was never about the path is not grounds to reopen it either.
````


### M2. Two Claude accounts on this Mac

- **File:** `allostatik/knowledge/environment.md`
- **Size:** 1,997 bytes
- **Why:** Moment: a question about a login, an account, a usage limit or the settings folders. Its last bullet, on the 5-hour window, may deserve one line in view.
- **Second look (s61-t3):** moved in the fifth build. Its last bullet, on usage limits, stays in view word for word.
- **What does its job afterwards:** A page of its own, or `other-surfaces.md`.
- **Its words:**

````text
- **Two Claude accounts on this Mac, one per terminal (s58).** traxgen moves to a second account (Claude Max) from s59.
  - `claude-max` is an alias in `~/.zshrc`, `CLAUDE_CONFIG_DIR=$HOME/.claude-max claude`; plain `claude` stays on the old account (Ultra). Each settings folder keeps its own login, conversation records, prompt history and plugins; `/status` shows which account a terminal is on.
  - In `~/.claude-max`, `settings.json` and `CLAUDE.md` are symlinks to `~/.claude`'s, so there is one copy, tracked in `~/.claude`'s git. `ls -l ~/.claude-max/settings.json` must still show `->`: a save that replaces the file would quietly turn the link into a copy. The old one-line settings file is kept as `settings.json.bak-s58`.
  - Claude's auto-memory notes for traxgen were copied to `~/.claude-max/projects/-Users-colbykauk-Claude-Projects-traxgen/memory/`, so the two copies drift from here. The old account's conversation records (traxgen back to 2026-11-24, about 500 MB) stay in `~/.claude/projects/`, kept by `cleanupPeriodDays` 36500, which the linked settings give the new account too.
  - `scripts.night_tokens` needs `--project-dir ~/.claude-max/projects/-Users-colbykauk-Claude-Projects-traxgen` on the new account (plan.md, *Named, not fixed*).
  - An exported `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN` would override both logins; neither is set (checked 2026-12-15).
  - **Open at s58's close:** the `claude-max` folder was still signed in with the old email, because `/login`'s browser page used the browser's own claude.ai account; the fix is `/login` with the link pasted into a private window. pstack's plugin install there was not confirmed.
  - Max usage: a 5-hour window from the first message, and a weekly limit, both shared with claude.ai and counting subagents; `/usage` shows them. Every turn re-sends the whole conversation, so `/clear` between unrelated pieces of work, and pick the model at a session's start (switching mid-session re-reads it uncached).
````


### M3. The course corpus

- **File:** `allostatik/knowledge/environment.md`
- **Size:** 804 bytes
- **Why:** Moment: before reading, counting or harvesting the corpus.
- **Second look (s61-t3):** moved in the fifth build. Where the corpus is stays in view.
- **What does its job afterwards:** `tools.md`.
- **Its words:**

````text
- **The course corpus lives at `~/Claude/Projects/traxgen-corpus/`** — `buildable_courses.json` (820 codes) + `raw/*.course` (808 files), harvested 2026-08-18 from murmelbahn: `POST /api/buildable` with a maximal sets inventory enumerates its cached corpus; `/api/course/{code}/raw` fetches bytes. Outside the repo by locked decision (`decisions.md` 2026-08-18); refetchable; the sandbox egress proxy cannot reach murmelbahn.fly.dev, so harvesting runs from this Mac. The corpus holds 14 GUIDs with more than one saved version; dedupe by GUID when per-course counts matter (s52-t16). Since s57-t4 the parser reads 700 v3-v5 and 31 v7 courses; the v2 files are refused. s58-t10's count: 808 files, 700 v3-v5, 31 v7 and 77 v2; 25 duplicate files of 14 courses; `FLW4TMLP5V` in it is traxgen's own upload.
````


### M4. The "fired on" notes under *Triggered reviews*

- **File:** `allostatik/plan.md`
- **Size:** 1,959 bytes (not counted in the totals)
- **Why:** Each trigger stays. About half of this text is the story of when each one fired. Moment: the same as the plan items' history. The size shown is the whole span, triggers included.
- **Second look (s61-t3):** left as it is. Left to the close, which rewrites the plan's state anyway.
- **What does its job afterwards:** `knowledge/docs/plan-items-s61.md`.
- **Its words:**

````text
- When a milestone completes → refresh the README's status paragraph (it drifts otherwise). **Fired 2026-09-07 (Phase 1 closed) and missed at that close; discharged 2026-09-09 (s33).** **Fired again by s55's generator and discharged in s55-t25.**
- When murmelbahn's schema changes upstream → update `types.py` to match and note the source commit in the docstring (per `.cursorrules`). **Fired 2026-08-18** — upstream `8d7974a` (PR #28) adds the SkyTrax era: v7 body, generation ids through 13, TileKind through 126. Scoped into Sequenced work item 8 (SkyTrax; this said "item 5" until s32 -- the number was reused); retire this note when it lands. **Retired 2026-12-07 (s57-t4):** item 8 landed for types and parser, at upstream `e5a3d692e132`; `8d7974a` is gone from upstream history.
- When `ROTATION_OUT_OF_RANGE` appears to false-positive on an app-accepted course → revisit the modulo-normalization hypothesis (open unknown #11).
- ~~When rendering in the emulator gets laggy → upgrade the harness from fixed sleeps to polling-based waits.~~ **Fired 2026-08-07**; stopgap applied and the polling primitives built. **Fired again 2026-08-10** via a different route — GPU throttling of an occluded emulator window, not general lag. Retire this row once Sequenced work item 3 (polling) lands.
- When the two Unity-surface waits (`after_load`, `after_render_load`) start failing → they cannot be polled via `uiautomator` (the game surface is opaque to it); a pixel-stability predicate is the only route. Not yet triggered — the IME step is what failed. **Built ahead of the trigger 2026-08-24 (s26)**: `wait_for_stable_frame` exists and is tested offline, but the two waits still run on fixed sleeps until item 3 wires it in. Retire this row when that lands. **s58:** `after_render_load` is wired (s58-t12, t28). `after_load` cannot be polled by stillness, because its screen is the animating main menu; keep the row until it has a signature.
````


### M5. The gotcha about broken test versions and cached bytecode

- **File:** `allostatik/knowledge/environment.md`
- **Size:** 363 bytes
- **Why:** Moment: the panel's mutation lens.
- **Second look (s61-t3):** left as it is. On a second look its moment is any task that breaks code on purpose to see a test fail, not only a panel. Moving it to the panel page would hide it from that moment.
- **What does its job afterwards:** `panel.md`.
- **Its words:**

````text
- Run deliberately broken versions of the code (mutants) with `PYTHONDONTWRITEBYTECODE=1` set (s38-t4). Python reuses a cached `.pyc` while the source's recorded size and modification time, to the second, still match, so a broken file the same size as the original, restored within the same second, kept the broken version's bytecode and produced a false failure.
````


### M6. A chat-surface gotcha

- **File:** `allostatik/knowledge/environment.md`
- **Size:** 152 bytes
- **Why:** "A standalone artifact download" is a claude.ai chat's tool. Moment: on that surface.
- **Second look (s61-t3):** left as it is. On a second look the gotcha holds wherever Colby pastes a long command, not only in a chat.
- **What does its job afterwards:** `other-surfaces.md`.
- **Its words:**

````text
- Long bash blocks with markdown-bearing heredocs fail silently sometimes; prefer writing the file via a standalone artifact download when that happens.
````

