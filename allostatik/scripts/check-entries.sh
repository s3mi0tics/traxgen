#!/bin/sh
# BEGIN allostatik-check-entries v0.5.0 sha256:f9f6904446a3
# check-entries.sh -- checks on a record kept as one file per entry (D367, D372, D373).
# Run from the project root:  sh allostatik/scripts/check-entries.sh MODE [ARGS]
#
#   shape                    The project is in one shape, not both. Refuses, naming the file,
#                            when allostatik/decisions/, observations/ or log/ sits beside the old
#                            decisions.md, observations.md or log.md. Why: a row written the old
#                            way on a branch that was open during the conversion would merge in
#                            silently and sit where no index reads it.
#   written-once COMMIT      Names every entry, change, log or conversion file that existed at
#                            COMMIT and has since been changed or deleted. Why: each is written
#                            once, and a correction is a new file, so two lanes never meet in one.
#   arrived COMMIT SITTING   Lists the entry, change and log files present now and absent at
#                            COMMIT whose names do not start with "SITTING-": what other lanes
#                            added. A lane reads this at its end check, after pulling its parent.
#   fresh                    Prints the newest session entry, "newest: sN", N the highest number
#                            among the log's sN-outcomes files compared as numbers. In the files
#                            shape it exits 2, un-runnable: an old log.md names its entries freely,
#                            so the AI reads it instead (Part 1, drift-check 4). Fails with "skipped close" when
#                            the ledger closed a later session (a close that wrote no entry), when
#                            its last session line opened a later one, or when that line is a
#                            REOPENED with no CLOSED after it. Run at the open before OPENED is
#                            written, and at the close after the entry is, it names no running
#                            session; run between, it names this one, and says so (s150).
#   stamps                   Every stamped region hashes to its stamp, or to a permission entry
#                            naming that hash: one line of a decision file, or in the old shape a
#                            row of decisions.md, reading "Upgrade-kept customization (region NAME,
#                            vA→vB, SITTING)" with "sha256:HASH", not marked [SUPERSEDED and, for a
#                            file, with no superseded, retired or corrected change file. SITTING
#                            names the sitting that kept it, any lane's: sN, or LANE-N as alpha-1.
#                            Marker lines are read whole, as stamp-regions.py reads them (s153).
#                            Fails naming each unrecorded fork or malformed region; a script region
#                            with anything but its #! line outside its markers, since a script
#                            runs whole; the lane routine with any line above its BEGIN marker or
#                            any text below its END, since it is its whole file and is read
#                            whole; and, as un-runnable rather than passed, when no sha256
#                            tool gives a hash (s152). It checks its own region too, but an edited
#                            copy can report anything about itself, so Part 1 states a command that
#                            hashes this script's region without it. The regions are thirteen, and
#                            two more where lanes are on: workflow-lanes.md and scripts/lanes.sh.
#                            Seven of the thirteen are the routine files under routines/ (0.5.0),
#                            each its whole file, as the lane routine is; one that Part 1 names and
#                            the project lacks fails, and an install from before 0.5.0 has none.
#                            Lanes are on where the project holds lanes.sh, and with lanes off the
#                            two are not read. A project that holds one of those two files without
#                            the other fails this check.
#   start                    The start: what every session reads before its first reply, in bytes,
#                            since a byte tracks a token more closely than a word does. It counts
#                            the manifest (CLAUDE.md, or AGENTS.md where there is no CLAUDE.md) and
#                            each file it loads, the lane routine where lanes are on, and the record
#                            the open reads: the index it builds in the entries shape, or in the
#                            files shape its routine file and the saved index or the two record
#                            files. Line ends are read with CR taken off. Prints the count
#                            beside the figure Part 2 of workflow.md records in its Settings, a row
#                            `start`. Exit 1 when the start has grown past that figure, a ratchet and
#                            not a target: the user trims what grew or records the new figure. Exit
#                            2 when no figure is recorded (load-budget, s179-s180).
#   converted COMMIT         The conversion from the old files lost no byte (D373, D380). COMMIT holds
#                            the old decisions.md, observations.md and log.md. For each one there,
#                            allostatik/record-conversion/NAME.list names its pieces in order, one
#                            line each, the old start line, a space, the path from the project root; joined, the
#                            pieces must rebuild the old file byte for byte (cmp), and each piece must
#                            start on the line after the one before it ends, so the list is also the
#                            lookup for an old line reference. Prints SAME or DIFFERENT per file.
#
# Exit 0 pass, 1 fail, 2 usage or un-runnable here. Shell and git only (D287).

A=allostatik
FOLDERS="$A/decisions $A/observations $A/changes $A/log $A/record-conversion"
g() { git --no-optional-locks "$@"; }
h12() { if command -v sha256sum >/dev/null 2>&1; then sha256sum; else shasum -a 256; fi | cut -c1-12; }
usage() { echo "usage: sh $A/scripts/check-entries.sh shape | written-once COMMIT | arrived COMMIT SITTING | fresh | stamps | start | converted COMMIT" >&2; exit 2; }
[ -d "$A" ] || { echo "no $A/ here: run this from the project root" >&2; exit 2; }   # else every check passes on nothing

shape() {
  new=""
  for d in decisions observations log; do [ -d "$A/$d" ] && new="$new $A/$d/"; done
  [ -n "$new" ] || exit 0
  bad=0
  for f in decisions.md observations.md log.md; do
    if [ -e "$A/$f" ]; then echo "both shapes: $A/$f is beside$new"; bad=1; fi
  done
  [ "$bad" = 0 ] || ! grep -E '^STEP(-DONE)? convert' "$A/session-ledger.md" 2>/dev/null | tail -1 | grep -q '^STEP convert' ||
    echo "the ledger shows a conversion begun: resume it from its last STEP convert line (CONVERTING.md)"
  exit $bad
}

written_once() {
  [ -n "${1:-}" ] || usage
  g rev-parse -q --verify "$1^{commit}" >/dev/null || { echo "not a commit: $1" >&2; exit 2; }
  out=$(g diff --name-status --no-renames "$1" -- $FOLDERS | awk -F'\t' '$1 != "A" && $2 !~ /\/README\.md$/ { print $1 "\t" $2 }')
  [ -z "$out" ] && exit 0
  printf '%s\n' "$out" | awk -F'\t' '{ print ($1 == "D" ? "deleted: " : "changed: ") $2 }'
  echo "written once: these existed at $1 and have since changed; a correction is a new file"
  exit 1
}

arrived() {
  [ -n "${1:-}" ] && [ -n "${2:-}" ] || usage
  g rev-parse -q --verify "$1^{commit}" >/dev/null || { echo "not a commit: $1" >&2; exit 2; }
  t=$(mktemp); trap 'rm -f "$t"' EXIT
  g -c core.quotePath=false ls-tree -r --name-only "$1" -- $FOLDERS > "$t"   # names as find prints them, not quoted (s152)
  for d in $FOLDERS; do [ -d "$d" ] && find "$d" -type f -name '*.md'; done |
    if [ -s "$t" ]; then grep -vxF -f "$t"; else cat; fi |       # BusyBox grep prints nothing given an empty pattern file (s152)
    while IFS= read -r f; do
      b=${f##*/}
      case "$b" in README.md|"$2"-*) continue ;; esac
      echo "$f"
    done | sort
  exit 0
}

fresh() {
  if [ -d "$A/log" ]; then
    newest=$(for f in "$A"/log/s*-outcomes*.md; do
      [ -f "$f" ] || continue
      b=${f##*/s}; printf '%s\n' "$b" | sed -n 's/^\([0-9][0-9.]*\)-outcomes.*/\1/p; s/^\([0-9][0-9]*\)-[0-9][0-9]*-outcomes.*/\1/p'
    done | sort -n | tail -1)
  elif [ -f "$A/log.md" ]; then   # the files shape names entries freely (by number, date or milestone): read it, never guess (s153)
    echo "files shape: this check reads only the entries shape; read log.md's newest entry yourself (Part 1, drift-check 4)"; exit 2
  else
    echo "no log: neither $A/log/ nor $A/log.md"; exit 1
  fi
  shown=${newest:+s$newest}; shown=${shown:-none yet}   # a new project's log has no entry before its first close
  echo "newest: $shown"
  [ -f "$A/session-ledger.md" ] || exit 0
  # The ledger's session lines, read by field so `CLOSED s3` with nothing after it counts too.
  # Prints the newest session closed, then the last line's session if that line opened or reopened one.
  set -- $(awk '{ sub(/\r$/, "") }
    ($1 == "OPENED" || $1 == "REOPENED" || $1 == "CLOSED") && $2 ~ /^s[0-9]+$/ {
      n = substr($2, 2) + 0; last = $1; at = n; if ($1 == "CLOSED" && n > c) c = n }
    END { print c + 0, (last == "OPENED" || last == "REOPENED") ? at : 0, (last == "REOPENED") ? at : 0 }' "$A/session-ledger.md")
  closed=$1; open=$2; reopened=$3
  if awk -v c="$closed" -v n="${newest:-0}" 'BEGIN { exit !(c + 0 > n + 0) }'; then
    echo "skipped close: the ledger closed s$closed, and the newest log entry is $shown"
    exit 1
  fi
  if awk -v o="$open" -v n="${newest:-0}" 'BEGIN { exit !(o + 0 > n + 0) }'; then
    echo "skipped close: the ledger opened s$open and has no CLOSED after it, and the newest log entry is $shown (unless s$open is the session running now and has not written its entry yet)"
    exit 1
  fi
  if [ "$reopened" != 0 ]; then
    echo "skipped close: the ledger reopened s$reopened and has no CLOSED after it (unless s$reopened is the session running now, between its reopen and its second close)"
    exit 1
  fi
  exit 0
}

# The stamp contract, read the way the Python reference (stamp-regions.py) reads it, so the open's
# check and the upgrade's never split (s153; test-installers case 24 holds them together). A marker
# line is the whole line: BEGIN, the region's tag, an optional stamp " vX.Y.Z sha256:" and 12 hex,
# an optional " (comment)" holding no "--", then " -->" in markdown; END is the tag alone, or in
# markdown the tag, an optional " (managed)" and " -->". A region has exactly one of each.
markers() {   # FILE TAG STYLE: prints "BEGIN-LINE END-LINE STAMP", "none", or "bad: why"
  awk -v kind="$2" -v st="$3" '
    BEGIN {
      x = "[0-9a-f]"; x12 = x x x x x x x x x x x x
      stamp = " v[0-9]+[.][0-9]+[.][0-9]+([-+][0-9A-Za-z.-]+)? sha256:" x12
      if (st == "html") { pre = "<!-- "; post = " -->"; endre = "^<!-- END " kind "( [(]managed[)])? -->$" }
      else { pre = "# "; post = ""; endre = "^# END " kind "$" }
      begre = "^" pre "BEGIN " kind "(" stamp ")?( [(].*[)])?" post "$"
      stamped = "^" pre "BEGIN " kind stamp
    }
    { sub(/\r$/, "") }
    $0 ~ begre && index(substr($0, length(pre) + 1, length($0) - length(pre) - length(post)), "--") == 0 { nb++; b = NR; line = $0 }
    $0 ~ endre { ne++; e = NR }
    END {
      if (nb + ne == 0) { print "none"; exit }
      if (nb == 0) { print "bad: no BEGIN marker, only an END"; exit }
      if (nb != 1 || ne != 1) { printf "bad: %d BEGIN and %d END markers\n", nb, ne; exit }
      if (e < b) { print "bad: END before BEGIN"; exit }
      s = ""; if (line ~ stamped) { i = index(line, " sha256:"); s = substr(line, i + 8, 12) }
      print b, e, s
    }' "$1"
}

permitted() {   # NAME HASH FILE: a line of FILE grants NAME this hash, unmarked as superseded
  # The title ends with the name of the sitting that kept it: sN, or LANE-N on any other lane, as lanes.sh names one.
  awk -v n="$1" -v h="sha256:$2" 'BEGIN { re = "Upgrade-kept customization [(]region " n ", v?[A-Za-z0-9_.-]+(\342\206\222|->)v[0-9.]+, (s[0-9]+|[a-z0-9]+(-[a-z0-9]+)*-[0-9]+)[)]" }
    { sub(/\r$/, "") } $0 ~ re && index($0, h) && !index($0, "[SUPERSEDED") { f = 1 } END { exit !f }' "$3"
}

withdrawn() {   # STEM: a change file says the decision is superseded, retired or corrected
  for c in $(grep -lF "entry: $1" "$A"/changes/*.md 2>/dev/null); do
    awk -v s="$1" '{ sub(/\r$/, "") } $0 == "entry: " s { e = 1 }
      $1 == "what:" && ($2 == "superseded" || $2 == "retired" || $2 == "corrected") { w = 1 } END { exit !(e && w) }' "$c" && return 0
  done
  return 1
}

stamps() {
  bad=0
  set -- "part1 $A/workflow.md html" "claude-md CLAUDE.md html" "agents-md AGENTS.md html" \
         "state-check $A/scripts/state-check.sh sh" "build-index $A/scripts/build-index.sh sh" \
         "check-entries $A/scripts/check-entries.sh sh"
  for r in about close files-shape first-run offer-lanes stamps upgrade-contract; do
    set -- "$@" "routine-$r $A/routines/$r.md html"   # the routine files, each its whole file (0.5.0)
  done
  # The two lane files are regions only where lanes are on, and lanes are on where the project
  # holds lanes.sh. Both come and go together, so a project that holds one of those two files
  # without the other fails this check.
  LR="$A/workflow-lanes.md"; LS="$A/scripts/lanes.sh"
  if [ -f "$LS" ] && [ -f "$LR" ]; then set -- "$@" "lanes-routine $LR html" "lanes $LS sh"
  elif [ -f "$LS" ]; then echo "lane files: $LS is here and $LR is not: one of the two lane files without the other"; bad=1
  elif [ -f "$LR" ]; then echo "lane files: $LR is here and $LS is not: one of the two lane files without the other"; bad=1
  fi
  for spec in "$@"; do
    set -- $spec; name=$1; file=$2; style=$3
    case "$name" in claude-md|agents-md) tag="allostatik" ;; *) tag="allostatik-$name" ;; esac
    if [ ! -f "$file" ]; then                      # a fence or a script may be absent (Part 1); the routine may not
      case "$name" in routine-*)                    # absent before 0.5.0; missing once Part 1 points at it
        awk '/^<!-- BEGIN allostatik-part1/ { f = 1 } /^<!-- END allostatik-part1/ { f = 0 } f' "$A/workflow.md" 2>/dev/null |
          grep -qF "$file" || continue              # Part 1's own text, never a note in Part 2
        echo "region $name ($file): Part 1 points at this file, and it is missing"; bad=1; continue ;;
      esac
      [ "$name" = part1 ] || continue
      echo "region part1 ($file): the file is missing"; bad=1; continue
    fi
    m=$(markers "$file" "$tag" "$style")
    case "$m" in
      none)
        case "$name" in
          claude-md|agents-md) continue ;;           # no markers: the adopter's own file, not a region
          part1) echo "region part1 ($file): no markers, so not the routine as shipped"; bad=1; continue ;;
          lanes-routine) echo "region lanes-routine ($file): no markers, so not the lane routine as shipped"; bad=1; continue ;;
          routine-*) echo "region $name ($file): no markers, so not the routine file as shipped"; bad=1; continue ;;
          *) echo "region $name ($file): no BEGIN marker, so not the script as shipped"; bad=1; continue ;;
        esac ;;
      bad:*) echo "region $name ($file): malformed, ${m#bad: }"; bad=1; continue ;;
    esac
    set -- $m; b=$1; e=$2; stamp=${3:-}
    if [ "$style" = sh ]; then                     # a script runs whole, so nothing but its #! line may sit outside the region (s152)
      x=$(awk -v b="$b" -v e="$e" '{ sub(/\r$/, "") } (NR < b && !(NR == 1 && /^#!/)) || (NR > e && NF) { print NR; exit }' "$file")
      [ -z "$x" ] || { echo "region $name ($file): line $x is outside its markers, so not the script as shipped"; bad=1; continue; }
    fi
    case "$name" in lanes-routine|routine-*)      # the lane routine and each routine file are their whole file, BEGIN on its first line and END on its last: a line outside them is read, and no stamp covers it
      x=$(awk -v b="$b" -v e="$e" '{ sub(/\r$/, "") } NR < b || (NR > e && NF) { print NR; exit }' "$file")
      what="lane routine"; [ "$name" = lanes-routine ] || what="routine file"
      [ -z "$x" ] || { echo "region $name ($file): line $x is outside its markers, so not the $what as shipped"; bad=1; continue; } ;;
    esac
    [ -n "$stamp" ] || { echo "region $name ($file): no stamp on its BEGIN marker"; bad=1; continue; }
    # the body, CRLF read as LF and a lone CR kept as content, as the stamp's definition says
    hash=$(sed -n "$((b + 1)),$((e - 1))p" "$file" | awk '{ sub(/\r$/, ""); print }' | h12)
    printf '%s\n' "$hash" | grep -qx '[0-9a-f]\{12\}' ||    # else an empty hash matches any permission entry (s152)
      { echo "region $name ($file): no sha256 tool gave a hash here, so the check is un-runnable, not passed"; bad=1; continue; }
    [ "$hash" = "$stamp" ] && continue
    found=""
    for f in "$A"/decisions/*.md "$A/decisions.md"; do
      [ -f "$f" ] || continue
      permitted "$name" "$hash" "$f" || continue
      case "$f" in "$A"/decisions/*) stem=${f##*/}; withdrawn "${stem%.md}" && continue ;; esac
      found=1; break
    done
    [ -n "$found" ] && continue
    echo "unrecorded fork: region $name ($file) hashes to $hash, its stamp says $stamp, and no permission entry names sha256:$hash"
    bad=1
  done
  exit $bad
}

start() {
  # CR is taken off first, so a checkout with CRLF line ends reads the same paths (else none resolve and it passes on nothing)
  if [ -f CLAUDE.md ]; then man=CLAUDE.md; list=$(tr -d '\r' < CLAUDE.md | sed -n 's/^@\([^ ]*\).*/\1/p')
  elif [ -f AGENTS.md ]; then man=AGENTS.md    # no import syntax there: the fenced block lists each file as a bullet
    list=$(tr -d '\r' < AGENTS.md | awk '/^<!-- BEGIN allostatik/ { f = 1 } /^<!-- END allostatik/ { f = 0 } f' | sed -n 's/^- `\([^`]*\)`$/\1/p')
  else echo "no CLAUDE.md or AGENTS.md here, so no manifest to count from"; exit 2; fi
  bytes() { wc -c < "$1" | tr -d ' '; }
  total=$(bytes "$man"); k=0; missing=""
  for f in $list; do
    if [ -f "$f" ]; then total=$((total + $(bytes "$f"))); k=$((k + 1)); else missing="$missing $f"; fi
  done
  parts="$man and the $k files it loads $total"
  if [ -f "$A/scripts/lanes.sh" ] && [ -f "$A/workflow-lanes.md" ]; then
    n=$(bytes "$A/workflow-lanes.md"); total=$((total + n)); parts="$parts, the lane routine $n"
  fi
  n=0
  if [ -d "$A/decisions" ]; then
    [ -f "$A/scripts/build-index.sh" ] && n=$(sh "$A/scripts/build-index.sh" 2>/dev/null | wc -c | tr -d ' ')
  else                                           # the files shape: open step 4 reads its routine file at every open, then the record
    [ -f "$A/routines/files-shape.md" ] && n=$(bytes "$A/routines/files-shape.md")
    if [ -f "$A/decisions-and-observations-index.md" ]; then n=$((n + $(bytes "$A/decisions-and-observations-index.md")))
    else for f in "$A/decisions.md" "$A/observations.md"; do [ -f "$f" ] && n=$((n + $(bytes "$f"))); done; fi
  fi
  total=$((total + n)); parts="$parts, the record $n"
  fig=$(awk -F'|' '/^<!-- END allostatik-part1/ { p = 1 } p && $2 ~ /^ *`start` *$/ {
    v = $3; gsub(/,/, "", v); if (match(v, /[0-9]+/)) { print substr(v, RSTART, RLENGTH); exit } }' "$A/workflow.md" 2>/dev/null)
  line="start: $total bytes ($parts)${missing:+; missing:$missing}"
  [ -n "$fig" ] || { echo "$line; no figure recorded: add a Settings section to Part 2 of $A/workflow.md with the row | \`start\` | $total bytes |, or a figure the user chooses, to start the ratchet"; exit 2; }
  if [ "$total" -gt "$fig" ]; then
    echo "$line; grown past the $fig recorded: trim what grew, or record $total in Settings as the new figure"; exit 1
  fi
  echo "$line; at or under the $fig recorded"
  exit 0
}

converted() {
  [ -n "${1:-}" ] || usage
  g rev-parse -q --verify "$1^{commit}" >/dev/null || { echo "not a commit: $1"; exit 2; }
  T=$(mktemp -d) || exit 2
  trap 'rm -rf "$T"' EXIT
  # lines in a file: its newlines, plus one when the last byte is not a newline
  lines() { n=$(wc -l < "$1" | tr -d ' '); if [ -s "$1" ] && [ -n "$(tail -c 1 "$1")" ]; then n=$((n + 1)); fi; echo "$n"; }
  bad=0; seen=0
  for name in decisions observations log; do
    # ./ reads the old file from here, not from the repository's top folder (s154)
    g show "$1:./$A/$name.md" > "$T/old" 2>/dev/null || { echo "$name.md: not in $1, nothing to rebuild"; continue; }
    seen=1
    L="$A/record-conversion/$name.list"
    [ -f "$L" ] || { echo "$name.md: DIFFERENT (no $L)"; bad=1; continue; }
    : > "$T/new"; expect=1; lookup=0
    while read -r start path || [ -n "$start" ]; do   # a last line with no newline is still read (s153)
      [ -n "$start" ] || continue
      path=$(printf '%s' "$path" | tr -d '\r')
      case "$path" in                               # a piece is a file in the record's folders, named plainly (s153)
        *//*|*/./*|*..*) echo "$name.md: $path is not a plain path"; bad=1; lookup=1; continue ;;
        "$A"/decisions/*|"$A"/observations/*|"$A"/changes/*|"$A"/log/*|"$A"/record-conversion/*) ;;
        *) echo "$name.md: $path is not in the record's folders"; bad=1; lookup=1; continue ;;
      esac
      [ -f "$path" ] || { echo "$name.md: missing piece $path"; bad=1; lookup=1; continue; }
      [ "$start" = "$expect" ] || { echo "$name.md: $path starts at line $start, but the piece before it ends at line $((expect - 1))"; lookup=1; }
      cat "$path" >> "$T/new"
      expect=$((start + $(lines "$path")))
    done < "$L"
    total=$(lines "$T/old")
    [ "$((expect - 1))" = "$total" ] || { echo "$name.md: the pieces end at line $((expect - 1)), the old file at $total"; lookup=1; }
    if cmp -s "$T/old" "$T/new"; then echo "$name.md: SAME"; else echo "$name.md: DIFFERENT"; bad=1; fi
    [ "$lookup" = 0 ] || { echo "$name.md: the list is not a lookup: a piece starts off its line"; bad=1; }
  done
  [ "$seen" = 1 ] || { echo "no old record file in $1: nothing was converted from it"; exit 1; }
  exit "$bad"
}

case "${1:-}" in
  shape) shape ;;
  written-once) shift; written_once "$@" ;;
  arrived) shift; arrived "$@" ;;
  fresh) fresh ;;
  stamps) stamps ;;
  start) start ;;
  converted) shift; converted "$@" ;;
  *) usage ;;
esac
# END allostatik-check-entries
