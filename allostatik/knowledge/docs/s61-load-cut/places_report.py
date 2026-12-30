#!/usr/bin/env python3
"""Places 1 to 3 (cut, fire, run), asked of each rule the fourth-build copy still loads.

    python3 -B places_report.py <root of the copy>

Builds `places-1-3.md` beside this script. Each candidate names its file and two
markers; the script takes the words between them from the copy, so the page shows
the file's own words and not a retyped version. It stops if a marker is missing or
stands more than once. Nothing here is tested and nothing is changed: the page is
what Colby sees before any of it is tried (s61-t2).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

W = "allostatik/workflow.md"
P = "allostatik/plan.md"
E = "allostatik/knowledge/environment.md"
I = "allostatik/project-instructions.md"
C = "CLAUDE.md"
CLOSE_PAGE = "allostatik/knowledge/close-additions.md"
DRIFT_PAGE = "allostatik/knowledge/drift-surfaces.md"

START_FILES = (C, I, W, P, E)

GROUPS = (
    ("done", "The job is already done elsewhere, and the words stayed",
     "Each line below says something a script, git or a later fix has made untrue or "
     "unneeded. I checked each against the code or the file it names."),
    ("template", "Cut: written for whoever sets a project up",
     "This text came with the template. It tells the person filling in a section what "
     "belongs there. A session reads it at every start and does nothing with it. "
     "**Not checked:** whether an Allostatik upgrade expects this text to be there. "
     "Part 2 is outside the stamped region (the stamp ends at line 111), so the text "
     "is this project's, but ask Allostatik before it goes."),
    ("twice", "Cut: said twice, or its moment is not the start", ""),
    ("story", "Cut: the story inside a rule that stays",
     "The rule stays in view. The part quoted here tells how the rule came about. "
     "**Not checked:** that the record holds each story. Where it does not, this is a "
     "move to the rule's page, not a cut."),
    ("ask", "Only on your word: may be out of date",
     "I cannot tell from here whether these still hold. Each is a question for you."),
    ("fire", "Fire: the tool refuses the wrong move",
     "These save few bytes. What they buy is a rule that holds without being "
     "remembered. The playbook warns about hooks made in a hurry, so each would be "
     "tried in a throwaway copy first."),
    ("run", "Run: a script does it and reports back", ""),
    ("move", "Moves the first pass missed (place 4)",
     "Not places 1 to 3. Going rule by rule turned up parts that have a clear moment "
     "and were never put in a row. Each would move word for word, like rows A to I."),
)

# (id, group, name, spans, why, afterwards, counted)
# spans: (file, start marker, end marker). counted=False keeps a candidate out of the
# byte totals: it overlaps another one, or it is not loaded at the start.
CANDIDATES = [
    ("S1", "done", "The `night_tokens` flag, in the plan",
     [(P, "- `scripts/night_tokens.py` defaults to", "-Users-colbykauk-Claude-Projects-traxgen`.")],
     "The script already picks the Max account's folder by itself. `default_project_dir` "
     "reads `$CLAUDE_CONFIG_DIR` (`scripts/night_tokens.py`, lines 38 to 44, s59), and "
     "this session's shell has it set to the `.claude-max` folder. From a plain terminal, "
     "where that variable is not set, the script still reads the old account's folder; the "
     "accounts page says so in its header.",
     "The script, inside a `claude-max` session; the accounts page's header for a plain terminal.", True),
    ("S2", "done", "The `night_tokens` flag, in the environment file",
     [(E, "  - `scripts.night_tokens` needs `--project-dir", "(plan.md, *Named, not fixed*).")],
     "The same fact as S1, said a second time.", "The script.", True),
    ("S3", "done", "The frame-stability docstrings",
     [(P, "- `tests/test_frame_stability.py`'s docstrings still call", "(s58-t12).")],
     "s59-t15 fixed them (commit `20c6dc1`). The one \"unmeasured\" left in the file, at "
     "line 246, is about how many quiet pairs the wait needs, not about the tolerance.",
     "Nothing is needed.", True),
    ("S4", "done", "The `deliver --help` text for `--levels`",
     [(P, "- `deliver --help` still says", "unverified valid.")],
     "s59-t15 fixed this too. The help now reads \"handed out verified, or unverified "
     "valid when the trail reader cannot tell\" (`scripts/deliver.py`, line 640).",
     "Nothing is needed.", True),
    ("S5", "done", "\"The next trims are...\"",
     [(P, "s58's close moved this file's old order lines", "Part 2's dated notes.")],
     "It names the cut this session tested. Once rows C to I land, it is done.",
     "s61's log entry.", True),
    ("S6", "done", "The gotcha about agent shells",
     [(E, "- **Agent worktrees refuse compound shell commands**", "paths spelled out.")],
     "`knowledge/docs/s59-close-notes.md`, ENV-6, says this gotcha is out of date: "
     "joined commands, pipes, redirects and heredocs ran in seven s59 tasks, and only a "
     "`cd ... &&` chain was refused, once. The line in view still says the opposite, "
     "and the note that corrects it is not loaded.",
     "ENV-6. If you want one line in view, it should be the corrected one.", True),
    ("S7", "done", "Agent worktrees and `task_check`",
     [(E, "- Agents in worktrees: add `.claude/worktrees/`", "once their branches are committed.")],
     "Git can do this by itself with one line, `.claude/worktrees/`, in the committed "
     "`.gitignore`. Today that line sits only in this checkout's `.git/info/exclude`, "
     "which a new clone does not get, so the rule has to be remembered. (This is a "
     "\"fire\": the tool does it.)",
     "`.gitignore`. \"Remove them once their branches are committed\" is housekeeping "
     "the ignore line does not do; it could stay as one short line.", True),
    ("S8", "done", "\"Handoff files stay local\" (on the close page, not in view)",
     [(CLOSE_PAGE, "**Handoff files stay local.**", "Don't commit them.")],
     "`.gitignore` line 61 already ignores `Claude outputs/`, so git will not add a "
     "handoff unless forced.",
     "`.gitignore`.", False),

    ("T1", "template", "Part 2's opening sentence",
     [(W, "Fill these in for your project. Keep the `<TOKEN>` placeholders", "what belongs there.")],
     "Addressed to the person setting the project up.", "Nothing.", True),
    ("T2", "template", "*Canonical files*: both paragraphs",
     [(W, "The close's *update canonical state* step (Part 1) routes each kind of change",
       "(a drop is a `decisions.md` skip row).")],
     "The section declares nothing for traxgen. Both paragraphs say what one could "
     "declare.", "Nothing; Part 1's close names the files.", True),
    ("T3", "template", "*Drift-check surfaces*: \"Add a row...\"",
     [(W, "Add a row for any other surface where a canonical file is deployed and could drift.",
       "so the drift-check compares all of them:")],
     "It says how to add rows. The rows themselves stay.", "The two tables.", True),
    ("T4", "template", "*Closing-protocol additions*: the opening paragraph",
     [(W, "The universal close (Part 1) runs the standard steps", "use a `decisions.md` skip row.)")],
     "It says what to list in the section.", "The pointer to the close page, which stays.", True),
    ("T5", "template", "*Handoff conventions*: the opening paragraph",
     [(W, "The *Writing the handoff* routine (Part 1) holds the universal shape",
       "specific to *this* project's handoffs.")],
     "It says what to add in the section.", "The pointer to the close page, which stays.", True),
    ("T6", "template", "*Essentials bundle (optional)*: both paragraphs",
     [(W, "Paste-loaded setups — where Claude can't read your files directly",
       "pick the one for your system.")],
     "It says Claude Code does not need the section, and to leave the template as it "
     "is. The real bundle is in `project-instructions.md`.",
     "The bundle in `project-instructions.md`.", True),
    ("T7", "template", "*Working notes*: the opening paragraph",
     [(W, "Operational notes specific to how work runs in this project",
       "live in `project-instructions.md` instead.")],
     "It says what kind of note goes in the section.", "Nothing.", True),
    ("T8", "template", "*Related files*",
     [(W, "## Related files",
       "that the close reads from and writes to.")],
     "A list of files. Two of them, `decisions.md` and `observations.md`, no longer "
     "exist here: the record is in folders.",
     "`CLAUDE.md` and Part 1 name the files a session needs.", True),

    ("D1", "twice", "The plan's *Living document discipline*",
     [(P, "## Living document discipline",
       "source of truth for its own domain.")],
     "Its moment is the close, and `routines/close.md` step 2 already says it (\"work "
     "in flight and what comes next, with no per-session status → `plan.md`\"; \"When "
     "`plan.md` carries finished narrative... move it out\"). Loaded at every start, "
     "it did not do its job either: \"Item completed? Remove it\" stood above 14 "
     "finished items.",
     "`routines/close.md`, step 2, read at the close.", True),
    ("D2", "twice", "The plan's *Session log* line and *Cross-references*",
     [(P, "## Session log", "beyond what the files above carry.")],
     "A list of where files are. `CLAUDE.md`, `project-instructions.md` and Part 1 "
     "name the same files, and all of them load together with the plan.",
     "`CLAUDE.md` (the archived `docs/PLAN.md`, `vision.md`), `project-instructions.md` "
     "(`knowledge/`, `docs/refs/`), Part 1 (the record's folders).", True),
    ("D3", "twice", "`CLAUDE.md`: *Why this file is thin*",
     [(C, "## Why this file is thin", "rather than copying them.")],
     "It explains why the file is short. No step depends on it.", "Nothing.", True),
    ("D4", "twice", "The `ctree` gotcha",
     [(E, "- `ctree` outputs the project structure", "rather than reconstructing the tree.")],
     "`project-instructions.md` says the same under *Other files available on "
     "request*. It is for a chat that cannot list files; Claude Code can.",
     "The line in `project-instructions.md`.", True),
    ("D5", "twice", "`uv run` builds a `.venv` in a fresh worktree",
     [(E, "- **`uv run` in a fresh worktree builds its own `.venv` there first**", "s57-t2).")],
     "The line itself says the thing is harmless.", "Nothing.", True),
    ("D6", "twice", "`gh` is installed",
     [(E, "- `gh` CLI is installed and authenticated over SSH", "rather than the web UI.")],
     "A session can find `gh` with one command at the moment it wants it. Small.",
     "Nothing.", True),
    ("D7", "twice", "Hammerspoon is installed",
     [(E, "- Hammerspoon is installed", "if a workflow ever wants it.")],
     "\"If a workflow ever wants it\" names no moment. Small.", "Nothing.", True),
    ("D8", "twice", "The plan's first \"monthly\" line",
     [(P, "- monthly → check the tool's CHANGELOG.md for a newer release",
       "- monthly → check the tool's CHANGELOG.md for a newer release")],
     "The last line of the same list says it again, with the version.",
     "The line that starts \"Monthly → check Allostatik's `CHANGELOG.md`\".", True),

    ("H1", "story", "First Cowork note: how the rule came about",
     [(W, " and the s32 open broke it seven times", "step 1 runs before step 4.")],
     "The rule before it (\"D058 forbids every `git` command from the bridge VM, reads "
     "included\") and the check after it both stay. Taking this out needs one comma "
     "turned into a full stop.",
     "The rule's own sentences, which stay.", True),
    ("H2", "story", "Second Cowork note: how the rule came about",
     [(W, "`environment.md`'s fifth-bridge note measured that in s28;",
       "the same reason the D058 note above does.")],
     "It also names `environment.md` for a note that the move puts in "
     "`other-surfaces.md`.",
     "The rule's own sentences, which stay.", True),
    ("H3", "story", "Personal-layer note: the time it was broken",
     [(W, "A claude.ai cloud chat broke this once in 2026-10,", "at its suggestion.")],
     "", "The rule and its test, which stay.", True),
    ("H4", "story", "Session naming: the back-numbering",
     [(W, "Sessions number cumulatively across this project's conversations",
       "making that day's session s20.")],
     "`ledger.sh next` prints the session's number, so nobody has to work it out.",
     "`ledger.sh next`.", True),

    ("Q1", "ask", "The Playwright note: one clause",
     [(I, "Being mid-course is not a reason to reach for browser automation: ",
       "Being mid-course is not a reason to reach for browser automation: ")],
     "Colby, 2026-12-30: \"Im not in the course anymore. but you can still take "
     "playwrights concepts\". So this clause goes, and the rest of the note stays as "
     "it is, with the sentence that says its concepts are fair game.",
     "The rest of the note.", True),
    ("Q2", "ask", "\"Open at s58's close\"",
     [(E, "  - **Open at s58's close:**", "was not confirmed.")],
     "This session runs from the Max folder with pstack loaded, so the plugin half is "
     "settled. Colby, 2026-12-30: \"I am signed into the max account on this "
     "session\"; his `/status` showed a Claude Max login.",
     "Nothing is needed.", True),
    ("Q3", "ask", "\"The work now runs in a container\"",
     [(E, "- **The work now runs in a container, and renders cross a drop folder.**",
       "the version of what it installed.")],
     "The same file says further down that Claude Code on this Mac renders in-session "
     "(s41). Colby, 2026-12-30: \"I don think I need the container anymore. too "
     "complicated to try and run the emulator\". Retiring it for good is more than "
     "this note: decisions D090 and D091, `.devcontainer/`, `scripts/render_door.py`, "
     "three deny rules and two folders on the Mac. That is a plan item of its own.",
     "D090 and D091 hold the why; `.devcontainer/README.md` holds the how.", True),
    ("Q4", "ask", "The two long Cowork notes",
     [(W, "- **On Cowork, the open's capability check is a file listing, never `git status`.**",
       "(Added 2026-09-02, s32.)"),
      (W, "- **On Cowork, read the cloud clone with `sed`/`grep` through Bash, never the `Read` tool.**",
       "(Added 2026-09-09, s33.)")],
     "No log entry after s39's (2026-10) mentions Cowork. Do you still open traxgen "
     "there? They are in view because a pointer comes too late on Cowork. If Cowork is "
     "no longer used, they could go behind the one line that already points at "
     "`other-surfaces.md`.",
     "`other-surfaces.md`, and the one line that points at it.", False),

    ("F1", "fire", "A hook that refuses an edit no open task covers",
     [(W, "Nothing is edited until the task's `TASK-OPEN` line is in the ledger and committed.",
       "`knowledge/environment.md` and `knowledge/resources.md`.")],
     "The hook would run before each edit, read the ledger, and refuse a file outside "
     "every open task's scope, and a close-only file outside a close. Its message "
     "would name the rule and the page. It has to let through the ledger, the task "
     "reports, files outside the repo and the close's own writes. It does not see a "
     "file written by a shell command, and a helper in a worktree reads that "
     "worktree's ledger. `task_check` already catches the same faults afterwards, at "
     "the task's close; the hook would catch them before.",
     "The words stay. The hook backs them.", False),
    ("F2", "fire", "Deny rules for the personal layer",
     [(W, "Never edit them from here, even for a one-line change and even with write access.",
       "Never edit them from here, even for a one-line change and even with write access.")],
     "Three `Edit(...)` deny lines in `.claude/settings.json`. **Not checked:** whether "
     "a deny on `~/.claude/` also covers an edit made through the `~/.claude-max` "
     "links. It must not block this project's own memory notes, which sit under "
     "`~/.claude-max/projects/`. It would not stop a shell command, and it cannot stop "
     "a chat from suggesting the edit to you, which is how the rule was broken. I "
     "would not build this one.",
     "The words stay.", False),
    ("F3", "fire", "The three render-door deny rules that never match",
     [(P, "- `.claude/settings.json`'s three `Write(/traxgen-door/...)` deny rules never match",
       "Colby's call (#109).")],
     "Already in the plan. These are a \"fire\" that does not fire: Claude Code checks "
     "`Edit(...)`, not `Write(...)`. The repair is three words in the settings file.",
     "Your call, as the plan says.", False),

    ("R1", "run", "One script for the paste bundle",
     [(I, "{\n  cd /Users/colbykauk/Claude/Projects/traxgen && \\\n  for f in",
       "} 2>&1 | tee >(pbcopy)")],
     "The list of files to paste lives in two places, here and in the claude.ai field, "
     "and the two have drifted (\"The deployed field's copy of this list is behind as "
     "of s60\"). A script would hold the list once. Each place keeps one line that "
     "runs it. The claude.ai field cannot open a file, but it only has to tell you "
     "which command to run.",
     "The script, and one line in each place.", True),
    ("R2", "run", "A script that compares a claude.ai field with its saved copy",
     [(DRIFT_PAGE, "", "")],
     "You copy the field in the browser, and the session runs a script that reads the "
     "clipboard and compares it with the file under `allostatik/deployed/`, ignoring "
     "whitespace. Drift-check 1 has been \"un-runnable\" on Claude Code at every open, "
     "and the instructions field has been known wrong since 2026-12-21. Nothing "
     "leaves the start; most of this page's how-to would go.",
     "The script.", False),
    ("R3", "run", "A script that prints the handoff's exact forms",
     [(CLOSE_PAGE, "**Name it for the transition, not the date:", "(Declared by Colby 2026-08-24, s25.)"),
      (CLOSE_PAGE, "**On Claude Code, the handoff ends with what to type, last in the message.**",
       "and \"This session is closed.\""),
      (CLOSE_PAGE, "**The handoff names its commit with this command, run after the push**", "(s52.)")],
     "Three conventions are exact forms: the file name and title, the commit command, "
     "and the closing lines. The commit command was written wrong once (s52) and fixed "
     "(s54). A script would print all three with the session number from the ledger, "
     "and the `/rename` line you asked for on 2026-12-30. Nothing leaves the start; "
     "the close page gets shorter.",
     "The script.", False),
    ("R4", "run", "`task_check` names the affected tests",
     [(E, "- `uv run python -m scripts.affected_tests [--base REF] [--run]`", "(`python -m scripts.x`).")],
     "\"Run it before calling a change done\" is a thing to remember. `task_check` "
     "runs at every task's close, and could print the affected tests there.",
     "`task_check`'s output, plus the limit about modules run by name.", True),
    ("R5", "run", "\"Monthly\" is not an event a session can see",
     [(P, "- Monthly → check Allostatik's `CHANGELOG.md`", "(placed 2026-08-27, s29).")],
     "A session has no clock, so nothing tells it a month has gone by. A script at the "
     "open could compare the installed version with the newest release and print one "
     "line. It needs the network.",
     "The script's line at the open.", False),

    ("M1", "move", "The plan's Phase 1 definition and its closing notes",
     [(P, "`python -m traxgen generate --set vertical-starter` produces a `.course` binary that:",
       "is not grounds to reopen it either.")],
     "Phase 1 closed in s32. Moment: a question about Phase 1 or what \"done\" meant.",
     "`knowledge/docs/plan-items-s61.md`, and one line that says Phase 1 is closed.", True),
    ("M2", "move", "Two Claude accounts on this Mac",
     [(E, "- **Two Claude accounts on this Mac, one per terminal (s58).**",
       "(switching mid-session re-reads it uncached).")],
     "Moment: a question about a login, an account, a usage limit or the settings "
     "folders. Its last bullet, on the 5-hour window, may deserve one line in view.",
     "A page of its own, or `other-surfaces.md`.", True),
    ("M3", "move", "The course corpus",
     [(E, "- **The course corpus lives at `~/Claude/Projects/traxgen-corpus/`**",
       "is traxgen's own upload.")],
     "Moment: before reading, counting or harvesting the corpus.", "`tools.md`.", True),
    ("M4", "move", "The \"fired on\" notes under *Triggered reviews*",
     [(P, "- When a milestone completes → refresh the README's status paragraph",
       "keep the row until it has a signature.")],
     "Each trigger stays. About half of this text is the story of when each one "
     "fired. Moment: the same as the plan items' history. The size shown is the whole "
     "span, triggers included.",
     "`knowledge/docs/plan-items-s61.md`.", False),
    ("M5", "move", "The gotcha about broken test versions and cached bytecode",
     [(E, "- Run deliberately broken versions of the code (mutants)", "produced a false failure.")],
     "Moment: the panel's mutation lens.", "`panel.md`.", True),
    ("M6", "move", "A chat-surface gotcha",
     [(E, "- Long bash blocks with markdown-bearing heredocs fail silently sometimes;",
       "when that happens.")],
     "\"A standalone artifact download\" is a claude.ai chat's tool. Moment: on that "
     "surface.", "`other-surfaces.md`.", True),
]


# id -> (what the fifth build does, why). "cut", "trim" and "move" are built by
# apply_places.py; everything else is left as it is in the fourth build.
BUILD = {
    **{f"S{n}": ("cut", "") for n in range(1, 8)},
    "S6": ("cut", "The fresh reader found the cut took away the only line that named ENV-6, which a "
           "helper in a worktree needs. The second build puts one sentence with a moment in its place."),
    "S7": ("cut", "One short line stays in its place: remove a helper's worktree once its branch is "
           "committed."),
    "S8": ("left", "The fresh reader found the pointer in view still says \"before you name, deliver or "
           "commit one\". The page is not loaded at the start, so this cut saved nothing there."),
    **{f"T{n}": ("cut", "The upgrade contract writes only inside the stamped regions, and "
                 "`routines/about.md` says the Part 2 sections are the project's. The headings and "
                 "the template's comments stay.") for n in range(2, 9)},
    "T1": ("left", "The fresh reader found that Allostatik's own `routines/first-run.md` cites this "
           "sentence (\"per its own header\")."),
    "D1": ("move", "One clause has no other home: \"naming its sequencing strategy\". So it moves, "
           "word for word, to the close page, and is not cut."),
    **{f"D{n}": ("cut", "") for n in (2, 4, 5, 6, 7, 8)},
    "D3": ("left", "The fresh reader found it is the only line at the start that names `AGENTS.md`, "
           "the twin of `CLAUDE.md` that Cursor reads. Without it nothing says the two go together."),
    "H1": ("left", "On a second look this is the part that says why the rule is in view (\"step 1 "
           "runs before step 4\"). The playbook asks a copy kept on purpose to say so."),
    "H2": ("left", "The same: \"This line exists so the rule sits in the file the open does load\" "
           "is the marker the playbook asks for."),
    "H3": ("left", "The record does not hold this story, and it is 121 bytes."),
    "H4": ("left", "The record does not hold this story. \"Sessions number cumulatively\" is also a "
           "rule, not only a story."),
    "Q1": ("trim", ""),
    "Q2": ("move", "Moved with the accounts note, not cut: the fresh reader found it is the only copy "
           "of the `/login` fix, which matters again when the Max month ends (2027-01-13)."),
    "Q3": ("trim", "Replaced by one line that says the container is no longer used and where its why "
           "and how are kept. The fresh reader found other lines still name \"the container\" and "
           "\"the render door\"."),
    "Q4": ("left", "Colby, 2026-12-30: \"I will likely not open traxgen in cowork anymore but I "
           "still want that option.\" Both notes stay in view."),
    "F1": ("task", "A task of its own, tried in a throwaway copy first."),
    "F2": ("left", "Not worth building: it does not reach the way the rule was broken."),
    "F3": ("task", "With the container retired, the three rules can simply go. Colby's call."),
    **{f"R{n}": ("task", "A task of its own.") for n in range(1, 6)},
    "M1": ("move", ""), "M2": ("move", "Its last bullet, on usage limits, stays in view word for word."),
    "M3": ("move", "Where the corpus is stays in view."),
    "M4": ("left", "Left to the close, which rewrites the plan's state anyway."),
    "M5": ("left", "On a second look its moment is any task that breaks code on purpose to see a "
           "test fail, not only a panel. Moving it to the panel page would hide it from that moment."),
    "M6": ("left", "On a second look the gotcha holds wherever Colby pastes a long command, not only "
           "in a chat."),
}
VERDICT = {"cut": "cut in the fifth build", "trim": "trimmed in the fifth build",
           "move": "moved in the fifth build", "left": "left as it is", "task": "not in the fifth build"}


def loaded(text: str) -> str:
    """The text as Claude Code loads it: block HTML comments are taken out."""
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def span(root: Path, file: str, start: str, end: str) -> tuple[str, int, int]:
    """The words between two markers, and where they stand in the file."""
    text = (root / file).read_text(encoding="utf-8")
    if not start:
        return text, 0, len(text)
    if text.count(start) != 1:
        sys.exit(f"{file}: start marker stands {text.count(start)} times: {start[:60]!r}")
    i = text.index(start)
    j = text.find(end, i)
    if j < 0:
        sys.exit(f"{file}: no end marker after the start: {end[:60]!r}")
    words = text[i : j + len(end)]
    if "<!--" in words:
        sys.exit(f"{file}: the span runs into a comment: {start[:60]!r}")
    return words, i, j + len(end)


def union_bytes(root: Path, ranges: dict[str, list[tuple[int, int]]]) -> int:
    """Bytes covered by the ranges, each byte once: candidates can sit inside each other."""
    total = 0
    for file, pairs in ranges.items():
        text = (root / file).read_text(encoding="utf-8")
        covered = set()
        for i, j in pairs:
            covered.update(range(i, j))
        total += len("".join(text[k] for k in sorted(covered)).encode())
    return total


def upstream_bytes(root: Path) -> int:
    """Bytes of the two stamped regions, as loaded: Part 1 and CLAUDE.md's block."""
    total = 0
    for file, begin, finish in (
        (W, "<!-- BEGIN allostatik-part1", "<!-- END allostatik-part1 -->"),
        (C, "<!-- BEGIN allostatik ", "<!-- END allostatik (managed) -->"),
    ):
        text = (root / file).read_text(encoding="utf-8")
        i, j = text.index(begin), text.index(finish) + len(finish)
        total += len(loaded(text[i:j]).encode())
    return total


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]).expanduser()
    start_total = sum(len(loaded((root / f).read_text(encoding="utf-8")).encode()) for f in START_FILES)
    upstream = upstream_bytes(root)
    own = start_total - upstream

    out: list[str] = []
    totals: dict[str, list[int]] = {g[0]: [0, 0] for g in GROUPS}
    found = 0
    ranges: dict[str, list[tuple[int, int]]] = {}
    body: list[str] = []
    for key, title, note in GROUPS:
        body.append(f"\n## {title}\n")
        if note:
            body.append(note + "\n")
        for cid, group, name, spans, why, after, counted in CANDIDATES:
            if group != key:
                continue
            got = [span(root, f, s, e) for f, s, e in spans]
            words = [w for w, _, _ in got]
            if counted:
                for (f, _, _), (_, i, j) in zip(spans, got):
                    ranges.setdefault(f, []).append((i, j))
            found += sum(1 for _, s, _ in spans if s)
            size = sum(len(w.encode()) for w in words)
            totals[key][0] += 1
            if counted:
                totals[key][1] += size
            files = ", ".join(sorted({f for f, _, _ in spans}))
            whole_page = not spans[0][1]
            body.append(f"\n### {cid}. {name}\n")
            body.append(f"- **File:** `{files}`")
            body.append(f"- **Size:** {size:,} bytes" + ("" if counted else " (not counted in the totals)"))
            if why:
                body.append(f"- **Why:** {why}")
            verdict, note = BUILD[cid]
            body.append(f"- **Second look (s61-t3):** {VERDICT[verdict]}." + (f" {note}" if note else ""))
            body.append(f"- **What does its job afterwards:** {after}")
            if whole_page:
                body.append("- **Its words:** the whole page; see the file.")
                continue
            body.append("- **Its words:**\n")
            for w in words:
                body.append("````text\n" + w.strip("\n") + "\n````\n")

    out.append("# Places 1 to 3, asked rule by rule\n")
    out.append(
        "Built by `places_report.py` from the fourth-build copy (s61-t2). Every quote "
        "below was taken from the copy's file by the script, so the words are the "
        "file's own.\n"
    )
    out.append(
        "**Nothing here is tested and nothing is changed.** s61-t1 put almost every "
        "part in the fourth place (a page behind a pointer). This page asks the first "
        "three places of what stayed in view: can it be cut, can the tool refuse the "
        "wrong move, can a script do it. Each answer is a candidate from reading. A cut "
        "goes only on Colby's yes to that one, by name. s61-t3 took a second look at "
        "each one, and its verdict stands under each candidate; `fifth-build.md` lists "
        "what the fifth copy does.\n"
    )
    out.append("## The size of it\n")
    out.append(f"- The five start files on the copy, as loaded: {start_total:,} bytes.")
    out.append(f"- Of that, Allostatik's stamped text (Part 1 and `CLAUDE.md`'s block): {upstream:,} bytes. Not this project's to cut.")
    out.append(f"- This project's own text in view: {own:,} bytes.\n")
    out.append("| Group | Candidates | Bytes that could leave the start |")
    out.append("|---|---|---|")
    grand = union_bytes(root, ranges)
    for key, title, _ in GROUPS:
        n, b = totals[key]
        out.append(f"| {title} | {n} | {b:,} |")
    out.append(f"| **All groups** | **{sum(t[0] for t in totals.values())}** | **{grand:,}** |\n")
    out.append(
        f"That is {grand:,} of {own:,} bytes, about {round(100 * grand / own)}% of this "
        "project's own text in view. The last row counts each byte once: two candidates "
        "(S2 and Q2) sit inside a third (M2), so the rows above add up to a little more. "
        "A candidate is left out of the totals when its words would stay (a hook that "
        "backs a rule), when it is not loaded at the start, or when it is a question "
        "about text another candidate already counts. The one script that replaces text "
        "in view (R1) is counted in full, though one line would stay behind.\n"
    )
    out.extend(body)
    page = Path(__file__).with_name("places-1-3.md")
    page.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{len(CANDIDATES)} candidates, {found} quotes found once each, "
          f"{grand:,} of {own:,} own bytes in view; wrote {page.name}")


if __name__ == "__main__":
    main()
