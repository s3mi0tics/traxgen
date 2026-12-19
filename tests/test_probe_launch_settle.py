"""Tests for scripts/probe_launch_settle.py, offline: real phone-log lines, fake boots and adb.

The excerpts below are lines copied from saved evidence files, with the long
configuration strings cut after their first words. A "fake" is a stand-in we
hand to the code under test in place of the emulator or adb, so we choose what
the phone answers and can see what the probe asked for, in what order.

Path: traxgen/tests/test_probe_launch_settle.py
"""

from __future__ import annotations

import json
import re
import subprocess
from collections.abc import Sequence
from functools import partial
from pathlib import Path

import pytest

import scripts.probe_launch_settle as probe
from scripts.emulator import (
    SETTLE_LOG_ARGS,
    KillOutcome,
    SettleWait,
    parse_log,
    session,
    wait_for_launch_settle,
)
from scripts.preflight import Check
from scripts.probe_launch_settle import (
    FULL_LOG_ARGS,
    NIGHT_PATTERN,
    SETTLED,
    TODAY,
    BootResult,
    LaunchCount,
    census,
    count_launch,
    night_running,
    plan,
    run_boot,
    run_probe,
    verdict,
)
from tests.test_android_foreground import adb_args
from traxgen.android import AdbContext, WrongForegroundAppError

REQ = "I adbd    : adbd service requested 'shell,v2,TERM=xterm-256color,raw:"
OVERLAY = "cmd overlay enable-exclusive --user current --category com.android."
UNITY = "com.ravensburger.gravitrax/com.unity3d.player.UnityPlayerActivity"
CONFIG = "I ActivityTaskManager: Config changes=80000000 {1.0 "

# 20261124-072539.txt: GraviTrax's activity starts at 07:24:07.086, the
# asset-path change lands at 07:24:07.228, and the app closes itself (cause A1).
A1_BOOT = "\n".join([
    "11-24 07:23:53.234   538   558 " + CONFIG + "?mcc0mnc [en_US] ldltr sw411dp",
    "11-24 07:24:03.254   538   558 I uc_send_user_broadcast: "
    "[0,android.intent.action.BOOT_COMPLETED]",
    "11-24 07:24:04.782   409   409 " + REQ
    + "monkey -p com.ravensburger.gravitrax -c android.intent.category.LAUNCHER 1'",
    "11-24 07:24:06.161   409   409 " + REQ + OVERLAY + "internal.emulation.pixel_6'",
    "11-24 07:24:06.383   409   409 " + REQ + OVERLAY + "systemui.emulation.pixel_6'",
    "11-24 07:24:06.647   538   608 I ActivityTaskManager: START u0 "
    "{act=android.intent.action.MAIN cat=[android.intent.category.LAUNCHER] "
    "flg=0x10200000 cmp=" + UNITY + "}",
    "11-24 07:24:06.824   538   571 I am_proc_start: "
    "[0,2246,10192,com.ravensburger.gravitrax,next-top-activity,{" + UNITY + "}]",
    "11-24 07:24:07.086   538  1583 I wm_restart_activity: [0,174675372,335," + UNITY + "]",
    "11-24 07:24:07.228   538   558 " + CONFIG + "310mcc260mnc [en_US] ldltr sw411dp",
    "11-24 07:24:07.428   538   558 I wm_relaunch_resume_activity: "
    "[0,174675372,335," + UNITY + ",80000000]",
    "11-24 07:24:08.747  2246  2246 I wm_on_stop_called: "
    "[174675372,com.unity3d.player.UnityPlayerActivity,handleRelaunchActivity,1]",
    "11-24 07:24:08.747  2246  2246 I Process : Sending signal. PID: 2246 SIG: 9",
    "11-24 07:24:08.776   538   556 I ActivityManager: "
    "Process com.ravensburger.gravitrax (pid 2246) has died: fg  TOP",
    "11-24 07:24:08.971   982   982 I wm_on_stop_called: [89692081,"
    "com.google.android.apps.nexuslauncher.NexusLauncherActivity,handleRelaunchActivity,77]",
])

# 20261124-070735.txt: the change lands at 07:06:49.762, before the activity
# starts at 07:06:51.648; only the home screen is relaunched.
CLEAN_BOOT = "\n".join([
    "11-24 07:06:45.155   541   558 " + CONFIG + "?mcc0mnc [en_US] ldltr sw411dp",
    "11-24 07:06:48.843   403   403 " + REQ + OVERLAY + "internal.emulation.pixel_6'",
    "11-24 07:06:49.141   403   403 " + REQ + OVERLAY + "systemui.emulation.pixel_6'",
    "11-24 07:06:49.213   403   403 " + REQ
    + "monkey -p com.ravensburger.gravitrax -c android.intent.category.LAUNCHER 1'",
    "11-24 07:06:49.762   541   558 " + CONFIG + "310mcc260mnc [en_US] ldltr sw411dp",
    "11-24 07:06:49.872   541   558 I wm_relaunch_resume_activity: "
    "[0,214902729,320,com.google.android.apps.nexuslauncher/.NexusLauncherActivity,80000000]",
    "11-24 07:06:49.941   935   935 I wm_on_stop_called: [214902729,"
    "com.google.android.apps.nexuslauncher.NexusLauncherActivity,handleRelaunchActivity,43]",
    "11-24 07:06:50.718   541  1829 I ActivityTaskManager: START u0 "
    "{act=android.intent.action.MAIN cat=[android.intent.category.LAUNCHER] "
    "flg=0x10200000 cmp=" + UNITY + "}",
    "11-24 07:06:50.750   541   569 I am_proc_start: "
    "[0,2383,10192,com.ravensburger.gravitrax,next-top-activity,{" + UNITY + "}]",
    "11-24 07:06:51.648   541  1920 I wm_restart_activity: [0,73455242,321," + UNITY + "]",
])

EVIDENCE = Path(__file__).resolve().parent.parent / "screenshots" / "device_evidence"


def count(text: str) -> LaunchCount:
    return count_launch(parse_log(text))


# --- Counting ------------------------------------------------------------------


def test_a1_boot_counts_a_relaunch_and_a_self_close():
    got = count(A1_BOOT)
    assert (got.relaunches, got.self_closes, got.activity_before_change) == (1, 1, True)
    assert got.change_after_launch_request == pytest.approx(2.446)  # 07:24:04.782 -> 07:24:07.228


def test_clean_boot_counts_neither():
    got = count(CLEAN_BOOT)
    assert (got.relaunches, got.self_closes, got.activity_before_change) == (0, 0, False)
    assert got.change_after_launch_request == pytest.approx(0.549)


def test_a_kill_sent_by_another_process_is_not_a_self_close():
    # 20261102-092728.txt: system_server kills GraviTrax on a force-stop, and an
    # unrelated app (pid 1728) kills itself. Neither is GraviTrax closing itself.
    text = "\n".join([
        "11-02 09:24:49.103  1728  1728 I Process : Sending signal. PID: 1728 SIG: 9",
        "11-02 09:24:55.319   545   578 I am_proc_start: "
        "[0,4977,10192,com.ravensburger.gravitrax,next-top-activity,{" + UNITY + "}]",
        "11-02 09:26:43.896   545  2079 I Process : Sending signal. PID: 4977 SIG: 9",
    ])
    assert count(text).self_closes == 0


def test_a_log_without_overlay_requests_places_nothing():
    # The October 5 and 6 logs carry no adbd request lines: unknown, never a side.
    text = "\n".join(line for line in A1_BOOT.splitlines() if "cmd overlay" not in line)
    assert count(text).activity_before_change is None


@pytest.mark.parametrize(
    ("name", "expected"),
    [("20261124-072539.txt", (1, 1, True)), ("20261124-070735.txt", (0, 0, False))],
)
def test_whole_evidence_files(name: str, expected: tuple[int, int, bool]):
    path = EVIDENCE / name
    if not path.exists():
        pytest.skip(f"{path} is local evidence, absent here")
    got = count(path.read_bytes().decode("utf-8", "replace"))
    assert (got.relaunches, got.self_closes, got.activity_before_change) == expected


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


# --- The arms ------------------------------------------------------------------


class FakePhone:
    """Each boot goes through the real `scripts.emulator.session()`, with a fake boot,
    kill and adb, so the wait under test is the harness's own.

    The session's settle reads reach adb through the context's runner. Each boot's
    full log depends on whether that wait ran before the launch.
    """

    def __init__(self, boots_fail: set[int] = frozenset(), launch_error: Exception | None = None):
        self.calls: list[str] = []
        self.boots = 0
        self.boots_fail = boots_fail
        self.launch_error = launch_error
        self.settle_reads = 0
        self.ctx = AdbContext(adb_path=Path("/fake/adb"), runner=self.adb)

    def session(self, **kwargs: object):
        return session(
            ctx=self.ctx,
            out=lambda _line: None,
            boot_fn=self.boot,
            kill_fn=self.kill,
            evidence_fn=lambda *_args, **_kwargs: Path("/nonexistent/evidence.txt"),
            **kwargs,  # type: ignore[arg-type]
        )

    def boot(self, **_: object) -> list[Check]:
        self.boots += 1
        self.settle_reads = 0
        self.calls.append("boot")
        return [Check("renderer", self.boots not in self.boots_fail, "Apple M1 Pro")]

    def kill(self, ctx: AdbContext, **_: object) -> KillOutcome:
        self.calls.append("kill")
        return KillOutcome(False, True, 0.0, (), "no qemu-system process was running")

    def adb(self, cmd: Sequence[str], **_: object) -> subprocess.CompletedProcess[bytes]:
        assert adb_args(list(cmd)) == list(SETTLE_LOG_ARGS)  # the session's wait, nothing else
        self.calls.append("settle read")
        self.settle_reads += 1
        lines = CLEAN_BOOT.splitlines()
        dump = "\n".join(lines[: 3 if self.settle_reads == 1 else 5])
        return subprocess.CompletedProcess(list(cmd), 0, dump.encode(), b"")

    def launch(self, ctx: AdbContext) -> None:
        self.calls.append("launch")
        if self.launch_error:
            raise self.launch_error

    def read(self, ctx: AdbContext, args: tuple[str, ...]) -> bytes:
        assert args == FULL_LOG_ARGS
        self.calls.append("log")
        return (CLEAN_BOOT if self.settle_reads else A1_BOOT).encode()


def boot_fn(phone: FakePhone, out_dir: Path):
    clock = FakeClock()
    return partial(
        run_boot,
        session_fn=phone.session,
        settle_fn=partial(wait_for_launch_settle, clock=clock, sleep=clock.sleep),
        launch_fn=phone.launch,
        read=phone.read,
        out_dir=out_dir,
    )


def test_plan_alternates_the_arms_in_abba_order():
    assert plan(2) == [TODAY, SETTLED, SETTLED, TODAY]
    assert plan(5).count(TODAY) == plan(5).count(SETTLED) == 5


def test_only_the_settled_arm_waits_and_it_waits_before_the_launch(tmp_path: Path):
    phone = FakePhone()
    results = run_probe(plan(2), boot_fn(phone, tmp_path), out_dir=tmp_path, out=lambda _: None)

    assert [r.arm for r in results] == [TODAY, SETTLED, SETTLED, TODAY]
    assert phone.calls[:5] == ["kill", "boot", "launch", "log", "kill"]
    assert phone.calls[5:12] == [
        "kill", "boot", "settle read", "settle read", "launch", "log", "kill"
    ]
    assert [r.settle is not None for r in results] == [False, True, True, False]
    assert results[1].settle == SettleWait(seconds=1.0, timed_out=False, polls=2, read_failures=0)
    assert [r.count.relaunches for r in results] == [1, 0, 0, 1]
    assert [r.count.self_closes for r in results] == [1, 0, 0, 1]
    assert all(r.menu and r.error is None for r in results)
    for r in results:
        assert Path(r.log).read_bytes() == (A1_BOOT if r.arm == TODAY else CLEAN_BOOT).encode()
    saved = json.loads((tmp_path / "probe.json").read_text())
    assert [b["arm"] for b in saved["boots"]] == [TODAY, SETTLED, SETTLED, TODAY]
    assert verdict(results).startswith("FIX HOLDS")


def test_a_failed_boot_is_recorded_and_the_run_goes_on(tmp_path: Path):
    phone = FakePhone(boots_fail={1})
    results = run_probe(plan(1), boot_fn(phone, tmp_path), out_dir=tmp_path, out=lambda _: None)
    assert results[0].error.startswith("boot: EmulatorLifecycleError")
    assert (results[0].menu, results[0].count) == (False, None)
    assert results[1].count is not None


def test_a_failed_launch_still_saves_and_counts_the_log(tmp_path: Path):
    error = WrongForegroundAppError(
        expected="com.ravensburger.gravitrax", found="com.google.android.apps.nexuslauncher"
    )
    phone = FakePhone(launch_error=error)
    result = boot_fn(phone, tmp_path)(1, TODAY)
    assert not result.menu
    assert result.error.startswith("WrongForegroundAppError")
    assert result.count.self_closes == 1


# --- The declared outcomes -----------------------------------------------------


def boot(index: int, arm: str, *, relaunched: bool, before: bool | None, timed_out=False):
    settle = SettleWait(3.0, timed_out, 3, 0) if arm == SETTLED else None
    count = LaunchCount(int(relaunched), int(relaunched), before, 2.0)
    return BootResult(index, arm, settle, not relaunched, None, "x.log", count)


HOLDS = [
    boot(1, TODAY, relaunched=True, before=True),
    boot(2, SETTLED, relaunched=False, before=False),
]


@pytest.mark.parametrize(
    ("boots", "outcome"),
    [
        (HOLDS, "FIX HOLDS"),
        (
            [HOLDS[0], boot(2, SETTLED, relaunched=True, before=False)],
            "FIX FAILS",
        ),
        (
            [boot(1, TODAY, relaunched=False, before=False), HOLDS[1]],
            "INCONCLUSIVE",
        ),
        (
            [HOLDS[0], boot(2, SETTLED, relaunched=False, before=False, timed_out=True)],
            "PROBE BROKEN",
        ),
        (
            [boot(1, TODAY, relaunched=True, before=False), HOLDS[1]],
            "MECHANISM DISAGREES",
        ),
    ],
)
def test_verdict_names_the_declared_outcome(boots: list[BootResult], outcome: str):
    assert verdict(boots).split(":")[0] == outcome


# --- The guard, the dry run and the census -------------------------------------


def test_night_pattern_matches_a_night_and_not_its_report():
    assert re.search(NIGHT_PATTERN, "uv run python -m scripts.night --until 06:00")
    assert re.search(NIGHT_PATTERN, "python -m scripts.night")
    assert not re.search(NIGHT_PATTERN, "python -m scripts.night_report screenshots/night/x")


def test_night_running_reads_pgrep():
    def found(stdout: str):
        return lambda *a, **k: type("Done", (), {"stdout": stdout})()

    assert night_running(run=found("4242\n"))
    assert not night_running(run=found(""))


def _never(*_args, **_kwargs):
    raise AssertionError("the probe must not boot here")


def test_dry_run_prints_the_plan_and_boots_nothing(monkeypatch, capsys, tmp_path: Path):
    monkeypatch.setattr(probe, "session", _never)
    monkeypatch.setattr(probe, "run_probe", _never)
    assert probe.main(["--dry-run", "--per-arm", "5", "--out", str(tmp_path)]) == 0
    printed = capsys.readouterr().out
    assert "plan: 10 cold boots, 5 per arm" in printed
    assert "estimated time: 15 min" in printed


def test_a_running_night_refuses_the_probe(monkeypatch, capsys, tmp_path: Path):
    monkeypatch.setattr(probe, "night_running", lambda: True)
    monkeypatch.setattr(probe, "run_probe", _never)
    assert probe.main(["--per-arm", "1", "--out", str(tmp_path)]) == 2
    assert "REFUSED" in capsys.readouterr().out


def test_census_counts_each_boot_once(tmp_path: Path):
    header = "device evidence, 2026-11-24 07:25:39\nwhy: x\n\n===== adb logcat -d -b all =====\n"
    (tmp_path / "20261124-072539.txt").write_text(header + A1_BOOT)
    (tmp_path / "20261124-072600.txt").write_text(header + A1_BOOT + "\n" + A1_BOOT)
    (tmp_path / "20261124-070735.txt").write_text(header + CLEAN_BOOT)
    (tmp_path / "20261208-001036.txt").write_text("device evidence\nwhy: adb timed out\n")

    rows, no_launch = census(tmp_path.glob("*.txt"))

    by_file = {r.file: r for r in rows}
    assert sorted(by_file) == ["20261124-070735.txt", "20261124-072600.txt"]
    assert by_file["20261124-072600.txt"].files == 2
    assert by_file["20261124-072600.txt"].count.relaunches == 2  # the later file's log
    assert by_file["20261124-070735.txt"].count.relaunches == 0
    assert no_launch == ["20261208-001036.txt"]
