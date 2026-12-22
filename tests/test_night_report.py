# tests/test_night_report.py
"""The morning summary, on fixture folders (s58-t25). No device, no search.

A fixture is the files a night leaves: night.json beside deliver folders. The wanted
placements are injected, so the 35 s search never runs here.
"""

from __future__ import annotations

import json
import shutil
from dataclasses import asdict
from pathlib import Path

import pytest

from scripts import night_report
from scripts.night import Stop, SwapCheck, SwapWait, read_deliver
from traxgen.types import TileKind


def own_tiles(code: str) -> list:
    """A launch pad and a goal rail on a row of the board that is this code's alone, so
    no two codes are one build unless a test gives them one (`builds`)."""
    y = int(code, 36)
    return [["STARTER", [y, 0], 0], ["GOAL_RAIL", [y, 1], 3]]


def deliver_folder(
    root: Path, name: str, codes: list[str], unverified: tuple[str, ...] = (),
    goal_hidden: tuple[str, ...] = (), switch_one_marble: tuple[str, ...] = (),
    builds: dict[str, dict] | None = None,
) -> Path:
    """`builds` gives a code its row's `tiles` (and `rails`) in place of `own_tiles`."""
    folder = root / "deliver" / name
    folder.mkdir(parents=True)
    rows = [{"name": f"c{i}", "code": c, "tiles": own_tiles(c)} | (builds or {}).get(c, {})
            for i, c in enumerate(codes)]
    manifest = {"palette": "p", "grader": "ok", "rows": rows, "delivered": codes,
                "unverified": list(unverified)}
    if goal_hidden:  # deliver writes the list from s59 on
        manifest["goal_hidden"] = list(goal_hidden)
    if switch_one_marble:  # from s59-t13 on
        manifest["switch_one_marble"] = list(switch_one_marble)
    (folder / "deliver.json").write_text(json.dumps(manifest))
    return folder


def round_entry(i: int, name: str, folder: Path, handed: list[tuple[str, str]], **kw) -> dict:
    base = {"index": i, "name": name, "folder": str(folder), "seconds": 600.0,
            "exit_code": 0, "outcome": "played", "detail": "ok", "uploads": 4,
            "handed_out": [{"code": c, "label": lab} for c, lab in handed],
            "min_handed_out": 2, "min_verified": 0, "met": True, "plays": 6}
    return base | kw


def night_folder(root: Path, rounds: list[dict], stopped: dict | None, **extra: object) -> Path:
    folder = root / "night" / "20261207-231939"
    folder.mkdir(parents=True)
    (folder / "night.json").write_text(json.dumps({
        "started": "2026-12-07T23:19:39", "until": "2026-12-08T02:30", "upload_cap": 750,
        "uploads": sum(r["uploads"] for r in rounds), "rounds": rounds,
        "handed_out": [{**h, "round": r["index"]} for r in rounds for h in r.get("handed_out", [])],
        "stopped": stopped, **extra}))
    return folder


def run(night: Path, tmp_path: Path, *extra: str, project_dir: Path | None = None) -> list[str]:
    lines: list[str] = []
    wanted = {(TileKind.STARTER, "rotation", 0), (TileKind.GOAL_RAIL, "rotation", 3),
              (TileKind.CURVE, "rotation", 0)}
    # Injected wanted set: bypass the search by calling build directly.
    also = [Path(p) for p in extra]
    lines += night_report.build(night, also, wanted=lambda: wanted,
                                project_dir=project_dir or tmp_path / "no-transcripts")
    return lines


STOP = {"reason": "swap over 5 GB before a boot", "detail": "swap used 5.87 GB",
        "at": "2026-12-07T23:35:06"}


def test_summary_counts_codes_once_verified_first(tmp_path: Path) -> None:
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA", "BBBBBBBBBB"], unverified=("AAAAAAAAAA",))
    f2 = deliver_folder(tmp_path, "r2", ["BBBBBBBBBB", "CCCCCCCCCC"])  # B again
    also = deliver_folder(tmp_path, "pre", ["DDDDDDDDDD", "CCCCCCCCCC"])  # C again
    rounds = [
        round_entry(1, "cover", f1,
                    [("AAAAAAAAAA", "unverified valid"), ("BBBBBBBBBB", "verified")]),
        round_entry(2, "plain", f2, [("BBBBBBBBBB", "verified"), ("CCCCCCCCCC", "verified")]),
    ]
    night = night_folder(tmp_path, rounds, STOP)
    text = "\n".join(run(night, tmp_path, str(also)))
    code_lines = [ln for ln in text.splitlines() if ln[:10].isupper() and ln[10:12] == "  "]
    assert [ln[:10] for ln in code_lines] == [
        "BBBBBBBBBB", "CCCCCCCCCC", "DDDDDDDDDD", "AAAAAAAAAA"]
    assert "codes: 4 (3 verified, 1 unverified valid)" in text
    # 4 + 4 from the rounds' own counts, 2 from the also folder's two rows.
    assert "uploads: 10 (cap 750)" in text
    assert "boots: 3 (0 dead)" in text
    assert "stopped: swap over 5 GB before a boot: swap used 5.87 GB" in text
    assert "coverage: 1 of 3 placements missing (2 of 3 wanted held)" in text


def test_a_code_in_the_goal_hidden_bucket_is_named(tmp_path: Path) -> None:
    """Colby's call 3: an unverified-valid code whose goal the camera cannot see is
    followed by `goal hidden`, and the summary counts them."""
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA", "BBBBBBBBBB", "CCCCCCCCCC"],
                        unverified=("AAAAAAAAAA", "BBBBBBBBBB"), goal_hidden=("BBBBBBBBBB",))
    rounds = [round_entry(1, "levels", f1, [("AAAAAAAAAA", "unverified valid"),
                                            ("BBBBBBBBBB", "unverified valid"),
                                            ("CCCCCCCCCC", "verified")])]
    lines = run(night_folder(tmp_path, rounds, STOP), tmp_path)
    assert "codes: 3 (1 verified, 2 unverified valid, 1 of them goal hidden)" in lines
    assert "CCCCCCCCCC  verified" in lines
    assert "AAAAAAAAAA  unverified valid" in lines
    assert "BBBBBBBBBB  unverified valid, goal hidden" in lines


def test_a_code_in_the_switch_one_marble_bucket_is_named_whatever_its_label(
    tmp_path: Path,
) -> None:
    """Colby's call 8: the checker's mark spans both labels, so it is counted apart."""
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA", "BBBBBBBBBB", "CCCCCCCCCC"],
                        unverified=("BBBBBBBBBB", "CCCCCCCCCC"), goal_hidden=("BBBBBBBBBB",),
                        switch_one_marble=("AAAAAAAAAA", "BBBBBBBBBB"))
    rounds = [round_entry(1, "plain", f1, [("AAAAAAAAAA", "verified"),
                                           ("BBBBBBBBBB", "unverified valid"),
                                           ("CCCCCCCCCC", "unverified valid")])]
    lines = run(night_folder(tmp_path, rounds, STOP), tmp_path)
    assert ("codes: 3 (1 verified, 2 unverified valid, 1 of them goal hidden; "
            "2 switch one marble)") in lines
    assert "AAAAAAAAAA  verified, switch one marble" in lines
    assert "BBBBBBBBBB  unverified valid, goal hidden, switch one marble" in lines
    assert "CCCCCCCCCC  unverified valid" in lines


def test_a_gone_round_folder_keeps_its_codes_marks_from_night_json(tmp_path: Path) -> None:
    """The round's folder is removed and none of its name sits beside the night folder:
    night.json's handed-out entries, as `night.read_deliver` writes them, still carry
    both buckets. An entry from before s59-t13 has no mark keys and reads unmarked."""
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA", "BBBBBBBBBB"],
                        unverified=("BBBBBBBBBB",), goal_hidden=("BBBBBBBBBB",),
                        switch_one_marble=("AAAAAAAAAA", "BBBBBBBBBB"))
    handed = read_deliver(f1, 0).handed_out
    old = {"code": "CCCCCCCCCC", "label": "unverified valid"}
    rounds = [round_entry(1, "plain", tmp_path / "gone" / "r1", [], handed_out=handed),
              round_entry(2, "plain", tmp_path / "gone" / "r2", [], handed_out=[old])]
    night_dir = night_folder(tmp_path, rounds, STOP)
    shutil.rmtree(f1)  # the fallback beside the night folder is gone too
    lines = run(night_dir, tmp_path)
    assert ("codes: 3 (1 verified, 2 unverified valid, 1 of them goal hidden; "
            "2 switch one marble)") in lines
    assert "AAAAAAAAAA  verified, switch one marble" in lines
    assert "BBBBBBBBBB  unverified valid, goal hidden, switch one marble" in lines
    assert "CCCCCCCCCC  unverified valid" in lines


@pytest.mark.parametrize("folder_gone", [False, True])
def test_a_corrected_code_is_reported_in_the_bucket_and_says_so(
    tmp_path: Path, folder_gone: bool,
) -> None:
    """Colby's call 15 (s59-t54): TV7WBR7QUI is stored verified and reported unverified
    valid, goal hidden, with the correction named; the plain code keeps its label. Read
    from deliver.json, and from night.json alone once the round's folder is gone."""
    f1 = deliver_folder(tmp_path, "r1", ["TV7WBR7QUI", "AAAAAAAAAA"])
    rounds = [round_entry(1, "cover", f1, [("TV7WBR7QUI", "verified"),
                                           ("AAAAAAAAAA", "verified")])]
    night = night_folder(tmp_path, rounds, STOP)
    if folder_gone:
        shutil.rmtree(f1)
    lines = run(night, tmp_path)
    assert ("codes: 2 (1 verified, 1 unverified valid, 1 of them goal hidden; "
            "1 corrected)") in lines
    assert ("TV7WBR7QUI  unverified valid, goal hidden "
            "(corrected from verified: Colby's call 15, 2026-12-19)") in lines
    assert "AAAAAAAAAA  verified" in lines
    assert any("2 handed out (1 verified, 1 corrected)" in ln for ln in lines)
    assert json.loads((night / "night.json").read_text())["handed_out"][0]["label"] == "verified"


def test_a_code_handed_out_by_two_rounds_is_flagged_under_the_codes_count(
    tmp_path: Path,
) -> None:
    """s58's round 6 handed out five of round 3's codes again, found only by reading
    deliver.json files by hand (s58-t67). Round 1's codes come from its folder and
    night.json, round 3's from night.json alone (its folder is gone), round 4's from its
    folder alone. A code listed twice inside one round is one hand-out, not a repeat."""
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA", "BBBBBBBBBB"])
    f4 = deliver_folder(tmp_path, "r4", ["BBBBBBBBBB", "DDDDDDDDDD"])
    rounds = [
        round_entry(1, "cover", f1, [("AAAAAAAAAA", "verified"), ("BBBBBBBBBB", "verified")]),
        probe_entry(2),
        round_entry(3, "rails", tmp_path / "gone" / "r3",
                    [("CCCCCCCCCC", "verified"), ("CCCCCCCCCC", "verified"),
                     ("AAAAAAAAAA", "verified")]),
        round_entry(4, "plain", f4, []),
    ]
    lines = run(night_folder(tmp_path, rounds, STOP), tmp_path)
    after_count = lines[lines.index("codes: 4 (4 verified, 0 unverified valid)") + 1:]
    assert after_count[:3] == [
        "REPEAT: AAAAAAAAAA handed out in rounds 1, 3",
        "REPEAT: BBBBBBBBBB handed out in rounds 1, 4",
        "AAAAAAAAAA  verified",
    ]
    assert [ln for ln in lines if ln.startswith("REPEAT")] == after_count[:2]


# --- one build under two codes (s59-t75) ------------------------------------------------
# deliver titles a course by its index in the round, so one route picked at two indexes
# is two files and two share codes. The `REPEAT:` line above keys on the code and cannot
# see it.

TILES = [["STARTER", [-1, 4], 0], ["CURVE", [-3, 4], 0], ["GOAL_BASIN", [-3, 5], 1]]
RAILS = [{"from": 0, "direction": 2, "drop": 0}]
BUILD = {"tiles": TILES, "rails": RAILS}


def two_rounds(tmp_path: Path, first: dict, second: dict) -> list[str]:
    """Round 1 hands out AAAAAAAAAA as `first` and round 2 BBBBBBBBBB as `second`, each
    beside a code on a build of its own."""
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA", "CCCCCCCCCC"],
                        builds={"AAAAAAAAAA": first})
    f2 = deliver_folder(tmp_path, "r2", ["DDDDDDDDDD", "BBBBBBBBBB"],
                        builds={"BBBBBBBBBB": second})
    rounds = [
        round_entry(1, "rails", f1, [("AAAAAAAAAA", "verified"), ("CCCCCCCCCC", "verified")]),
        round_entry(2, "rails", f2, [("DDDDDDDDDD", "verified"), ("BBBBBBBBBB", "verified")]),
    ]
    return run(night_folder(tmp_path, rounds, STOP), tmp_path)


def test_one_build_handed_out_under_two_codes_is_flagged_and_names_both(
    tmp_path: Path,
) -> None:
    lines = two_rounds(tmp_path, BUILD, BUILD)
    after_count = lines[lines.index("codes: 4 (4 verified, 0 unverified valid)") + 1:]
    assert after_count[:2] == [
        "REPEAT: the same tiles and rails under 2 codes: "
        "AAAAAAAAAA (round 1), BBBBBBBBBB (round 2)",
        "AAAAAAAAAA  verified",
    ]
    assert [ln for ln in lines if ln.startswith("REPEAT")] == after_count[:1]


@pytest.mark.parametrize("other", [
    {"tiles": [TILES[0], ["CURVE", [-3, 3], 0], TILES[2]], "rails": RAILS},  # a cell
    {"tiles": [TILES[0], ["CURVE", [-3, 4], 1], TILES[2]], "rails": RAILS},  # a turn
    {"tiles": TILES, "rails": [{"from": 1, "direction": 2, "drop": 0}]},  # the rail's piece
    {"tiles": TILES, "rails": [{"from": 0, "direction": 3, "drop": 0}]},  # its direction
    {"tiles": TILES, "rails": [{"from": 0, "direction": 2, "drop": 1}]},  # its drop
    {"tiles": TILES},  # no rail
], ids=["cell", "turn", "rail from", "rail direction", "rail drop", "no rail"])
def test_two_builds_of_the_same_kinds_are_not_a_repeat(tmp_path: Path, other: dict) -> None:
    """The same three kinds in the same order; one cell, one turn or one rail differs."""
    lines = two_rounds(tmp_path, BUILD, other)
    assert "codes: 4 (4 verified, 0 unverified valid)" in lines
    assert not [ln for ln in lines if ln.startswith("REPEAT")]


def test_a_repeated_code_and_a_repeated_build_each_get_their_line(tmp_path: Path) -> None:
    """Round 2 hands out round 1's code again, and the same build under a third code: the
    code's line stays as it was (s59-t28) and the build's line follows it. The repeated
    code is one code, so it is no build repeat of itself."""
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA"], builds={"AAAAAAAAAA": BUILD})
    f2 = deliver_folder(tmp_path, "r2", ["AAAAAAAAAA", "BBBBBBBBBB"],
                        builds={"AAAAAAAAAA": BUILD, "BBBBBBBBBB": BUILD})
    rounds = [
        round_entry(1, "rails", f1, [("AAAAAAAAAA", "verified")]),
        round_entry(2, "rails", f2, [("AAAAAAAAAA", "verified"), ("BBBBBBBBBB", "verified")]),
    ]
    lines = run(night_folder(tmp_path, rounds, STOP), tmp_path)
    assert [ln for ln in lines if ln.startswith("REPEAT")] == [
        "REPEAT: AAAAAAAAAA handed out in rounds 1, 2",
        "REPEAT: the same tiles and rails under 2 codes: "
        "AAAAAAAAAA (rounds 1, 2), BBBBBBBBBB (round 2)",
    ]


def test_a_build_handed_out_before_the_night_is_flagged_with_its_folder(
    tmp_path: Path,
) -> None:
    """A run outside the runner, added with `--also`, handed the build out first. It has
    no round, so the line names its folder. Its code's own label and count are unchanged."""
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA"], builds={"AAAAAAAAAA": BUILD})
    also = deliver_folder(tmp_path, "pre", ["BBBBBBBBBB"], builds={"BBBBBBBBBB": BUILD})
    rounds = [round_entry(1, "rails", f1, [("AAAAAAAAAA", "verified")])]
    lines = run(night_folder(tmp_path, rounds, STOP), tmp_path, str(also))
    assert "codes: 2 (2 verified, 0 unverified valid)" in lines
    assert [ln for ln in lines if ln.startswith("REPEAT")] == [
        "REPEAT: the same tiles and rails under 2 codes: "
        "AAAAAAAAAA (round 1), BBBBBBBBBB (also pre)",
    ]


def test_a_row_played_and_not_handed_out_is_no_repeat(tmp_path: Path) -> None:
    """A row can say `delivered: true` (its label may be handed out) and still be left
    out of the file's top-level `delivered` list (beyond `--count`): it was played, not
    handed out. s58's VJ4CM76ARU was such a row beside the handed-out TV7WBR7QUI."""
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA"], builds={"AAAAAAAAAA": BUILD})
    manifest = json.loads((f1 / "deliver.json").read_text())
    manifest["rows"][0]["delivered"] = True
    manifest["rows"].append({"name": "c9", "code": "BBBBBBBBBB", "delivered": True, **BUILD})
    (f1 / "deliver.json").write_text(json.dumps(manifest))
    rounds = [round_entry(1, "rails", f1, [("AAAAAAAAAA", "verified")])]
    lines = run(night_folder(tmp_path, rounds, STOP), tmp_path)
    assert "codes: 1 (1 verified, 0 unverified valid)" in lines
    assert not [ln for ln in lines if ln.startswith("REPEAT")]


def test_round_without_deliver_json_does_not_crash(tmp_path: Path) -> None:
    gone = tmp_path / "deliver" / "gone"
    gone.mkdir(parents=True)  # a folder with no deliver.json
    rounds = [round_entry(1, "cover", gone, [("AAAAAAAAAA", "verified")], outcome="dead boot",
                          handed_out=[], met=None, uploads=3)]
    night = night_folder(tmp_path, rounds, STOP)
    text = "\n".join(run(night, tmp_path))
    assert "codes: 0 (0 verified, 0 unverified valid)" in text
    assert "boots: 1 (1 dead)" in text
    assert "dead boot" in text


def test_missing_round_folder_falls_back_to_the_same_name_beside_night(tmp_path: Path) -> None:
    real = deliver_folder(tmp_path, "20261207-231939", ["AAAAAAAAAA"])
    recorded = tmp_path / "elsewhere" / "deliver" / real.name  # does not exist
    rounds = [round_entry(1, "cover", recorded, [("AAAAAAAAAA", "verified")])]
    night = night_folder(tmp_path, rounds, STOP)
    assert night_report.resolve_folder(str(recorded), night) == real
    text = "\n".join(run(night, tmp_path))
    assert "AAAAAAAAAA  verified" in text


def test_a_folder_recorded_relative_to_the_night_folder_is_read_from_there(
    tmp_path: Path,
) -> None:
    """Since s59-t19 night.json holds a round's folder relative to the night folder.
    This one is not under screenshots/deliver, and night.json lists none of its codes,
    so the code and its placements come only from reading the folder where it says."""
    deliver_folder(tmp_path / "elsewhere", "r1", ["AAAAAAAAAA"])
    rounds = [round_entry(1, "cover", Path("../../elsewhere/deliver/r1"), [])]
    lines = run(night_folder(tmp_path, rounds, STOP), tmp_path)
    assert "AAAAAAAAAA  verified" in lines
    assert "coverage: 1 of 3 placements missing (2 of 3 wanted held)" in lines


def test_coverage_met_when_every_wanted_placement_is_held(tmp_path: Path) -> None:
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA"])
    night = night_folder(tmp_path, [round_entry(1, "c", f1, [("AAAAAAAAAA", "verified")])], STOP)
    lines = night_report.build(
        night, [], wanted=lambda: {(TileKind.STARTER, "rotation", 0),
                                   (TileKind.GOAL_RAIL, "rotation", 3)},
        project_dir=tmp_path / "none")
    assert "coverage: MET (2 of 2 wanted held)" in lines


def transcript(project: Path, when: str, out_tokens: int, mid: str) -> None:
    project.mkdir(parents=True, exist_ok=True)
    line = {"type": "assistant", "timestamp": when,
            "message": {"id": mid, "model": "m", "usage": {
                "input_tokens": 1, "output_tokens": out_tokens,
                "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}}}
    with (project / "t.jsonl").open("a") as fh:
        fh.write(json.dumps(line) + "\n")


def test_tokens_only_count_the_nights_window(tmp_path: Path) -> None:
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA"])
    night = night_folder(tmp_path, [round_entry(1, "c", f1, [("AAAAAAAAAA", "verified")])], STOP)
    project = tmp_path / "proj"
    # Local-time naive stamps in night.json; transcripts are UTC. Build matching stamps.
    from datetime import datetime
    start = datetime.fromisoformat("2026-12-07T23:19:39").astimezone()
    inside = datetime.fromisoformat("2026-12-07T23:25:00").astimezone()
    before = datetime.fromisoformat("2026-12-07T20:00:00").astimezone()
    after = datetime.fromisoformat("2026-12-08T01:00:00").astimezone()
    assert start < inside
    transcript(project, inside.isoformat(), 111, "in")
    transcript(project, before.isoformat(), 5000, "before")
    transcript(project, after.isoformat(), 7000, "after")
    text = "\n".join(run(night, tmp_path, project_dir=project))
    assert "111" in text
    assert "5,000" not in text and "7,000" not in text


def test_tokens_not_measured_without_transcripts(tmp_path: Path) -> None:
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA"])
    night = night_folder(tmp_path, [round_entry(1, "c", f1, [("AAAAAAAAAA", "verified")])], STOP)
    text = "\n".join(run(night, tmp_path))
    assert "tokens: not measured" in text


def test_a_night_still_running_says_so(tmp_path: Path) -> None:
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA"])
    night = night_folder(tmp_path, [round_entry(1, "c", f1, [("AAAAAAAAAA", "verified")])], None)
    text = "\n".join(run(night, tmp_path))
    assert "stopped: not recorded" in text


def test_main_refuses_a_folder_without_night_json(tmp_path: Path) -> None:
    assert night_report.main([str(tmp_path)]) == 2


@pytest.mark.parametrize("flag", ["--no-coverage"])
def test_main_runs_end_to_end_without_the_search(tmp_path: Path, flag: str) -> None:
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA"])
    night = night_folder(tmp_path, [round_entry(1, "c", f1, [("AAAAAAAAAA", "verified")])], STOP)
    lines: list[str] = []
    assert night_report.main([str(night), flag], project_dir=tmp_path / "none",
                             out=lines.append) == 0
    assert any(ln.startswith("coverage: ") and "not searched" in ln for ln in lines)


def probe_entry(i: int, outcome: str = "played", **kw) -> dict:
    base = {"index": i, "name": "rail-edge", "seconds": 300.0, "exit_code": 0,
            "outcome": outcome, "detail": "ok", "uploads": 0, "plays": 4,
            "probe": ["PPPPPPPPPP", "QQQQQQQQQQ"], "runs": 2, "declared": "all load",
            "judge": "scripts.probe_rail_limit --judge", "results": "r.json", "frames": [],
            "loaded": 4, "judge_exit": 0, "judge_output": None}
    return base | kw


def test_a_probe_round_is_reported_and_hands_out_nothing(tmp_path: Path) -> None:
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA"])
    rounds = [round_entry(1, "cover", f1, [("AAAAAAAAAA", "verified")]),
              probe_entry(2),
              probe_entry(3, outcome="dead boot", loaded=0, judge_exit=None)]
    night = night_folder(tmp_path, rounds, STOP)
    text = "\n".join(run(night, tmp_path))
    assert ("round 2 rail-edge: probe, played, 2 codes, 4 of 4 plays loaded; "
            "judge scripts.probe_rail_limit --judge exit 0; 0 uploads, 5 min") in text
    assert "round 3 rail-edge: probe, DEAD, 2 codes, 0 of 4 plays loaded" in text
    assert "not run" in text
    assert "codes: 1 (1 verified, 0 unverified valid)" in text
    assert "PPPPPPPPPP" not in text.split("codes:")[1]
    assert "REPEAT" not in text  # rounds 2 and 3 play the same codes and hand out none
    assert "boots: 3 (1 dead)" in text


def test_each_swap_wait_is_reported_with_how_it_ended(tmp_path: Path) -> None:
    """The waits are written by night.py's own dataclasses, so the shape is the runner's."""
    gone = tmp_path / "deliver" / "gone"
    gone.mkdir(parents=True)
    dead = [round_entry(i, "cover", gone, [], outcome="dead boot", met=None)
            for i in (1, 2, 3)]
    checks = [SwapCheck("2026-12-08T00:10:00", 12288.0, 31.0),
              SwapCheck("2026-12-08T00:15:00", None, None),
              SwapCheck("2026-12-08T00:20:00", 9216.0, 44.0)]
    waits = [asdict(SwapWait([1, 2, 3], "2026-12-08T00:10:00", checks, "resumed")),
             asdict(SwapWait([4, 5, 6], "2026-12-08T01:00:00", checks[:1],
                             Stop.DEAD_BOOTS.value))]
    night = night_folder(tmp_path, dead, STOP, swap_waits=waits)
    lines = run(night, tmp_path)
    assert lines[lines.index("boots: 3 (3 dead)") + 1:][:2] == [
        "swap wait after dead boots in rounds 1, 2, 3: 3 checks, swap 12.00 GB to 9.00 GB; "
        "resumed",
        "swap wait after dead boots in rounds 4, 5, 6: 1 check, swap 12.00 GB; dead boots",
    ]


def test_a_night_before_s59_has_no_swap_wait_lines(tmp_path: Path) -> None:
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA"])
    night = night_folder(tmp_path, [round_entry(1, "c", f1, [("AAAAAAAAAA", "verified")])], STOP)
    assert not any(ln.startswith("swap wait") for ln in run(night, tmp_path))


def test_each_round_says_its_power_reading_and_an_older_round_says_nothing(
    tmp_path: Path,
) -> None:
    """s59-t50: the rounds as night.py writes them, `power_source` and `battery_pct`
    read before the boot."""
    f1 = deliver_folder(tmp_path, "r1", ["AAAAAAAAAA"])
    rounds = [
        round_entry(1, "cover", f1, [("AAAAAAAAAA", "verified")], power_source="AC",
                    battery_pct=100),
        round_entry(2, "plain", f1, [], power_source="unreadable", battery_pct=None),
        probe_entry(3, power_source="AC", battery_pct=None),  # a desktop Mac
        round_entry(4, "plain", f1, []),  # before s59-t50
    ]
    stop = {"reason": Stop.ON_BATTERY.value, "detail": "round plain would boot on battery 41%",
            "at": "2026-12-08T00:10:00"}
    lines = run(night_folder(tmp_path, rounds, stop), tmp_path)
    assert lines[2].endswith(": met; 4 uploads, 10 min; power AC 100%")
    assert lines[3].endswith(", 10 min; power unreadable")
    assert lines[4].endswith("0 uploads, 5 min; power AC")
    assert lines[5].endswith(", 10 min")
    assert "stopped: on battery power: round plain would boot on battery 41%" in lines


def test_each_dead_boot_says_its_cause_and_a_check_not_loaded_its_code_and_screen(
    tmp_path: Path,
) -> None:
    """s59-t33: the rounds as night.py writes them, with `cause` and the new outcome."""
    gone = tmp_path / "deliver" / "gone"
    gone.mkdir(parents=True)
    not_loaded = ("the control played; planted check did not load: 9SJW2ZA42P: "
                  "D1 a refused screen instead of the course, screen 'build_tutorial'")
    rounds = [
        round_entry(1, "cover", gone, [], outcome="dead boot", met=None,
                    cause="A1 app closed itself after a relaunch"),
        round_entry(2, "plain", gone, [], outcome="check not loaded", met=None,
                    cause="D1 a refused screen instead of the course", detail=not_loaded),
        round_entry(3, "plain", gone, [], outcome="dead boot", met=None),  # before s59-t33
        probe_entry(4, outcome="dead boot", loaded=0, judge_exit=None, cause="unknown"),
    ]
    lines = run(night_folder(tmp_path, rounds, STOP), tmp_path)
    assert lines[2].startswith(
        "  round 1 cover: dead boot (A1 app closed itself after a relaunch), 0 handed out")
    assert lines[3].startswith(f"  round 2 plain: check not loaded ({not_loaded}), 0 handed")
    assert lines[4].startswith("  round 3 plain: dead boot, 0 handed out")
    assert lines[5].startswith("  round 4 rail-edge: probe, DEAD (unknown), 2 codes")
    assert "boots: 4 (3 dead, 1 with a planted check not loaded)" in lines
