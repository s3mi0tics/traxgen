"""Probe which upload headers the share-code endpoint needs (#12, s58-t36).

Uploads one course with the uploader's full header set, then once with each
header left out, then the full set again. A header whose removal fails is
repeated once before it is called required. At most MAX_UPLOADS requests.

Uses http.client, not urllib, because urllib quietly adds its own User-Agent
when one is missing, which would hide the very thing being tested.

Run: uv run python -m scripts.probe_upload_headers COURSE_FILE

Path: traxgen/scripts/probe_upload_headers.py
"""

from __future__ import annotations

import http.client
import json
import sys
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import urlparse

from traxgen import uploader

MAX_UPLOADS = 12
SPACING_SECONDS = 4.0
OUT_PATH = Path("screenshots/upload_headers/results.json")

# (status, body text); status 0 means a transport failure.
Transport = Callable[[dict[str, str], bytes], tuple[int, str]]


@dataclass
class Row:
    label: str  # "full", "without <header>"
    dropped: str | None
    attempt: int
    status: int
    code: str | None
    body: str


def full_headers(boundary: str) -> dict[str, str]:
    """The uploader's own header set, as upload_course sends it."""
    return {
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "x-unity-version": uploader._UNITY_VERSION,
        "user-agent": uploader._USER_AGENT,
        "accept": "*/*",
    }


def without(headers: dict[str, str], name: str) -> dict[str, str]:
    return {k: v for k, v in headers.items() if k.lower() != name.lower()}


def http_transport(headers: dict[str, str], body: bytes) -> tuple[int, str]:
    """POST with exactly these headers (plus Host and Content-Length)."""
    url = urlparse(uploader.UPLOAD_URL)
    conn = http.client.HTTPSConnection(url.netloc, timeout=30)
    try:
        conn.request("POST", url.path, body=body, headers=headers)
        resp = conn.getresponse()
        return resp.status, resp.read().decode("utf-8", errors="replace")
    except (OSError, http.client.HTTPException) as exc:
        return 0, f"transport failure: {exc}"
    finally:
        conn.close()


def _code_of(status: int, body: str) -> str | None:
    if status != 200:
        return None
    try:
        code = json.loads(body).get("code")
    except (ValueError, AttributeError):
        return None
    return code if isinstance(code, str) and code else None


def run_probe(
    binary: bytes,
    transport: Transport,
    sleep: Callable[[float], None] = time.sleep,
    spacing: float = SPACING_SECONDS,
) -> tuple[list[Row], str]:
    """Return (rows, verdict note). Stops early on a rate limit (429/503)."""
    boundary = uploader._generate_boundary(binary)
    body = uploader._build_multipart_body(binary, boundary)
    base = full_headers(boundary)
    rows: list[Row] = []

    def send(label: str, dropped: str | None, attempt: int) -> Row:
        if rows:
            sleep(spacing)
        headers = base if dropped is None else without(base, dropped)
        status, text = transport(headers, body)
        row = Row(label, dropped, attempt, status, _code_of(status, text), text[:200])
        rows.append(row)
        return row

    def limited(row: Row) -> bool:
        return row.status in (429, 503)

    first = send("full (start)", None, 1)
    if limited(first):
        return rows, "rate limited at the first request; stopped"
    if first.code is None:
        return rows, "the full set failed at the start; nothing to compare"

    for name in list(base):
        row = send(f"without {name}", name, 1)
        if limited(row):
            return rows, f"rate limited at 'without {name}'; stopped"
        if row.code is None and len(rows) < MAX_UPLOADS - 1:
            row = send(f"without {name}", name, 2)
            if limited(row):
                return rows, f"rate limited at 'without {name}'; stopped"

    last = send("full (end)", None, 1)
    note = "ok" if last.code is not None else "the full set FAILED at the end"
    return rows, note


def required_headers(rows: list[Row]) -> dict[str, bool]:
    """A header is required if its removal failed on every attempt (two)."""
    out: dict[str, bool] = {}
    for r in rows:
        if r.dropped is None:
            continue
        failed = r.code is None
        out[r.dropped] = failed if r.dropped not in out else out[r.dropped] and failed
    return out


def main(argv: list[str]) -> int:
    binary = Path(argv[1]).read_bytes()
    rows, note = run_probe(binary, http_transport)
    required = required_headers(rows)
    for r in rows:
        print(f"{r.label:32} try {r.attempt}  HTTP {r.status}  code={r.code}  {r.body[:60]!r}")
    for name, req in required.items():
        print(f"{name:20} {'REQUIRED' if req else 'not required'}")
    print(f"uploads: {len(rows)}  note: {note}")
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(
        json.dumps(
            {"rows": [asdict(r) for r in rows], "required": required, "note": note},
            indent=2,
        )
    )
    print(f"saved: {OUT_PATH}")
    return 0 if note == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
