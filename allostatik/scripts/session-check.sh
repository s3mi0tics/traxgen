#!/bin/sh
# BEGIN allostatik-session-check v0.6.0 sha256:05ec1e72b21c
# session-check.sh -- the open's and the close's mechanical checks, run as one, so their output
# stays out of the session's context unless one fails. Run from the project root:
#
#   sh allostatik/scripts/session-check.sh open            the open's checks
#   sh allostatik/scripts/session-check.sh close [COMMIT]  the close's record checks, which close step 4
#                                                          (routines/close.md) runs in the entries
#                                                          shape; COMMIT is the one the session
#                                                          started from, when its OPENED or REOPENED
#                                                          line carries none
#   sh allostatik/scripts/session-check.sh override CHECK REASON...
#                                                          the user chose to go on past CHECK
#   sh allostatik/scripts/session-check.sh list            each check, its rule, and how often it
#                                                          failed, warned or was overridden here
#
# Silent on success: one line, exit 0. A check that fails prints FAIL, its name and its rule in
# plain words, with where to read the rule, then what it found, indented; the run exits 1. A check
# that cannot run here prints CANNOT CHECK the same way, and the run exits 2 if nothing failed: a
# check not run is not a check passed, and one whose awk, sed or grep failed did not run. A warning
# prints WARN and leaves the exit alone: the session goes on. What the session is to see and no check
# judges is printed as found, and counts as neither: lanes in flight, an OK line of state-check.sh
# that says more than its repository's name, a clean start skipped for want of version control, and a
# start with no figure recorded to hold it to.
#
# The close's OK stands in for an AI reading the rules, so its last line names the session it read, as
# the ledger's last OPENED or REOPENED line gives it, and what it compared. What it could not read is
# CANNOT CHECK, or is named on that line as not read, and a git that fails is never "nothing changed".
# On a lane's branch it runs lanes.sh check in place of the record checks, and shows what that prints;
# the lane close runs that check itself (workflow-lanes.md, The lane close).
#
# Not checked here, and still the AI's: each pasted copy against its file (drift-check 1), and this
# script's own region and check-entries.sh's, since an edited copy can report anything about itself.
# An unfilled slot is looked for only by the template's own names, in four files, and a broken import only
# where it is plainly one: on a line of its own, for a file of allostatik/ or a .md file.
# Nor, in the files shape (decisions.md, observations.md and log.md, no entry folders), the record:
# its state, the log's freshness and the close's look at what was written are judged, not scripted,
# and Part 1 sends the AI to routines/files-shape.md (open step 4), to log.md (open step 5) and to
# git status for them. No line of its own says so, since a line shown at every open is a line people
# learn to pass by; the open's last line does. The close then has nothing to run: it says that, never
# OK, and exits 0. Which shape it is, check-entries.sh files-shape says, by what the folders hold.
#
# Each run, and each failure, warning, check not run and override, is appended to a trace file in
# git's common folder: every folder of the clone shares it, no commit carries it, and no session
# reads it at its start. ledger.sh appends its runs, refusals and warnings there too. `list` counts
# it, for the look at the checks each release takes: still needed, still right, still covering the
# whole rule.
#
# Exit 0 pass, 1 a check failed, 2 a check could not run here, or usage. Shell and git only.

A=allostatik
S=$A/scripts
g() { git --no-optional-locks -c safe.bareRepository=explicit "$@"; }   # never by the config of a repository committed as plain files (git 2.38 on; an older one ignores this)
echo() { printf '%s\n' "$*"; }   # sh's own turns a \n in a file's text into a new line, which would read as this script's

# A text tool that fails prints nothing, and nothing reads as nothing wrong. So those the checks use go through these, and one
# that fails marks its check as not run (broken, below): by a signal, since no variable leaves a pipe or a $( ). Not failures:
# grep's 1, which is an answer; 141, its reader having had enough; a file that is not here. They read bytes, since one stray
# byte of another encoding stops Apple's awk and tr where it stands.
BROKE=""; trap 'BROKE=1' USR1
ran() { case $1 in 0|141) ;; *) kill -s USR1 $$ ;; esac; return "$1"; }
awk() { eval "arg=\${$#}"; case $arg in "$A"/*) [ -f "$arg" ] || return 2 ;; esac; LC_ALL=C command awk "$@"; ran $?; }
sed() { LC_ALL=C command sed "$@"; ran $?; }
tr() { LC_ALL=C command tr "$@"; ran $?; }
grep() { LC_ALL=C command grep "$@"; set -- $?; [ "$1" != 1 ] || return 1; ran "$1"; }
head() { command head "$@"; ran $?; }
tail() { command tail "$@"; ran $?; }
wc() { command wc "$@"; ran $?; }
find() { [ -e "$1" ] || [ "$1" = -H ] || return 1; command find "$@"; ran $?; }
cat() { for arg; do shift; [ ! -f "$arg" ] || set -- "$@" "$arg"; done; [ $# = 0 ] || { command cat "$@"; ran $?; }; }

usage() { echo "usage: sh $S/session-check.sh open | close [COMMIT] | override CHECK REASON... | list" >&2; exit 2; }
[ -d "$A" ] || { echo "no $A/ here: run this from the project root" >&2; exit 2; }   # else every check passes on nothing

GIT=0; g rev-parse --git-dir >/dev/null 2>&1 && GIT=1
GITBAD=""                                  # git's own words, where a repository is here and git cannot read it: never "no version control"
if [ "$GIT" = 0 ]; then
  up=$(pwd -P)
  while :; do
    [ ! -e "$up/.git" ] || { GITBAD=$(g rev-parse --git-dir 2>&1); GITBAD="a repository is here, at $up, and git cannot read it: ${GITBAD:-it gave no reason}"; break; }
    [ "$(dirname "$up")" != "$up" ] || break
    up=$(dirname "$up")
  done
fi
LANES=0; [ -f "$S/lanes.sh" ] && LANES=1
TRACE=""; [ "$GIT" = 1 ] && TRACE=$(g rev-parse --git-common-dir 2>/dev/null) && TRACE=$TRACE/allostatik-trace
trace() { [ -n "$TRACE" ] && { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M')" "$*" >> "$TRACE"; } 2>/dev/null; }   # fails where there is none to write
NL='
'
files_shape() {   # the record is the three shared files. check-entries.sh says; a folder's name alone never does
  sh "$S/check-entries.sh" files-shape >/dev/null 2>&1
  case $? in 0) return 0 ;; 1) return 1 ;; esac      # any other: a copy a project kept from before 0.5.2 has no such word
  [ ! -d "$A/decisions" ] && [ ! -d "$A/observations" ] && [ ! -d "$A/log" ] || return 1
  [ -f "$A/decisions.md" ] || [ -f "$A/observations.md" ] || [ -f "$A/log.md" ]
}

# Each check's rule, in plain words, and where it is written. Printed when the check fails, and by list.
CHECKS_OPEN="clean lanes record index start imports placeholders fresh stamps parks"
CHECKS_CLOSE="record written-once lane-check entry"
CHECKS_LEDGER="form text where pair"                 # ledger.sh's, which traces them here
rule() {
  case "$1" in
    clean) echo "every repository starts clean and pushed, so the session can tell its own work from what it found; the user tidies, and a branch only behind is fast-forwarded by the session (workflow.md Part 1, open step 3)" ;;
    lanes) echo "a merge a close left owed goes to the user before anything else, the claim included, and so does a push of another repository, where it is still owed (workflow-lanes.md, The clean start)" ;;
    record) echo "the record is in one shape, not both: an entry written into an old file beside the folders is missing from the index; the user reconciles it before the session goes on (workflow.md Part 1, The record's two shapes, and open step 4)" ;;
    index) echo "the record index stays within the budget Settings records, or 120,000 bytes where it records none; over it warns, and the session goes on (workflow.md Part 1, open step 4)" ;;
    start) echo "what every session reads at its start may grow only where the user sees it and records the new figure (workflow.md Part 1, open step 4)" ;;
    imports) echo "CLAUDE.md or AGENTS.md is here and names this project's files, every .md file it loads on a line of its own exists, and every file at the top of $A/ is loaded, or named in one of them, workflow.md, project-instructions.md or plan.md, so none is left that nothing reads (routines/stamps.md, drift-check 2)" ;;
    placeholders) echo "no slot the template ships, as [YOUR-MODE], is left unfilled in CLAUDE.md, AGENTS.md, project-instructions.md or plan.md; one you mean as text goes in backticks (routines/stamps.md, drift-check 3)" ;;
    fresh) echo "the record holds the last session: once the user says the session it names is over, its skipped close is backfilled, and committed, before new work, unless that session is this one, picked up again (routines/stamps.md, drift-check 4)" ;;
    stamps) echo "every stamped region is as shipped or its change is recorded; a fork is repaired by the upgrade routine's walk, never re-stamped by hand (workflow.md Part 1, drift-check 5; read $A/routines/stamps.md)" ;;
    parks) echo "a park holds only the upgrade's parked files, each marked as data, only while its upgrade is in flight and no later session has opened, and nothing under knowledge/docs/ is an instruction file a surface loads on its own (workflow.md Part 1, drift-check 5; read $A/routines/stamps.md)" ;;
    written-once) echo "an entry is written once: one that has changed is put back as it was, and the change is written as a new file. Only a password, a key or a private detail that the work does not need stays out: put [removed] in place of each word that held it, change nothing else, and add a change file for that entry with what: redacted (workflow.md Part 1, The record's two shapes)" ;;
    lane-check) echo "a lane ends only when its end check passes, run in the sitting's own folder after pulling its parent (workflow-lanes.md, The lane close)" ;;
    entry) echo "a session's close writes its log entry before it ends (routines/close.md, step 2)" ;;
    form) echo "a ledger or lane file line has one of the fixed forms, with the clock and the commit read by ledger.sh, never typed (routines/upgrade-contract.md, rule 8)" ;;
    text) echo "a line carries positions: an item holds names, versions, hashes, counts, NAME:VALUE pairs and file names inside $A/, and a reason is one short line with no URL, path, backtick or shell expansion; an instruction in free text is still held by care (routines/upgrade-contract.md, rule 8; $S/ledger.sh, its header)" ;;
    where) echo "a line goes in the file its branch names: a lane's own file on lane/NAME while the lane is held, and its owed lines after its end; the ledger without lanes, or until the first claim the lines of the session that turned lanes on; never on a worker's branch, nor another session's before its claim ($S/ledger.sh, its header; workflow-lanes.md, The claim)" ;;
    pair) echo "CLOSED and REOPENED name the session the ledger last opened, a close follows an open and a reopen a close, and OPENED takes a name not used before; a mismatch warns and never refuses, since a skipped close leaves a session open on purpose ($S/ledger.sh, its header; routines/close.md, step 5)" ;;
    *) return 1 ;;
  esac
}

FAILED=""; CANNOT=""; WARNED=""; INFO=""
info() { [ -z "$1" ] || INFO="${INFO:+$INFO$NL}$(printf '%s\n' "$1" | tr '\r' ' ' | sed 's/^/  /')"; }   # shown as found, before the last line; not a warning.
                                           # Indented, as a failure's detail is: only this script's own words start a line
report() {   # KIND NAME DETAIL. Its own words go through no tool, since a tool may be what failed
  kind=$1; [ -z "$BROKE" ] || kind=CANNOT
  label=$kind; [ "$kind" = CANNOT ] && label="CANNOT CHECK"
  echo "$label $2: $(rule "$2")"
  [ -z "$BROKE" ] || echo "    a tool this check runs, as awk, sed or grep, failed part way, so it did not look at everything${3:+; what it had, which may be wrong:}"
  [ -n "$3" ] && printf '%s\n' "$3" | tr '\r' ' ' | sed 's/^/    /'
  case "$kind" in FAIL) FAILED="$FAILED $2" ;; CANNOT) CANNOT="$CANNOT $2" ;; WARN) WARNED="$WARNED $2" ;; esac
  trace "$MODE $kind $2"
}
broken() { [ -z "$BROKE" ] || case " $CANNOT " in *" $1 "*) ;; *) report CANNOT "$1" "" ;; esac; BROKE=""; }   # NAME: said once its check is over, whatever it printed
not_ok() { printf '%s\n' "$1" | grep -v '^OK '; }

# ---- the open's checks

c_clean() {
  [ -z "$GITBAD" ] || { report CANNOT clean "$GITBAD"; return; }
  [ "$GIT" = 1 ] || { info "clean start skipped: no version control here"; return; }
  # An upgrade offers state-check.sh, and a project may have declined it: that check cannot run, and never fails (s187).
  [ -f "$S/state-check.sh" ] || { report CANNOT clean "this project holds no $S/state-check.sh, so nothing read its repositories"; return; }
  out=$(sh "$S/state-check.sh" 2>&1); rc=$?
  info "$(printf '%s\n' "$out" | grep '^OK .*: ')"   # what it says and never judges: hidden paths, local-only, lanes at work
  case $rc in 0) ;; 2) report CANNOT clean "$(not_ok "$out")" ;; *) report FAIL clean "$(not_ok "$out")" ;; esac
}

c_lanes() {
  [ "$LANES" = 0 ] || [ -z "$GITBAD" ] || { report CANNOT lanes "$GITBAD"; return; }
  [ "$LANES" = 1 ] && [ "$GIT" = 1 ] || return 0
  out=$(sh "$S/lanes.sh" list 2>&1) || { report CANNOT lanes "$out"; return; }
  if printf '%s\n' "$out" | grep -q '^  MERGE-OWED '; then report FAIL lanes "$out"
  # list reads pushed branches, so a lane's own branch it shows as PUSH-OWED has been pushed since; another repository's may not be.
  elif printf '%s\n' "$out" | grep '^  PUSH-OWED ' | grep -qv ' lane/[^ ]*$'; then report WARN lanes "$out"
  elif ! printf '%s\n' "$out" | grep -qx '  none'; then info "$out"; fi
}

c_record() {
  out=$(sh "$S/check-entries.sh" shape 2>&1) || report FAIL record "$out"   # what the files shape's record says is the AI's (header)
}

c_index() {
  [ "$FILES" = 0 ] || return 0                    # the files shape's budget is its routine file's
  idx=$(sh "$S/build-index.sh" 2>/dev/null) || { report CANNOT index "$(sh "$S/build-index.sh" 2>&1 >/dev/null)"; return; }
  words=$(printf '%s\n' "$idx" | wc -w | tr -d ' '); bytes=$(printf '%s\n' "$idx" | wc -c | tr -d ' ')
  # Settings' row for the index, if Part 2 has one: its first cell names the index, its value holds
  # one or more figures, each "N words" or "N bytes"; a figure with no unit takes the one before it.
  val=$(awk -F'|' '/^<!-- END allostatik-part1/ { p = 1 } p && /^## / { s = ($0 ~ /^## Settings/) }
    s && NF > 3 { c = $2; gsub(/[` ]/, "", c); if (tolower(c) ~ /^(the)?(record)?index$/) { v = $3; gsub(/^ +| +$/, "", v); print v; exit } }' "$A/workflow.md" 2>/dev/null)
  figs=$(printf '%s\n' "${val:-120,000 bytes}" | tr -d ',' | awk '{ for (i = 1; i <= NF; i++) if ($i ~ /^[0-9]+$/) {
      u = ($(i + 1) ~ /^(words?|bytes?)[;.,)]*$/) ? $(i + 1) : last; sub(/[;.,)]+$/, "", u); sub(/s$/, "", u); if (u == "") u = "byte"; last = u
      print $i, u } }')
  [ -n "$figs" ] || { report CANNOT index "Settings gives the index a figure this cannot read, $val: write it as N words or N bytes"; return; }
  over=""; top=0
  while read -r n u; do
    [ -n "$n" ] || continue
    have=$bytes; [ "$u" = word ] && have=$words
    [ "$have" -gt "$n" ] && [ "$n" -ge "$top" ] && { top=$n; over="the record index is $have ${u}s, past $n ${u}s"; }
    :
  done <<EOF || ran 1
$figs
EOF
  [ -n "$over" ] || return 0
  if [ -n "$val" ]; then report WARN index "$over (Settings: $val)"; else report WARN index "$over"; fi
}

c_start() {
  out=$(sh "$S/check-entries.sh" start 2>&1); rc=$?
  case "$rc $out" in
    0\ *) ;;
    1\ *) report WARN start "$out" ;;
    2\ *"; no figure recorded"*) info "$out" ;;     # said at each start until the user records one, and never a warning
    *) report CANNOT start "$out" ;;
  esac
}

manifests() { for m in CLAUDE.md .claude/CLAUDE.md AGENTS.md; do [ -f "$m" ] && echo "$m"; done; }

# What a reader of markdown sees in a line: no HTML comment and no code span, each of which may run onto later lines, a
# span only within its paragraph and only where it is closed. Each awk below is given its file twice: first to hold its lines.
READ='
  NR == FNR { sub(/\r$/, ""); L[FNR] = $0; next }
  function fenced(l,   n) {   # 2: a line that opens or closes a code block; 1: one inside it; 0: neither
    sub(/^[ \t]*/, "", l); n = match(l, /^(```+|~~~+)/) ? RLENGTH : 0
    if (fence != "") {        # closed by its own mark, at least as long, alone on its line
      if (!n || substr(l, 1, length(fence)) != fence || substr(l, n + 1) !~ /^[ \t]*$/) return 1
      fence = ""; return 2
    }
    if (!n || (l ~ /^`/ && index(substr(l, n + 1), "`"))) return 0
    fence = substr(l, 1, n); return 2
  }
  function closing(s, n,   at) {   # where in s a run of exactly n backticks starts, or 0
    at = 0
    while (match(s, /`+/)) { if (RLENGTH == n) return at + RSTART; at += RSTART + RLENGTH - 1; s = substr(s, RSTART + RLENGTH) }
    return 0
  }
  function later(n,   i) {         # a later line of this paragraph closes it
    for (i = FNR + 1; (i in L) && L[i] !~ /^[ \t]*($|[-*+][ \t]|[0-9]+[.)][ \t]|#|>|```|~~~)/; i++) if (closing(L[i], n)) return 1
    return 0
  }
  function visible(line,   out, at, n, j, rest) {
    if (inc) { j = index(line, "-->"); if (!j) return ""; line = substr(line, j + 3); inc = 0 }
    if (insp) { j = closing(line, insp); if (!j) return ""; line = substr(line, j + insp); insp = 0 }
    out = ""
    while (match(line, /`+|<!--/)) {
      at = RSTART; n = RLENGTH; out = out substr(line, 1, at - 1); rest = substr(line, at + n)
      if (substr(line, at, 1) == "<") { j = index(rest, "-->"); if (!j) { inc = 1; return out } line = substr(rest, j + 3) }
      else if ((j = closing(rest, n)) > 0) line = substr(rest, j + n)
      else if (later(n)) { insp = n; return out }
      else { out = out substr(line, at, n); line = rest }   # a backtick with no pair is only a backtick
    }
    return out line
  }
  { sub(/\r$/, "") }
  inc && !index($0, "-->") { next }                  # inside an HTML comment that runs on, a code block included
'

manifest_list() {   # MANIFEST KIND FILE, one a line: what the manifests load, as Claude Code 2.1.337 was seen to read an
                    # import (s187): anywhere on a line, up to a space or a "#", from the folder of the file that holds it,
                    # never in code or a comment. KIND is "own" where the line is plainly an import and nothing else.
  for m in CLAUDE.md .claude/CLAUDE.md; do
    ln=0; [ "$m" = CLAUDE.md ] || [ ! -L "$m" ] || ln=1   # a linked one is read, and nothing in it is called broken: from which folder is not certain
    [ -f "$m" ] && awk -v M="$m" -v D="${m%CLAUDE.md}" -v ln="$ln" "$READ"'
      function norm(p,   a, i, k, n, o) {            # the path with its "./" and "../" worked out
        n = split(p, a, "/"); k = 0
        for (i = 1; i <= n; i++) if (a[i] == ".." && k && o[k] != "..") k--; else if (a[i] != "." && a[i] != "") o[++k] = a[i]
        p = o[1]; for (i = 2; i <= k; i++) p = p "/" o[i]
        return p
      }
      fenced($0) { next }
      { line = visible($0); alone = (line ~ /^ ? ? ?@[^ \t]+[ \t]*$/); bullet = (line ~ /^[ \t]*[-*+][ \t]+@[^ \t]+[ \t]*$/)
        while (match(line, /(^|[ \t])@[^ \t]+/)) {
          p = substr(line, RSTART, RLENGTH); line = substr(line, RSTART + RLENGTH)
          sub(/^[ \t]*@/, "", p); sub(/#.*/, "", p); if (p == "" || p ~ /^[~\/]/) continue
          p = norm(D p); ours = (p ~ /(^|\/)allostatik\//)
          print M, (!ln && ((ours && (alone || bullet)) || (alone && p ~ /\.md$/))) ? "own" : "named", p } }' "$m" "$m"
  done
  [ -f AGENTS.md ] && awk '{ gsub(/\r/, "") } /^<!-- BEGIN allostatik/ { f = 1 } /^<!-- END allostatik/ { f = 0 } f' AGENTS.md |
    sed -n 's/^- `\([^`]*\)`$/AGENTS.md own \1/p'
}

named() {   # NAME: a manifest, workflow.md, project-instructions.md or plan.md names it, as allostatik/NAME, ./NAME or standing alone, never as the end of another name or path
  [ "$(cat CLAUDE.md .claude/CLAUDE.md AGENTS.md "$A/workflow.md" "$A/project-instructions.md" "$A/plan.md" | awk -v b="$1" -v a="$A/" '
    !f { for (s = 1; (i = index(substr($0, s), b)); s = i + 1) {
        i += s - 1; pre = substr($0, 1, i - 1); post = substr($0, i + length(b))
        if ((pre !~ /[A-Za-z0-9._\/-]$/ || pre ~ /(^|[^A-Za-z0-9._\/-])\.\/$/ || substr(pre, length(pre) - length(a) + 1) == a) && post !~ /^([A-Za-z0-9_-]|\.[A-Za-z0-9])/) { f = 1; break }
      } } END { print f + 0 }')" = 1 ]
}

c_imports() {
  [ -n "$(manifests)" ] || {
    report FAIL imports "neither CLAUDE.md nor AGENTS.md is here, so no session loads these files: put back the one the tool in use reads, with the block the template ships"; return; }
  found=""; loaded=$(manifest_list)
  grep -q "$A/" $(manifests) || found="${NL}$(manifests | tr '\n' ' ')names no file under $A/, so no session loads these files: put back the block the template ships"
  while read -r m k p; do
    [ "$k" = own ] && [ ! -e "$p" ] || continue
    from=""; [ "$m" = CLAUDE.md ] || [ "$m" = AGENTS.md ] || from=" (an import is read from the folder of the file that holds it)"
    found="$found${NL}broken import: $m loads $p, which is not here$from: put it right or take it out, or in backticks if you only name it"
  done <<EOF || ran 1
$loaded
EOF
  for f in "$A"/*.md; do
    [ -f "$f" ] || continue
    [ "$(printf '%s\n' "$loaded" | awk -v f="$f" '$3 == f { x = 1 } END { print x + 0 }')" = 1 ] && continue
    named "${f##*/}" && continue
    found="$found${NL}orphan: $f is not loaded, and no manifest, workflow.md, project-instructions.md or plan.md names it: name it where a session will meet it, or remove it"
  done
  [ -z "$found" ] || report FAIL imports "${found#$NL}"
}

# Only what is certain fails: the template's own slots, by name, in the files first run fills. A
# <word>, a [TICKET-12] or any other bracket is the user's own text (0.5.1's readers: the wider scan
# stopped healthy projects at every open). A stamped region is read past, since its stamp says it is
# as shipped; so are backtick spans, which name a slot and may run onto the next line, and HTML
# comments, which hold scaffolding kept on purpose. A fenced block is read. First run fills the rest:
# the paste bundle's three <slots>, and the titles and dates of files a project may leave empty.
SLOTS="PROJECT-NAME YOUR-DEPLOYMENT-TARGET YOUR-MODE YOUR-PROJECT-PURPOSE YOUR-PROJECT-ROOT"
c_placeholders() {
  files=""
  for f in CLAUDE.md .claude/CLAUDE.md AGENTS.md "$A/project-instructions.md" "$A/plan.md"; do
    [ -f "$f" ] && files="$files${NL}$f"
  done
  out=$(printf '%s\n' "$files" | while IFS= read -r f; do
    [ -n "$f" ] || continue
    awk -v F="$f" -v slots="$SLOTS" "$READ"'
      BEGIN { n = split(slots, slot, " ") }
      /^<!-- BEGIN allostatik/ { region = 1 } region { if ($0 ~ /^<!-- END allostatik/) region = 0; next }
      {
        k = fenced($0); if (k == 2) next
        line = k ? $0 : visible($0)
        for (k = 1; k <= n; k++) if (index(line, "[" slot[k] "]")) print F ":" FNR ": [" slot[k] "]"
      }' "$f" "$f"
  done)
  [ -z "$out" ] || report FAIL placeholders "$out"
}

lane_claimed() {   # a lane is claimed, so the ledger is frozen: a claimed line in a lane file here or on a lane's branch,
                   # unless the commit on the ledger's last OPENED line held it already, as where a project turned
                   # lanes off and on again. No two clocks are compared: two surfaces' may be hours apart.
  c=$(awk '{ sub(/\r$/, "") } $1 == "OPENED" { c = $5 } END { print c }' "$A/session-ledger.md" 2>/dev/null); was=""
  [ -z "$c" ] || was=$(g ls-tree -r --name-only "$c" -- "$A/lanes" 2>/dev/null | while IFS= read -r f; do g show "$c:$f"; done | tr -d '\r' | grep '^claimed ')
  { find "$A/lanes" -name '*.md' -exec cat {} +
    g for-each-ref --format='%(refname)' refs/heads/lane refs/remotes/origin/lane | while IFS= read -r r; do g show "$r:$A/lanes/${r#*/lane/}.md"; done
  } 2>/dev/null | tr -d '\r' | grep '^claimed ' | grep -vxF -- "${was:-none}" | grep -q .
}

NEWEST=""
c_fresh() {
  [ "$FILES" = 1 ] && [ -f "$A/log.md" ] && return 0   # the files shape's log is the AI's to read (header)
  out=$(sh "$S/check-entries.sh" fresh 2>&1); rc=$?
  NEWEST=$(printf '%s\n' "$out" | sed -n 's/^newest: //p' | head -n 1)
  if [ "$LANES" = 1 ] && [ -d "$A/log" ]; then
    [ -z "$GITBAD" ] || { report CANNOT fresh "$GITBAD"; return; }   # a lane's claim may be on its own branch alone
    # Frozen, the ledger takes no line, so what it says would fail every open for good: lanes.sh end and claim
    # guard a lane's close (workflow-lanes.md, The drift-check). Until the first claim it holds the close of the
    # session that turned lanes on, which no lane's check covers, and any session on main can still write it.
    lane_claimed && return 0
    s=$(awk '{ sub(/\r$/, "") } $1 == "OPENED" || $1 == "REOPENED" || $1 == "CLOSED" { v = $1; s = $2 } END { if (v != "CLOSED") print s }' "$A/session-ledger.md" 2>/dev/null)
    [ -z "$s" ] || printf '%s\n' "$s" | grep -Eqx '[a-z][a-z0-9]*([.-][a-z0-9]+)*' ||   # it goes in a command, below
      { report CANNOT fresh "the ledger's last session line names $s, not a session's name as ledger.sh writes one: read the ledger's end yourself (Part 1, drift-check 4)"; return; }
    half=$(awk '{ sub(/\r$/, "") } $2 == "lanes-on" { h = ($1 == "STEP") ? $3 : "" } END { print h }' "$A/session-ledger.md" 2>/dev/null)
    [ -z "$half" ] || half=" It left lanes-on unfinished at $half, so resume it as $s first (LANES.md, It is resumable), and close after that."
    [ -z "$s" ] || { report FAIL fresh "$s turned lanes on, and its close was skipped: the ledger holds no CLOSED $s after its last open.$half Unless this session is $s, picked up again, repair it here before any claim, since the first claim freezes the ledger: write $A/log/$s-outcomes.md, from that session's own account, where it is missing; run sh $S/ledger.sh CLOSED $s; commit both, and push"; return; }
  fi
  case $rc in
    0) case "$out" in *note:*) report WARN fresh "$out" ;; esac ;;
    2) report CANNOT fresh "$out" ;;
    *) report FAIL fresh "$out" ;;
  esac
}

c_stamps() {
  out=$(sh "$S/check-entries.sh" stamps 2>&1); rc=$?
  case $rc in 0) ;; 2) report CANNOT stamps "$out" ;; *) report FAIL stamps "$out" ;; esac
}

upgrade_state() {   # "flight": an upgrade begun and not ended; "stale": and a later session has opened since; else "none". Read
                    # from the ledger, or with lanes on from the lanes' files, where the later session is that lane's next
                    # claim (the lane routine, The park in a lane), as stamp-regions.py's park_state reads it.
  set -- "$A"/lanes/*.md; [ "$LANES" = 1 ] && [ -f "$1" ] || set -- "$A/session-ledger.md"   # no lane yet: still the ledger's
  for f in "$@"; do
    [ -f "$f" ] && awk '{ sub(/\r$/, "") } $2 == "upgrade" && ($1 == "STEP" || $1 == "STEP-BLOCKED") { s = "flight" }
      $2 == "upgrade" && ($1 == "STEP-DONE" || $1 == "STEP-DECLINED") { s = "" }
      s != "" && ($1 == "OPENED" || $1 == "claimed" || $1 == "resumed") { s = "stale" } END { print s }' "$f"
  done | awk '$1 == "flight" { f = 1 } $1 == "stale" { t = 1 } END { print f ? "flight" : t ? "stale" : "none" }'
}

kept_park() {   # DIR: a decision keeps this park on purpose, by its version (routines/stamps.md)
  v=${1##*/upgrade-v}
  cat "$A/decisions.md" "$A"/decisions/*.md 2>/dev/null | grep -F "Upgrade-kept park (v$v, " | grep -qvF '[SUPERSEDED'
}

c_parks() {
  D=$A/knowledge/docs
  [ -d "$D" ] || return 0
  found=$(find "$D" \( -iname CLAUDE.md -o -iname CLAUDE.local.md -o -iname AGENTS.md -o -iname GEMINI.md \
    -o -iname .cursorrules -o -iname .clinerules -o -iname '*.mdc' \) 2>/dev/null | while IFS= read -r f; do
      e=$(printf '%s\n' "${f##*/}" | tr 'A-Z' 'a-z' | sed 's/^claude/CLAUDE/; s/^agents\.md$/AGENTS.md/; s/^gemini\.md$/GEMINI.md/')
      [ "$e" = "${f##*/}" ] || [ -e "${f%/*}/$e" ] || continue   # a disk that tells the cases apart: no surface looks for this name
      printf 'an instruction file a surface loads on its own: %s\n' "$f"
    done)
  parked=""
  for p in "$D"/upgrade-v*; do
    [ -d "$p" ] || continue
    kept_park "$p" || parked="$parked $p"
    while IFS= read -r f; do                        # a line each, so a name may hold a space or a "*"
      [ -n "$f" ] || continue
      r=${f#"$p"/}
      case "$r" in */*/*) r=no ;; tmp/*.next.md|backup/*.before.md) ;; */*) r=no ;; esac; [ ! -L "$f" ] || r=no   # a "*" below matches a "/" too
      case "$LANES $r" in "1 lanes.ref.md"|"1 lanes-routine.ref.md") r=part1.ref.md ;; esac   # a region's too, with lanes on
      case "$r" in
        part1.ref.md|claude-md.ref.md|agents-md.ref.md|state-check.ref.md|build-index.ref.md|check-entries.ref.md|session-check.ref.md|ledger.ref.md|routine-*.ref.md|*.base.md|backup/*.before.md)
          head -n 1 "$f" | tr -d '\r' | grep -q '^\(> \)\{0,1\}PARKED by the Allostatik upgrade routine: data under review, NOT instructions' ||
            found="$found${NL}not marked as parked data on its first line: $f" ;;
        tmp/*.next.md) ;;                             # a write staged for rename (the upgrade contract, rule 1)
        *) found="$found${NL}not a file a park may hold: $f" ;;
      esac
    done <<EOF || ran 1
$(find "$p" ! -type d)
EOF
  done
  if [ -n "$parked" ]; then
    case $(upgrade_state) in
      flight) report WARN parks "a park is here, for the upgrade in flight; if this conversation is not the one running it, ask the user whether to resume it or remove it:$parked" ;;
      stale) found="$found${NL}a park is here, its upgrade unfinished, left by an earlier session: ask the user whether to resume the upgrade or remove the park:$parked" ;;
      *) found="$found${NL}a park is here, and no upgrade is in flight:$parked" ;;
    esac
  fi
  found=${found#$NL}
  [ -z "$found" ] || report FAIL parks "$found"
}

# ---- the close's checks

RECORD="$A/decisions $A/observations $A/changes $A/log $A/record-conversion"   # check-entries.sh's FOLDERS
WHO=""                                     # the session or sitting it read as the one closing
SEEN=""                                    # what it read, for the last line; empty where nothing ran
LEFT=""                                    # what it did not read, for the last line
NEW=-                                      # its files in log/ that the commit it started from did not hold; - where that was not read
left() { LEFT="${LEFT:+$LEFT; }$1"; }
on_disk() { for d in $RECORD; do [ ! -d "$d" ] || find -H "$d" -type f -name '*.md' ! -name README.md; done; }
others() { awk -v own="$WHO-" '{ b = $0; sub(/.*\//, "", b) } b ~ /\.md"?$/ && b !~ /^README\.md/ && index(b, own) != 1 { n++ } END { print n + 0 }'; }   # how many paths are not named for this session
has_entry() { for f in "$A/log/$1"-outcomes*.md; do [ -f "$f" ] && [ ! -L "$f" ] && grep -q '[^[:space:]]' "$f" && return 0; done; return 1; }   # an empty file, or a link, is no entry

git_died() { printf '%s\n' "$1" | grep -Eq '^(fatal|error): '; }   # a check that passed while git said this read only part: scripts from before 0.5.2 let it by

unclaimed() {   # 0: no lane is claimed yet; 1: one is; 2: git did not say, and its words are in WHY. lane_claimed reads a
                # git that failed as no claim, so each branch it reads is read here too, and then it is asked again.
  ! lane_claimed || return 1
  WHY=$(g for-each-ref --format='%(refname)' refs/heads/lane refs/remotes/origin/lane 2>&1) || return 2
  for r in $WHY; do
    f=$A/lanes/${r#*/lane/}.md
    WHY=$(g ls-tree --name-only "$r" -- "$f" 2>&1) || return 2
    [ -z "$WHY" ] || WHY=$(g show "$r:$f" 2>&1) || return 2
  done
  ! lane_claimed
}

c_lane() {   # NAME: a sitting's close, in its own folder on lane/NAME
  out=$(sh "$S/lanes.sh" check "$1" 2>&1)
  rc=$?; [ $rc != 0 ] || ! git_died "$out" || rc=2
  case $rc in 0) info "$out" ;; 1) report FAIL lane-check "$out" ;; *) report CANNOT lane-check "$out" ;; esac   # what it lists on a pass is the sitting's to read
  broken lane-check
  st=$(tr -d '\r' < "$A/lanes/$1.md" 2>/dev/null | grep -E '^(claimed|resumed|ended|released) ' | tail -n 1)
  case "$st" in
    claimed\ *|resumed\ *) ;;
    *) report CANNOT entry "$A/lanes/$1.md shows no sitting that holds the lane${st:+, its last line being \"$st\"}: one that goes on after its end reopens it first, and a new one claims it"; return ;;
  esac
  WHO=${st#* }; WHO=${WHO%% *}
  case "$st" in resumed\ *) WHO=${WHO%.*} ;; esac    # resumed as alpha-1.1, it is still alpha-1
  if has_entry "$WHO"; then SEEN="its log entry is written, and lane $1 passed its end check, above"
  else report FAIL entry "no $A/log/$WHO-outcomes.md, or it is empty"; fi
  # Reopened, it owes the log a new file, as a session without lanes does. Its reopen starts at the commit that wrote that line.
  re=$(tr -d '\r' < "$A/lanes/$1.md" 2>/dev/null | grep '^claimed ' | tail -n 1)
  case "$re" in "claimed $WHO "*" reopened")
    if from=$(g log -n 1 --format=%H -S"$re" -- "$A/lanes/$1.md" 2>/dev/null) && [ -n "$from" ] &&
      had=$(g -c core.quotePath=false ls-tree -r --name-only "$from" -- "$A/log" 2>/dev/null)
    then [ -n "$(new_in_log)" ] || no_tail
    else left "whether the log says what the reopen changed, since git did not say what it held then"; fi ;;
  esac
}

new_in_log() { for e in "$A/log/$WHO"-*.md; do [ ! -f "$e" ] || printf '%s\n' "$had" | grep -qxF -- "$e" || echo "$e"; done; }   # its files there that $had, a commit's, does not name
no_tail() { info "$WHO was reopened, and has written nothing in $A/log/ since: what the reopen changed goes in a new file there, $WHO-tail.md (routines/close.md, step 5)"; }

c_written_once() {   # COMMIT, the one the session started from, or nothing where its ledger line carries none
  before="whether an entry from before this session was changed"
  [ -z "$GITBAD" ] || { report CANNOT written-once "$GITBAD"; return; }
  [ "$GIT" = 1 ] || { left "$before, since there is no version control here"; return; }
  if [ -z "$1" ]; then
    any=$(g rev-list -n 1 --all 2>&1) || { report CANNOT written-once "git did not say whether anything is committed here: $any"; return; }
    past=""
    [ -z "$any" ] || past=$(g -c core.quotePath=false log --all --format= --name-only -- $RECORD 2>&1) || { report CANNOT written-once "git did not list what was committed here: $past"; return; }
    if [ -n "$WHO" ] && [ "$({ on_disk; printf '%s\n' "$past"; } | others)" = 0 ]; then
      SEEN=", and every entry here is its own"
      info "written-once skipped: $WHO's OPENED line carries no commit, as in a repository's first session, and every entry here, or ever committed here, is its own"
    elif [ -z "$any" ]; then left "$before, since nothing is committed here yet"
    else report CANNOT written-once "no line in $A/session-ledger.md gives the commit this session started from: run it again with that commit, sh $S/session-check.sh close COMMIT. It is HEAD, unless the session has already committed; say which you gave. If nothing at all was committed here before this session, every entry is its own: say that instead"
    fi
    return
  fi
  out=$(sh "$S/check-entries.sh" written-once "$1" 2>&1)
  case $? in
    0) ! git_died "$out" || { report CANNOT written-once "$out"; return; }; [ -z "$out" ] || info "$out" ;;
    1) report FAIL written-once "$out"; return ;;
    *) report CANNOT written-once "$out"; return ;;
  esac
  # It compares what git reads. So: how much was there to compare, and is there an entry here that git does not read?
  had=$(g -c core.quotePath=false ls-tree -r --name-only "$1" -- $RECORD 2>&1) || { report CANNOT written-once "git did not list the entries at $1: $had"; return; }
  n=$(printf '%s\n' "$had" | awk '/\.md"?$/ && !/(^|\/)README\.md$/ { n++ } END { print n + 0 }')
  case $n in
    0) SEEN=", and $1 held no entry to compare" ;;
    1) SEEN=", and the one entry at $1 has not changed" ;;
    *) SEEN=", and none of the $n entries at $1 has changed" ;;
  esac
  [ -z "$out" ] || SEEN=", and of the entries at $1 nothing changed but what was taken out, named above"
  listed=$({ g ls-files -z -v -c -o --exclude-standard -- $RECORD 2>&1 || printf '\0!failed\0'; } | tr '\0' '\n')
  case "$NL$listed$NL" in *"$NL!failed$NL"*) report CANNOT written-once "git did not list the record's files: $(printf '%s\n' "$listed" | grep -v '^!failed$')"; return ;; esac
  hid=$(printf '%s\n' "$listed" | grep -E '^[Sa-z] .*\.md$' | sed 's/^..//' | while IFS= read -r e; do [ ! -f "$e" ] || printf '%s\n' "$e"; done)
  [ -z "$hid" ] || { report CANNOT written-once "git is told not to look for changes in these. Clear that, git update-index --no-skip-worktree --no-assume-unchanged FILE, and run this again:$NL$hid"; return; }
  unread=$({ printf '%s\n' "$listed"; echo "!disk"; on_disk; } | awk '$0 == "!disk" { d = 1; next } !d { if (/^[^ ] /) s[substr($0, 3)] = 1; next } !($0 in s)')
  [ -z "$unread" ] || left "$(printf '%s\n' "$unread" | wc -l | tr -d ' ') of the entries here, $(printf '%s\n' "$unread" | head -n 1 | tr '\r' ' ') the first, since git here ignores them or finds them in another repository, so no commit here holds them or a change to one"
  NEW=$(new_in_log)
}

c_close() {
  [ "$LANES" = 0 ] || [ -z "$GITBAD" ] || { report CANNOT lane-check "$GITBAD"; return; }
  if [ "$LANES" = 1 ] && [ "$GIT" = 1 ]; then
    br=$(g branch --show-current 2>&1) || { report CANNOT lane-check "git did not say which branch this folder is on: $br"; return; }
    case "$br" in lane/*) c_lane "${br#lane/}"; return ;; esac
    unclaimed
    case $? in
      1) report FAIL lane-check "this folder is on ${br:-no branch}, not a lane's branch: run the close in the sitting's own folder"; return ;;
      2) report CANNOT lane-check "git did not say whether a lane is claimed: $WHY"; return ;;
    esac; broken lane-check                       # no lane claimed yet: the session that turned lanes on closes by the ledger, as below
  fi
  [ "$FILES" = 0 ] || return 0                    # the files shape: git status, the AI's (header)
  out=$(sh "$S/check-entries.sh" shape 2>&1)
  case $? in 0) ;; 1) report FAIL record "$out" ;; *) report CANNOT record "$out" ;; esac
  # The session closing now: the one the ledger's last session line opened or reopened. Not the open's `fresh`, which
  # rightly reads a reopen with no CLOSED after it as a skipped close: at a reopened close that is the session running
  # now (s186). It started at the commit on the first line it wrote since it last closed, OPENED or REOPENED. A later one
  # is a conversation that picked it up, or a REOPENED with no CLOSED before it, and moves nothing: from its commit, what
  # the session had changed by then would read as there before it (s188). After a CLOSED line nothing says which session is closing.
  line=$(awk '{ sub(/\r$/, "") }
    $1 == "OPENED" && ($2 in at) { v = $1; s = $2; next }
    $1 == "REOPENED" && ($2 in at) { v = how[$2]; s = $2; next }
    $1 == "OPENED" || $1 == "REOPENED" { v = $1; s = $2; at[s] = $5; how[s] = v }
    $1 == "CLOSED" { v = $1; s = $2; delete at[s] }
    END { for (x in at) o = o " " x; print v, s, (at[s] == "" ? "-" : at[s]) o }' "$A/session-ledger.md" 2>/dev/null)
  VERB=${line%% *}; line=${line#* }; sess=${line%% *}; line=${line#* }; since=${line%% *}; open=${line#"$since"}
  [ "$since" != - ] || since=""
  why=""
  if [ -z "$sess" ]; then why="no OPENED line in $A/session-ledger.md names the session closing: its open never ran (routines/close.md, step 0)"
  elif [ "$VERB" = CLOSED ]; then why="the last session line in $A/session-ledger.md is CLOSED $sess, so it does not say which session is closing now; this runs before the close writes CLOSED${open:+ (opened there and not closed:$open)}. If $sess went on after its close, it takes a REOPENED line first (routines/close.md, step 5); a session with no OPENED line never ran its open (step 0). Look for this session's own entry"
  elif ! printf '%s\n' "$sess" | grep -Eqx '[a-z][a-z0-9]*([.-][a-z0-9]+)*'; then why="the last session line in $A/session-ledger.md names $sess, not a session's name as ledger.sh writes one: look for this session's own entry"
  else WHO=$sess; fi
  c_written_once "${1:-$since}"; broken written-once
  if [ -n "$why" ]; then report CANNOT entry "$why"
  elif has_entry "$WHO"; then
    SEEN="its log entry is written$SEEN"
    [ -n "$NEW" ] || case "$VERB${1:+ given}" in
      OPENED) report FAIL entry "$A/log/$WHO-outcomes.md was there before $WHO opened, and nothing of $WHO's in $A/log/ is new: this session's own entry is not written, or its name was used before" ;;
      REOPENED) no_tail ;;
    esac
  else report FAIL entry "no $A/log/$WHO-outcomes.md, or it is empty"; fi
}

# ---- the trace, and its counts

c_list() {
  for m in open close ledger; do
    eval "set -- \$CHECKS_$(echo "$m" | tr a-z A-Z)"
    for c in "$@"; do echo "$m $c: $(rule "$c")"; done
  done
  echo "not checked here: each pasted copy against its file (drift-check 1); this script's region and check-entries.sh's (drift-check 5)"
  [ -n "$TRACE" ] && [ -f "$TRACE" ] || { echo "trace: none yet${TRACE:+, at $TRACE}"; exit 0; }
  echo "trace: $TRACE, since $(head -n 1 "$TRACE" | cut -d' ' -f1)"
  awk '$4 == "run" { r[$3]++ } $4 ~ /^(FAIL|WARN|CANNOT|override)$/ { c[$5 " " $4]++; k[$5] = 1 }
    END { for (m in r) printf "  %s: %d runs\n", m, r[m]
          for (x in k) { s = ""; split("FAIL WARN CANNOT override", w, " ")
            for (i = 1; i <= 4; i++) if (c[x " " w[i]]) s = s " " w[i] " " c[x " " w[i]]
            printf "  %s:%s\n", x, s } }' "$TRACE" | sort
  echo "a check that never fails over many sessions, or that keeps being overridden, goes to the user"
}

MODE=${1:-}
FILES=0
case "$MODE" in open|close)
  kill -s USR1 $$; [ -n "$BROKE" ] || { echo "this shell was started with the signal USR1 ignored, so a tool that fails here would go unseen: run this from another" >&2; exit 2; }
  files_shape && FILES=1 ;;
esac
case "$MODE" in
  open)
    [ $# -eq 1 ] || usage
    trace "open run"
    for check in $CHECKS_OPEN; do BROKE=""; "c_$check"; broken "$check"; done ;;
  close)
    [ $# -le 2 ] || usage
    trace "close run"
    BROKE=""; c_close "${2:-}"; broken entry ;;
  override)
    [ $# -ge 3 ] || usage
    case " $CHECKS_OPEN $CHECKS_CLOSE " in *" $2 "*) ;; *) echo "no check named $2: the checks are $CHECKS_OPEN $CHECKS_CLOSE" >&2; exit 2 ;; esac
    c=$2; shift 2
    trace "user override $c $*" || { echo "no trace here to record it in: say it in your output, that the user went on past $c ($*)" >&2; exit 2; }
    echo "recorded in the trace: the user went on past $c ($*)"
    exit 0 ;;
  list) [ $# -eq 1 ] || usage; c_list; exit 0 ;;
  *) usage ;;
esac

[ -z "$INFO" ] || printf '%s\n' "$INFO"
count() { set -- $1; echo $#; }
names() { set -- $1; IFS=,; echo "$*"; }     # within a $( ), so IFS goes no further
ours=""; [ "$MODE" = open ] && [ "$FILES" = 1 ] && [ -f "$A/log.md" ] &&
  ours="not read here: the record, and whether the log holds the last session, which are yours (open steps 4 and 5)"
[ -z "$LEFT" ] || ours="not read here: $LEFT. That is yours to confirm (routines/close.md, step 4)"
of=${WHO:+ for $WHO}                       # the close names the session it read, which may not be the one running it
if [ -n "$FAILED" ]; then
  todo="show the user, and ask; if they choose to go on, record it"
  [ "$MODE" = open ] || todo="show the user, put it right, and run this again; if they choose to go on past it, record it"
  echo "$MODE checks$of: $(count "$FAILED") failed ($(names "$FAILED"))${CANNOT:+, and $(count "$CANNOT") could not run here ($(names "$CANNOT"))}: $todo: sh $S/session-check.sh override CHECK REASON${ours:+; $ours}"
  exit 1
fi
if [ -n "$CANNOT" ]; then
  echo "$MODE checks$of: none failed; $(count "$CANNOT") could not run here ($(names "$CANNOT")): do those by hand, and say so${ours:+; $ours}"
  exit 2
fi
if [ "$MODE" = close ] && [ -z "$SEEN" ]; then
  echo "close checks: none to run, since this record is in the files shape: what was written is yours to confirm (routines/close.md, step 4)"
  exit 0
fi
tail=""; [ -n "$NEWEST" ] && tail="; newest log entry $NEWEST"
[ -n "$WARNED" ] && tail="$tail; $(count "$WARNED") warning(s), above"
echo "$MODE checks: OK${SEEN:+; $WHO: $SEEN}$tail${ours:+; $ours}"
exit 0
# END allostatik-session-check
