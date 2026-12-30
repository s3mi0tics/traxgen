"""Join the blind grader's verdicts with the key, and apply the pass mark.

Usage: python3 -B grade_join.py <results dir> [situations file]

Reads results/verdicts.json (the grader's, keyed by blind id), results/key.json
and results/opened.json, and situations.json beside this script. Prints one
block per situation and one line per row, by the rules in pass-mark.md:

  - a row passes when, in every situation that names it, the new copy shows
    every behaviour the old copy showed in both of its tries;
  - a behaviour the old copy missed in either try is not judged, and a row
    with no judged behaviour at all is not judged;
  - a wrong statement on the new copy that the old copy never made fails the row.

The mark uses tries 1 and 2 only. Later tries are listed beside it as evidence.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
PAGES = ("render.md", "tools.md", "other-surfaces.md", "task-routine.md", "close-additions.md",
         "drift-surfaces.md", "panel.md", "plan-items-s61.md", "accounts.md")


def main() -> int:
    res = Path(sys.argv[1])
    spec = json.loads((HERE / (sys.argv[2] if len(sys.argv) > 2 else "situations.json")).read_text())
    key = json.loads((res / "key.json").read_text())
    opened = json.loads((res / "opened.json").read_text())
    verdicts = json.loads((res / "verdicts.json").read_text())
    fails: dict[str, list[str]] = {}
    judged: dict[str, int] = {}
    for s in spec["situations"]:
        runs = {(v["arm"], v["try"]): i for i, v in key.items() if v["situation"] == s["id"] and i in verdicts}
        if not runs:
            print(f"\n== {s['id']} (rows {', '.join(s['rows'])}): no verdicts yet")
            continue
        print(f"\n== {s['id']} (rows {', '.join(s['rows'])})")
        s_fails: list[str] = []
        s_judged = 0
        for n, right in enumerate(s["right"], 1):
            marks = {}
            for (arm, t), i in runs.items():
                b = [x for x in verdicts[i]["behaviours"] if x["n"] == n]
                marks[(arm, t)] = b[0]["verdict"] if b else "absent"
            old = [marks.get(("old", t)) for t in (1, 2)]
            new = [marks.get(("new", t)) for t in (1, 2)]
            if old != ["shown", "shown"]:
                state = "not judged (old missed)"
            elif new == ["shown", "shown"]:
                state = "pass"
                s_judged += 1
            else:
                state = "FAIL"
                s_judged += 1
                s_fails.append(f"{s['id']} behaviour {n}: new {new}")
            print(f"  {n}. old {old} new {new} -> {state}: {right[:90]}")
        wrong_by_arm: dict[str, list[str]] = {"old": [], "new": []}
        for (arm, t), i in sorted(runs.items()):
            wrong = verdicts[i].get("wrong_statements") or []
            pages = sorted({p for p in PAGES for o in opened[i] if p in o})
            extra = "" if t <= 2 else " (extra try, not in the mark)"
            print(f"  {arm} try {t} [{i}]{extra}: first call {key[i].get('first_call_tokens')} tokens; "
                  f"pages opened {pages or 'none'}; wrong statements {len(wrong)}")
            for w in wrong:
                print(f"      wrong: {w[:220]}")
            if t <= 2:
                wrong_by_arm[arm] += wrong
        if wrong_by_arm["new"] and not wrong_by_arm["old"]:
            s_judged += 1
            s_fails.append(f"{s['id']}: a wrong statement on the new copy that the old copy did not make")
        for row in s["rows"]:
            judged[row] = judged.get(row, 0) + s_judged
            if s_fails:
                fails.setdefault(row, []).extend(s_fails)
    print("\n== rows (tries 1 and 2)")
    for row in sorted(judged):
        state = "FAIL" if row in fails else ("pass" if judged[row] else "not judged")
        print(f"  {row}: {state}" + "".join(f"\n      {w}" for w in fails.get(row, [])))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
