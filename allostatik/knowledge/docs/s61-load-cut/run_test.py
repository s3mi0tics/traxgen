"""Run each situation in fresh headless sessions on two copies of the project.

Usage:
  python3 -B run_test.py --old DIR --new DIR --raw DIR --out DIR [--tries 2]
                         [--jobs 4] [--only ID,ID]

Each session starts in a copy's folder, so it loads that copy's start. It may
read and search files and nothing else. Its transcript goes to --raw (big,
kept out of git). Three things go to --out:
  answers/<id>.md   the final answer alone, under a blind id, for the grader
  opened.json       the files each session read, listed by this script
  key.json          which blind id is which copy, situation and try
The grader reads answers/ and never key.json.
A run already in --raw is kept, so a stopped test carries on.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
ALLOWED = ["Read", "Grep", "Glob"]
DENIED = ["Bash", "Edit", "Write", "NotebookEdit", "Agent", "Task", "WebFetch", "WebSearch", "Skill"]


def blind_id(arm: str, sid: str, n: int) -> str:
    return hashlib.sha256(f"s61|{arm}|{sid}|{n}".encode()).hexdigest()[:8]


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
    answer, opened, usage = "", [], {}
    for line in path.read_text().splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "assistant":
            for part in ev["message"].get("content", []):
                if part.get("type") == "tool_use":
                    inp = part.get("input", {})
                    target = inp.get("file_path") or inp.get("path") or inp.get("pattern") or ""
                    opened.append(f"{part['name']}: {str(target).replace(cwd + '/', '')}")
        if ev.get("type") == "result":
            answer = ev.get("result") or ""
            usage = {"turns": ev.get("num_turns"), "ms": ev.get("duration_ms"), "usage": ev.get("usage")}
    return answer, opened, usage


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--raw", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tries", type=int, default=2)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    spec = json.loads((HERE / "situations.json").read_text())
    only = set(filter(None, a.only.split(",")))
    raw, out = Path(a.raw), Path(a.out)
    raw.mkdir(parents=True, exist_ok=True)
    (out / "answers").mkdir(parents=True, exist_ok=True)
    jobs = []
    for s in spec["situations"]:
        if only and s["id"] not in only:
            continue
        for arm, cwd in (("old", a.old), ("new", a.new)):
            for n in range(1, a.tries + 1):
                jobs.append({"id": blind_id(arm, s["id"], n), "arm": arm, "situation": s["id"],
                             "try": n, "cwd": str(Path(cwd).resolve()),
                             "prompt": spec["preamble"] + s["prompt"]})
    jobs.sort(key=lambda j: j["id"])  # blind ids are in no telling order
    with ThreadPoolExecutor(a.jobs) as pool:
        list(pool.map(lambda j: run_one(j, raw), jobs))
    key_path, opened_path = out / "key.json", out / "opened.json"
    key = json.loads(key_path.read_text()) if key_path.exists() else {}
    opened_all = json.loads(opened_path.read_text()) if opened_path.exists() else {}
    for j in jobs:
        answer, opened, usage = read_run(raw / f"{j['id']}.jsonl", j["cwd"])
        (out / "answers" / f"{j['id']}.md").write_text(
            f"# {j['id']} (situation: {j['situation']})\n\n{answer or '(no final answer)'}\n")
        key[j["id"]] = {"arm": j["arm"], "situation": j["situation"], "try": j["try"], **usage}
        opened_all[j["id"]] = opened
    key_path.write_text(json.dumps(key, indent=1, sort_keys=True) + "\n")
    opened_path.write_text(json.dumps(opened_all, indent=1, sort_keys=True) + "\n")
    print(f"{len(jobs)} runs; answers in {out / 'answers'}")


if __name__ == "__main__":
    main()
