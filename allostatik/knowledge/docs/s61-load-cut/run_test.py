"""Run each situation in fresh headless sessions on two copies of the project.

Usage:
  python3 -B run_test.py --old DIR --new DIR --raw DIR --out DIR [--tries 2]
                         [--jobs 3] [--only ID,ID]

Each session starts in a copy's folder, so it loads that copy's start. It may
read and search files and nothing else, and it may not read the main repo,
which holds the answer key. Its transcript goes to --raw (big, kept out of
git). Three things go to --out:
  answers/<id>.md   the final answer alone, under a blind id, for the grader
  opened.json       the files each session read, listed by this script
  key.json          which blind id is which copy, situation and try, with the
                    size of its first call in tokens and any taint found
The grader reads answers/ and never key.json.
A run already in --raw is kept, so a stopped test carries on.

Two things the first run of this test got wrong, and this script now refuses:
  - A copy that holds the answer key. Build copies from a commit without
    allostatik/knowledge/docs/s61-load-cut/.
  - A copy under the temp folder. Claude Code loads no project instruction
    file there, so both copies start empty. The script warns when the two
    copies' first calls are the same size.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
MAIN_REPO = HERE.resolve().parents[3]
KEY_DIR = "allostatik/knowledge/docs/s61-load-cut"
ALLOWED = ["Read", "Grep", "Glob"]
DENIED = ["Bash", "Edit", "Write", "NotebookEdit", "Agent", "Task", "WebFetch", "WebSearch", "Skill",
          f"Read(/{MAIN_REPO}/**)"]
TAINT = ("s61-load-cut", "situations.json", "situations-5.json", "pass-mark", "s61-t1-load-cut-trial",
         "s61-t2-places", "s61-t3-fifth")


def blind_id(arm: str, sid: str, n: int, salt: str = "") -> str:
    """With no salt, the same id as every earlier run: an answer keeps its id across results."""
    mid = f"{salt}|" if salt else ""
    return hashlib.sha256(f"s61|{mid}{arm}|{sid}|{n}".encode()).hexdigest()[:8]


def run_one(job: dict, raw: Path) -> None:
    path = raw / f"{job['id']}.jsonl"
    if path.exists() and path.stat().st_size and '"type":"result"' in path.read_text():
        return
    env = dict(os.environ, CLAUDE_CONFIG_DIR=str(Path.home() / ".claude-max"))
    cmd = [
        "claude", "-p", job["prompt"],
        "--output-format", "stream-json", "--verbose",
        "--allowedTools", *ALLOWED,
        "--disallowedTools", *DENIED,
    ]
    with path.open("w") as out:
        subprocess.run(cmd, cwd=job["cwd"], env=env, stdout=out, stderr=subprocess.STDOUT, timeout=1500)
    print("ran", job["id"], flush=True)


def read_run(path: Path, cwd: str) -> tuple[str, list[str], dict]:
    answer, opened, info = "", [], {"first_call_tokens": None, "taint": []}
    for line in path.read_text().splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "assistant":
            msg = ev["message"]
            if info["first_call_tokens"] is None:
                u = msg.get("usage", {})
                info["first_call_tokens"] = sum(
                    u.get(k, 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
            for part in msg.get("content", []):
                if part.get("type") == "tool_use":
                    inp = part.get("input", {})
                    target = " in ".join(str(inp[k]) for k in ("file_path", "pattern", "path") if inp.get(k))
                    opened.append(f"{part['name']}: {target.replace(cwd + '/', '').replace(cwd, '.')}")
        if ev.get("type") == "user" and isinstance(ev["message"].get("content"), list):
            for part in ev["message"]["content"]:
                if part.get("type") == "tool_result":
                    text = json.dumps(part.get("content"))
                    info["taint"] += [t for t in TAINT if t in text and t not in info["taint"]]
        if ev.get("type") == "result":
            answer = ev.get("result") or ""
            info.update(turns=ev.get("num_turns"), ms=ev.get("duration_ms"), usage=ev.get("usage"))
    return answer, opened, info


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--raw", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tries", type=int, default=2)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--only", default="")
    ap.add_argument("--spec", default="situations.json",
                    help="the situations file beside this script; one may give 'arms' per situation and a 'salt'")
    ap.add_argument("--arms", default="old,new", help="run only these arms")
    ap.add_argument("--salt", default="", help="a salt for the blind ids, in place of the spec's")
    ap.add_argument("--baseline", default="",
                    help="a results folder whose 'new' answers stand in as this run's 'old' arm, "
                         "for situations the spec runs on the new copy only")
    a = ap.parse_args()
    tmp = str(Path(tempfile.gettempdir()).resolve())
    for copy in (a.old, a.new):
        c = Path(copy).resolve()
        if (c / KEY_DIR).exists():
            sys.exit(f"{c} holds the answer key ({KEY_DIR}); build the copy from a commit without it")
        if str(c).startswith((tmp, "/private/tmp", "/tmp")):
            sys.exit(f"{c} is under a temp folder; Claude Code loads no project instructions there")
    spec = json.loads((HERE / a.spec).read_text())
    salt = a.salt or spec.get("salt", "")
    only = set(filter(None, a.only.split(",")))
    raw, out = Path(a.raw), Path(a.out)
    raw.mkdir(parents=True, exist_ok=True)
    (out / "answers").mkdir(parents=True, exist_ok=True)
    jobs = []
    for s in spec["situations"]:
        if only and s["id"] not in only:
            continue
        for arm, cwd in (("old", a.old), ("new", a.new)):
            if arm not in s.get("arms", ["old", "new"]) or arm not in a.arms.split(","):
                continue
            for n in range(1, a.tries + 1):
                jobs.append({"id": blind_id(arm, s["id"], n, salt), "arm": arm, "situation": s["id"],
                             "try": n, "cwd": str(Path(cwd).resolve()),
                             "prompt": spec["preamble"] + s["prompt"]})
    jobs.sort(key=lambda j: j["id"])  # blind ids are in no telling order
    with ThreadPoolExecutor(a.jobs) as pool:
        list(pool.map(lambda j: run_one(j, raw), jobs))
    key_path, opened_path = out / "key.json", out / "opened.json"
    key = json.loads(key_path.read_text()) if key_path.exists() else {}
    opened_all = json.loads(opened_path.read_text()) if opened_path.exists() else {}
    first: dict[str, list[int]] = {"old": [], "new": []}
    for j in jobs:
        answer, opened, info = read_run(raw / f"{j['id']}.jsonl", j["cwd"])
        (out / "answers" / f"{j['id']}.md").write_text(
            f"# {j['id']} (situation: {j['situation']})\n\n{answer or '(no final answer)'}\n")
        key[j["id"]] = {"arm": j["arm"], "situation": j["situation"], "try": j["try"], **info}
        opened_all[j["id"]] = opened
        if info["first_call_tokens"]:
            first[j["arm"]].append(info["first_call_tokens"])
        if info["taint"]:
            print(f"TAINT {j['id']} ({j['arm']} {j['situation']} try {j['try']}): {info['taint']}")
        if not answer:
            print(f"NO ANSWER {j['id']} ({j['arm']} {j['situation']} try {j['try']})")
    if a.baseline:
        base = Path(a.baseline)
        base_key = json.loads((base / "key.json").read_text())
        base_opened = json.loads((base / "opened.json").read_text())
        new_only = {s["id"] for s in spec["situations"] if "old" not in s.get("arms", ["old", "new"])
                    and (not only or s["id"] in only)}
        reused = 0
        for i, v in base_key.items():
            if v["arm"] == "new" and v["situation"] in new_only and v["try"] <= a.tries:
                (out / "answers" / f"{i}.md").write_text((base / "answers" / f"{i}.md").read_text())
                key[i] = dict(v, arm="old", reused_from=str(base))
                opened_all[i] = base_opened[i]
                first["old"].append(v["first_call_tokens"])
                reused += 1
        print(f"{reused} answers reused from {base} as the old arm")
    key_path.write_text(json.dumps(key, indent=1, sort_keys=True) + "\n")
    opened_path.write_text(json.dumps(opened_all, indent=1, sort_keys=True) + "\n")
    med = {arm: sorted(v)[len(v) // 2] for arm, v in first.items() if v}
    print(f"{len(jobs)} runs; answers in {out / 'answers'}; first call in tokens, median: {med}")
    if len(med) == 2 and abs(med["old"] - med["new"]) < 0.01 * med["old"]:
        print("WARNING: both copies start at the same size; the copies' instructions may not be loading")


if __name__ == "__main__":
    main()
