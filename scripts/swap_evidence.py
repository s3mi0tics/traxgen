# scripts/swap_evidence.py
"""Every emulator boot on record (s49-s58) beside the Mac's nearest memory reading (s58-t24).

Each row cites the file it is read from and a short quote that must appear there, so
`--check` can re-derive the table from the record. Run with no arguments to print the
table, the counts by swap band, and the boots that have no reading near them.

    uv run python -m scripts.swap_evidence [--window MIN] [--check]
"""

from __future__ import annotations

import argparse
import math
import sys
from collections import Counter
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TR = "allostatik/knowledge/task_reports/"


class Outcome(Enum):
    CLEAN = "clean"  # the boot's first load worked
    RETRY = "retry"  # the first load failed and a later load in the same boot worked
    DEAD = "dead"  # no load worked in the boot


@dataclass(frozen=True)
class Boot:
    name: str
    at: str  # approximate boot time, from commit times and evidence-file stamps
    outcome: Outcome
    swap_gb: float | None  # nearest swap-used reading, GB
    swap_gap_min: int | None  # reading time minus boot time; None when untimed
    free_pct: int | None  # nearest "memory free" reading
    free_gap_min: int | None
    cites: tuple[tuple[str, str], ...]  # (repo-relative path, quote found in it)
    note: str = ""


@dataclass(frozen=True)
class Unread:
    """Boots on record with no usable reading or outcome, counted rather than listed."""

    name: str
    boots: int
    why: str
    cites: tuple[tuple[str, str], ...]


S49_SWAP = (TR + "2026-11-02-s49-t5-course-a-freed-mac.md", "was 18,352 of 19,456")
S52_T17 = TR + "2026-11-24-s52-t17-goal-basin.md"
S52_T19 = TR + "2026-11-24-s52-t19-goal-basin-play.md"
S53_T2 = TR + "2026-11-24-s53-t2-control-render.md"
S54_T5 = TR + "2026-11-30-s54-t5-live-search-course.md"
S54_T6 = TR + "2026-11-30-s54-t6-trail-hard-cases.md"
S54_T6_SWAP = (S54_T6, "gave 3 dead boots of 5 at 3.3 GB swap")
S55_T8 = TR + "2026-11-30-s55-t8-search-switches-basin.md"
S58_T19 = TR + "2026-12-07-s58-t19-night-block-a.md"
S58_SWAP = (S58_T19, "Swap had risen from 0.4 GB at 22:38 to 5.9 GB, with memory free "
                     "falling from 62% to 34%")
EVIDENCE = "screenshots/device_evidence/"

BOOTS: tuple[Boot, ...] = (
    Boot("s49-t2 boot 1", "2026-11-02 16:28", Outcome.RETRY, 17.9, 32, None, None,
         ((TR + "2026-11-02-s49-t2-switch-to-goal-live.md", "B loaded first try and played"),
          S49_SWAP),
         "swap read once, at the s49 close, about 17:00 (18,352 MiB)"),
    Boot("s49-t2 boot 2", "2026-11-02 16:33", Outcome.DEAD, 17.9, 27, None, None,
         ((TR + "2026-11-02-s49-t2-switch-to-goal-live.md",
           "attempt 2 an adb timeout on `am force-stop`"), S49_SWAP)),
    Boot("s49-t3", "2026-11-02 16:41", Outcome.DEAD, 17.9, 19, None, None,
         ((TR + "2026-11-02-s49-t3-switch-to-goal-warm.md",
           "all four attempts (B twice, then A twice) timed out"), S49_SWAP)),
    Boot("s49-t4", "2026-11-02 16:54", Outcome.DEAD, 17.9, 6, None, None,
         ((TR + "2026-11-02-s49-t4-course-a-again.md",
           "Attempt 2: `monkey` launching the app timed out"), S49_SWAP)),
    Boot("s49-t5", "2026-11-02 17:06", Outcome.CLEAN, 14.3, -1, None, None,
         ((TR + "2026-11-02-s49-t5-course-a-freed-mac.md", "swap 14,648 of 15,360 MB used"),
          (TR + "2026-11-02-s49-t5-course-a-freed-mac.md", "the first launch was clean")),
         "after BambuStudio and a Docker workload were quit"),
    Boot("s50-t2", "2026-11-02 17:50", Outcome.RETRY, 14.1, -1, 44, -1,
         ((TR + "2026-11-02-s50-t2-two-marbles-live.md",
           "memory free 44%; swap 14,404 of 15,360 MB used"),
          (TR + "2026-11-02-s50-t2-two-marbles-live.md",
           "1 boot, 3 load attempts, 2 good (the bad one caught)"),
          (EVIDENCE + "20261102-175215.txt", "OGIVHBFRK7 attempt 1"))),
    Boot("s50-t3", "2026-11-02 18:06", Outcome.RETRY, 14.1, -17, 32, -1,
         ((TR + "2026-11-02-s50-t3-half-holes.md",
           "The control's first attempt found the launcher in front and was refused"),
          (TR + "2026-11-02-s50-t3-half-holes.md", "memory free 32% before, 43% after")),
         "no swap read in t3; nearest is t2's"),
    Boot("s52-t17 boot 1", "2026-11-24 06:42", Outcome.DEAD, 21.2, -1, 32, 0,
         ((S52_T17, "the first launch died to the launcher"),
          (S52_T17, "Swap 21.2 GB used before, 22.9 of 24.6 GB after"),
          (S52_T17, "Swap 21.2 -> 22.9 GB used, memory free 32%"))),
    Boot("s52-t17 boot 2", "2026-11-24 06:45", Outcome.DEAD, 22.9, 2, 32, 3,
         ((S52_T17, "the second reached the menu after 69 s and then an adb call timed out"),
          (S52_T17, "Swap 21.2 GB used before, 22.9 of 24.6 GB after"))),
    Boot("s52-t19 control", "2026-11-24 07:06", Outcome.DEAD, 18.9, -1, None, None,
         ((S52_T19, "control (menu 25.2 s, then a loading screen refused, 0.650 white)"),
          (S52_T19, "Swap 18.9 -> 20.3 GB around the control")),
         "Colby had stopped Docker containers since t17 (21.7 -> 18.9 GB)"),
    Boot("s52-t19 basin", "2026-11-24 07:08", Outcome.RETRY, 20.3, 0, None, None,
         ((S52_T19, "Attempt 2, same boot: menu after 15.9 s"),
          (S52_T19, "Swap 18.9 -> 20.3 GB around the control"))),
    Boot("s52-t20", "2026-11-24 07:13", Outcome.CLEAN, 20.3, 5, None, None,
         ((TR + "2026-11-24-s52-t20-generated-routes.md", "one boot, all five first attempt"),
          (S52_T19, "Swap 18.9 -> 20.3 GB around the control")),
         "s52's log says first launch 0 of 7; this report and the evidence folder say clean"),
    Boot("s52-t21", "2026-11-24 07:20", Outcome.RETRY, 20.3, 12, None, None,
         ((TR + "2026-11-24-s52-t21-cannon-ring.md",
           "attempt 1 the launcher in front (main-menu wait timeout), attempt 2 same boot played"),
          (S52_T19, "Swap 18.9 -> 20.3 GB around the control"))),
    Boot("s52 control after t22", "2026-11-24 07:24", Outcome.DEAD, 20.3, 16, None, None,
         ((TR + "2026-11-24-s52-t22-basin-rule.md", "the control render's result, then the close"),
          (EVIDENCE + "20261124-072539.txt", "why: WrongForegroundAppError"),
          (S52_T19, "Swap 18.9 -> 20.3 GB around the control")),
         "render_course --fresh had one launch per boot until s53-t1"),
    Boot("s53-t2 run 1", "2026-11-24 09:10", Outcome.DEAD, 13.9, 0, None, None,
         ((S53_T2, "**`--fresh` run 1, exit 3.**"),
          (S53_T2, "Swap was 13.2 to 13.9 GB used throughout")),
         "both attempts found the launcher after a Google app ANR"),
    Boot("s53-t2 diagnostic", "2026-11-24 09:12", Outcome.CLEAN, 13.9, 0, None, None,
         ((S53_T2, "GraviTrax had focus every time"),
          (S53_T2, "Swap was 13.2 to 13.9 GB used throughout")),
         "reached the menu; no course was loaded"),
    Boot("s53-t2 run 2", "2026-11-24 09:14", Outcome.CLEAN, 13.9, 0, None, None,
         ((S53_T2, "**`--fresh` run 2, exit 0, on attempt 1.**"),
          (S53_T2, "Swap was 13.2 to 13.9 GB used throughout"))),
    Boot("s53-t6 boot 2", "2026-11-30 10:00", Outcome.CLEAN, 4.6, None, None, None,
         ((TR + "2026-11-30-s53-t6-phone-log.md",
           "one clean boot (20.4 s, Metal), every course first attempt"),
          ("allostatik/log.md", "11-30, 4 boots, 3 good (4.3-4.6 GB swap)")),
         "the 4.3-4.6 GB range is untimed"),
    Boot("s53-t7", "2026-11-30 10:24", Outcome.DEAD, 5.16, 3, None, None,
         ((TR + "2026-11-30-s53-t7-trail-decides.md",
           "both attempts found the launcher in front after a 90 s main-menu wait"),
          (TR + "2026-11-30-s53-t7-trail-decides.md", "Mac: swap 5.16 of 6.14 GB")),
         "63 s boot; the phone's low-memory killer took GraviTrax"),
    Boot("s53-t8", "2026-11-30 11:32", Outcome.CLEAN, 4.62, -1, None, None,
         ((TR + "2026-11-30-s53-t8-trail-live.md", "Swap 4.62 GB before, 4.59 GB after"),
          (TR + "2026-11-30-s53-t8-trail-live.md", "passed on attempt 1")),
         "after Colby closed Chrome tabs"),
    Boot("s54-t5 s-1", "2026-11-30 13:00", Outcome.CLEAN, 3.3, 0, None, None,
         ((S54_T5, "at 3.3 GB swap"), (S54_T5, "`s-1` passed on its first attempt"))),
    Boot("s54-t5 s-2", "2026-11-30 13:02", Outcome.RETRY, 3.3, 0, None, None,
         ((S54_T5, "at 3.3 GB swap"), (S54_T5, "The second attempt in the same boot rendered"))),
    Boot("s54-t6 miss", "2026-11-30 13:17", Outcome.RETRY, 3.3, 0, None, None,
         ((S54_T6, "`miss` and `one_misses` rendered"), S54_T6_SWAP,
          (EVIDENCE + "20261130-131810.txt", "render attempt 1: OracleFrameError"))),
    Boot("s54-t6 long", "2026-11-30 13:19", Outcome.DEAD, 3.3, 0, None, None,
         ((S54_T6, "each failed both attempts in their boot"), S54_T6_SWAP)),
    Boot("s54-t6 two_far", "2026-11-30 13:22", Outcome.DEAD, 3.3, 0, None, None,
         ((S54_T6, "each failed both attempts in their boot"), S54_T6_SWAP)),
    Boot("s54-t6 two_near", "2026-11-30 13:25", Outcome.DEAD, 3.3, 0, None, None,
         ((S54_T6, "each failed both attempts in their boot"), S54_T6_SWAP)),
    Boot("s54-t6 one_misses", "2026-11-30 13:28", Outcome.CLEAN, 3.3, 0, None, None,
         ((S54_T6, "`miss` and `one_misses` rendered"), S54_T6_SWAP),
         "clean inferred: no failed attempt on file"),
    Boot("s54-t6 probe", "2026-11-30 13:30", Outcome.RETRY, 3.8, 0, None, None,
         ((S54_T6, "Swap 3.8 GB, load 4.2"),
          (EVIDENCE + "20261130-133109.txt", "NEJM79WSO7 attempt 1: WrongForegroundAppError"))),
    Boot("s55-t2", "2026-11-30 21:32", Outcome.CLEAN, 2.9, 0, None, None,
         ((TR + "2026-11-30-s55-t2-goal-rail-rule-live.md",
           "every one on the first attempt. Swap was 2.9 GB at the start"),)),
    Boot("s55-t7", "2026-11-30 22:00", Outcome.CLEAN, 2.9, 0, None, None,
         ((TR + "2026-11-30-s55-t7-deliver.md", "each loaded on the first attempt"),
          (TR + "2026-11-30-s55-t7-deliver.md", "Swap was 2.9 GB"))),
    Boot("s55-t8 boot 1", "2026-11-30 22:24", Outcome.DEAD, 2.9, 0, None, None,
         ((S55_T8, "the `monkey` launch timed out on all 6 attempts, load 9.45, swap 2.9 GB"),),
         "load average 9.45; 3 bad color buffer lines"),
    Boot("s55-t8 boot 2", "2026-11-30 22:27", Outcome.CLEAN, 2.9, 3, None, None,
         ((S55_T8, "The retry boot played 3 of 3"),
          (S55_T8, "the `monkey` launch timed out on all 6 attempts, load 9.45, swap 2.9 GB")),
         "clean inferred: no failed attempt on file"),
    Boot("s58-t1", "2026-12-07 22:44", Outcome.RETRY, 0.4, -6, 62, -6,
         ((TR + "2026-12-07-s58-t1-first-live-cover-round.md",
           "The control's first launch after the cold boot failed and its retry in the same "
           "boot worked"), S58_SWAP),
         "the Mac had just been restarted"),
    Boot("s58-t15", "2026-12-07 23:07", Outcome.RETRY, 5.87, 28, 34, 28,
         (("screenshots/night/s58-t15.log", "9SJW2ZA42P: attempt 1 failed"),
          ("screenshots/night/20261207-231939/night.json", "swap used 5.87 GB before the boot")),
         "the report says the first load was clean, its log says attempt 1 was refused; "
         "the other reading is 0.4 GB at -29 min"),
    Boot("s58-t19 round 1", "2026-12-07 23:21", Outcome.CLEAN, None, None, None, None,
         (("screenshots/night/20261207-231939/round_01.log", "KN6F459ZR3: playing, attempt 1"),
          (S58_T19, "round 1 `deliver --cover --count 12 --candidates 12`, exit 0")),
         "the runner read swap under 5 GB just before the boot and did not record the value"),
)

UNREAD: tuple[Unread, ...] = (
    Unread("s50, an accidental boot", 1, "outcome not kept",
           (("allostatik/log.md",
             "a third boot was an accident (#71) whose screens were not kept"),)),
    Unread("s53-t6 boot 1", 1, "excluded: the script's own bug, not the device",
           ((TR + "2026-11-30-s53-t6-phone-log.md",
             "The first run failed every attempt on my own `pidof` before the app was running"),)),
    Unread("s55 overnight, other boots", 17,
           "no reading; 21 boots in all, 1 dead (s55-t8, listed); 4 failed first loads "
           "on file (23:27, 23:56, 01:58, 02:20)",
           (("allostatik/knowledge/docs/unattended-loop-proposal.md",
             "It booted the emulator 21 times"),
            ("allostatik/knowledge/docs/unattended-loop-proposal.md",
             "s55 had 1 dead boot in 21"))),
    Unread("s55 reopen, 05:32-07:02", 12,
           "no reading; at least one boot per live task (t46, t51-t54, t57, t63, t64, t66, "
           "t68, t69, t72); failed first loads on file at 06:04, 06:07 and 06:26",
           ((TR + "2026-12-01-s55-t54-board-screen-live.md",
             "one launcher-in-front first attempt, retried"),)),
)

BANDS: tuple[tuple[float, float], ...] = ((0, 5), (5, 10), (10, 15), (15, math.inf))


def near(gap: int | None, window: int) -> bool:
    """A reading counts only when it is timed and within `window` minutes of the boot."""
    return gap is not None and abs(gap) <= window


def swap_near(boots: tuple[Boot, ...], window: int) -> list[Boot]:
    return [b for b in boots if b.swap_gb is not None and near(b.swap_gap_min, window)]


def band_label(band: tuple[float, float]) -> str:
    low, high = band
    return f"{low:g} GB and over" if math.isinf(high) else f"{low:g}-{high:g} GB"


def by_band(boots: list[Boot]) -> dict[str, Counter[Outcome]]:
    """Outcome counts per swap band; the band includes its low end."""
    out: dict[str, Counter[Outcome]] = {band_label(b): Counter() for b in BANDS}
    for boot in boots:
        assert boot.swap_gb is not None
        band = next(b for b in BANDS if b[0] <= boot.swap_gb < b[1])
        out[band_label(band)][boot.outcome] += 1
    return out


def fisher_p(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact p for the 2x2 table [[a, b], [c, d]]."""
    row1, col1, n = a + b, a + c, a + b + c + d

    def prob(x: int) -> float:
        return math.comb(col1, x) * math.comb(n - col1, row1 - x) / math.comb(n, row1)

    observed = prob(a)
    lo, hi = max(0, row1 + col1 - n), min(row1, col1)
    return min(1.0, sum(p for x in range(lo, hi + 1) if (p := prob(x)) <= observed * (1 + 1e-9)))


@dataclass(frozen=True)
class RuleScore:
    limit_gb: float
    stopped: Counter[Outcome]
    let_through: Counter[Outcome]
    dead_p: float  # Fisher p: is the dead rate different on the two sides of the limit?


def score_rule(boots: list[Boot], limit_gb: float) -> RuleScore:
    """What a 'stop when swap is at or over limit_gb' rule would have done to these boots."""
    stopped = Counter(b.outcome for b in boots if b.swap_gb is not None and b.swap_gb >= limit_gb)
    through = Counter(b.outcome for b in boots if b.swap_gb is not None and b.swap_gb < limit_gb)
    p = fisher_p(stopped[Outcome.DEAD], stopped.total() - stopped[Outcome.DEAD],
                 through[Outcome.DEAD], through.total() - through[Outcome.DEAD])
    return RuleScore(limit_gb, stopped, through, p)


def free_near(boots: tuple[Boot, ...], window: int) -> list[Boot]:
    return [b for b in boots if b.free_pct is not None and near(b.free_gap_min, window)]


def check_cites(boots: tuple[Boot, ...], unread: tuple[Unread, ...],
                root: Path = REPO) -> tuple[list[str], list[str]]:
    """(missing quotes, unreadable paths): every quote must appear in the file it cites."""
    missing: list[str] = []
    absent: list[str] = []
    cites = [c for b in boots for c in b.cites] + [c for u in unread for c in u.cites]
    for path, quote in cites:
        text = cited_text(root, path)
        if text is None:
            absent.append(path)
        elif quote not in text:
            missing.append(f"{path}: {quote!r}")
    return missing, sorted(set(absent))


# The record's three shared files, each a folder of entry files once the record is
# converted (`workflow.md` Part 1, *The record's two shapes*).
RECORD_FILES = ("allostatik/log.md", "allostatik/decisions.md", "allostatik/observations.md")


def cited_text(root: Path, path: str) -> str | None:
    """The text a cite is looked for in; None when nothing is there to read. A record
    file that is gone is read from its folder's entry files (s59-t57): a quote cited in
    `allostatik/log.md` sits in one file of `allostatik/log/` after the conversion."""
    file = root / path
    if file.exists():
        return file.read_text(errors="replace")
    folder = root / path.removesuffix(".md")
    if path in RECORD_FILES and folder.is_dir():
        return "\n".join(f.read_text(errors="replace") for f in sorted(folder.glob("*.md")))
    return None


def fmt_counts(c: Counter[Outcome]) -> str:
    return (f"{c.total():2d} boots: {c[Outcome.CLEAN]} clean, {c[Outcome.RETRY]} retry, "
            f"{c[Outcome.DEAD]} dead")


def fmt_gap(gap: int | None) -> str:
    return "untimed" if gap is None else f"{gap:+d} min"


def report(window: int) -> str:
    lines = [f"Boots on record, s49-s58 ({len(BOOTS)} rows). Gap = reading time minus boot time.",
             f"{'boot':24} {'at':16} {'outcome':7} {'swap GB':>8} {'gap':>9} "
             f"{'free %':>6} {'gap':>9}"]
    for b in BOOTS:
        swap = "-" if b.swap_gb is None else f"{b.swap_gb:g}"
        free = "-" if b.free_pct is None else str(b.free_pct)
        lines.append(f"{b.name:24} {b.at:16} {b.outcome.value:7} {swap:>8} "
                     f"{fmt_gap(b.swap_gap_min) if b.swap_gb is not None else '':>9} "
                     f"{free:>6} {fmt_gap(b.free_gap_min) if b.free_pct is not None else '':>9}")
    for w in sorted({window, 30}):
        near_boots = swap_near(BOOTS, w)
        lines += ["", f"Swap read within {w} min of the boot: {len(near_boots)} of "
                      f"{len(BOOTS)} rows."]
        lines += [f"  {label:15} {fmt_counts(c)}" for label, c in by_band(near_boots).items()]
        for limit in (5.0, 10.0, 15.0):
            s = score_rule(near_boots, limit)
            lines.append(f"  stop at {limit:g} GB: stops {fmt_counts(s.stopped)}; lets through "
                         f"{fmt_counts(s.let_through)}; dead-rate p = {s.dead_p:.2f}")
    far = [b for b in BOOTS if b not in swap_near(BOOTS, window)]
    lines += ["", f"Rows with no swap reading within {window} min: {len(far)}"]
    lines += [f"  {b.name}: {b.outcome.value}, "
              f"{'no value recorded' if b.swap_gb is None else fmt_gap(b.swap_gap_min)}"
              for b in far]
    lines += ["", f"Memory free read within {window} min of the boot:"]
    lines += [f"  {b.name}: {b.free_pct}% ({fmt_gap(b.free_gap_min)}), {b.outcome.value}"
              for b in free_near(BOOTS, window)]
    lines += ["", f"Boots counted, not listed: {sum(u.boots for u in UNREAD)}"]
    lines += [f"  {u.name}: {u.boots} ({u.why})" for u in UNREAD]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--window", type=int, default=15,
                        help="minutes between a reading and its boot for the reading to count")
    parser.add_argument("--check", action="store_true",
                        help="check every cited quote against its file")
    args = parser.parse_args(argv)
    print(report(args.window))
    if args.check:
        missing, absent = check_cites(BOOTS, UNREAD)
        print(f"\ncites: {len(missing)} quotes missing, {len(absent)} files not on this disk")
        for m in missing:
            print(f"  MISSING {m}")
        for a in absent:
            print(f"  ABSENT {a}")
        return 1 if missing else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
