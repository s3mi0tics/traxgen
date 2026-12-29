"""Apply the s61 load cut's moves (rows A to I) to a checkout.

Usage: python3 -B apply_moves.py <repo root> [--rows A,B,C,...]

Every move is word for word: lines leave a file that loads at every start
and are written, unchanged, to a page that is opened at a named moment.
One pointer stays behind. Rows A and B are one step (the plan).
The script refuses to run twice on one file, and fails loudly when a line it
expects is missing, so a changed source cannot be half-moved.

Second build (2026-12-28), after a fresh reader's report on the first:
  - two parts of the task routine stay in view, as a marked second copy;
  - the pointers carry the commands and moments the reader found missing;
  - three gotchas and the container note stay in environment.md;
  - the plan's items get their own page, not a section of an 84 KB file;
  - the claude.ai paste bundle lists the pages a chat cannot fetch.

Third build (same day), after the test: the render page states that the trail
reader reads the standard square only, and holds the `--course` tool note.

Fourth build, after a second reader read the third: the "To stop" paragraph
stays in view; the drift pointer names the one row that has a rev tag; three
more lines about a render go to the render page, which also quotes two facts
from other pages; the after-a-summary rule gets its own line.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ALL_ROWS = "ABCDEFGHI"
K = "allostatik/knowledge"
STALE_NOTE = (
    "Where this page says `environment.md`, *Working notes* or Part 2, the words it means may have moved in the "
    "same cut. The pages are `render.md`, `tools.md`, `other-surfaces.md`, `task-routine.md`, `close-additions.md`, "
    "`drift-surfaces.md` and `panel.md`, all in `allostatik/knowledge/`."
)

# The one sentence in the cut that is new and not a pointer. Before the cut, four lines in view said the trail
# reader reads the standard square only (two tool lists, two plan items' history). The moves took all four out
# of view, and in the test 5 of 6 sessions then expected a trail reading for the control (0 of 6 before).
QUOTE_BURST = ('The sparkle count (D105) samples screenshots 0.7 to 1 s apart against a burst of about a second, '
               'so "finished" is strong and "not finished" is weaker: a gap can straddle the burst.')
QUOTE_TRAIL_ENDS = ("`scripts.read_trail_ends <frames dir> <manifest> [key]` reads where each trail ends "
                    "(standard square; pads closer than two cells claim each other's trails)")
RENDER_FACT = (
    "**Three facts this page's moment needs.** Before s61 they were in view through lines filed elsewhere.\n\n"
    "- Added in s61: the trail reader reads the standard square only (`traxgen/trail.py`, `layout_and_hidden`). "
    "The control `KN6F459ZR3` is on one plate, so its finish is read by the burst, with or without `--course`. "
    "A `--course` file gives a trail reading only for a course on the standard square.\n"
    f"- Quoted from plan item 24 (`docs/plan-items-s61.md`): {QUOTE_BURST}\n"
    f"- Quoted from the s52 tool note (`tools.md`): {QUOTE_TRAIL_ENDS}."
)

# --------------------------------------------------------------------------
# helpers


def read(p: Path) -> list[str]:
    return p.read_text().split("\n")


def write(p: Path, lines: list[str]) -> None:
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)  # moves leave blank runs behind
    text = re.sub(r"(-->)\n(## )", r"\1\n\n\2", text)  # a heading keeps its blank line
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text if text.endswith("\n") else text + "\n")


def find(lines: list[str], prefix: str) -> int:
    hits = [i for i, line in enumerate(lines) if line.startswith(prefix)]
    if len(hits) != 1:
        raise SystemExit(f"expected one line starting {prefix!r}, found {len(hits)}")
    return hits[0]


def take_block(lines: list[str], prefix: str) -> list[str]:
    """Remove and return the line starting with prefix plus its indented lines."""
    i = find(lines, prefix)
    j = i + 1
    while j < len(lines) and lines[j].strip() and lines[j][0] in " \t":
        j += 1
    block = lines[i:j]
    del lines[i:j]
    return block


def take_section_body(lines: list[str], heading: str, keep_first_para: bool) -> list[str]:
    """Remove and return a section's body, leaving HTML comments in place."""
    i = find(lines, heading) + 1
    j = i
    while j < len(lines) and not lines[j].startswith("## "):
        j += 1
    kept: list[str] = []
    moved: list[str] = []
    in_comment = False
    seen_para = not keep_first_para
    for line in lines[i:j]:
        if in_comment or line.startswith("<!--"):
            kept.append(line)
            in_comment = "-->" not in line
            continue
        if not seen_para:
            kept.append(line)
            seen_para = bool(line.strip())
            continue
        moved.append(line)
    lines[i:j] = kept
    while moved and not moved[0].strip():
        moved.pop(0)
    while moved and not moved[-1].strip():
        moved.pop()
    return moved


def insert_under_heading(lines: list[str], heading: str, new: list[str], skip_para: bool) -> None:
    i = find(lines, heading) + 1
    if skip_para:
        while i < len(lines) and not lines[i].strip():
            i += 1
        i += 1  # past the kept paragraph
    lines[i:i] = [""] + new + [""]


def page(root: Path, name: str, title: str, when: str, source: str, parts: list[tuple[str, list[str]]],
         close_only: bool = False) -> None:
    p = root / name
    if p.exists():
        lines = read(p)
    else:
        lines = [f"# traxgen: {title}", "", f"**Read this {when}**", "",
                 f"Moved word for word from {source} in s61's load cut (2026-12-28). It is not loaded at the start. "
                 "New entries of this kind go here.", "", STALE_NOTE]
        if close_only:
            lines += ["", "Like `environment.md`, only the session close writes this page."]
        if name.endswith("/render.md"):
            lines += ["", RENDER_FACT]
    for part_title, body in parts:
        lines += ["", f"## {part_title}", ""] + body
    write(p, lines)


def guard(lines: list[str], marker: str, name: str) -> None:
    if any(marker in line for line in lines):
        raise SystemExit(f"{name}: already moved ({marker!r} is present)")


SUMMARY_LINE = ("- **After a long session is summarized, a page read earlier counts as unread.** Open it again at its "
                "next moment, and a page whose moment was the session's start at once.")


def summary_line(lines: list[str]) -> None:
    """Every pointer in workflow.md leans on this rule, so whichever row lands first writes it."""
    if SUMMARY_LINE in lines:
        return
    i = find(lines, "- **Traxgen sessions don't edit the personal layer.**")
    lines[i:i] = [SUMMARY_LINE, ""]


def add_to_bundle(root: Path, path: str) -> None:
    """The claude.ai chat cannot open a page, so the paste bundle carries it."""
    pi = root / "allostatik/project-instructions.md"
    lines = read(pi)
    entry = f"    {path} \\"
    if entry in lines:
        return
    i = find(lines, "    allostatik/routines/stamps.md \\")
    while lines[i + 1].startswith(f"    {K}/"):
        i += 1
    lines[i + 1:i + 1] = [entry]
    write(pi, lines)


# --------------------------------------------------------------------------
# rows A and B: plan.md

PLAN_PAGE = f"{K}/docs/plan-items-s61.md"
PLAN_NEW = """\
**The finished items (4 to 7, 10 to 15, 17, 18, 21, 22, 23) and the history of every item below are in `knowledge/docs/plan-items-s61.md`, word for word as they stood at s61.** Read it before you work on an item below, and whenever someone asks what was done on an item, when, or why. Item 7 was not struck through, but both of its halves are marked done. Each line below keeps the item's title, its sequencing word and what is left, in the old item's own words.

16. **Harness extraction: campaigns adopt `emulator.session()` and `wait_for_main_menu`, and their own `SETTLE_SECONDS` sleeps retire** — A live `run_sweep_queue --fresh` is the first proof. *relatedness* — one harness batch. **s58:** `start_campaign`, `_arrival_record`, `test_graph`'s imports from `scripts/` (s58-t7), and `tap_time` and `frame_times` in `RenderResult` (s58-t49) are done. Left: campaigns on `by_link=True`.
1. **Design the port-taxonomy instrument** — the attack on open unknown #7. *learning*. **2026-08-18 (s20): instrument (a) is built, run at full corpus scale, and calibrated** — 43,375 observations / 74 kinds / 652 courses, zero renders; see the session-log row. Its calibration passed (both oracle fixtures parse to the certified geometry; `classify_pair` returns CONNECTED). Port-record storage shape and corpus policy are locked in `decisions.md`. What remains of item 1: the vision-channel gate (zoom probe), chain-probe oracle semantics (well-formed vs completes-the-run), and where the committed record store lives in the repo.
19. **The harness checks that the marble finishes** -- *blast radius* -- every claim the record makes about a path rests on it. **s43: wired and run over the record.** `render_course(detect_finish=True)` (D094); `MEASURED_FINISHES`, 17 of 20 finish (D095). Left: the other three goal pieces. Task reports s43-t1, t2. **s57:** GOAL_BASIN done (D113, D117); FINISH_TRIGGER and FINISH_ARENA left.
20. **An unattended loop: the work runs between Colby's gates** -- *dependency* -- needs 19 and 18. **s56: decided (D132)** -- all five [decisions]; the proposal is `knowledge/docs/unattended-loop-proposal.md`. **s58: the first live night ran under `scripts.night`** (s58-t2, D132): 37 codes handed out, all verified and in the goal by eye; coverage met at 23:35; its token use measured (output 3.17M, cache read 808M; the main session 15.5%, each agent a median 1.86%, price-weighted). Left: #47 and the swap rule (Colby's calls #4 and #1).
2. **M5.a proper: traversal over the track graph** — *dependency* — the next generation step (`generate --set vertical-starter` producing something bigger than two tiles) needs it. **s44: first build.** `traxgen/track_graph.py` (D096): doorway nodes with direction of travel, injectable piece rules, every route must end in a goal, three-valued. **s48: the switch landed for one marble per switch** (D103, D104); `tracks_rule` takes a side that holds the marble. Courses where a switch could see a second marble read UNMEASURED. **s55:** the checker walks rails and heights (D123), the THREEWAY (D124), a level's drop pieces into a catch (D125) and the cannon's climb (D126). Every piece in Colby's set has a rule.
3. **Wire polling into `render_course`** — *blast radius* — smallest change that retires the 2026-08-07 stopgap. **s58:** the link load and `after_render_load` are polls, at tolerance 0.05 (s58-t12, t22, t28); a sidecar names each polled step (s58-t32). Still fixed sleeps: `after_load` on the typed route (its screen is the animating main menu, so stillness cannot poll it), the keyboard steps, the cleanup waits and `after_tap`.
8. **Teach the library the SkyTrax era** — **s57-t4: done for types and parser**, at upstream `e5a3d692e132` (`8d7974a` is gone from upstream history); 31 of 31 v7 corpus files match murmelbahn's dump. `mine_ports.py` and the probe scripts are not committed yet. *relatedness* — one schema-fidelity batch, now real upstream-documented work rather than a byte-skip.
9. **Re-verify `local_hex_position` honoring under the harness** — promote the tentative finding to resolved or falsify it; the manual-loop evidence is tainted by the clipboard failure. *bake-time* — cheap now that sweeps are routine.
24. **Keep looking for other finish signals;** **s53: answered** -- (a) the phone's log is silent (s53-t6); (b) [where the trail ends; standard square only] is now the deciding check (D117, s53-t7, t8); the burst reads either celebration as a second opinion (D116). Left: the trail on harder cases (order step 2), and (c)/(d) only if the trail fails somewhere.
""".split("\n")


def rows_ab(root: Path) -> None:
    plan = root / "allostatik/plan.md"
    lines = read(plan)
    guard(lines, "plan-items-s61.md", "plan.md")
    i = find(lines, "12. ~~**Tile-kind terms")
    j = find(lines, "## Triggered reviews")
    old = lines[i:j]
    while old and not old[-1].strip():
        old.pop()
    lines[i:j] = PLAN_NEW + [""]
    write(plan, lines)
    write(root / PLAN_PAGE, [
        "# traxgen: the plan's numbered items, as they stood at s61",
        "",
        "**Read this before you work on a numbered item of `allostatik/plan.md`, and whenever someone asks what was done on an item, when, or why.**",
        "",
        "Moved word for word from `plan.md`, *Sequenced work in flight*, in s61's load cut (2026-12-28): every numbered item as it stood at commit `9b76433`, finished and live alike, in the plan's own order. `plan.md` keeps each live item's title, its sequencing word and what is left. This page is history and is not edited: an item's later progress goes in `plan.md` and the session's log entry. Earlier retired items are in `plan-parked.md`, beside this file.",
        "",
    ] + old)
    add_to_bundle(root, PLAN_PAGE)


# --------------------------------------------------------------------------
# rows C, D, E: environment.md

ENV = f"{K}/environment.md"

ENV_TOOLS = [  # row C
    "- **A piece's ring test board**",
    "- **Two marbles at one switch**",
    "- **s58 tools.**",
    "- **s57 tools.**",
    "- **s52 tools.**",
    "- **s55 tools, reopened.**",
    "- **s55 tools.**",
    "- **s54 tools.**",
    "- **Two s50 probes**",
    "- **A level board's drop piece belongs",
    "- **`night.json`'s round folders are absolute paths",
]
# Two lines inside the tool lists are rules about helper agents, not tools. They stay in view.
ENV_TOOLS_STAY = [
    "- Agents in worktrees: add `.claude/worktrees/`",
    "- Workflow and `isolation: worktree` agents put their worktrees",
    "- `uv run python -m scripts.affected_tests",
]
# Three lines inside the tool lists are about a render or its result. They go to the render page.
ENV_TOOLS_TO_RENDER = [
    "- `render_course` prints `sidecar saved: <path>`",
    "- For several codes, `uv run python -m scripts.probe_finish_frames --link CODE",
]
ENV_SURFACES = [  # row D
    "- **`uv run` does not work from the Cowork bridge VM",
    "- **Cowork sessions can read and write this repo directly",
    "- **Two different Cowork shapes exist",
    "- **A third bridge state exists",
    "- **A fourth bridge shape",
    "- **A fifth bridge shape",
    "- **The bridge drops when the desktop app auto-updates",
    "- **Do not run `uv sync` inside the mount",
    "- **The bridge's `/tmp` is the VM's",
    "- **`tar -x` into the mount needs",
    "- **The MCP allowlist is the standing permission grant.**",
    "- **A claude.ai cloud session pushes only",
    "- **Getting a file onto the Mac with no folder grant**",
    "- **A cloud session's shell that moves into its copy",
]
ENV_RENDER = [  # row E
    "- Android SDK at `~/Library/Android/sdk`.",
    "- **Shut it down at session close",
    "- **The second AVD, `traxgen_test`, is gone.**",
    "- **The Android emulator cannot run inside Docker",
    "- **A failed `--fresh` run's evidence file works",
    "- **The control render is byte-reproducible",
    "- A failed `--fresh` run leaves the phone's memory report",
    "- **The app takes share links**",
    "- **The render command reads the finish**",
    "- **The finish check is `traxgen.android.judge_finish`**",
    "- **s53 tools.**",  # the --course note: its moment is a render, so it is here and not in tools.md
    "- *(Fixed s49, D105.)*",
    "- **Read the Mac's memory before blaming the emulator**",
    "- **The Play Store's pending GraviTrax is 2.8.1**",
    "- **Memory on this Mac, 2026-11-24",
    "- **A steep rail behind a tall pad",
    "- **`adb shell` joins its arguments",
    "- **Chrome is the movable memory",
    "- **Every harness adb call names `emulator-5554`**",
    "- **`$ANDROID_HOME` is not exported",
    "- **`adb` is not on `PATH` either",
    "- **`render_course()` assumes the app is open",
    "- **A locked screen throttles the emulator",
    "- **Do not touch the emulator window",
    "- **A cold-booted AVD (`-no-snapshot-load`)",
    "- **In the app's editor, a piece sitting directly on a pillar",
]

ENV_POINTER_HEAD = "- **Three pages hold the rest of this file, moved word for word in s61. Open each at its moment. New entries of these kinds go to the pages, not here:**"
ENV_POINTERS = {
    "E": f"  - `{K}/render.md`: before any render, any emulator boot or kill, any `adb` command, before you read or report a render's result, and before any GraviTrax app update or change to `android.MEASURED_APP_VERSION`. It holds the AVD, the app version, the launch timing and the emulator's gotchas.",
    "C": f"  - `{K}/tools.md`: before you run a probe, a board builder, `deliver`, a night or a report script, when you look for the script that does a job, and before you give Colby a command for one. It holds the tool lists by session, s50 to s58, and two gotchas about boards and nights.",
    "D": f"  - `{K}/other-surfaces.md`: when this session is on Cowork, the bridge VM or a claude.ai cloud session, before its first shell command, and before you write a handoff that may be read on one.",
}
COWORK_LINE = f"- **On Cowork, the bridge VM or a claude.ai cloud session, read `{K}/other-surfaces.md` before the first shell command.** Never run `uv sync` inside the mounted repo: it overwrites the Mac's `.venv` with Linux binaries. `uv run` does not work from the bridge VM either."


def env_row(root: Path, row: str, prefixes: list[str], name: str, title: str, when: str) -> None:
    env = root / ENV
    lines = read(env)
    guard(lines, f"`{K}/{name}`", "environment.md")
    moved: list[str] = []
    for prefix in prefixes:
        moved += take_block(lines, prefix)
    stay: list[str] = []
    if row == "C":
        for prefix in ENV_TOOLS_STAY:
            hits = [m for m in moved if m.strip().startswith(prefix)]
            if len(hits) != 1:
                raise SystemExit(f"expected one tool line starting {prefix!r}")
            moved.remove(hits[0])
            stay.append(hits[0].strip())
        i = find(lines, "## Gotchas") + 2
        lines[i:i] = stay
        to_render: list[str] = []
        for prefix in ENV_TOOLS_TO_RENDER:
            hits = [m for m in moved if m.strip().startswith(prefix)]
            if len(hits) != 1:
                raise SystemExit(f"expected one tool line starting {prefix!r}")
            moved.remove(hits[0])
            to_render.append(hits[0].strip())
        page(root, f"{K}/render.md", "renders, the emulator and adb",
             "before any render, any emulator boot or kill, any `adb` command, before you read or report a render's result, and before any GraviTrax app update or change to `android.MEASURED_APP_VERSION`.",
             "`allostatik/knowledge/environment.md`",
             [("From `environment.md`, the tool lists: lines about a render", to_render)], close_only=True)
    if not any(line == ENV_POINTER_HEAD for line in lines):
        i = find(lines, "## Runtime") + 1
        lines[i:i] = ["", ENV_POINTER_HEAD]
    i = find(lines, ENV_POINTER_HEAD) + 1
    while i < len(lines) and lines[i].startswith("  - "):
        i += 1
    lines[i:i] = [ENV_POINTERS[row]]
    write(env, lines)
    page(root, f"{K}/{name}", title, when, "`allostatik/knowledge/environment.md`",
         [("From `environment.md`", moved)], close_only=True)
    if row == "D":
        wf = root / WF
        w = read(wf)
        i = find(w, "- **On Cowork, read the cloud clone with `sed`/`grep`") + 1
        w[i:i] = ["", COWORK_LINE]
        write(wf, w)


# --------------------------------------------------------------------------
# rows F, G, H, I: workflow.md Part 2

WF = "allostatik/workflow.md"
PART2 = "Part 2 of `allostatik/workflow.md`"

F_STAY = [  # kept in view as a second copy, on purpose; the page holds the same words
    "**Stop and ask Colby** when the first of these fires, and only then:",
    "1. The next step needs his hands:",
    "2. A result would change the shape of the session's goal",
    "3. Every way forward is hard to undo.",
    "4. Stuck: the same step failed twice",
    "To stop: put the question in the report's status line",
    "**Continuity.** A `TASK-OPEN` with no `TASK-CLOSED` after it",
]


def row_f(root: Path) -> None:
    wf = root / WF
    lines = read(wf)
    guard(lines, f"`{K}/task-routine.md`", "workflow.md")
    body = take_section_body(lines, "## Task routine", keep_first_para=False)
    stay = [body[find(body, prefix)] for prefix in F_STAY]
    insert_under_heading(lines, "## Task routine", [
        f"**The task routine is in `{K}/task-routine.md`. Read it before the first edit of any piece of work, before you write a `TASK-OPEN` or `TASK-CLOSED` line, before you start a helper agent on a task, and at the close, before you write the log entry: the close folds every report's *For the record*.** A session's approved goal is cut into tasks. Nothing is edited until the task's `TASK-OPEN` line is in the ledger and committed. Only the session close writes `plan.md`, the record's four folders, `knowledge/environment.md` and `knowledge/resources.md`.",
        "",
        "Two parts of the routine stay in view here, because they can come up at any moment. They are a second copy, kept on purpose, word for word; `apply_moves.py` in `knowledge/docs/s61-load-cut/` checked each line against the page when it made the copy.",
        "",
        stay[0],
        "",
        *stay[1:5],
        "",
        stay[5],
        "",
        stay[6],
    ], skip_para=False)
    summary_line(lines)
    write(wf, lines)
    page(root, f"{K}/task-routine.md", "the task routine",
         "before the first edit of any piece of work, before a `TASK-OPEN` or `TASK-CLOSED` line, and before starting a helper agent on a task.",
         PART2, [("Task routine", body)])
    add_to_bundle(root, f"{K}/task-routine.md")


def row_g(root: Path) -> None:
    wf = root / WF
    lines = read(wf)
    guard(lines, f"`{K}/close-additions.md`", "workflow.md")
    close = take_section_body(lines, "## Closing-protocol additions", keep_first_para=True)
    hand = take_section_body(lines, "## Handoff conventions", keep_first_para=True)
    insert_under_heading(lines, "## Closing-protocol additions", [
        f"**This project's own close steps are in `{K}/close-additions.md`. Read it at the moment you read `allostatik/routines/close.md`, before the close's first step.** Its first step comes before anything else in the close: shut the emulator down with `uv run python -m scripts.emulator kill`, never by killing the process directly.",
    ], skip_para=True)
    insert_under_heading(lines, "## Handoff conventions", [
        f"**This project's handoff conventions are in `{K}/close-additions.md`, under *Handoff conventions*. Read them before you write any handoff, and before you name, deliver or commit one.** If this session cannot push, the handoff waits for Colby's push output.",
    ], skip_para=True)
    summary_line(lines)
    write(wf, lines)
    page(root, f"{K}/close-additions.md", "this project's close steps and handoff conventions",
         "at the moment you read `allostatik/routines/close.md`, and before you write any handoff.",
         PART2, [("Closing-protocol additions", close), ("Handoff conventions", hand)])
    add_to_bundle(root, f"{K}/close-additions.md")


H_PARAS = [
    "**The claude.ai project exposes TWO fields",
    "*Test (comparison):* read both fields back",
    "**Compare the rev tag before diffing any body",
    "Found 2026-08-24 (s25), when a parallel conversation",
]


def row_h(root: Path) -> None:
    wf = root / WF
    lines = read(wf)
    guard(lines, f"`{K}/drift-surfaces.md`", "workflow.md")
    moved: list[str] = []
    for prefix in H_PARAS:
        moved += take_block(lines, prefix) + [""]
    i = find(lines, "| `allostatik/deployed/claude-ai-project-instructions.md` |") + 1
    lines[i:i] = [
        "",
        f"**The claude.ai project has two fields, Description and Project instructions, and both rows above are checked. How to compare them, and the check's blind spot, are in `{K}/drift-surfaces.md`. Read it at open step 5 when this surface can read the claude.ai fields, when Colby pastes a field back or says he pasted one, before you edit anything under `allostatik/deployed/`, and before you trust a drift result, pass or fail, from a conversation that has been open a while.** On the global-preferences row, compare the `Rev:` tag before diffing any body; the claude.ai fields have no such stamp yet. Do not pass this check from memory of a paste.",
    ]
    summary_line(lines)
    write(wf, lines)
    page(root, f"{K}/drift-surfaces.md", "the drift-check surfaces: how to compare, and the blind spot",
         "when this surface can read the claude.ai project's fields, when Colby pastes a field back or says he pasted one, before editing anything under `allostatik/deployed/`, and before trusting a drift result from a conversation that has been open a while.",
         PART2, [("Drift-check surfaces", moved[:-1])])
    add_to_bundle(root, f"{K}/drift-surfaces.md")


PANEL_STAY = "- **The adversarial panel is standing procedure here, and it is the session's largest single cost.** Run it on work that is finished, green, self-reviewed, and about to be committed — that is exactly the state in which it has paid, four sessions running (observations #19). Scope it to the diff, never the repo. Skip it for doc-only edits, mechanical refactors the suite already covers, and anything a clean revert undoes."


def row_i(root: Path) -> None:
    wf = root / WF
    lines = read(wf)
    guard(lines, f"`{K}/panel.md`", "workflow.md")
    run = take_block(lines, "- **A render run is `render_course.py --fresh`")
    boot = take_block(lines, "- **Boot the emulator at session open, cold")
    panel = take_block(lines, "- **The adversarial panel is standing procedure here")
    if not panel[0].startswith(PANEL_STAY):
        raise SystemExit("the panel note no longer starts with the words kept in view")
    i = find(lines, "- **Traxgen sessions don't edit the personal layer.**")
    lines[i:i] = [
        f"- **Before any render, any emulator boot or kill, any `adb` command, before you read or report a render's result, and before any GraviTrax app update or change to `android.MEASURED_APP_VERSION`, read `{K}/render.md`.** A render run is `render_course.py --fresh`, or a campaign inside `scripts.emulator.session()` -- never a render against whatever emulator happens to be up. Boot the emulator only if the session will render.",
        "",
        f"{PANEL_STAY} **The three lenses, the measured cost and the worktree rule for the mutation lens are in `{K}/panel.md`. Read it before you start a panel, or any review by fresh agents.**",
        "",
    ]
    summary_line(lines)
    write(wf, lines)
    page(root, f"{K}/panel.md", "the adversarial panel",
         "before you start a panel, or any review by fresh agents.",
         f"{PART2} (*Working notes*)", [("From *Working notes*", panel)])
    page(root, f"{K}/render.md", "renders, the emulator and adb",
         "before any render, any emulator boot or kill, any `adb` command, before you read or report a render's result, and before any GraviTrax app update or change to `android.MEASURED_APP_VERSION`.",
         f"{PART2} (*Working notes*) and `allostatik/knowledge/environment.md`",
         [("From `workflow.md`, *Working notes*", run + [""] + boot)], close_only=True)
    add_to_bundle(root, f"{K}/panel.md")


# --------------------------------------------------------------------------


def main() -> None:
    root = Path(sys.argv[1])
    rows = ALL_ROWS
    if "--rows" in sys.argv:
        rows = sys.argv[sys.argv.index("--rows") + 1].replace(",", "").upper()
    if "A" in rows or "B" in rows:
        rows_ab(root)
    if "I" in rows:  # before E, so render.md opens with the two rules
        row_i(root)
    if "E" in rows:
        env_row(root, "E", ENV_RENDER, "render.md", "renders, the emulator and adb",
                "before any render, any emulator boot or kill, any `adb` command, before you read or report a render's result, and before any GraviTrax app update or change to `android.MEASURED_APP_VERSION`.")
    if "C" in rows:
        env_row(root, "C", ENV_TOOLS, "tools.md", "tools by session",
                "before you run a probe, a board builder, `deliver`, a night or a report script, when you look for the script that does a job, and before you give Colby a command for one.")
    if "D" in rows:
        env_row(root, "D", ENV_SURFACES, "other-surfaces.md", "Cowork, the bridge and cloud sessions",
                "when this session is not Claude Code on the Mac, before its first shell command, and before you write a handoff that may be read on another surface.")
    if "F" in rows:
        row_f(root)
    if "G" in rows:
        row_g(root)
    if "H" in rows:
        row_h(root)
    for quote, source in ((QUOTE_BURST, PLAN_PAGE), (QUOTE_TRAIL_ENDS, f"{K}/tools.md")):
        src = root / source
        if (root / f"{K}/render.md").exists() and src.exists() and quote not in src.read_text():
            raise SystemExit(f"render.md quotes words that are not in {source}: {quote[:60]}")
    print("moved rows:", ",".join(r for r in ALL_ROWS if r in rows))


if __name__ == "__main__":
    main()
