# scripts/night_tokens.py
"""Sum token usage from Claude Code transcripts between two times, by model (read-only)."""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path

FIELDS = ("input", "output", "cache_write", "cache_read")
_USAGE_KEYS = {
    "input": "input_tokens",
    "output": "output_tokens",
    "cache_write": "cache_creation_input_tokens",
    "cache_read": "cache_read_input_tokens",
}


@dataclass
class Meter:
    """Totals per model, plus how much was read."""

    by_model: dict[str, dict[str, int]] = field(
        default_factory=lambda: defaultdict(lambda: dict.fromkeys(FIELDS, 0)))
    transcripts: int = 0
    messages: int = 0
    skipped_lines: int = 0

    def total(self) -> dict[str, int]:
        return {f: sum(m[f] for m in self.by_model.values()) for f in FIELDS}


def default_project_dir(repo: Path | None = None) -> Path:
    """Claude Code's folder for a repo: slashes (and dots) become dashes. It sits under
    `$CLAUDE_CONFIG_DIR` when that is set (the `claude-max` account, s59), else `~/.claude`."""
    path = str((repo or Path.cwd()).resolve())
    config = os.environ.get("CLAUDE_CONFIG_DIR")
    root = Path(config).expanduser() if config else Path.home() / ".claude"
    return root / "projects" / path.replace("/", "-").replace(".", "-")


def parse_time(text: str) -> datetime:
    """ISO time; a bare time is read as local, 'Nh'/'Nm' as that long ago."""
    if text[-1] in "hm" and text[:-1].replace(".", "", 1).isdigit():
        n = float(text[:-1])
        return datetime.now(UTC) - (timedelta(hours=n) if text[-1] == "h" else timedelta(minutes=n))
    dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    return dt.astimezone() if dt.tzinfo is None else dt


def transcript_files(project_dir: Path) -> list[Path]:
    """Every .jsonl under the folder, subagent transcripts included."""
    return sorted(project_dir.rglob("*.jsonl"))


def _stamp(obj: dict) -> datetime | None:
    raw = obj.get("timestamp")
    if not isinstance(raw, str):
        return None
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None


def measure(project_dir: Path, since: datetime, until: datetime | None = None) -> Meter:
    """Sum usage of assistant messages in [since, until]; each message id counts once."""
    meter = Meter()
    best: dict[str, tuple[int, str, dict[str, int]]] = {}  # id -> (output, model, usage)
    for path in transcript_files(project_dir):
        meter.transcripts += 1
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for line in lines:
            try:
                obj = json.loads(line)
                if obj.get("type") != "assistant":
                    continue
                msg = obj["message"]
                usage = msg["usage"]
                when = _stamp(obj)
                if when is None or when < since or (until is not None and when > until):
                    continue
                mid = msg.get("id") or obj.get("uuid") or f"{path}:{len(best)}"
                counts = {f: int(usage.get(k) or 0) for f, k in _USAGE_KEYS.items()}
            except (ValueError, KeyError, TypeError, AttributeError):
                meter.skipped_lines += 1
                continue
            prev = best.get(mid)
            if prev is None or counts["output"] >= prev[0]:
                best[mid] = (counts["output"], str(msg.get("model") or "unknown"), counts)
    for _, model, counts in best.values():
        meter.messages += 1
        for f in FIELDS:
            meter.by_model[model][f] += counts[f]
    return meter


def format_report(meter: Meter) -> str:
    rows = [("model", *FIELDS)]
    for model in sorted(meter.by_model):
        rows.append((model, *(f"{meter.by_model[model][f]:,}" for f in FIELDS)))
    rows.append(("TOTAL", *(f"{v:,}" for v in meter.total().values())))
    widths = [max(len(r[i]) for r in rows) for i in range(5)]
    lines = ["  ".join(c.ljust(widths[i]) if i == 0 else c.rjust(widths[i])
                       for i, c in enumerate(r))
             for r in rows]
    lines.append(
        f"read {meter.transcripts} transcripts, {meter.messages} messages, "
        f"{meter.skipped_lines} lines skipped"
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--since", required=True, help="ISO time, or 2h / 90m for that long ago")
    ap.add_argument("--until", help="ISO time (default: now)")
    ap.add_argument("--project-dir", type=Path, help="default: derived from the current repo path")
    args = ap.parse_args(argv)
    project_dir = args.project_dir or default_project_dir()
    if not project_dir.is_dir():
        print(f"no such project folder: {project_dir}", file=sys.stderr)
        return 2
    until = parse_time(args.until) if args.until else None
    print(format_report(measure(project_dir, parse_time(args.since), until)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
