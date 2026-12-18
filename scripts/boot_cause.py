# scripts/boot_cause.py
"""Why a failed attempt failed: one cause from a fixed list (s59-t33, morning item 4).

    uv run python -m scripts.boot_cause                       # screenshots/device_evidence
    uv run python -m scripts.boot_cause DIR_OR_FILE ... --skip 20261218 --each

The causes are s59-t31's census (`allostatik/knowledge/docs/s59-dead-boot-causes.md`),
A1 to E1, plus `unknown`. `classify` reads one failure: the error's type and fields, and
the phone's log from its evidence file. Three causes are read from the log, each a
plain-text match the census made: GraviTrax's newest process relaunching its screen and
then sending itself `SIG: 9` (A1), a `Fatal signal` from that process (A2), and the
system watchdog's `WATCHDOG KILLING SYSTEM PROCESS` (C3). Every other cause is read from
the error alone.

A cause is about the whole boot or about one course (`Cause.whole_boot`). D1 to D3 are
one course not loading: the app and the phone answered, and showed something other than
the course. Everything else, `unknown` included, is the boot.

This module also owns the evidence file's header (`evidence_header`, `read_evidence`):
the lines under `why:` that name the boot's start and keep the error's fields, so the
next census reads fields instead of message text. The command line prints the cause of
every evidence file it is given, as a count per cause; it never boots or writes.
"""

from __future__ import annotations

import argparse
import builtins
import json
import re
import sys
from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import Path

from traxgen.android import DEFAULT_PACKAGE, DEFAULT_SCREENSHOT_DIR


class Cause(StrEnum):
    """Why one attempt failed. The letter and number are the census's (s59-t31)."""

    APP_CLOSED_ITSELF = "A1 app closed itself after a relaunch"
    APP_CRASHED = "A2 app crashed"
    HOME_SCREEN_NO_APP_DEATH = "A3 home screen in front, no app death in the log"
    MAIN_MENU_NEVER_CAME = "B1 main menu never came"
    ADB_TIMED_OUT = "C1 phone did not answer adb in time"
    PHONE_OUT_OF_MEMORY = "C2 phone out of memory"
    SYSTEM_PROCESS_KILLED = "C3 Android's system process killed"
    ADB_LOST_PHONE = "C4 adb lost the phone"
    REFUSED_SCREEN = "D1 a refused screen instead of the course"
    LOADING_SCREEN = "D2 a loading screen instead of the course"
    COURSE_NEVER_SETTLED = "D3 course never settled"
    TRUNCATED_SCREENSHOT = "D4 truncated screenshot"
    HARNESS_BUG = "E1 harness bug"
    UNKNOWN = "unknown"

    @property
    def whole_boot(self) -> bool:
        """True unless the cause is one course not loading (D1 to D3)."""
        return self not in ONE_COURSE


ONE_COURSE = frozenset({Cause.REFUSED_SCREEN, Cause.LOADING_SCREEN, Cause.COURSE_NEVER_SETTLED})


# --- an error as fields ----------------------------------------------------------------

# Attributes the harness's errors carry (traxgen/android.py), kept under these names.
_ATTRIBUTES = {"cmd": "command", "returncode": "returncode", "stderr": "stderr",
               "screen": "screen", "distance": "distance", "threshold": "threshold",
               "path": "path", "found": "found"}


def error_fields(exc: BaseException) -> dict[str, object]:
    """An exception as JSON fields: type, message, notes, and what it carries (an adb
    error's command, return code and stderr; a refused screen's name, distance and frame;
    the app found in front)."""
    fields: dict[str, object] = {
        "type": type(exc).__name__,
        "message": str(exc),
        "notes": list(getattr(exc, "__notes__", ())),
    }
    for attribute, key in _ATTRIBUTES.items():
        value = getattr(exc, attribute, None)
        if value is None:
            continue
        if isinstance(value, Path):
            value = str(value)
        elif isinstance(value, (list, tuple)):
            value = [str(v) for v in value]
        fields[key] = value
    return fields


@dataclass(frozen=True)
class Failure:
    """One failed attempt as the classifier reads it."""

    type: str | None  # None: an old record that kept only the message
    message: str
    notes: tuple[str, ...] = ()
    command: tuple[str, ...] = ()
    returncode: int | None = None
    stderr: str | None = None
    screen: str | None = None

    @classmethod
    def from_fields(cls, fields: Mapping[str, object]) -> Failure:
        """From `error_fields`' keys, as a record or an evidence header holds them."""
        def text(key: str) -> str | None:
            value = fields.get(key)
            return None if value is None else str(value)

        returncode = fields.get("returncode")
        failure = cls(
            type=text("type"),
            message=text("message") or "",
            notes=tuple(str(n) for n in _as_list(fields.get("notes"))),
            command=tuple(str(c) for c in _as_list(fields.get("command"))),
            returncode=returncode if isinstance(returncode, int) else None,
            stderr=text("stderr"),
            screen=text("screen"),
        )
        return failure.with_text_parsed()

    @classmethod
    def from_text(cls, text: str) -> Failure:
        """From an old record's `error` string or an old evidence file's `why:` text:
        `Type: message`, or a bare adb message that predates the type (s53-t6)."""
        first, *rest = text.split("\n")
        message_lines = [first]
        notes = []
        for line in rest:
            if line.startswith("  stderr: ") or not line.startswith("  "):
                message_lines.append(line)
            elif line.strip():
                notes.append(line.strip())
        message = "\n".join(message_lines).rstrip("\n")
        found = TYPED.match(message)
        kind = None
        if found is not None:
            kind, message = found.group(1), found.group(2)
        return cls(kind, message, tuple(notes)).with_text_parsed()

    def with_text_parsed(self) -> Failure:
        """Fields an old message holds only as text: an adb error's command, return code
        and stderr, and a refused screen's name."""
        kind, command, rc, stderr, screen = (self.type, self.command, self.returncode,
                                             self.stderr, self.screen)
        adb = ADB_MESSAGE.match(self.message)
        if adb is not None:
            kind = kind or "AdbCommandFailedError"
            rc = rc if rc is not None else int(adb.group(1))
            command = command or tuple(adb.group(2).split())
            stderr = stderr if stderr is not None else (adb.group(3) or "")
        refused = REFUSED.search(self.message)
        if refused is not None:
            screen = screen or refused.group(1)
        return Failure(kind, self.message, self.notes, command, rc, stderr, screen)


def _as_list(value: object) -> list[object]:
    return list(value) if isinstance(value, (list, tuple)) else []


TYPED = re.compile(r"([A-Z]\w*(?:Error|Timeout|Exception)): (.*)\Z", re.S)
ADB_MESSAGE = re.compile(r"adb failed \(rc=(-?\d+)\): ([^\n]*)(?:\n  stderr: (.*))?\Z", re.S)
REFUSED = re.compile(r"refused screen '(\w+)'")
# A `why:` line's own prefix, written by deliver, probe_finish_frames and render_course:
# `<code> attempt 2: `, `render attempt 1: `.
ATTEMPT_PREFIX = re.compile(r"\A[^:\n]*? attempt \d+: ")


# --- the phone's log --------------------------------------------------------------------

_LINE = r"^\d\d-\d\d \d\d:\d\d:\d\d\.\d+\s+{pid}\s+\d+\s+\w\s+"


def _app_starts(log: str, package: str) -> list[str]:
    return re.findall(rf"Start proc (\d+):{re.escape(package)}/", log)


def app_death(log: str, package: str = DEFAULT_PACKAGE) -> Cause:
    """How the app's newest process ended, by the log: it closed itself after a relaunch
    (A1), it crashed (A2), or neither shows (A3: it is alive, gone from the log, or died
    some other way)."""
    starts = _app_starts(log, package)
    if not starts:
        return Cause.HOME_SCREEN_NO_APP_DEATH
    pid = starts[-1]
    died = re.search(rf"Process {re.escape(package)} \(pid {pid}\) has died", log)
    if died is None:
        return Cause.HOME_SCREEN_NO_APP_DEATH
    own = _LINE.format(pid=pid)
    self_kill = re.search(own + rf".*Sending signal\. PID: {pid} SIG: 9", log, re.M)
    if self_kill is not None and re.search(
            own + r".*UnityPlayerActivity,handleRelaunchActivity", log[:self_kill.start()],
            re.M):
        return Cause.APP_CLOSED_ITSELF
    if re.search(own + r".*(?:Fatal signal|FATAL EXCEPTION)", log, re.M):
        return Cause.APP_CRASHED
    return Cause.HOME_SCREEN_NO_APP_DEATH


WATCHDOG = "WATCHDOG KILLING SYSTEM PROCESS"
# Exceptions of Python's own: a bug in the harness, unless it is the Mac failing to start
# a process (OSError and its family).
_PYTHON_ERRORS = frozenset(
    name for name, value in vars(builtins).items()
    if isinstance(value, type) and issubclass(value, Exception)
    and not issubclass(value, OSError))


def classify(failure: Failure, log: str = "", package: str = DEFAULT_PACKAGE) -> Cause:
    """The cause of one failed attempt, from its error and the phone's log ("" when none
    was saved)."""
    message = failure.message
    match failure.type:
        case "WrongForegroundAppError":
            return app_death(log, package)
        case "UiConditionTimeout" if "main_menu" in message:
            return Cause.MAIN_MENU_NEVER_CAME
        case "UiConditionTimeout" if "stop changing" in message:
            return _settle_cause(message)
        case "RefusedScreenError":
            return Cause.REFUSED_SCREEN
        case "OracleFrameError":
            return Cause.LOADING_SCREEN
        case "FrameUnreadableError":
            return Cause.TRUNCATED_SCREENSHOT
        case "AdbCommandFailedError":
            return _adb_cause(failure, log)
        case str(kind) if kind in _PYTHON_ERRORS:
            return Cause.HARNESS_BUG
    return Cause.UNKNOWN


# What a settle wait's timeout ends with (`android.wait_for_stable_frame`): the frames it
# compared, and how many frames it skipped as near-white or unreadable.
_COMPARED = re.compile(r"within (?P<tolerance>[\d.]+)\); last differences: "
                       r"(?P<differences>none|[\d., ]+)")
_SKIPPED = re.compile(r"(?P<kind>near-white|unreadable) frames: (?P<count>\d+)")


def _settle_cause(message: str) -> Cause:
    """A settle wait that timed out (s59-t37). The course never settled (D3) only when
    frames it compared, readable and not near-white, kept changing. An unreadable frame
    is a truncated screenshot, the boot's (D4, as when one is raised directly). Near-white
    frames with no changing frame between them are a loading screen (D2). A message that
    says neither is unknown."""
    skipped = {m["kind"]: int(m["count"]) for m in _SKIPPED.finditer(message)}
    if skipped.get("unreadable"):
        return Cause.TRUNCATED_SCREENSHOT
    compared = _COMPARED.search(message)
    if compared is not None and compared["differences"] != "none":
        tolerance = float(compared["tolerance"])
        if any(float(d) > tolerance for d in compared["differences"].split(",")):
            return Cause.COURSE_NEVER_SETTLED
    if skipped.get("near-white"):
        return Cause.LOADING_SCREEN
    return Cause.UNKNOWN


def _adb_cause(failure: Failure, log: str) -> Cause:
    stderr = failure.stderr or ""
    if "Out of memory" in stderr:
        return Cause.PHONE_OUT_OF_MEMORY
    if "Can't find service: activity" in stderr or WATCHDOG in log:
        return Cause.SYSTEM_PROCESS_KILLED
    if "device offline" in stderr or re.search(r"device '\S+' not found", stderr):
        return Cause.ADB_LOST_PHONE
    if failure.returncode == -1:  # `_run_adb` raises rc -1 only on a timeout
        return Cause.ADB_TIMED_OUT
    if failure.returncode == 1 and "pidof" in failure.command:
        # s53-t6's script asked for GraviTrax's process before the app ran.
        return Cause.HARNESS_BUG
    return Cause.UNKNOWN


# --- the evidence file ------------------------------------------------------------------

BOOT_STARTED = "boot_started"
ERROR_PREFIX = "error_"
_HEADER_LINE = re.compile(rf"({BOOT_STARTED}|{ERROR_PREFIX}[a-z]+): (.*)\Z")
LOG_SECTION = "===== adb logcat"
STAMP = "%Y-%m-%d %H:%M:%S"


def evidence_header(boot_started: datetime | None, error: BaseException | None) -> str:
    """The lines under `why:` (s59-t33): when the boot started (None: unreadable), then
    each of the error's fields as `error_<key>: <JSON>`, one per line."""
    lines = [f"{BOOT_STARTED}: "
             + json.dumps(None if boot_started is None else f"{boot_started:{STAMP}}")]
    if error is not None:
        lines += [f"{ERROR_PREFIX}{key}: {json.dumps(value)}"
                  for key, value in error_fields(error).items()]
    return "".join(line + "\n" for line in lines)


def why_block(reason: str) -> str:
    """`why: <reason>`, every line after the first indented, so a header line can never
    be mistaken for part of it."""
    first, *rest = reason.split("\n")
    rest = [line if line.startswith("  ") else "  " + line for line in rest]
    return "".join(line + "\n" for line in [f"why: {first}", *rest])


@dataclass(frozen=True)
class Evidence:
    """An evidence file as the classifier reads it."""

    path: Path
    why: str  # the `why:` text, its continuation lines included
    fields: dict[str, object]  # the header (s59-t33); empty in an older file
    log: str  # the phone's log; "" when it was not saved

    @property
    def boot_started(self) -> str | None:
        value = self.fields.get(BOOT_STARTED)
        return value if isinstance(value, str) else None

    def failure(self) -> Failure:
        """The header's error fields when it has them, else the `why:` text."""
        error = {k.removeprefix(ERROR_PREFIX): v for k, v in self.fields.items()
                 if k.startswith(ERROR_PREFIX)}
        if error:
            return Failure.from_fields(error)
        return Failure.from_text(ATTEMPT_PREFIX.sub("", self.why, count=1))


def read_evidence(path: Path) -> Evidence:
    """One evidence file: its `why:` text, its header and the phone's log."""
    text = path.read_bytes().decode("utf-8", errors="replace")
    head = text.split("\n=====", 1)[0]
    why: list[str] = []
    fields: dict[str, object] = {}
    for line in head.split("\n"):
        header = _HEADER_LINE.match(line)
        if header is not None and why:
            try:
                fields[header.group(1)] = json.loads(header.group(2))
                continue
            except ValueError:
                pass
        if line.startswith("why: "):
            why = [line.removeprefix("why: ")]
        elif why and not fields and line:
            why.append(line)
    log = ""
    start = text.find(LOG_SECTION)
    if start >= 0:
        body = text[text.index("\n", start) + 1:]
        log = body.split("\n=====", 1)[0]
    return Evidence(path, "\n".join(why), fields, log)


def classify_evidence(evidence: Evidence) -> Cause:
    return classify(evidence.failure(), evidence.log)


# --- failed attempts in a play record ---------------------------------------------------


@dataclass(frozen=True)
class FailedAttempt:
    """One failed attempt as a play record keeps it (deliver's or the probe's)."""

    failure: Failure
    evidence: str | None  # the evidence file's path; None when none was saved

    def cause(self) -> Cause:
        """The attempt's cause, reading the phone's log when its evidence is on disk."""
        log = ""
        if self.evidence is not None and Path(self.evidence).is_file():
            log = read_evidence(Path(self.evidence)).log
        return classify(self.failure, log)

    @property
    def screen(self) -> str | None:
        return self.failure.screen


def _evidence_path(value: object) -> str | None:
    """A saved evidence path; None for a capture that failed (`NOT saved: ...`)."""
    if not isinstance(value, str) or not value or value.startswith("NOT saved"):
        return None
    return value


def failed_attempts(record: Mapping[str, object]) -> list[FailedAttempt]:
    """A play record's failed attempts in order: its `failed_attempts` list (s59-t33),
    else, in an older record, its one `error`, the last attempt's."""
    listed = record.get("failed_attempts")
    if isinstance(listed, list) and listed:
        return [FailedAttempt(Failure.from_fields(a), _evidence_path(a.get("evidence")))
                for a in listed if isinstance(a, dict)]
    error = record.get("error")
    if not error:
        return []
    return [FailedAttempt(Failure.from_text(str(error)), _evidence_path(record.get("evidence")))]


def first_failure(records: Iterable[Mapping[str, object]]) -> FailedAttempt | None:
    """The first failed attempt over records given in the order they were played."""
    for record in records:
        attempts = failed_attempts(record)
        if attempts:
            return attempts[0]
    return None


# --- the command line -------------------------------------------------------------------


def evidence_files(paths: Iterable[Path], skip: Iterable[str] = ()) -> list[Path]:
    """Every `*.txt` under the folders given, and the files given, sorted by name;
    names starting with a `skip` prefix are left out."""
    found: list[Path] = []
    for path in paths:
        found += sorted(path.glob("*.txt")) if path.is_dir() else [path]
    prefixes = tuple(skip)
    return sorted((p for p in found if not p.name.startswith(prefixes)), key=lambda p: p.name)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="boot_cause", description=__doc__.splitlines()[0])
    parser.add_argument("paths", type=Path, nargs="*",
                        default=[DEFAULT_SCREENSHOT_DIR / "device_evidence"],
                        help="evidence files or folders (default: screenshots/device_evidence)")
    parser.add_argument("--skip", action="append", default=[],
                        help="leave out files whose name starts with this (repeatable)")
    parser.add_argument("--each", action="store_true", help="print one line per file")
    args = parser.parse_args(argv)
    files = evidence_files(args.paths, args.skip)
    counts: Counter[Cause] = Counter()
    for path in files:
        cause = classify_evidence(read_evidence(path))
        counts[cause] += 1
        if args.each:
            print(f"{path.name}  {cause}")
    for cause in Cause:
        if counts[cause]:
            print(f"{counts[cause]:4d}  {cause}  ({'boot' if cause.whole_boot else 'one course'})")
    print(f"{sum(counts.values()):4d}  total, {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
