"""Tests for scripts/probe_upload_headers.py, with a fake transport (no network).

A fake transport stands in for the server: it is a plain function we hand to
the code under test, so we choose what the "server" answers.

Path: traxgen/tests/test_probe_upload_headers.py
"""

from __future__ import annotations

import json

from scripts.probe_upload_headers import MAX_UPLOADS, required_headers, run_probe

OK = (200, json.dumps({"code": "ABCDEFGHIJ"}))


def make_server(needs: set[str], rate_limit_after: int | None = None):
    calls: list[dict[str, str]] = []

    def transport(headers: dict[str, str], body: bytes):
        calls.append(headers)
        if rate_limit_after is not None and len(calls) > rate_limit_after:
            return 429, "slow down"
        present = {k.lower() for k in headers}
        if any(n.lower() not in present for n in needs):
            return 400, "bad request"
        return OK

    return transport, calls


def no_sleep(_: float) -> None:
    pass


def test_nothing_required():
    transport, _calls = make_server(set())
    rows, note = run_probe(b"x" * 10, transport, sleep=no_sleep)
    assert note == "ok"
    assert len(rows) == 6  # full, four removals, full
    assert rows[0].dropped is None and rows[-1].dropped is None
    assert not any(required_headers(rows).values())


def test_required_header_is_retried_once_then_called_required():
    transport, _calls = make_server({"Content-Type"})
    rows, note = run_probe(b"x" * 10, transport, sleep=no_sleep)
    assert note == "ok"
    ct = [r for r in rows if r.dropped == "Content-Type"]
    assert [r.attempt for r in ct] == [1, 2]
    assert required_headers(rows) == {
        "Content-Type": True,
        "x-unity-version": False,
        "user-agent": False,
        "accept": False,
    }


def test_each_request_drops_exactly_one_header():
    transport, calls = make_server(set())
    run_probe(b"x" * 10, transport, sleep=no_sleep)
    sizes = [len(c) for c in calls]
    assert sizes == [4, 3, 3, 3, 3, 4]


def test_rate_limit_stops_the_probe():
    transport, _calls = make_server(set(), rate_limit_after=2)
    rows, note = run_probe(b"x" * 10, transport, sleep=no_sleep)
    assert "rate limited" in note
    assert len(rows) == 3


def test_upload_count_stays_under_the_cap():
    transport, _calls = make_server({"Content-Type", "x-unity-version", "user-agent", "accept"})
    rows, _ = run_probe(b"x" * 10, transport, sleep=no_sleep)
    assert len(rows) <= MAX_UPLOADS


def test_failed_start_stops_early():
    def dead(headers, body):
        return 500, "boom"

    rows, note = run_probe(b"x" * 10, dead, sleep=no_sleep)
    assert len(rows) == 1 and "failed at the start" in note
