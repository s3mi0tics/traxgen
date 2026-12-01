"""The ring exit reader reproduces the measured CURVE and CROSS tracks (s55-t21).

Path: traxgen/tests/test_read_ring_exits.py
"""

from __future__ import annotations

import pytest

import scripts.read_ring_exits as rre
from traxgen.track_graph import CROSS_TRACKS, CURVE_TRACKS


@pytest.mark.parametrize(("kind", "tracks"), [("CURVE", CURVE_TRACKS), ("CROSS", CROSS_TRACKS)])
def test_the_reader_reads_the_measured_tracks(kind: str, tracks) -> None:
    manifest = rre.RING_DIR / f"{kind}-nogoals.json"
    if not manifest.exists():
        pytest.skip(f"no {kind} ring board on this machine")
    try:
        rows = rre.read_board(kind)
    except FileNotFoundError:
        pytest.skip(f"no saved run of the {kind} board")
    for row in rows:
        want = tracks.get(row["entered_piece_side"])
        got = row["exit_piece_side"]
        assert got == ("no marble" if want is None else want), row


def test_the_marble_enters_by_the_pads_side() -> None:
    assert rre.ENTERED == 5
