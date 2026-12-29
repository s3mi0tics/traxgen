"""Apply the s61 load cut's moves (rows A to I) to a checkout.

Usage: python3 -B apply_moves.py <repo root> [--rows A,B,C,...]

Every move is word for word: lines leave a file that loads at every start
and are appended, unchanged, to a page that is opened at a named moment.
One pointer line stays behind. Rows A and B are one step (the plan).
The script refuses to run twice on one file, and fails loudly when a line it
expects is missing, so a changed source cannot be half-moved.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ALL_ROWS = "ABCDEFGHI"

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


def find(lines: list[str], prefix: str, start: int = 0) -> int:
    hits = [i for i in range(start, len(lines)) if lines[i].startswith(prefix)]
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
    body = lines[i:j]
    kept: list[str] = []
    moved: list[str] = []
    in_comment = False
    seen_para = not keep_first_para
    for line in body:
        if in_comment or line.startswith("<!--"):
            kept.append(line)
            in_comment = "-->" not in line
            continue
        if not seen_para:
            kept.append(line)
            if line.strip():
                seen_para = True
            continue
        moved.append(line)
    lines[i:j] = kept
    while moved and not moved[0].strip():
        moved.pop(0)
    while moved and not moved[-1].strip():
        moved.pop()
    return moved


def insert_after_heading_para(lines: list[str], heading: str, new: list[str], skip_para: bool) -> None:
    i = find(lines, heading) + 1
    if skip_para:
        while i < len(lines) and not lines[i].strip():
            i += 1
        i += 1  # past the kept paragraph
    lines[i:i] = [""] + new + [""]


def append_page(p: Path, header: list[str], parts: list[tuple[str, list[str]]]) -> None:
    lines = read(p) if p.exists() else header
    for title, body in parts:
        lines += ["", f"## {title}", ""] + body
    write(p, lines)


def guard(lines: list[str], marker: str, name: str) -> None:
    if any(marker in line for line in lines):
        raise SystemExit(f"{name}: already moved ({marker!r} is present)")


# --------------------------------------------------------------------------
# rows A and B: plan.md

PLAN_NEW = """\
**The finished items (4, 5, 6, 10 to 15, 17, 18, 21, 22, 23) and the history of every item below are in `knowledge/docs/plan-parked.md`, under *Retired 2026-12-28 (s61)*, word for word as they stood.** Read that section before you work on an item below, and whenever someone asks what was done on an item, when, or why. Each line below keeps the item's title and what is left.

16. **Harness extraction: campaigns adopt `emulator.session()` and `wait_for_main_menu`, and their own `SETTLE_SECONDS` sleeps retire** — *relatedness* — one harness batch. **s58:** `start_campaign`, `_arrival_record`, `test_graph`'s imports from `scripts/` (s58-t7), and `tap_time` and `frame_times` in `RenderResult` (s58-t49) are done. Left: campaigns on `by_link=True`.
1. **Design the port-taxonomy instrument** — the attack on open unknown #7. *learning*. What remains of item 1: the vision-channel gate (zoom probe), chain-probe oracle semantics (well-formed vs completes-the-run), and where the committed record store lives in the repo.
19. **The harness checks that the marble finishes** -- built (D093), wired (D094) and run over the record (D095). **s57:** GOAL_BASIN done (D113, D117); FINISH_TRIGGER and FINISH_ARENA left.
20. **An unattended loop: the work runs between Colby's gates** -- **s56: decided (D132)** -- all five; the proposal is `knowledge/docs/unattended-loop-proposal.md`. **s58: the first live night ran under `scripts.night`** (s58-t2, D132). Left: #47 and the swap rule (Colby's calls #4 and #1).
2. **M5.a proper: traversal over the track graph** — `traxgen/track_graph.py` (D096). **s55:** the checker walks rails and heights (D123), the THREEWAY (D124), a level's drop pieces into a catch (D125) and the cannon's climb (D126). Every piece in Colby's set has a rule.
3. **Wire polling into `render_course`** — **s58:** the link load and `after_render_load` are polls, at tolerance 0.05 (s58-t12, t22, t28); a sidecar names each polled step (s58-t32). Still fixed sleeps: `after_load` on the typed route (its screen is the animating main menu, so stillness cannot poll it), the keyboard steps, the cleanup waits and `after_tap`.
7. **The two remaining s24 panel recommendations, each enacted green and each a real change** — (a) **DONE 2026-12-01 (s55-t47), re-verified s57-t7**. (b) **DONE 2026-12-08 (s58-t34)**.
8. **Teach the library the SkyTrax era** — **s57-t4: done for types and parser**, at upstream `e5a3d692e132`. `mine_ports.py` and the probe scripts are not committed yet.
9. **Re-verify `local_hex_position` honoring under the harness** — promote the tentative finding to resolved or falsify it; the manual-loop evidence is tainted by the clipboard failure. *bake-time* — cheap now that sweeps are routine.
24. **Keep looking for other finish signals;** **s53: answered** -- (a) the phone's log is silent (s53-t6); (b) is now the deciding check (D117, s53-t7, t8); the burst reads either celebration as a second opinion (D116). Left: the trail on harder cases (order step 2), and (c)/(d) only if the trail fails somewhere.
""".split("\n")


def rows_ab(root: Path) -> None:
    plan = root / "allostatik/plan.md"
    lines = read(plan)
    guard(lines, "Retired 2026-12-28 (s61)", "plan.md")
    i = find(lines, "12. ~~**Tile-kind terms")
    j = find(lines, "## Triggered reviews")
    old = lines[i:j]
    while old and not old[-1].strip():
        old.pop()
    lines[i:j] = PLAN_NEW + [""]
    write(plan, lines)
    parked = root / "allostatik/knowledge/docs/plan-parked.md"
    p = read(parked)
    p += [
        "",
        "## Retired 2026-12-28 (s61) — from *Sequenced work in flight*",
        "",
        "Moved word for word in s61's load cut: every numbered item of `plan.md` as it stood at commit `9b76433`, finished and live alike, in the plan's own order. `plan.md` keeps each live item's title and what is left.",
        "",
    ] + old
    write(parked, p)


# --------------------------------------------------------------------------
# rows C, D, E: environment.md

ENV = "allostatik/knowledge/environment.md"

ENV_TOOLS = [  # row C
    "- **A piece's ring test board**",
    "- **Two marbles at one switch**",
    "- **s58 tools.**",
    "- **s57 tools.**",
    "- **s52 tools.**",
    "- **s55 tools, reopened.**",
    "- **s55 tools.**",
    "- **s54 tools.**",
    "- **s53 tools.**",
    "- **Two s50 probes**",
    "- **A level board's drop piece belongs",
    "- **`night.json`'s round folders are absolute paths",
    "- **`probe_finish_frames` has no `--help`",
]
ENV_SURFACES = [  # row D
    "- **The work now runs in a container",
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

ENV_POINTER_HEAD = "- **Three pages hold the rest of this file, moved word for word in s61. Open each at its moment:**"
ENV_POINTERS = {
    "E": "  - `allostatik/knowledge/render.md`: before any render, any emulator boot or kill, any `adb` command, and before you read or report a render's result. It holds the AVD, the app version, the launch timing and the emulator's gotchas.",
    "C": "  - `allostatik/knowledge/tools.md`: before you run or look for a script under `scripts/`, and before you give Colby a command for one. It holds the tool lists by session, s50 to s58.",
    "D": "  - `allostatik/knowledge/other-surfaces.md`: when this session is not Claude Code on the Mac (Cowork, the bridge VM, a claude.ai cloud session, the container), and before you write a handoff that may be read on one.",
}


def env_row(root: Path, row: str, prefixes: list[str], page: str, title: str, when: str) -> None:
    env = root / ENV
    lines = read(env)
    guard(lines, f"`allostatik/knowledge/{page}`", "environment.md")
    moved: list[str] = []
    for prefix in prefixes:
        moved += take_block(lines, prefix)
    if not any(line == ENV_POINTER_HEAD for line in lines):
        i = find(lines, "## Runtime") + 1
        lines[i:i] = ["", ENV_POINTER_HEAD]
    i = find(lines, ENV_POINTER_HEAD) + 1
    while i < len(lines) and lines[i].startswith("  - "):
        i += 1
    lines[i:i] = [ENV_POINTERS[row]]
    write(env, lines)
    header = [
        f"# traxgen: {title}",
        "",
        f"**Read this {when}**",
        "",
        "Moved word for word from `allostatik/knowledge/environment.md` in s61's load cut. It is not loaded at the start. New entries of this kind go here, not there.",
    ]
    append_page(root / "allostatik/knowledge" / page, header, [("From `environment.md`", moved)])


# --------------------------------------------------------------------------
# rows F, G, H, I: workflow.md Part 2

WF = "allostatik/workflow.md"


def wf_page(root: Path, page: str, title: str, when: str, parts: list[tuple[str, list[str]]]) -> None:
    header = [
        f"# traxgen: {title}",
        "",
        f"**Read this {when}**",
        "",
        "Moved word for word from Part 2 of `allostatik/workflow.md` in s61's load cut. It is not loaded at the start. It is this project's own text, not Allostatik's.",
    ]
    append_page(root / "allostatik/knowledge" / page, header, parts)


def row_f(root: Path) -> None:
    wf = root / WF
    lines = read(wf)
    guard(lines, "`allostatik/knowledge/task-routine.md`", "workflow.md")
    body = take_section_body(lines, "## Task routine", keep_first_para=False)
    insert_after_heading_para(lines, "## Task routine", [
        "**The task routine is in `allostatik/knowledge/task-routine.md`. Read it before the first edit of any piece of work, before you write a `TASK-OPEN` or `TASK-CLOSED` line, before you start a helper agent on a task, and when the open or the close finds a task left open.** A session's approved goal is cut into tasks. Nothing is edited until the task's `TASK-OPEN` line is in the ledger and committed, and only the session close writes `plan.md`, the record's folders, `knowledge/environment.md` and `knowledge/resources.md`.",
    ], skip_para=False)
    write(wf, lines)
    wf_page(root, "task-routine.md", "the task routine",
            "before the first edit of any piece of work, before a `TASK-OPEN` or `TASK-CLOSED` line, before starting a helper agent on a task, and when a task is found left open.",
            [("Task routine", body)])


def row_g(root: Path) -> None:
    wf = root / WF
    lines = read(wf)
    guard(lines, "`allostatik/knowledge/close-additions.md`", "workflow.md")
    close = take_section_body(lines, "## Closing-protocol additions", keep_first_para=True)
    hand = take_section_body(lines, "## Handoff conventions", keep_first_para=True)
    insert_after_heading_para(lines, "## Closing-protocol additions", [
        "**This project's own close steps are in `allostatik/knowledge/close-additions.md`. Read it at the moment you read `allostatik/routines/close.md`, before the close's first step.** Its first step comes before anything else in the close: shut the emulator down.",
    ], skip_para=True)
    insert_after_heading_para(lines, "## Handoff conventions", [
        "**This project's handoff conventions are in `allostatik/knowledge/close-additions.md`, under *Handoff conventions*. Read them before you write any handoff, and before you name, deliver or commit one.**",
    ], skip_para=True)
    write(wf, lines)
    wf_page(root, "close-additions.md", "this project's close steps and handoff conventions",
            "at the moment you read `allostatik/routines/close.md`, and before you write any handoff.",
            [("Closing-protocol additions", close), ("Handoff conventions", hand)])


H_PARAS = [
    "**The claude.ai project exposes TWO fields",
    "*Test (comparison):* read both fields back",
    "**Compare the rev tag before diffing any body",
    "Found 2026-08-24 (s25), when a parallel conversation",
]


def row_h(root: Path) -> None:
    wf = root / WF
    lines = read(wf)
    guard(lines, "`allostatik/knowledge/drift-surfaces.md`", "workflow.md")
    moved: list[str] = []
    for prefix in H_PARAS:
        moved += take_block(lines, prefix) + [""]
    i = find(lines, "| `allostatik/deployed/claude-ai-project-instructions.md` |") + 1
    lines[i:i] = [
        "",
        "**The claude.ai project has two fields, Description and Project instructions, and both rows above are checked. How to compare them, and the check's blind spot, are in `allostatik/knowledge/drift-surfaces.md`. Read it when this surface can read the claude.ai fields, when Colby pastes a field back or says he pasted one, and before you edit anything under `allostatik/deployed/`.** Do not pass this check from memory of a paste.",
    ]
    write(wf, lines)
    wf_page(root, "drift-surfaces.md", "the claude.ai drift-check surfaces",
            "when this surface can read the claude.ai project's fields, when Colby pastes a field back or says he pasted one, and before editing anything under `allostatik/deployed/`.",
            [("Drift-check surfaces", moved[:-1])])


def row_i(root: Path) -> None:
    wf = root / WF
    lines = read(wf)
    guard(lines, "`allostatik/knowledge/panel.md`", "workflow.md")
    run = take_block(lines, "- **A render run is `render_course.py --fresh`")
    boot = take_block(lines, "- **Boot the emulator at session open, cold")
    panel = take_block(lines, "- **The adversarial panel is standing procedure here")
    i = find(lines, "- **Traxgen sessions don't edit the personal layer.**")
    lines[i:i] = [
        "- **Before any render, emulator boot or `adb` command, read `allostatik/knowledge/render.md`.** A render run is `render_course.py --fresh`, or a campaign inside `scripts.emulator.session()` -- never a render against whatever emulator happens to be up. Boot the emulator only if the session will render.",
        "",
        "- **Before you commit finished code, read `allostatik/knowledge/panel.md`: the adversarial panel is standing procedure here.** Skip it for doc-only edits.",
        "",
    ]
    write(wf, lines)
    header = [
        "# traxgen: the adversarial panel",
        "",
        "**Read this before you commit finished code, and before you start any review by fresh agents.**",
        "",
        "Moved word for word from Part 2 of `allostatik/workflow.md` (*Working notes*) in s61's load cut. It is not loaded at the start.",
    ]
    append_page(root / "allostatik/knowledge/panel.md", header, [("From *Working notes*", panel)])
    render = root / "allostatik/knowledge/render.md"
    header = [
        "# traxgen: renders, the emulator and adb",
        "",
        "**Read this before any render, any emulator boot or kill, any `adb` command, and before you read or report a render's result.**",
        "",
        "Moved word for word in s61's load cut. It is not loaded at the start.",
    ]
    append_page(render, header, [("From `workflow.md`, *Working notes*", run + [""] + boot)])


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
                "before any render, any emulator boot or kill, any `adb` command, and before you read or report a render's result.")
    if "C" in rows:
        env_row(root, "C", ENV_TOOLS, "tools.md", "tools by session",
                "before you run or look for a script under `scripts/`, and before you give Colby a command for one.")
    if "D" in rows:
        env_row(root, "D", ENV_SURFACES, "other-surfaces.md", "Cowork, the bridge, cloud sessions and the container",
                "when this session is not Claude Code on the Mac, and before you write a handoff that may be read on another surface.")
    if "F" in rows:
        row_f(root)
    if "G" in rows:
        row_g(root)
    if "H" in rows:
        row_h(root)
    print("moved rows:", ",".join(r for r in ALL_ROWS if r in rows))


if __name__ == "__main__":
    main()
