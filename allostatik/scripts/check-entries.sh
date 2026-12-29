#!/bin/sh
# BEGIN allostatik-check-entries v0.6.0 sha256:ddeb204a1793
# check-entries.sh -- checks on a record kept as one file per entry (D367, D372, D373).
# Run from the project root:  sh allostatik/scripts/check-entries.sh MODE [ARGS]
#
#   shape                    The project is in one shape, not both. Refuses, naming the file,
#                            when allostatik/decisions/, observations/ or log/ sits beside the old
#                            decisions.md, observations.md or log.md. Why: a row written the old
#                            way on a branch that was open during the conversion would merge in
#                            silently and sit where no index reads it. A folder is judged by what it
#                            holds, not by its name: see files-shape.
#   files-shape              Prints nothing, and exits 0 where the record is the shared files: one of the
#                            three is here, and nothing says the record is entries. Four things say so:
#                            record-conversion/, which a conversion begins with; the placed rules in the
#                            README.md of any of the four folders; lanes on, which need entries; a file
#                            named as an entry is. So a folder the project made for itself, as
#                            allostatik/decisions/ for long decision records, beside its three shared
#                            files is read past, by shape, fresh and start too (s188). Exits 1 anywhere
#                            else, a project with an old file back beside its entries included.
#   written-once COMMIT      Names every entry, change, log or conversion file that existed at
#                            COMMIT and has since been changed or deleted. Why: each is written
#                            once, and a correction is a new file, so two lanes never meet in one.
#                            One change passes (0.6.0), since a password or a key may never be kept:
#                            whole words became [removed], one for each and on the same line, every
#                            space and line ending stands as it was, and a change file written since
#                            COMMIT says "what: redacted" and names the entry by its path from the
#                            project root, "entry: allostatik/observations/s6-a-key.md". A word is what
#                            stands between spaces, or between marks that hold one: quotes, backticks,
#                            bold, brackets, = : / @ & and |. The lines of a change file that the index
#                            reads may not change. Nor may what the index prints of an entry, but on the
#                            user's yes: the change file's "approved" line, under the name of whoever
#                            gave it and keyed to the new index line, so another change asks again. The
#                            entry is still named, on stderr, so a run that keeps only what failed shows
#                            it too, and a change refused beside a "redacted" change file says why.
#   arrived COMMIT SITTING   Lists the entry, change and log files present now and absent at
#                            COMMIT whose names do not start with "SITTING-": what other lanes
#                            added. A lane reads this at its end check, after pulling its parent.
#   fresh                    Prints the newest session entry, "newest: sN", N the highest number
#                            among the log's sN-outcomes files, compared as numbers part by part, so
#                            s4.10 is newer than s4.9. In the files
#                            shape it exits 2, un-runnable: an old log.md names its entries freely,
#                            so the AI reads it instead (Part 1, drift-check 4). Fails with "skipped close" when
#                            the ledger closed a later session (a close that wrote no entry), and when
#                            its last session line is a REOPENED, or an OPENED whose session has no
#                            entry. An OPENED whose entry is there prints a "note:" and exits 0, since
#                            that session may be the one running. A last session whose name is not s
#                            and a number, as s32b or s050.1, is looked for by its name; one that is
#                            no name exits 2. Run at the open before OPENED is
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
#                            whole. Exits 2, un-runnable rather than passed or failed, when all
#                            it found is that no sha256 tool gives a hash (s152, s187). It checks its own region too, but an edited
#                            copy can report anything about itself, so Part 1 states a command that
#                            hashes this script's region without it. The regions are sixteen, and
#                            two more where lanes are on: workflow-lanes.md and scripts/lanes.sh.
#                            Seven of the sixteen are the routine files under routines/ (0.5.0), and an
#                            eighth is the core's page beside them, routines/core.md (0.6.0),
#                            each its whole file, as the lane routine is. A routine file or a script
#                            that Part 1 names and the project lacks fails (s187), and an install
#                            from before the release that adds it has a Part 1 that does not name it.
#                            state-check.sh and routines/core.md alone may be absent: a project may
#                            decline either.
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
#                            2 when no figure is recorded, or when the start could not be counted: no
#                            manifest here, or an index build-index.sh could not build whole. Where it
#                            names a figure to record, that is the count plus 5,000, rounded up to a
#                            thousand.
#   converted COMMIT         The conversion from the old files lost no byte (D373, D380). COMMIT holds
#                            the old decisions.md, observations.md and log.md. For each one there,
#                            allostatik/record-conversion/NAME.list names its pieces in order, one
#                            line each, the old start line, a space, the path from the project root; joined, the
#                            pieces must rebuild the old file byte for byte (cmp), and each piece must
#                            start on the line after the one before it ends, so the list is also the
#                            lookup for an old line reference. Prints SAME or DIFFERENT per file.
#
# Exit 0 pass, 1 fail, 2 usage or un-runnable here: a git that stopped is never read as nothing found
# (s188). Shell and git only (D287).

A=allostatik
nl='
'
tab=$(printf '\t')
FOLDERS="$A/decisions $A/observations $A/changes $A/log $A/record-conversion"
echo() { printf '%s\n' "$*"; }   # sh's own turns a \n in a file's text into a new line, which would read as this script's
g() { git --no-optional-locks -c safe.bareRepository=explicit "$@"; }   # never by the config of a repository committed as plain files (git 2.38 on; an older one ignores this)
# Read by bytes. One byte that is no text where this runs, an e-acute from an old editor in a UTF-8 shell say, stops
# macOS's awk, sed and tr partway, and what they had read by then passed for an answer: a stamp that is not there, a
# start too small (s188). What is looked for here is ASCII, and a class as [a-z0-9] holds the same letters read so.
awk() { LC_ALL=C command awk "$@"; }
sed() { LC_ALL=C command sed "$@"; }
tr() { LC_ALL=C command tr "$@"; }
grep() { LC_ALL=C command grep "$@"; }
h12() { if command -v sha256sum >/dev/null 2>&1; then sha256sum; else shasum -a 256; fi | cut -c1-12; }
usage() { echo "usage: sh $A/scripts/check-entries.sh shape | files-shape | written-once COMMIT | arrived COMMIT SITTING | fresh | stamps | start | converted COMMIT" >&2; exit 2; }
[ -d "$A" ] || { echo "no $A/ here: run this from the project root" >&2; exit 2; }   # else every check passes on nothing

un_run() { echo "un-runnable, not passed: $*" >&2; exit 2; }   # never behind a pipe: a pipe's exit is its last command's, and a git that died would read as one with nothing to say

RULES='per file, written once and never changed afterwards|its own small file, written once|file per session entry, written once'
entries_here() {   # one of the four things that say this record is kept as entries (files-shape, above)
  [ ! -d "$A/record-conversion" ] && [ ! -f "$A/scripts/lanes.sh" ] || return 0
  cat "$A/decisions/README.md" "$A/observations/README.md" "$A/changes/README.md" "$A/log/README.md" 2>/dev/null | grep -Eq "$RULES" && return 0
  for f in "$A"/decisions/*.md "$A"/observations/*.md "$A"/changes/*.md "$A"/log/*.md; do
    case "${f#"$A"/}" in decisions/d[0-9][0-9][0-9]-*|observations/[0-9][0-9][0-9]-*|*/s[0-9]*-*) return 0 ;; esac
  done
  return 1
}
files_shape() {
  [ -e "$A/decisions.md" ] || [ -e "$A/observations.md" ] || [ -e "$A/log.md" ] || return 1
  ! entries_here
}

shape() {
  ! files_shape || exit 0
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

named_out() {   # COMMIT: the entries a "redacted" change file written since COMMIT names, a line each: PATH, a tab, what its "approved" line says
  [ -d "$A/changes" ] || return 0
  c=$(LC_ALL=C; export LC_ALL; find "$A/changes" -type f -name '*.md' -exec awk '
    function out() { if (w == "redacted" && e !~ /^$|\t/ && f ~ /^[^\/]*\/changes\/[^\/[:cntrl:]]*$/) print f "\t" e "\t" a }
    FNR == 1 { out(); e = w = a = ""; f = FILENAME }
    { sub(/\r$/, "") }  /^entry: / { e = substr($0, 8) }  /^what: / { w = substr($0, 7) }  /^approved: / { a = substr($0, 11) }
    END { out() }' {} +) || un_run "awk could not read the change files"
  [ -n "$c" ] || return 0
  # Which of these COMMIT held already is asked once. Asked of git for each change file, it took minutes on a long record.
  { { g ls-tree -z --name-only "$1" -- "$A/changes/" && printf '!end\0'; } | tr '\0' '\n'; printf '%s\n' "$c"; } |
    awk -F'\t' '!end { if ($0 == "!end") end = 1; else old[$0] = 1; next }  !($1 in old) { print $2 "\t" $3 }  END { if (!end) print "!died" }'
}

# Reads a file's diff, whole and in one hunk, and says "only" where whole words of it became [removed], one for each, and
# nothing else changed. Else why, by line number and never by the word. KEYS is set for a change file.
words_out() {   # [KEYS]. A NUL would end awk's line early, so it is made a byte no text holds
  tr '\000' '\001' | awk '
    function gone(o, n, further,   p, b, t, k) {   # n is o with one whole word or more become [removed]
      p = index(n, OUT); if (!p) return further && o "" == n ""
      b = substr(n, 1, p - 1); t = substr(n, p + length(OUT))
      if (substr(o, 1, p - 1) "" != b "" || (further && b == "")) return 0
      if (b !~ ("^" SOFT "*$") && b !~ (MARK SOFT "*$")) return 0            # it began at a mark, or began the run
      if (t !~ ("^" SOFT "*$") && t !~ ("^" SOFT "*" MARK)) return 0         # and ended at one, or ended it
      if (!index(t, OUT)) { k = length(o) - length(t) + 1; return k > p && substr(o, k) "" == t "" }
      for (k = p + 1; k <= length(o); k++) if (gone(substr(o, k), t, 1)) return 1
      return 0
    }
    function no(why) { if (bad == "") bad = why }
    BEGIN { OUT = "[removed]"; SOFT = "[.,;:!?\047]"; MARK = "[]`\"*()[{}<>=|:/@&]" }
    $0 == "!died" { died = 1 }
    /\001/ { no("it holds a byte that is no text") }
    !on { if (/^(old|new) mode /) no("its mode changed"); if (/^@@ /) on = 1; next }
    /^@@ / { no("it is too long to compare") }
    /^\\/ { if (side != "+") oe = 1; if (side != "-") ne = 1; next }
    { side = substr($0, 1, 1); x = substr($0, 2) }
    side != "+" { was[++lo] = x }
    side != "-" { now[++ln] = x }
    END {
      if (died) { print "!died"; exit }
      if (!on) no("git shows no text of it to compare")
      if (lo != ln) no("a line was added, deleted, broken or joined")
      if (oe != ne) no("the end of its last line changed")
      for (i = 1; i <= ln && bad == ""; i++) {
        a = was[i]; b = now[i]; if (a "" == b "") continue
        if (KEYS && a ~ /^(entry|what|date|sitting|into): /) no("line " i " is one the index reads, so it stays as it was")
        if (a ~ /\r$/ && b ~ /\r$/) { sub(/\r$/, "", a); sub(/\r$/, "", b) }
        k = split(a, u, /[ \t]+/); m = split(b, v, /[ \t]+/)
        gsub(/[^ \t]+/, "w", a); gsub(/[^ \t]+/, "w", b)
        if (k == m && a "" != b "") no("the spaces on line " i " changed")
        for (j = 1; j <= k && k == m; j++) if (u[j] "" != v[j] "") { if (gone(u[j] "", v[j] "", 0)) words++; else m = 0 }
        if (k != m) no("on line " i " more changed than whole words, each leaving one [removed] in its place, with every space and line ending as it was. A word stands between spaces, or between quotes, backticks, bold, brackets, = : / @ & or |")
      }
      if (!words) no("no word of it was taken out")
      print (bad == "") ? "only" : bad
    }' KEYS="${1:-}" -
}

taken_out() {   # COMMIT PATH: exit 0 where nothing changed but words taken out, and the user's yes if one is needed; else 1, and why. Run in a $( )
  case "$2" in *.md) ;; *) echo "only an entry's words come out, and this is none"; return 1 ;; esac
  [ -f "$2" ] && [ ! -L "$2" ] || { echo "it is a link, not a file"; return 1; }
  keys=""; case "$2" in "$A"/changes/*) keys=1 ;; esac
  w=$({ g diff --no-color --no-ext-diff --no-textconv -U9999999 "$1" -- ":(literal)$2" || printf '\n!died\n'; } | words_out $keys)
  case "$w" in only) ;; ''|'!died') un_run "git could not compare $2 with $1" ;; *) echo "$w"; return 1 ;; esac
  case "$2" in "$A"/decisions/*|"$A"/observations/*) ;; *) return 0 ;; esac
  # What every session reads of an entry is its line in the index, with any mark there that it no longer holds. So the
  # index itself is built of this entry alone, as it was and as it is.
  T=$(mktemp -d) || un_run "no temporary folder"
  trap 'rm -rf "$T"' EXIT
  e=${2#"$A"/}; mkdir -p "$T/old/${e%/*}" "$T/new/${e%/*}" && g show "$1:./$2" > "$T/old/$e" && cp "$2" "$T/new/$e" &&
    was=$(sh "$A/scripts/build-index.sh" "$T/old") && is=$(sh "$A/scripts/build-index.sh" "$T/new") || un_run "the index line of $2 could not be built, as it was and as it is"
  [ "$was" != "$is" ] || return 0
  was=$(printf '%s\n' "$was" | sed -n '5,$p'); is=$(printf '%s\n' "$is" | sed -n '5,$p')
  [ "$(printf '@@ @@\n-%s\n+%s\n' "$was" "$is" | words_out)" = only ] ||
    { echo "its line in the index would change by more than words taken out, so a mark on it would go. It stays as it was"; return 1; }
  k=$(printf '%s\n%s\n' "$2" "$is" | h12)
  [ ${#k} -eq 12 ] || un_run "no sha256 tool to key the new index line of $2 with"
  yes=$(printf '%s\n' "$SAID" | while IFS= read -r l; do case "$l" in ("$2$tab$k "*) printf '%s\n' "${l#"$2$tab$k "}" ;; esac; done |
    sed -e '/^<[^<>:]*>[[:space:]]*: "/d' -e '/^[^:]*: "[[:space:]]*<[^<>]*>[[:space:]]*"[[:space:]]*$/d' | sed -n '/^[^:[:space:]][^:]*: ".*[^ ].*"[[:space:]]*$/{ p; q; }')
  [ -z "$yes" ] || { echo "$yes"; return 0; }
  echo "a word came out of its line in the index, which every session reads, so the user says whether that stands. The line would read: \"$is\". Show it to them. On their yes, add this line to the redacted change file, with their name and their words in place of the angle brackets: approved: $k <name>: \"<their words>\""
  return 1
}

written_once() {
  [ -n "${1:-}" ] || usage
  g rev-parse -q --verify "$1^{commit}" >/dev/null || { echo "not a commit: $1" >&2; exit 2; }
  ch=$(g -c core.quotePath=false diff --name-status --no-renames "$1" -- $FOLDERS) || un_run "git could not say what changed since $1"
  out=$(printf '%s\n' "$ch" | awk -F'\t' 'NF && $1 != "A" && $2 !~ /\/README\.md$/ { print $1 "\t" $2 }') || un_run "awk could not read what changed since $1"
  [ -z "$out" ] && exit 0
  SAID=$(named_out "$1") || exit 2
  case "$SAID" in '!died'*) un_run "git could not list the change files at $1" ;; esac
  top=""; [ -z "$SAID" ] || top=$(g rev-parse --show-prefix) || un_run "git could not say where this folder is in its repository"
  left=""; why=""
  IFS=$nl; set -f
  for l in $out; do   # no here-document: one the shell could not write reads as nothing changed
    unset IFS; set +f
    f=${l#*"$tab"}; p=${f#"$top"}
    case "$nl$SAID$nl$l" in
      "$nl$nl"*) ;;   # none written since, so nothing is said to have been taken out
      *"$nl$p$tab"*"${nl}M$tab"*)
        w=$(taken_out "$1" "$p"); case $? in
          0) echo "taken out of: $f, and a redacted change file says so${w:+. Its line in the index changed with it, approved by $w}" >&2; continue ;;
          1) why="${why}not passed as a word taken out: $f: $w$nl" ;;
          *) exit 2 ;;
        esac ;;
      *"$nl$p$tab"*) why="${why}not passed as a word taken out: $f: it is not there as a file$nl" ;;
      *) why="${why}not passed as a word taken out: $f: no redacted change file written since names it. One names its entry by path, as entry: $p$nl" ;;
    esac
    left="$left$l$nl"
  done
  unset IFS; set +f
  [ -n "$left" ] || exit 0
  printf '%s' "$left" | awk -F'\t' '{ print ($1 == "D" ? "deleted: " : "changed: ") $2 }'
  echo "written once: these existed at $1 and have since changed; a correction is a new file"
  printf '%s' "$why"
  exit 1
}

arrived() {
  [ -n "${1:-}" ] && [ -n "${2:-}" ] || usage
  g rev-parse -q --verify "$1^{commit}" >/dev/null || { echo "not a commit: $1" >&2; exit 2; }
  t=$(mktemp) || exit 2
  trap 'rm -f "$t"' EXIT
  g -c core.quotePath=false ls-tree -r --name-only "$1" -- $FOLDERS > "$t" ||   # names as find prints them, not quoted (s152)
    un_run "git could not list the entries at $1"
  new=$(for d in $FOLDERS; do [ -d "$d" ] && find "$d" -type f -name '*.md'; done |
    if [ -s "$t" ]; then grep -vxF -f "$t"; else cat; fi |       # BusyBox grep prints nothing given an empty pattern file (s152)
    while IFS= read -r f; do
      b=${f##*/}
      case "$b" in (README.md|"$2"-*) continue ;; esac   # both brackets, or bash 3.2 ends the $( ) at the one
      echo "$f"
    done)
  [ -n "$new" ] || exit 0
  out=$(printf '%s\n' "$new" | sort 2>/dev/null) ||       # in the order the user's own sort gives; by bytes where it stops at a name
    out=$(printf '%s\n' "$new" | LC_ALL=C sort) || un_run "sort could not put what arrived since $1 in order"
  echo "$out"
  exit 0
}

fresh() {
  if [ -d "$A/log" ] && ! files_shape; then
    nums=$(for f in "$A"/log/s*-outcomes*.md; do   # one sed for every name: one each was 189 pairs of programs here (s188)
      [ ! -f "$f" ] || printf '%s\n' "${f##*/s}"
    done | sed -n 's/^\([0-9][0-9.]*\)-outcomes.*/\1/p; s/^\([0-9][0-9]*\)-[0-9][0-9]*-outcomes.*/\1/p' | sort -t. -k1,1n -k2,2n -k3,3n)   # by each part, so s4.10 is newer than s4.9 (s188)
    newest=$(printf '%s\n' "$nums" | tail -n 1)
  elif [ -f "$A/log.md" ]; then   # the files shape names entries freely (by number, date or milestone): read it, never guess (s153)
    echo "files shape: this check reads only the entries shape; read log.md's newest entry yourself (Part 1, drift-check 4)"; exit 2
  elif [ -d "$A/log" ]; then
    echo "no log: $A/log/ holds no session entry, and there is no $A/log.md"; exit 1
  else
    echo "no log: neither $A/log/ nor $A/log.md"; exit 1
  fi
  shown=${newest:+s$newest}; shown=${shown:-none yet}   # a new project's log has no entry before its first close
  echo "newest: $shown"
  [ -f "$A/session-ledger.md" ] || exit 0
  # The ledger's session lines, read by field so `CLOSED s3` with nothing after it counts too: the
  # highest number closed, and the last line, as "VERB SESSION".
  closed=$(awk '{ sub(/\r$/, "") } $1 == "CLOSED" && $2 ~ /^s[0-9]+$/ { n = substr($2, 2) + 0; if (n > c) c = n } END { print c + 0 }' "$A/session-ledger.md") || un_run "awk could not read the ledger"
  last=$(awk '{ sub(/\r$/, "") } $1 == "OPENED" || $1 == "REOPENED" || $1 == "CLOSED" { l = $1 " " $2 } END { print l }' "$A/session-ledger.md") || un_run "awk could not read the ledger"
  case $(awk -v c="$closed" -v n="${newest:-0}" 'BEGIN { if (c + 0 > n + 0) print "skipped"; else print "kept" }') in   # its answer in words, since an awk that died exits as a no does
    skipped) echo "skipped close: the ledger closed s$closed, and the newest log entry is $shown"; exit 1 ;;
    kept) ;;
    *) un_run "awk could not compare the ledger with the log" ;;
  esac
  [ -n "$last" ] || exit 0
  # The last line's session, and whether it wrote an entry: by number where its name is s and a number, else by name.
  v=${last%% *}; n=${last#* }; has=0; num=""
  case "$n" in s*[!0-9]*|s|[!s]*) ;; s*) num=${n#s} ;; esac
  if [ -n "$num" ]; then printf '%s\n' "$nums" | awk -v n="$num" 'NF && $1 + 0 == n + 0 { f = 1 } END { exit !f }' && has=1
  elif ls "$A/log/$n"-outcomes*.md >/dev/null 2>&1 || [ -f "$A/log/$n.md" ]; then has=1; fi
  case "$v $has $num" in "CLOSED 1 "*|"CLOSED 0 "?*) exit 0 ;; esac   # a number closed was counted above
  # The name goes in a command below, so its shape first.
  printf '%s\n' "$n" | grep -Eqx '[a-z0-9][a-z0-9.-]*' ||
    { echo "the ledger's last session line is $last, not a session's name as this reads one: compare it with the newest entry yourself (Part 1, drift-check 4)"; exit 2; }
  case "$v $has" in
    CLOSED*) echo "skipped close: the ledger closed $n, and there is no $A/log/$n-outcomes.md"; exit 1 ;;
    REOPENED*) echo "skipped close: the ledger reopened $n and has no CLOSED after it (unless $n is the session running now, between its reopen and its second close)"; exit 1 ;;
    *1) # its entry is written, so nothing of the record is lost, and it may be the session running now: said, never a failure
      echo "note: the ledger opened $n and has no CLOSED after it, though its entry is written. Unless $n is the session running now, ask the user whether it is over, and once they say so finish its close (routines/close.md, from step 3), then run sh $A/scripts/ledger.sh CLOSED $n"; exit 0 ;;
    *) echo "skipped close: the ledger opened $n and has no CLOSED after it, and no entry of its own, and the newest log entry is $shown (unless $n is the session running now and has not written its entry yet)"; exit 1 ;;
  esac
}

# The stamp contract, read the way the Python reference (stamp-regions.py) reads it, so the open's
# check and the upgrade's never split (s153; test-installers case 24 holds them together). A marker
# line is the whole line: BEGIN, the region's tag, an optional stamp " vX.Y.Z sha256:" and 12 hex,
# an optional " (comment)" holding no "--", then " -->" in markdown; END is the tag alone, or in
# markdown the tag, an optional " (managed)" and " -->". A region has exactly one of each. No hash
# covers a marker line, so a stamped one's comment is the one the two fences ship with, and no other region
# has one. A fence from before fences were stamped had other words, and fails for the stamp it lacks.
FENCE_NOTE="(managed — updated by the upgrade routine, gated on a verbatim diff; your edits belong outside it. Project additions — an extra canonical file to load, say — go below the END marker, outside the fence)"
markers() {   # FILE TAG STYLE: prints "BEGIN-LINE END-LINE STAMP", "none", or "bad: why"
  awk -v kind="$2" -v st="$3" -v note="$FENCE_NOTE" '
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
      i = index(line, " ("); if (i && s != "" && !(kind == "allostatik" && substr(line, i + 1) == note post)) { print "bad: its BEGIN marker holds text no release ships"; exit }
      print b, e, s
    }' "$1"
}

permitted() {   # NAME HASH FILE: a line of FILE grants NAME this hash, unmarked as superseded
  # The title ends with the name of the sitting that kept it: sN, or LANE-N on any other lane, as lanes.sh names one.
  awk -v n="$1" -v h="sha256:$2" 'BEGIN { re = "Upgrade-kept customization [(]region " n ", v?[A-Za-z0-9_.-]+(\342\206\222|->)v[0-9.]+, (s[0-9]+|[a-z0-9]+(-[a-z0-9]+)*-[0-9]+)[)]" }
    { sub(/\r$/, "") } $0 ~ re && index($0, h) && !index($0, "[SUPERSEDED") { f = 1 } END { exit !f }' "$3"
}

withdrawn() {   # STEM: a change file says the decision is superseded, retired or corrected
  grep -lF "entry: $1" "$A"/changes/*.md 2>/dev/null | while IFS= read -r c; do   # a line each: a name may hold a space
    awk -v s="$1" '{ sub(/\r$/, "") } $0 == "entry: " s { e = 1 }
      $1 == "what:" && ($2 == "superseded" || $2 == "retired" || $2 == "corrected") { w = 1 } END { exit !(e && w) }' "$c" && echo gone
  done | grep -q gone
}

stamps() {
  bad=0; un=0
  set -- "part1 $A/workflow.md html" "claude-md CLAUDE.md html" "agents-md AGENTS.md html" \
         "state-check $A/scripts/state-check.sh sh" "build-index $A/scripts/build-index.sh sh" \
         "check-entries $A/scripts/check-entries.sh sh" "session-check $A/scripts/session-check.sh sh" \
         "ledger $A/scripts/ledger.sh sh"
  for r in about close core files-shape first-run offer-lanes stamps upgrade-contract; do
    set -- "$@" "routine-$r $A/routines/$r.md html"   # the routine files, each its whole file (0.5.0), and the core's page (0.6.0)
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
    if [ ! -f "$file" ]; then                      # a fence may be absent, and so may state-check.sh and the core's page, which a project may decline
      case "$name" in
      routine-core) continue ;;
      routine-*|build-index|check-entries|session-check|ledger)   # absent before the release that adds it; missing once Part 1 points at it
        awk '/^<!-- BEGIN allostatik-part1/ { f = 1 } /^<!-- END allostatik-part1/ { f = 0 } f' "$A/workflow.md" 2>/dev/null |
          grep -qF "$file" || continue              # Part 1's own text, never a note in Part 2
        echo "region $name ($file): Part 1 points at this file, and it is missing"; bad=1; continue ;;
      esac
      [ "$name" = part1 ] || continue
      echo "region part1 ($file): the file is missing"; bad=1; continue
    fi
    m=$(markers "$file" "$tag" "$style") ||        # else what it did not read is named as missing
      { echo "region $name ($file): it could not be read here, so the check is un-runnable, not passed"; un=1; continue; }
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
      # The hash reads CRLF as LF, and a shell does not: a carriage return on some lines alone changes what the script does.
      x=$(awk '/\r$/ { n++; if (!l) l = NR } END { if (n && n < NR) print l }' "$file")
      [ -z "$x" ] || { echo "region $name ($file): line $x ends in a carriage return and others do not, so not the script as shipped"; bad=1; continue; }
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
      { echo "region $name ($file): no sha256 tool gave a hash here, so the check is un-runnable, not passed"; un=1; continue; }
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
  [ "$bad" = 0 ] || exit 1                         # a real fault fails, whatever could not be read beside it
  [ "$un" = 0 ] || exit 2
  exit 0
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
  if [ -d "$A/decisions" ] && ! files_shape; then
    # its exit read before its bytes: a partial index is no count (the "x" keeps its last newline)
    idx=$(sh "$A/scripts/build-index.sh" 2>/dev/null && echo x) ||
      { echo "the record index could not be counted: $(sh "$A/scripts/build-index.sh" 2>&1 >/dev/null)"; exit 2; }
    n=$(($(printf '%s' "$idx" | wc -c) - 1))
  else                                           # the files shape: open step 4 reads its routine file at every open, then the record
    [ -f "$A/routines/files-shape.md" ] && n=$(bytes "$A/routines/files-shape.md")
    if [ -f "$A/decisions-and-observations-index.md" ]; then n=$((n + $(bytes "$A/decisions-and-observations-index.md")))
    else for f in "$A/decisions.md" "$A/observations.md"; do [ -f "$f" ] && n=$((n + $(bytes "$f"))); done; fi
  fi
  total=$((total + n)); parts="$parts, the record $n"
  fig=$(awk -F'|' '/^<!-- END allostatik-part1/ { p = 1 } p && $2 ~ /^ *`start` *$/ {
    v = $3; gsub(/,/, "", v); if (match(v, /[0-9]+/)) { print substr(v, RSTART, RLENGTH); exit } }' "$A/workflow.md" 2>/dev/null)
  line="start: $total bytes ($parts)${missing:+; missing:$missing}"
  room=$(((total + 5999) / 1000 * 1000))           # with room for a few entries: the exact count warned after the next one (s188)
  [ -n "$fig" ] || { echo "$line; no figure recorded: add a Settings section to Part 2 of $A/workflow.md with the row | \`start\` | $room bytes |, this count plus 5,000, rounded up to a thousand, or a figure the user chooses, to start the ratchet"; exit 2; }
  if [ "$total" -gt "$fig" ]; then
    echo "$line; grown past the $fig recorded: trim what grew, or record $room in Settings as the new figure"; exit 1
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
    # ./ reads the old file from here, not from the repository's top folder (s154). Asked for by name first,
    # since git show gives one exit for a file that is not there and for a git that died.
    g rev-parse -q --verify "$1:./$A/$name.md" >/dev/null; c=$?
    [ $c -ne 1 ] || { echo "$name.md: not in $1, nothing to rebuild"; continue; }
    { [ $c -eq 0 ] && g show "$1:./$A/$name.md" > "$T/old"; } || un_run "git could not read $name.md at $1"
    seen=1
    L="$A/record-conversion/$name.list"
    [ -f "$L" ] || { echo "$name.md: DIFFERENT (no $L)"; bad=1; continue; }
    : > "$T/new"; expect=1; lookup=0
    while read -r start path || [ -n "$start" ]; do   # a last line with no newline is still read (s153)
      [ -n "$start" ] || continue
      case "$start" in *[!0-9]*) echo "$name.md: '$start' is not a line number"; bad=1; lookup=1; continue ;; esac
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
  files-shape) files_shape ;;
  written-once) shift; written_once "$@" ;;
  arrived) shift; arrived "$@" ;;
  fresh) fresh ;;
  stamps) stamps ;;
  start) start ;;
  converted) shift; converted "$@" ;;
  *) usage ;;
esac
# END allostatik-check-entries
