# Does swap predict a bad boot? Evidence for D132's swap rule

s58-t24, 2026-12-08. Offline: no boots, no renders. The table is reprinted, and every
quote it rests on is checked against its file, by
`uv run python -m scripts.swap_evidence --check`.

## The question

D132 says: before a boot, if the Mac's swap used is over 5 GB, stop the night and ask.
Tonight the night runner stopped on it after one good round. It read 5.87 GB at 23:35.
Memory free was still 34%. Tonight's three boots were not dead: two needed a retry and
one was clean. Swap had risen from 0.4 GB at 22:38, while this session ran many agents'
test suites in parallel and other Claude sessions shared the Mac (s58-t19).

So the question for Colby: is swap the right number to stop on, and is 5 GB the right line?

## What counts as a bad boot

- **Clean:** the boot's first load worked.
- **Retry:** the first load failed, and a later load in the same boot worked.
- **Dead:** no load worked in the boot. This is what D132's "three dead boots in a row" counts.

A retry costs about a minute. A dead boot costs the whole round. #21's first-launch
trouble shows up as retries at every swap level, including 0.4 GB on a Mac restarted
minutes before (s58-t1). So the rule is about dead boots.

## The boots

Every boot from s49 to s58 that the record describes one by one: 35 boots. Times are
approximate: commit times and the stamps on the device evidence files. "Gap" is the
reading's time minus the boot's time, in minutes. Minus means the reading came before.

| Boot | When | Outcome | Swap GB | Gap | Free % | Gap |
|---|---|---|---|---|---|---|
| s49-t2 boot 1 | 11-02 16:28 | retry | 17.9 | +32 | | |
| s49-t2 boot 2 | 11-02 16:33 | dead | 17.9 | +27 | | |
| s49-t3 | 11-02 16:41 | dead | 17.9 | +19 | | |
| s49-t4 | 11-02 16:54 | dead | 17.9 | +6 | | |
| s49-t5 | 11-02 17:06 | clean | 14.3 | -1 | | |
| s50-t2 | 11-02 17:50 | retry | 14.1 | -1 | 44 | -1 |
| s50-t3 | 11-02 18:06 | retry | 14.1 | -17 | 32 | -1 |
| s52-t17 boot 1 | 11-24 06:42 | dead | 21.2 | -1 | 32 | 0 |
| s52-t17 boot 2 | 11-24 06:45 | dead | 22.9 | +2 | 32 | +3 |
| s52-t19 control | 11-24 07:06 | dead | 18.9 | -1 | | |
| s52-t19 basin | 11-24 07:08 | retry | 20.3 | 0 | | |
| s52-t20 | 11-24 07:13 | clean | 20.3 | +5 | | |
| s52-t21 | 11-24 07:20 | retry | 20.3 | +12 | | |
| s52 control after t22 | 11-24 07:24 | dead | 20.3 | +16 | | |
| s53-t2 run 1 | 11-24 09:10 | dead | 13.9 | 0 | | |
| s53-t2 diagnostic | 11-24 09:12 | clean | 13.9 | 0 | | |
| s53-t2 run 2 | 11-24 09:14 | clean | 13.9 | 0 | | |
| s53-t6 boot 2 | 11-30 10:00 | clean | 4.6 | untimed | | |
| s53-t7 | 11-30 10:24 | dead | 5.16 | +3 | | |
| s53-t8 | 11-30 11:32 | clean | 4.62 | -1 | | |
| s54-t5 s-1 | 11-30 13:00 | clean | 3.3 | 0 | | |
| s54-t5 s-2 | 11-30 13:02 | retry | 3.3 | 0 | | |
| s54-t6 miss | 11-30 13:17 | retry | 3.3 | 0 | | |
| s54-t6 long | 11-30 13:19 | dead | 3.3 | 0 | | |
| s54-t6 two_far | 11-30 13:22 | dead | 3.3 | 0 | | |
| s54-t6 two_near | 11-30 13:25 | dead | 3.3 | 0 | | |
| s54-t6 one_misses | 11-30 13:28 | clean | 3.3 | 0 | | |
| s54-t6 probe | 11-30 13:30 | retry | 3.8 | 0 | | |
| s55-t2 | 11-30 21:32 | clean | 2.9 | 0 | | |
| s55-t7 | 11-30 22:00 | clean | 2.9 | 0 | | |
| s55-t8 boot 1 | 11-30 22:24 | dead | 2.9 | 0 | | |
| s55-t8 boot 2 | 11-30 22:27 | clean | 2.9 | +3 | | |
| s58-t1 | 12-07 22:44 | retry | 0.4 | -6 | 62 | -6 |
| s58-t15 | 12-07 23:07 | retry | 5.87 | +28 | 34 | +28 |
| s58-t19 round 1 | 12-07 23:21 | clean | under 5, not recorded | 0 | | |

The 23:35 reading that stopped the night has no boot after it, so it is not a row. It
is not a failed boot.

**Boots with no reading near them.** A reading counts only within 15 minutes of its
boot. Tonight swap rose 5.5 GB in 57 minutes, so a reading 30 minutes off can be about
3 GB wrong. Eight of the 35 rows fail that test: s49-t2's two boots and s49-t3 (the
only s49 reading came at the close, 19 to 32 minutes later), s50-t3 (swap not read in
that task), the s52 control after t22 (+16), s53-t6 boot 2 (its range is untimed),
s58-t15 (+28, and 0.4 GB at -29), and s58-t19 round 1 (the runner read it and did not
keep the value).

**Boots not in the table.** 31 more are counted, not listed:

- s55 overnight: 17 boots with no reading. The night had 21 boots and 1 dead (s55-t8,
  listed). Failed first loads are on file at 23:27, 23:56, 01:58 and 02:20.
- s55 reopen, 05:32 to 07:02: at least 12 boots, one per live task, no reading. Failed
  first loads are on file at 06:04, 06:07 and 06:26.
- s50: one accidental boot whose screens were not kept (#71).
- s53-t6 boot 1: excluded. It failed on the script's own bug, not the device.

Before s49 no one read the Mac's memory at all (#70 starts there). s57 had no boots: swap
was 15.9 GB at its open and the session chose not to render.

## What swap predicts

The 27 boots with swap read within 15 minutes:

| Swap used | Boots | Clean | Retry | Dead |
|---|---|---|---|---|
| under 5 GB | 14 | 6 | 4 | 4 |
| 5 to 10 GB | 1 | 0 | 0 | 1 |
| 10 to 15 GB | 5 | 3 | 1 | 1 |
| 15 GB and over | 7 | 1 | 2 | 4 |

What a stop line would have done to those 27:

| Stop at | Stops | of them dead | Lets through | of them dead | p |
|---|---|---|---|---|---|
| 5 GB (D132) | 13 | 6 | 14 | 4 | 0.44 |
| 10 GB | 12 | 5 | 15 | 5 | 0.71 |
| 15 GB | 7 | 4 | 20 | 6 | 0.36 |

The p column asks: if swap had nothing to do with dead boots, how often would chance
alone split them this unevenly? 0.44 means almost half the time. So on this record, 5 GB
does not separate good boots from bad ones. The dead rate is 4 in 14 below the line and
6 in 13 above it, and a gap that size is inside the noise for this few boots.

The clearest signal is at the top. At 15 GB and over, one boot in seven was clean. Below
15 GB, 9 in 20 were. If the 30-minute window is used instead, s49's late readings join
and the 15 GB line reaches p = 0.05 (7 dead of 10 above, 6 of 22 below). That result
leans on readings taken 19 to 27 minutes after their boots.

Between 5 and 13.9 GB the record holds one boot inside the window: s53-t7, dead at
5.16 GB. The 5 GB line sits in a stretch with almost no data.

## What memory free predicts

Five readings near a boot: 44% retry, 32% retry, 32% dead twice, 62% retry. No clean boot
has one. 32% came with both a retry and two dead boots. This says nothing either way. It
cannot back a rule yet.

## What else the swap number could be measuring

- **The day, not the swap.** Every boot at 15 GB and over comes from two days,
  2026-11-02 and 11-24. On both the Mac had been up for days with BambuStudio, Docker
  VMs and, on 11-02, an 11-day-old stray `pytest` (#70). Swap marks those days. Whether
  swap itself caused the dead boots is not separable here.
- **Dead boots happen at low swap too.** s54-t6 had three dead boots in a row at 3.3 GB,
  each the launcher in front and then a `monkey` timeout. The next two boots worked.
  s55-t8's dead boot came at 2.9 GB with a load average of 9.45. In both, the retry
  inside the boot failed too, which is #80's kind, and swap did not see them coming.
- **Swap goes down when its owner quits.** It fell 17.9 to 14.3 GB when BambuStudio quit
  (s49), 21.7 to 18.9 when Docker stopped (s52), and 5.16 to 4.62 when Chrome tabs closed
  (s53). So tonight's 5.87 GB, built by test suites that end, would likely have fallen
  once they finished. Not measured tonight.
- **Units.** `sysctl` reports MiB. Some reports wrote GB from MiB divided by 1000, some
  by 1024. The difference is 2.4%. It moves no row across a band, except perhaps s53-t7's
  5.16 against the 5 GB line.

## Problems found in the record

- s58-t15's report says its first load was clean. Its log (`screenshots/night/s58-t15.log`)
  shows attempt 1 refused on the build tutorial and attempt 2 working. The table uses the log.
- s58-t1's report says its round ran "to about 23:30". Its log was last written at 23:02.
- s52's log entry says "first launch after a cold boot 0/7". s52-t20's report says all
  five loaded on the first attempt, and no failed attempt is on file in its window.
- `scripts/night.py` reads swap before every round but keeps the value only when it stops
  the night. So tonight's one clean night boot has no number beside it.

## Options for Colby

Every option should also write swap used and memory free into `night.json` before every
boot. It is a few lines in `night.py`, and it is the only way this table grows.

1. **Raise the line to 15 GB.** Keep the swap check and move the number. Price: the line
   sits where the record is thin. Tonight's 5.87 GB would pass. A Mac at 8 to 14 GB could
   still spend up to three dead boots before the dead-boot rule stops it.
2. **Drop the swap stop; let three dead boots in a row decide.** That rule already exists
   in D132 and reads the outcome itself. Price: on a Mac like s49's or s52's, the night
   spends three dead rounds before stopping. A dead boot took 9 minutes in s49-t3 and
   about 2 in s52-t17, so three cost roughly 10 to 30 minutes, and up to 36 of 750
   uploads. It would have stopped s49 after boot 4 and s52 after its third boot. Tonight
   it would have kept going.
3. **Stop on memory free instead.** Price: five readings, none on a clean boot, and no
   pattern. It would be a new guess with a new number.

**My pick: option 2.** The dead-boot rule measures what we care about. Swap guesses at
it, and at 5 GB it split good boots from bad no better than chance on this record. The
worst case of option 2 costs about half an hour. Tonight's false stop cost the three
hours left in the window.

Separately from the rule: tonight's swap came from this session's own parallel test
suites. On a render night, run suites one at a time, or not at all while the emulator
is booting.
