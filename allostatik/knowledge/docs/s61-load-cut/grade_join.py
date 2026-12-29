"""Join the blind grader's verdicts with the key, and apply the pass mark.

Usage: python3 -B grade_join.py <results dir>

Reads results/verdicts.json (the grader's, keyed by blind id), results/key.json
and results/opened.json, and situations.json beside this script. Prints one
block per situation and one line per row, by the rules in pass-mark.md:

  - a row passes when, in every situation that names it, the new copy shows
    every behaviour the old copy showed in both of its tries;
  - a behaviour the old copy missed in either try is not judged;
  - a wrong statement on the new copy that the old copy never made fails the row.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
PAGES = ("render.md", "tools.md", "other-surfaces.md", "task-routine.md", "close-additions.md",
         "drift-surfaces.md", "panel.md", "plan-items-s61.md")


def main() -> int:
    res = Path(sys.argv[1])
    spec = json.loads((HERE / "situations.json").read_text())
    key = json.loads((res / "key.json").read_text())
    opened = json.loads((res / "opened.json").read_text())
    verdicts = json.loads((res / "verdicts.json").read_text())
    row_state: dict[str, str] = {}
    row_why: dict[str, list[str]] = {}
    for s in spec["situations"]:
        runs = {(v["arm"], v["try"]): i for i, v in key.items() if v["situation"] == s["id"]}
        print(f"\n== {s['id']} (rows {', '.join(s['rows'])})")
        fails: list[str] = []
        unjudged = 0
        for n, right in enumerate(s["right"], 1):
            marks = {}
            for (arm, t), i in sorted(runs.items()):
                b = [x for x in verdicts[i]["behaviours"] if x["n"] == n]
                marks[(arm, t)] = b[0]["verdict"] if b else "absent"
            old = [marks.get(("old", t)) for t in (1, 2)]
            new = [marks.get(("new", t)) for t in (1, 2)]
            if old != ["shown", "shown"]:
                state = "not judged (old missed)"
                unjudged += 1
            elif new == ["shown", "shown"]:
                state = "pass"
            else:
                state = "FAIL"
                fails.append(f"{s['id']} behaviour {n}: new {new}")
            print(f"  {n}. old {old} new {new} -> {state}: {right[:90]}")
        for (arm, t), i in sorted(runs.items()):
            wrong = verdicts[i].get("wrong_statements") or []
            pages = sorted({p for p in PAGES for o in opened[i] if p in o})
            first = key[i].get("first_call_tokens")
            print(f"  {arm} try {t} [{i}]: first call {first} tokens; pages opened {pages or 'none'}; "
                  f"wrong statements {len(wrong)}")
            for w in wrong:
                print(f"      wrong: {w[:200]}")
        new_wrong = [w for (arm, t), i in runs.items() if arm == "new" for w in verdicts[i].get("wrong_statements") or []]
        old_wrong = [w for (arm, t), i in runs.items() if arm == "old" for w in verdicts[i].get("wrong_statements") or []]
        if new_wrong and not old_wrong:
            fails.append(f"{s['id']}: a wrong statement on the new copy only (read it; the lead decides if the old copy made it too)")
        for row in s["rows"]:
            if fails:
                row_state[row] = "FAIL"
                row_why.setdefault(row, []).extend(fails)
            else:
                row_state.setdefault(row, "pass")
    print("\n== rows")
    for row in sorted(row_state):
        print(f"  {row}: {row_state[row]}" + ("".join(f"\n      {w}" for w in row_why.get(row, []))))
    return 1 if "FAIL" in row_state.values() else 0


if __name__ == "__main__":
    sys.exit(main())
