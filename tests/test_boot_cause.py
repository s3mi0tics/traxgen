# tests/test_boot_cause.py
"""The cause of a failed attempt, from its error and the phone's log (s59-t33).

The log lines below are copied from saved evidence files (named beside each), cut to
the lines the classifier reads. The files themselves live under the gitignored
screenshots/ folder, so the census over all 138 is a command (`python -m
scripts.boot_cause`), and its table is quoted in the task report, not asserted here.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pytest

from scripts.boot_cause import (
    Cause,
    FailedAttempt,
    Failure,
    classify,
    error_fields,
    evidence_header,
    failed_attempts,
    first_failure,
    read_evidence,
    why_block,
)
from traxgen.android import (
    AdbCommandFailedError,
    FrameUnreadableError,
    OracleFrameError,
    RefusedScreenError,
    UiConditionTimeout,
    WrongForegroundAppError,
)

PKG = "com.ravensburger.gravitrax"
ADB = "/Users/colbykauk/Library/Android/sdk/platform-tools/adb"

# 20261124-072539.txt: GraviTrax starts, its screen is relaunched, it kills itself.
START_2246 = ("11-24 07:24:06.824   538   571 I ActivityManager: Start proc 2246:"
              f"{PKG}/u0a192 for next-top-activity "
              f"{{{PKG}/com.unity3d.player.UnityPlayerActivity}}")
RELAUNCH_2246 = ("11-24 07:24:08.747  2246  2246 I wm_on_stop_called: [174675372,"
                 "com.unity3d.player.UnityPlayerActivity,handleRelaunchActivity,1]")
SELF_KILL_2246 = "11-24 07:24:08.747  2246  2246 I Process : Sending signal. PID: 2246 SIG: 9"
DIED_2246 = (f"11-24 07:24:08.776   538   556 I ActivityManager: Process {PKG} "
             "(pid 2246) has died: fg  TOP ")
CLOSED_ITSELF = "\n".join([START_2246, RELAUNCH_2246, SELF_KILL_2246, DIED_2246])
# 20261022-154223.txt: the app's own SIGSEGV.
CRASHED = "\n".join([
    f"10-22 15:40:50.752   545   577 I ActivityManager: Start proc 2624:{PKG}/u0a192 for x",
    "10-22 15:40:52.202  2624  2624 F libc    : Fatal signal 11 (SIGSEGV), code 1 "
    "(SEGV_MAPERR), fault addr 0x4123d1ac64fe713a in tid 2624 (urger.gravitrax), "
    "pid 2624 (urger.gravitrax)",
    f"10-22 15:40:53.796   545   908 I ActivityManager: Process {PKG} (pid 2624) "
    "has died: fg  TOP ",
])
# 20261130-102905.txt: the first process closed itself; the retry's process, 5142, is
# the newest, and nothing says it died.
RETRY_ALIVE = "\n".join([
    CLOSED_ITSELF,
    f"11-30 10:27:35.493   664   693 I ActivityManager: Start proc 5142:{PKG}/u0a192 for x",
])
# 20261208-005534.txt: the system process was blocked, and its watchdog killed it.
WATCHDOG_LOG = ("12-08 00:55:35.418   533   558 W Watchdog: *** WATCHDOG KILLING SYSTEM "
                "PROCESS: Blocked in handler on  on ActivityManager (ActivityManager) for 61s")


def wrong_app() -> WrongForegroundAppError:
    return WrongForegroundAppError(expected=PKG, found="com.google.android.apps.nexuslauncher")


def adb_error(args: str, rc: int, stderr: str) -> AdbCommandFailedError:
    return AdbCommandFailedError(cmd=[ADB, "-s", "emulator-5554", *args.split()],
                                 returncode=rc, stderr=stderr)


def failure(exc: BaseException) -> Failure:
    return Failure.from_fields(error_fields(exc))


REFUSED = RefusedScreenError(screen="build_tutorial", distance=1.841, threshold=10.0,
                             path=Path("/x/rendered.png"))
# 20261208-014302.txt's settle wait, up to the counts it ends with.
SETTLE_WAIT = ("timed out after 30.0s (29 polls) waiting for the course after "
               "loaded_track_hex to stop changing (3 consecutive samples within 0.05)")
CASES = [
    (wrong_app(), CLOSED_ITSELF, Cause.APP_CLOSED_ITSELF),
    (wrong_app(), CRASHED, Cause.APP_CRASHED),
    (wrong_app(), "", Cause.HOME_SCREEN_NO_APP_DEATH),
    (wrong_app(), RETRY_ALIVE, Cause.HOME_SCREEN_NO_APP_DEATH),
    (UiConditionTimeout("timed out after 90.0s (20 polls) waiting for the main_menu screen; "
                        f"{PKG} is in front"), "", Cause.MAIN_MENU_NEVER_CAME),
    (adb_error("shell monkey -p x 1", -1, "timeout: timed out after 30.0 seconds"), "",
     Cause.ADB_TIMED_OUT),
    (adb_error("shell am force-stop x", 126, "error: fork failed: Out of memory\n"), "",
     Cause.PHONE_OUT_OF_MEMORY),
    (adb_error("shell am force-stop x", 20, "cmd: Can't find service: activity"), "",
     Cause.SYSTEM_PROCESS_KILLED),
    (adb_error("shell am force-stop x", -1, "timeout: timed out after 10.0 seconds"),
     WATCHDOG_LOG, Cause.SYSTEM_PROCESS_KILLED),
    (adb_error("shell am force-stop x", 1, "adb: device offline"), "", Cause.ADB_LOST_PHONE),
    (REFUSED, "", Cause.REFUSED_SCREEN),
    (OracleFrameError("rendered.png: 0.650 of the frame is near-white (limit 0.5)"), "",
     Cause.LOADING_SCREEN),
    (UiConditionTimeout(SETTLE_WAIT + "; last differences: 1.797, 1.231, 0.714, 2.053, 2.367; "
                        "near-white frames: 0"), "", Cause.COURSE_NEVER_SETTLED),
    (FrameUnreadableError("cold 1: screencap returned a truncated PNG -- 574342 bytes, "
                          "no IEND chunk", truncated=True), "", Cause.TRUNCATED_SCREENSHOT),
    (adb_error(f"shell pidof {PKG}", 1, ""), "", Cause.HARNESS_BUG),
    (KeyError("frames"), "", Cause.HARNESS_BUG),
    (UiConditionTimeout("timed out after 5.0s waiting for node(class='x')"), "", Cause.UNKNOWN),
    (OSError(12, "Cannot allocate memory"), "", Cause.UNKNOWN),
    (adb_error("shell input tap 1 2", 1, "something new"), "", Cause.UNKNOWN),
]


@pytest.mark.parametrize(("exc", "log", "cause"), CASES,
                         ids=[f"{c.name}-{i}" for i, (_, _, c) in enumerate(CASES)])
def test_each_cause_from_the_error_and_the_log(exc: BaseException, log: str,
                                               cause: Cause) -> None:
    assert classify(failure(exc), log) is cause


def test_a_self_kill_with_no_relaunch_before_it_is_not_a1() -> None:
    """A1 is the census's pair: the relaunch, then the app's own SIG 9."""
    log = "\n".join([START_2246, SELF_KILL_2246, DIED_2246])
    assert classify(failure(wrong_app()), log) is Cause.HOME_SCREEN_NO_APP_DEATH


def test_a_kill_sent_by_another_process_is_not_the_app_closing_itself() -> None:
    """20261124-091138.txt: the system (pid 544) killed 2626; the app did not."""
    log = "\n".join([
        f"11-24 09:10:56.498   544   576 I ActivityManager: Start proc 2626:{PKG}/u0a192 for x",
        RELAUNCH_2246.replace("2246  2246", "2626  2626"),
        "11-24 09:11:21.827   544  1929 I Process : Sending signal. PID: 2626 SIG: 9",
        f"11-24 09:11:21.900   544   556 I ActivityManager: Process {PKG} (pid 2626) has died: x",
    ])
    assert classify(failure(wrong_app()), log) is Cause.HOME_SCREEN_NO_APP_DEATH


@pytest.mark.parametrize(("tail", "cause"), [
    # The census's D3s: every frame compared was readable, not near-white, and changing.
    ("; last differences: 1.651, 1.884, 1.585, 0.867, 1.606; near-white frames: 0",
     Cause.COURSE_NEVER_SETTLED),
    # A few loading screens among frames that kept changing: still the course.
    ("; last differences: 1.2, 0.9, 1.4; near-white frames: 3", Cause.COURSE_NEVER_SETTLED),
    # The reviewer's: truncated screenshots, which raised directly are D4, the boot's.
    ("; last differences: none; near-white frames: 0; unreadable frames: 27",
     Cause.TRUNCATED_SCREENSHOT),
    ("; last differences: 1.2, 0.9; near-white frames: 0; unreadable frames: 1",
     Cause.TRUNCATED_SCREENSHOT),
    # Only near-white frames: a loading screen that never cleared.
    ("; last differences: none; near-white frames: 28", Cause.LOADING_SCREEN),
    # Frames that settled between near-white ones never made a still run: the loading
    # screens kept it from settling, not the course.
    ("; last differences: 0.010, 0.020; near-white frames: 12", Cause.LOADING_SCREEN),
    # Nothing compared, nothing counted: no record says why.
    ("; last differences: none", Cause.UNKNOWN),
    ("", Cause.UNKNOWN),
], ids=["changing", "changing-some-white", "unreadable", "one-unreadable", "all-white",
        "still-between-white", "nothing-compared", "no-counts"])
def test_a_settle_wait_is_d3_only_when_readable_frames_kept_changing(
    tail: str, cause: Cause,
) -> None:
    """s59-t37, the reviewer's second finding: 'stop changing' alone read D3 (one course),
    though unreadable frames are the boot's (D4) and near-white ones a loading screen."""
    assert classify(failure(UiConditionTimeout(SETTLE_WAIT + tail))) is cause
    assert cause.whole_boot is (cause in {Cause.TRUNCATED_SCREENSHOT, Cause.UNKNOWN})


def test_only_d1_to_d3_are_one_course() -> None:
    one_course = {c for c in Cause if not c.whole_boot}
    assert one_course == {Cause.REFUSED_SCREEN, Cause.LOADING_SCREEN,
                          Cause.COURSE_NEVER_SETTLED}
    assert Cause.UNKNOWN.whole_boot


# --- the error's fields ------------------------------------------------------------------


def test_an_adb_error_keeps_its_command_return_code_and_stderr_as_fields() -> None:
    error = adb_error("exec-out screencap -p", -1, "timeout: after 30.0 seconds")
    error.add_note("main-menu wait: 3 of 29 frames unreadable")
    fields = error_fields(error)
    assert fields["type"] == "AdbCommandFailedError"
    assert fields["command"] == [ADB, "-s", "emulator-5554", "exec-out", "screencap", "-p"]
    assert (fields["returncode"], fields["stderr"]) == (-1, "timeout: after 30.0 seconds")
    assert fields["notes"] == ["main-menu wait: 3 of 29 frames unreadable"]
    json.dumps(fields)  # every value is JSON


def test_a_refused_screen_keeps_its_name_distance_and_frame() -> None:
    fields = error_fields(REFUSED)
    assert (fields["screen"], fields["distance"], fields["path"]) == (
        "build_tutorial", 1.841, "/x/rendered.png")
    assert failure(REFUSED).screen == "build_tutorial"


@pytest.mark.parametrize(("text", "cause"), [
    # 20261130-095821.txt's why, an old probe record with no type in front.
    (f"adb failed (rc=1): {ADB} -s emulator-5554 shell pidof {PKG}\n  stderr: ",
     Cause.HARNESS_BUG),
    # 20261101-205904.txt, and a deliver `error` string.
    (f"AdbCommandFailedError: adb failed (rc=1): {ADB} shell am force-stop {PKG}\n"
     "  stderr: adb: device offline", Cause.ADB_LOST_PHONE),
    ("RefusedScreenError: rendered.png matches the refused screen 'build_tutorial' "
     "(distance 1.841 <= 10.0); refusing", Cause.REFUSED_SCREEN),
    ("FrameUnreadableError: cold 1: screencap returned a truncated PNG",
     Cause.TRUNCATED_SCREENSHOT),
    ("device checks failed after cold boot: ['renderer']\n  renderer: FAIL", Cause.UNKNOWN),
])
def test_an_old_message_is_read_from_its_text(text: str, cause: Cause) -> None:
    assert classify(Failure.from_text(text)) is cause


def test_an_old_refused_screen_message_names_its_screen() -> None:
    old = Failure.from_text("RefusedScreenError: r.png matches the refused screen "
                            "'track_not_found' (distance 0.5 <= 10.0)")
    assert old.screen == "track_not_found"


# --- the evidence file ---------------------------------------------------------------------


def write_evidence(path: Path, reason: str, header: str, log: str | None) -> Path:
    """An evidence file as `save_device_evidence` writes it."""
    body = f"device evidence, 2026-12-18 01:02:03\n{why_block(reason)}{header}"
    body += "\n===== adb wait-for-device =====\n(no output)\n"
    body += "\n===== adb shell dumpsys meminfo =====\nTotal RAM: 2,014,524K\n"
    if log is not None:
        body += f"\n===== adb logcat -d -b all =====\n{log}\n"
    path.write_text(body)
    return path


def test_a_new_file_names_its_boot_and_keeps_the_errors_fields(tmp_path: Path) -> None:
    error = adb_error("shell monkey -p x 1", -1, "timeout: line one\nerror: line two")
    path =write_evidence(tmp_path / "new.txt", f"KN6F459ZR3 attempt 1: {error}",
                          evidence_header(datetime(2026, 12, 18, 0, 58, 10), error), "")
    evidence = read_evidence(path)
    assert evidence.boot_started == "2026-12-18 00:58:10"
    assert evidence.failure() == failure(error)
    assert evidence.why.startswith("KN6F459ZR3 attempt 1: adb failed (rc=-1)")
    # Old readers read `why:` and its indented lines: the stderr's second line is indented.
    lines = path.read_text().splitlines()
    assert lines[1].startswith("why: ") and lines[3] == "  error: line two"


def test_a_header_with_no_boot_and_no_error_still_reads(tmp_path: Path) -> None:
    path = write_evidence(tmp_path / "checks.txt", "device checks failed after cold boot: x",
                          evidence_header(None, None), None)
    evidence = read_evidence(path)
    assert (evidence.boot_started, evidence.log) == (None, "")
    assert classify(evidence.failure(), evidence.log) is Cause.UNKNOWN


def test_an_old_file_without_a_header_reads_from_its_why_line(tmp_path: Path) -> None:
    """20261124-072539.txt's shape: the session's why, its note indented under it."""
    reason = f"{type(wrong_app()).__name__}: {wrong_app()}\n  main-menu wait: timed out"
    path = write_evidence(tmp_path / "old.txt", reason, "", CLOSED_ITSELF)
    evidence = read_evidence(path)
    assert evidence.fields == {}
    assert evidence.failure().type == "WrongForegroundAppError"
    assert evidence.failure().notes == ("main-menu wait: timed out",)
    assert classify(evidence.failure(), evidence.log) is Cause.APP_CLOSED_ITSELF


# --- play records --------------------------------------------------------------------------


def test_a_record_keeps_every_failed_attempt_and_the_first_is_first(tmp_path: Path) -> None:
    first = write_evidence(tmp_path / "a.txt", "x attempt 1: y", "", CLOSED_ITSELF)
    record = {"attempt": 2, "placement": "active", "failed_attempts": [
        {"attempt": 1, **error_fields(wrong_app()), "evidence": str(first)}]}
    [attempt] = failed_attempts(record)
    assert attempt.evidence == str(first)
    assert attempt.cause() is Cause.APP_CLOSED_ITSELF  # the log, read from the file


def test_an_old_record_has_only_its_last_error() -> None:
    record = {"attempt": 2, "error": "RefusedScreenError: rendered.png matches the refused "
              "screen 'build_tutorial' (distance 1.9 <= 10.0)",
              "evidence": "NOT saved: OSError: no space"}
    [attempt] = failed_attempts(record)
    assert attempt.evidence is None
    assert (attempt.cause(), attempt.screen) == (Cause.REFUSED_SCREEN, "build_tutorial")


def test_a_played_record_has_no_failed_attempt() -> None:
    assert failed_attempts({"attempt": 1, "placement": "active", "frames": 9}) == []


def test_the_first_failure_is_the_first_records_first_attempt() -> None:
    timeout = adb_error("shell monkey -p x 1", -1, "timeout")
    records = [
        {"attempt": 1, "frames": 9},
        {"attempt": 2, "frames": 9, "failed_attempts": [
            {"attempt": 1, **error_fields(wrong_app()), "evidence": None}]},
        {"attempt": 2, "error": str(timeout), "failed_attempts": [
            {"attempt": 1, **error_fields(timeout)}, {"attempt": 2, **error_fields(timeout)}]},
    ]
    first = first_failure(records)
    assert first == FailedAttempt(failure(wrong_app()), None)
    assert first_failure(records[:1]) is None
