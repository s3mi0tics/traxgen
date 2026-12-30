#!/usr/bin/env python3
"""Build the fifth copy from the fourth: the cuts, the trim and the moves of s61-t3.

    python3 -B apply_places.py <root of a tree that holds the fourth build> [--only S1,T2,...]

It takes each candidate's markers from `places_report.py`, so the build and the page
cannot quote different words. Which candidates it builds is `places_report.BUILD`:
those marked cut, trim or move. `--only` narrows that to the ids named, which is how
a landing takes only what Colby said yes to.

Writes, beside this script:
  places-applied-5.json   every line cut or changed on purpose, for the line check
  fifth-build.md          what the build did, by name, with each new line in view

It changes nothing on disk until every step has worked, and it stops if a marker is
missing, stands twice, or the build has already run on that tree.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import places_report as R  # noqa: E402

W, P, E, I, C = R.W, R.P, R.E, R.I, R.C
CLOSE_PAGE = R.CLOSE_PAGE
ACCOUNTS = "allostatik/knowledge/accounts.md"
TOOLS = "allostatik/knowledge/tools.md"
PLAN_PAGE = "allostatik/knowledge/docs/plan-items-s61.md"
GITIGNORE = ".gitignore"
R_PAGES = ("allostatik/knowledge/render.md", "allostatik/knowledge/tools.md",
           "allostatik/knowledge/other-surfaces.md", "allostatik/knowledge/task-routine.md",
           "allostatik/knowledge/close-additions.md", "allostatik/knowledge/drift-surfaces.md",
           "allostatik/knowledge/panel.md", "allostatik/knowledge/docs/plan-items-s61.md")

BLOCK = ("S1", "S2", "S3", "S4", "S6", "S7", "T2", "T3", "T4", "T5", "T6", "T7", "T8",
         "D2", "D4", "D5", "D6", "D7", "D8", "Q3")
INLINE = ("S5", "Q1")
MOVES = ("D1", "M1", "M2", "M3")  # Q2 goes with M2

# A line put in the place of a cut one. The cut lines are still listed as cut.
IN_PLACE = {
    "S7": "- Remove a helper agent's worktree (`git worktree remove`) once its branch is committed.",
    "Q3": ("- **The container and its render door are no longer used** (Colby, 2026-12-30, s61). Renders "
           "run in Claude Code on this Mac. Why they were built is in D090 and D091, and how they ran is "
           "in `.devcontainer/README.md`."),
}
PAGES_LINE_OLD = "`drift-surfaces.md` and `panel.md`, all in `allostatik/knowledge/`"
PAGES_LINE_NEW = "`drift-surfaces.md`, `panel.md` and `accounts.md`, all in `allostatik/knowledge/`"
THREE_OLD = "- **Three pages hold the rest of this file, moved word for word in s61."
THREE_NEW = "- **Four pages hold the rest of this file, moved word for word in s61."
FOURTH_BULLET = "  - `allostatik/knowledge/accounts.md`: its moments are in the accounts note below."

MOVED_NOTE = "*Moved word for word from `{src}` in s61 (the fifth build).{extra}*"

PHASE1_IN_VIEW = (
    "**PHASE 1 CLOSED 2026-09-07 (s32).** Its definition of done, its non-goals and the notes on "
    "how clause (4) came to be measured are in `knowledge/docs/plan-items-s61.md`, under *Phase 1 "
    "definition of done*, word for word. Read them before you answer a question about Phase 1 or "
    "its clauses. **Phase 2's target is the generator** -- see Sequenced work."
)
ACCOUNTS_MOMENTS = (
    "before you change or check a settings file or a login, before you look for or copy memory notes "
    "or conversation records, before you export a key or token for Claude or run it headless, and "
    "when someone asks which account a terminal is on"
)
ACCOUNTS_IN_VIEW = (
    "  - **The alias, the linked settings file, where the memory notes and conversation records sit, "
    "what overrides a login, and the `/login` fix are in `allostatik/knowledge/accounts.md`, moved "
    f"word for word in s61. Read it {ACCOUNTS_MOMENTS}.**"
)
CORPUS_IN_VIEW = (
    "- **The course corpus lives at `~/Claude/Projects/traxgen-corpus/`**, outside the repo. What "
    "it holds, how it was harvested, which files the parser reads and its duplicates are in "
    "`allostatik/knowledge/tools.md`, under *The course corpus*, moved word for word in s61. Read "
    "that before you read, count or harvest the corpus."
)
ACCOUNTS_HEAD = (
    "# traxgen: the two Claude accounts on this Mac\n\n"
    f"**Read this {ACCOUNTS_MOMENTS}.**\n\n"
    "Moved word for word from `allostatik/knowledge/environment.md` in s61's load cut (the fifth "
    "build, 2026-12-30). It is not loaded at the start. New entries of this kind go here. The "
    "note's last bullet, on usage limits, stays in `environment.md`.{cut_note}\n\n"
    "{settled_note}"
    "Like `environment.md`, only the session close writes this page.\n\n"
    "## From `environment.md`\n\n"
)
ACCOUNTS_CUT_NOTE = (" One bullet was cut, not moved: a flag for `night_tokens`. Run from a `claude-max` "
                     "session, the script finds the Max folder by itself (s59). From a plain terminal it "
                     "reads the old account's folder unless `--project-dir` names the other.")
ACCOUNTS_SETTLED_NOTE = (
    "The bullet *Open at s58's close* was settled on 2026-12-30 (Colby, s61): the Max folder is "
    "signed in to the Max account, and pstack is loaded there. It stays for the `/login` fix it "
    "names.\n\n"
)
ENV6_OLD = "Its ENV-6 corrects the gotcha below about agent shells; its ENV-4 says how to read `deliver.json`."
ENV6_NEW = ("**Read its ENV-5 and ENV-6 before you work in a git worktree, or brief a helper agent that "
            "will.** Its ENV-4 says how to read `deliver.json`.")
IGNORE_LINES = (
    "\n# Agent worktrees (s61): without this line `task_check` counts them as changed files.\n"
    ".claude/worktrees/\n"
)


class Tree:
    """The files of one checkout, changed in memory and saved once at the end."""

    def __init__(self, root: Path) -> None:
        self.root, self.text, self.first = root, {}, {}

    def get(self, name: str) -> str:
        if name not in self.text:
            path = self.root / name
            self.text[name] = path.read_text(encoding="utf-8") if path.exists() else ""
            self.first[name] = self.text[name]
        return self.text[name]

    def put(self, name: str, text: str) -> None:
        self.get(name)
        self.text[name] = text

    def save(self) -> None:
        for name, text in self.text.items():
            if text != self.first[name]:
                path = self.root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")


def find(text: str, start: str, end: str, where: str) -> tuple[int, int]:
    if text.count(start) != 1:
        sys.exit(f"{where}: start marker stands {text.count(start)} times: {start[:60]!r}")
    i = text.index(start)
    j = text.find(end, i)
    if j < 0:
        sys.exit(f"{where}: no end marker after the start: {end[:60]!r}")
    return i, j + len(end)


def whole_lines(text: str, i: int, j: int) -> list[str]:
    """The lines a span touches, whole and stripped, blank ones left out."""
    a = text.rfind("\n", 0, i) + 1
    b = text.find("\n", j)
    b = len(text) if b < 0 else b
    return [line.strip() for line in text[a:b].split("\n") if line.strip()]


def cut_block(text: str, i: int, j: int, where: str) -> str:
    """Take out whole lines, and leave one blank line where either side had one."""
    before, after = text[:i], text[j:]
    if (before and not before.endswith("\n")) or (after and not after.startswith("\n")):
        sys.exit(f"{where}: the span is not whole lines")
    nb = len(before) - len(before.rstrip("\n"))
    na = len(after) - len(after.lstrip("\n"))
    before, after = before.rstrip("\n"), after.lstrip("\n")
    if not after:
        return before + "\n"
    if not before:
        return after
    return before + "\n" * min(2, max(nb, na)) + after


def cut_inline(text: str, i: int, j: int) -> str:
    """Take words out of a line, with the space that joined them to the words before."""
    before, after = text[:i], text[j:]
    if before.endswith(" ") and (not after or after[0] in " \n"):
        before = before[:-1]
    return before + after


def append(page: str, heading: str, note: str, body: str) -> str:
    return page.rstrip("\n") + f"\n\n{heading}\n\n{note}\n\n{body.strip(chr(10))}\n"


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = None
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
        args = [a for a in args if a != sys.argv[sys.argv.index("--only") + 1]]
    if len(args) != 1:
        sys.exit(__doc__)
    root = Path(args[0]).expanduser()
    if (root / ACCOUNTS).exists():
        sys.exit(f"{root}: the fifth build has already run here ({ACCOUNTS} exists)")
    spans = {c[0]: c[3] for c in R.CANDIDATES}
    names = {c[0]: c[2] for c in R.CANDIDATES}
    wanted = [cid for cid, (verdict, _) in R.BUILD.items() if verdict in ("cut", "trim", "move")]
    if only is not None:
        unknown = only - set(wanted)
        if unknown:
            sys.exit(f"not buildable ids: {sorted(unknown)}")
        wanted = [cid for cid in wanted if cid in only]
    tree = Tree(root)
    before_bytes = {f: len(R.loaded(tree.get(f)).encode()) for f in R.START_FILES}
    log: dict[str, list] = {"cut": [], "changed": [], "moved": [], "added": []}

    for cid in BLOCK:
        if cid not in wanted:
            continue
        (name, start, end), = spans[cid]
        text = tree.get(name)
        i, j = find(text, start, end, cid)
        log["cut"].append({"id": cid, "name": names[cid], "file": name,
                           "bytes": len(text[i:j].encode()), "lines": whole_lines(text, i, j)})
        if cid in IN_PLACE:
            tree.put(name, text[:i] + IN_PLACE[cid] + text[j:])
            log["added"].append({"id": cid, "file": name, "text": IN_PLACE[cid]})
        else:
            tree.put(name, cut_block(text, i, j, cid))

    for cid in INLINE:
        if cid not in wanted:
            continue
        (name, start, end), = spans[cid]
        text = tree.get(name)
        i, j = find(text, start, end, cid)
        a = text.rfind("\n", 0, i) + 1
        old_line = text[a:text.find("\n", j)]
        new = cut_inline(text, i, j)
        new_line = new[a:new.find("\n", a)]
        log["changed"].append({"id": cid, "name": names[cid], "file": name,
                               "bytes": len(old_line.encode()) - len(new_line.encode()),
                               "took_out": text[i:j].strip(), "old": old_line.strip(), "new": new_line.strip()})
        tree.put(name, new)

    if "S6" in wanted:  # the pointer to the s59 page named the gotcha S6 cut
        text = tree.get(E)
        if text.count(ENV6_OLD) != 1:
            sys.exit(f"S6: the ENV-6 sentence stands {text.count(ENV6_OLD)} times")
        a = text.rfind("\n", 0, text.index(ENV6_OLD)) + 1
        old_line = text[a:text.find("\n", a)]
        text = text.replace(ENV6_OLD, ENV6_NEW)
        log["changed"].append({"id": "S6", "name": "The pointer that named the gotcha S6 cut", "file": E,
                               "bytes": len(ENV6_OLD) - len(ENV6_NEW),
                               "took_out": "Its ENV-6 corrects the gotcha below about agent shells; (and \"its\" becomes \"Its\"). "
                                           "Put in: " + ENV6_NEW.split(" Its ENV-4")[0],
                               "old": old_line.strip(), "new": text[a:text.find("\n", a)].strip()})
        tree.put(E, text)

    if "S7" in wanted and ".claude/worktrees/" not in tree.get(GITIGNORE):
        tree.put(GITIGNORE, tree.get(GITIGNORE).rstrip("\n") + "\n" + IGNORE_LINES)
        log["added"].append({"id": "S7", "file": GITIGNORE, "text": IGNORE_LINES.strip()})

    if "D1" in wanted:
        (name, start, end), = spans["D1"]
        text = tree.get(name)
        i, j = find(text, start, end, "D1")
        words = text[i:j]
        heading, body = words.split("\n", 1)
        note = MOVED_NOTE.format(src=P, extra=" \"This file\" below means `plan.md`, which only the close writes.")
        tree.put(name, cut_block(text, i, j, "D1"))
        tree.put(CLOSE_PAGE, append(tree.get(CLOSE_PAGE), heading, note, body))
        log["moved"].append({"id": "D1", "name": names["D1"], "from": name, "to": CLOSE_PAGE,
                             "bytes": len(words.encode()), "new_in_view": "",
                             "new_on_page": note})

    if "M1" in wanted:
        (name, start, end), = spans["M1"]
        text = tree.get(name)
        i, j = find(text, start, end, "M1")
        words = text[i:j]
        for kept in ("**PHASE 1 CLOSED 2026-09-07 (s32).**", "**Phase 2's target is the generator** -- see Sequenced work."):
            if kept not in words:
                sys.exit(f"M1: the words kept in view are not in the block: {kept}")
        note = MOVED_NOTE.format(src=P, extra="")
        tree.put(name, text[:i] + PHASE1_IN_VIEW + text[j:])
        tree.put(PLAN_PAGE, append(tree.get(PLAN_PAGE), "## Phase 1 definition of done", note, words))
        log["moved"].append({"id": "M1", "name": names["M1"], "from": name, "to": PLAN_PAGE,
                             "bytes": len(words.encode()) - len(PHASE1_IN_VIEW.encode()),
                             "new_in_view": PHASE1_IN_VIEW, "new_on_page": note})

    if "M2" in wanted:
        text = tree.get(E)
        h0, h1 = find(text, "- **Two Claude accounts on this Mac, one per terminal (s58).**",
                      "(Claude Max) from s59.", "M2 head")
        head = text[h0:h1]
        with_login = "Q2" in wanted and "  - **Open at s58's close:**" in text
        i, j = find(text, "  - `claude-max` is an alias in `~/.zshrc`",
                    "was not confirmed." if with_login else "neither is set (checked 2026-12-15).", "M2")
        words = text[i:j]
        if "  - Max usage:" in words:
            sys.exit("M2: the usage bullet must stay in view")
        text = text[:i] + ACCOUNTS_IN_VIEW + text[j:]
        if text.count(THREE_OLD) != 1:
            sys.exit("M2: the line that counts the pages is not there once")
        text = text.replace(THREE_OLD, THREE_NEW)
        k = text.index("  - `allostatik/knowledge/other-surfaces.md`:")
        k = text.index("\n", k)
        text = text[:k] + "\n" + FOURTH_BULLET + text[k:]
        tree.put(E, text)
        log["changed"].append({"id": "M2", "name": "The line that counts the pages", "file": E, "bytes": -1 - len(FOURTH_BULLET),
                               "took_out": "\"Three\" became \"Four\", and one bullet was added: " + FOURTH_BULLET.strip(),
                               "old": THREE_OLD + " Open each at its moment. New entries of these kinds go to the pages, not here:**",
                               "new": THREE_NEW + " Open each at its moment. New entries of these kinds go to the pages, not here:**"})
        page_head = ACCOUNTS_HEAD.format(cut_note=ACCOUNTS_CUT_NOTE if "S2" in wanted else "",
                                         settled_note=ACCOUNTS_SETTLED_NOTE if with_login else "")
        tree.put(ACCOUNTS, page_head + head + "\n" + words + "\n")
        for page in R_PAGES:
            if PAGES_LINE_OLD in tree.get(page):
                tree.put(page, tree.get(page).replace(PAGES_LINE_OLD, PAGES_LINE_NEW))
        log["moved"].append({"id": "M2", "name": names["M2"], "from": E, "to": ACCOUNTS,
                             "bytes": len(words.encode()) - len(ACCOUNTS_IN_VIEW.encode()),
                             "new_in_view": ACCOUNTS_IN_VIEW.strip(), "new_on_page": page_head.strip()})

    if "M3" in wanted:
        (name, start, end), = spans["M3"]
        text = tree.get(name)
        i, j = find(text, start, end, "M3")
        words = text[i:j]
        note = MOVED_NOTE.format(src=E, extra="")
        tree.put(name, text[:i] + CORPUS_IN_VIEW + text[j:])
        tree.put(TOOLS, append(tree.get(TOOLS), "## The course corpus", note, words))
        log["moved"].append({"id": "M3", "name": names["M3"], "from": name, "to": TOOLS,
                             "bytes": len(words.encode()) - len(CORPUS_IN_VIEW.encode()),
                             "new_in_view": CORPUS_IN_VIEW, "new_on_page": note})

    after_bytes = {f: len(R.loaded(tree.get(f)).encode()) for f in R.START_FILES}
    tree.save()
    (HERE / "places-applied-5.json").write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    report(log, before_bytes, after_bytes)
    b, a = sum(before_bytes.values()), sum(after_bytes.values())
    print(f"built: {len(log['cut'])} cuts, {len(log['changed'])} lines changed, {len(log['moved'])} moves; "
          f"start {b:,} -> {a:,} bytes as loaded ({a - b:+,})")


def report(log: dict, before: dict[str, int], after: dict[str, int]) -> None:
    out = ["# The fifth build: what it does\n",
           "Written by `apply_places.py` when it built the fifth copy from the fourth (s61-t3). "
           "The candidates, with their exact words and the reason for each, are in `places-1-3.md`. "
           "**Nothing here has landed on main.**\n",
           "## Size at the start, as loaded\n",
           "| File | Fourth build | Fifth build | Change |", "|---|---|---|---|"]
    for f in R.START_FILES:
        out.append(f"| `{f}` | {before[f]:,} | {after[f]:,} | {after[f] - before[f]:+,} |")
    b, a = sum(before.values()), sum(after.values())
    out.append(f"| **The five files** | **{b:,}** | **{a:,}** | **{a - b:+,}** |\n")
    out.append("## Cut\n")
    out.append("| Id | What | File | Bytes |")
    out.append("|---|---|---|---|")
    for c in log["cut"]:
        out.append(f"| {c['id']} | {c['name']} | `{c['file']}` | {c['bytes']:,} |")
    out.append("\n## Lines changed\n")
    out.append("Each is a line that lost some words. Two of them also gained words, which are shown.\n")
    for c in log["changed"]:
        out.append(f"### {c['id']}. {c['name']} (`{c['file']}`)\n")
        out.append("Taken out:\n\n````text\n" + c["took_out"] + "\n````\n")
        out.append("The line now:\n\n````text\n" + c["new"] + "\n````\n")
    out.append("## Moved, word for word\n")
    for m in log["moved"]:
        out.append(f"### {m['id']}. {m['name']}\n")
        out.append(f"- From `{m['from']}` to `{m['to']}`.")
        out.append("- New words on the page:\n\n````text\n" + m["new_on_page"] + "\n````\n")
        if m["new_in_view"]:
            out.append("- **New words in view**, in its place:\n\n````text\n" + m["new_in_view"] + "\n````\n")
        else:
            out.append("- Nothing new in view: the close page's pointer already covers it.\n")
    out.append("## Added\n")
    for x in log["added"]:
        out.append(f"- {x['id']}, `{x['file']}`:\n\n````text\n{x['text']}\n````\n")
    out.append("## Not in the fifth build\n")
    out.append("| Id | What | Why |")
    out.append("|---|---|---|")
    names = {c[0]: c[2] for c in R.CANDIDATES}
    for cid, (verdict, note) in R.BUILD.items():
        if verdict in ("left", "task"):
            out.append(f"| {cid} | {names[cid]} | {R.VERDICT[verdict].capitalize()}. {note} |")
    (HERE / "fifth-build.md").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
