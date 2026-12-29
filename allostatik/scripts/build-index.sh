#!/bin/sh
# BEGIN allostatik-build-index v0.6.0 sha256:f62b71ffcdec
# build-index.sh -- the record's index, built at the start of every session and never saved (D374).
#
# Why built and not saved: when every entry is its own file, a saved index goes stale the
# moment another lane merges an entry, and two lanes that both save it meet in one file. Built
# fresh from the entry files, it cannot be stale and nothing about it can conflict.
#
# Run from the project root:  sh allostatik/scripts/build-index.sh [ROOT]
# ROOT is the folder that holds the record, allostatik by default. It prints:
#   - one line per decision and observation file, "name · first sentence", with a flag when a
#     change file marks the entry amended, superseded, retired or corrected, flagged with the
#     latest such file's session (s150). Two such files on one date that differ print CLASH and
#     both, in a fixed order, for a person to settle: two lanes can each write one without seeing
#     the other, and the files cannot say which came first (s170).
#     An entry converted from the old files, named by its old
#     number (d034-, 034-), was edited in place before it became a file, so its own text can mark
#     it too: [AMENDED], [SUPERSEDED], [RETIRED], [CORRECTED] or [CLOSES], or [?revised] when its
#     prose says it was superseded, retired, reversed, replaced or is no longer so. Any other entry
#     was written once and never marks itself, so a flag in its text is a quote (s152).
#     A flag means the title alone is not safe to act on: read the entry first.
#     An empty file prints "name · [empty file]", as awk would otherwise skip it (s152), and a link
#     "name · [a link, not read]": it can point outside the project, and an entry is a file.
#     An entry whose latest status is archived or merged is left out: archiving takes it out of
#     what every session loads (s131, s148), and a line that holds only its name is still loaded.
#     Its file stays in its folder, and its change files say why (s171).
#   - then one line per entry with change files, "name:", counting each event (fired, held,
#     applied, cited, named, broken) in sessions, not files, with the sessions listed; for an old
#     observation still open, the session its number was first seen in, where its count
#     starts; and the latest status
#     (archived, merged, promoted, revived, ...) with its date. A session is a file's
#     "sitting:"; a file with none counts as its own (D387). Two different statuses on that same
#     date print CLASH, for a person to settle, because the files cannot say which came first.
#     An archived or merged entry has no line here either.
#   - last, when any entry was left out, one line counting them: "not listed: N archived, M merged".
#     An entry whose archived or merged status clashes with another on its date is not settled, so
#     it stays listed, CLASH and all.
# Names sort by their number as a number: d11 before d100, s99 before s146, personnel-3 before
# personnel-12. A CRLF checkout reads as LF (s152).
# Shell and awk only, so it runs in any project (D287).
# Exit: 0 with the index printed; 2 when ROOT is not here; 1 when a step of it failed, with a line
# on stderr, because an index cut short reads like a whole one (s170).

echo() { printf '%s\n' "$*"; }   # sh's own turns a \n in a file's text into a new line, which would read as this script's
r="${1:-allostatik}"
[ -d "$r" ] || { echo "no $r/ here: run this from the project root, or name the record's folder" >&2; exit 2; }
tab=$(printf '\t')
nl='
'
fail() { echo "build-index: a step failed, so this index is not whole. Do not read it as the record." >&2; exit 1; }

# One byte that is no text where this runs, an e-acute from an old editor in a UTF-8 shell say, stops macOS's awk and
# its sort. Such a record is read again by bytes, and only such a one: read so, a line's place, a letter's case and
# what 40 characters are can differ, and a record that reads here must keep the index it has (s188). Each call
# names its files: given a pipe, the second reading would find only what the first left.
awk() { if o=$(command awk "$@" 2>/dev/null); then echo "$o"; else LC_ALL=C command awk "$@"; fi; }   # whole or not at all: half a reading is never printed

# How a step is handed a folder's files. Adding each name to "$@" copies the whole list every time, and on a
# record of 1,900 change files that copying was nearly all of a 27-second build (s188). So the names are
# printed once, a line each, and cut at the line breaks once.
wanted() {   # FILE: one the step reads. With $whole, never a link nor an empty file: each has a line of its own
  case "$1" in */README.md) return 1 ;; esac
  [ -f "$1" ] || return 1
  [ -z "$whole" ] || { [ ! -L "$1" ] && [ -s "$1" ]; }
}
names() {   # FOLDER: a line each; 3 where a name holds a control character, a line break say, and no list of lines can carry it
  for f in "$1"/*.md; do
    wanted "$f" || continue
    case "$f" in *[[:cntrl:]]*) return 3 ;; esac
    printf '%s\n' "$f" || return 1
  done
}
on() {   # FOLDER STEP [whole]: runs STEP with the folder's files as its arguments
  dir=$1; step=$2; whole=${3:-}
  # The list is made on a line of its own, while names still expand. Written as set -f; set -- $(names ...) they
  # never do: every change file is missed, archived entries come back, and the exit is still 0 (s188).
  if l=$(names "$dir"); then IFS=$nl; set -f; set -- $l; set +f; unset IFS
  else
    [ $? = 3 ] || return 1
    set --; for f in "$dir"/*.md; do if wanted "$f"; then set -- "$@" "$f"; fi; done   # one at a time: slow, and any name goes whole
  fi
  "$step" "$@"
}
show() (   # $lines in order, without the three keys that order them. A pipe's exit says nothing of a program that died
           # inside it, so what comes out is held against what went in (s188: a sort fed by one that died gave half an index, exit 0)
  [ -n "$lines" ] || exit 0
  sorted=$(printf '%s\n' "$lines" | sort -t "$tab" -k1,1 -k2,2n -k3,3 2>/dev/null) ||
    sorted=$(printf '%s\n' "$lines" | LC_ALL=C sort -t "$tab" -k1,1 -k2,2n -k3,3) || exit 1   # by bytes, as awk above
  LC_ALL=C; export LC_ALL   # and the rest by bytes for everyone: a tab is one byte in every text, and in a Shift_JIS shell bash 5.2 can leave on the line it is told to take off
  [ ${#sorted} -eq ${#lines} ] || exit 1
  shown=$(printf '%s\n.\n' "$sorted" | cut -f4-) || exit 1
  case "$shown" in *"$nl.") printf '%s\n' "${shown%"$nl."}" ;; *) exit 1 ;; esac
)

settled() {   # "entry TAB archived" or "entry TAB merged into X": the latest dated status, no clash
  [ $# -gt 0 ] || return 0
  awk '
  function take() {
    if (e == "" || w !~ /^(archived|merged|promoted|revived|unused)$/) return
    if (!(e in top) || d > top[e]) { top[e] = d; st[e] = w; into[e] = i; clash[e] = 0 }
    else if (d == top[e] && w != st[e]) clash[e] = 1
  }
  FNR == 1 { take(); e = w = d = i = "" }
  { sub(/\r$/, "") }                                   # a CRLF checkout reads as LF (s152)
  /^entry: / { e = substr($0, 8) }
  /^what: / { w = substr($0, 7) }
  /^date: / { d = substr($0, 7) }
  /^into: / { i = substr($0, 7) }
  END {
    take()
    for (x in st) if (!clash[x] && st[x] == "archived") print x "\tarchived"
                  else if (!clash[x] && st[x] == "merged") print x "\tmerged into " into[x]
  }' "$@"
}
SETTLED=""
if [ -d "$r/changes" ]; then SETTLED=$(on "$r/changes" settled) || fail; fi
export SETTLED

marked() {    # "entry TAB AMENDED s150": the latest change file saying the entry is not safe to act on alone;
              # "entry TAB CLASH: A and B" when files of that one date differ, whatever their order
  [ $# -gt 0 ] || return 0
  awk '
  function take() {
    if (e == "" || w !~ /^(amended|superseded|retired|corrected)$/) return
    v = (s != "") ? s : d; m = toupper(w) ((v != "") ? " " v : "") ((i != "") ? " by " i : "")
    if (!(e in top) || d > top[e]) { top[e] = d; n[e] = 1; mk[e, 1] = m; return }
    if (d != top[e]) return
    for (k = 1; k <= n[e]; k++) if (mk[e, k] == m) return
    mk[e, ++n[e]] = m
  }
  FNR == 1 { take(); e = w = d = s = i = "" }
  { sub(/\r$/, "") }
  /^entry: / { e = substr($0, 8) }
  /^what: / { w = substr($0, 7) }
  /^date: / { d = substr($0, 7) }
  /^sitting: / { s = substr($0, 10) }
  /^into: / { i = substr($0, 7) }
  END {
    take()
    for (x in top) {
      for (a = 2; a <= n[x]; a++) for (b = a; b > 1 && mk[x, b] < mk[x, b - 1]; b--) { m = mk[x, b]; mk[x, b] = mk[x, b - 1]; mk[x, b - 1] = m }
      out = mk[x, 1]; for (k = 2; k <= n[x]; k++) out = out " and " mk[x, k]
      print x "\t" ((n[x] > 1) ? "CLASH: " : "") out
    }
  }' "$@"
}
MARKED=""
if [ -d "$r/changes" ]; then MARKED=$(on "$r/changes" marked) || fail; fi
export MARKED

entries() {   # of $kind, decisions or observations
  EMPTY=""; LINKS=""
  for f in "$r/$kind"/*.md; do
    [ -f "$f" ] || [ -L "$f" ] || continue
    case "$f" in */README.md) continue ;; esac
    b=${f##*/}
    if [ -L "$f" ]; then LINKS="$LINKS${b%.md}$nl"
    elif [ ! -s "$f" ]; then EMPTY="$EMPTY${b%.md}$nl"; fi   # awk never sees an empty file, so it is listed by name (s152)
  done
  export EMPTY LINKS
  on "$r/$kind" titles whole
}
titles() {
  [ $# -gt 0 ] || [ -n "$EMPTY$LINKS" ] || return 0
  [ $# -gt 0 ] || set -- /dev/null
  lines=$(awk '
  BEGIN { m = split(ENVIRON["SETTLED"], z, "\n"); for (j = 1; j <= m; j++) { k = index(z[j], "\t"); if (k) ST[substr(z[j], 1, k - 1)] = substr(z[j], k + 1) } }
  BEGIN { m = split(ENVIRON["MARKED"], z, "\n"); for (j = 1; j <= m; j++) { k = index(z[j], "\t"); if (k) MK[substr(z[j], 1, k - 1)] = substr(z[j], k + 1) } }
  function emit(   s, t, b, i, n, key) {
    if (stem in ST) return                             # archived or merged: left out, and counted at the end (s131, s171)
    s = first; t = ""; b = ""
    if (substr(s, 1, 1) == "|") {                       # a decision row: the first cell is its title
      s = substr(s, 2); sub(/^ /, "", s)
      i = index(s, " | ")
      if (i) { t = substr(s, 1, i - 1); b = substr(s, i + 3) } else { t = s; b = "" }
      sub(/[ |]+$/, "", b); sub(/^[ \t]+/, "", t); sub(/[ \t]+$/, "", t)
    } else if (match(s, /^[0-9]+\.[ \t]+/)) {          # a numbered observation
      t = bold_or_sentence(substr(s, RLENGTH + 1)); b = BODY
    } else if (match(s, /^[ \t]*\*\*\(Candidate\) #[0-9]+ — /)) {
      t = bold("**" substr(s, RLENGTH + 1))
      if (t != "") { t = "**(Candidate) " substr(t, 3); b = BODY } else { t = "**(Candidate) " substr(s, RLENGTH + 1); b = "" }
    } else {
      t = bold_or_sentence(s); b = BODY
    }
    b = b rest
    if (t == "") t = "**[no title on its first line]**"
    line(stem, t ((stem ~ /^d?[0-9][0-9][0-9]/) ? flag(b) : "") ((stem in MK) ? " **[" MK[stem] "]**" : ""))
  }
  function line(n, text,   key, num) {
    key = n; sub(/[0-9].*/, "", key)                   # what comes before the number: s, d, or a lane as personnel- (s152)
    num = substr(n, length(key) + 1); sub(/[^0-9].*/, "", num); if (num == "") num = 0
    printf "%s\t%s\t%s\t%s · %s\n", key, num, n, n, text
  }
  function bold(s,   pos, j, p, c) {                    # a bold title ends at the first ** before a space or the end
    BODY = ""
    if (substr(s, 1, 2) != "**") return ""
    pos = 3
    while ((j = index(substr(s, pos), "**")) > 0) {
      p = pos + j - 1; c = substr(s, p + 2, 1)
      if (c == "" || c == " " || c == "\t") { BODY = substr(s, p + 2); return substr(s, 1, p + 1) }
      pos = p + 1
    }
    j = index(substr(s, 3), "**")
    if (j) { BODY = substr(s, j + 4); return substr(s, 1, j + 3) }
    return ""
  }
  function bold_or_sentence(s,   t, pos, j, p, c) {   # else the first sentence: up to a full stop before a space or the end
    t = bold(s); if (t != "") return t
    pos = 1
    while ((j = index(substr(s, pos), ".")) > 0) {
      p = pos + j - 1; c = substr(s, p + 1, 1)
      if (c == "" || c == " " || c == "\t") { BODY = substr(s, p + 1); return substr(s, 1, p) }
      pos = p + 1
    }
    BODY = ""; return s
  }
  function flag(b,   k, w, x, s) {
    if (match(b, /\[(AMENDED|SUPERSEDED|RETIRED|CORRECTED|CLOSES)/)) {
      k = substr(b, RSTART + 1, RLENGTH - 1)
      w = substr(b, RSTART + RLENGTH, 40); x = index(w, "]"); if (x) w = substr(w, 1, x - 1)
      s = " " w " "
      if (match(s, /[^A-Za-z0-9_]s[0-9][0-9]?[0-9]?[^A-Za-z0-9_]/)) return " **[" k " " substr(s, RSTART + 1, RLENGTH - 2) "]**"
      if (match(w, /[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]/)) return " **[" k " " substr(w, RSTART, RLENGTH) "]**"
      return " **[" k "]**"
    }
    if (match(" " tolower(b) " ", /[^a-z0-9_](superseded|no longer|retired|reversed|obsolete|replaced by)[^a-z0-9_]/)) return " **[?revised]**"
    return ""
  }
  { sub(/\r$/, "") }
  FNR == 1 { if (stem != "") emit(); stem = FILENAME; sub(/.*\//, "", stem); sub(/\.md$/, "", stem); first = $0; rest = ""; next }
  { rest = rest "\n" $0 }
  END {
    if (stem != "") emit()
    m = split(ENVIRON["EMPTY"], z, "\n"); for (j = 1; j <= m; j++) if (z[j] != "" && !(z[j] in ST)) line(z[j], "**[empty file]**")
    m = split(ENVIRON["LINKS"], z, "\n"); for (j = 1; j <= m; j++) if (z[j] != "" && !(z[j] in ST)) line(z[j], "**[a link, not read]**")
  }
  ' "$@") || return 1
  show
}

echo "# Record index -- built from the entry files at this session's start, not saved"
for kind in decisions observations; do
  [ -d "$r/$kind" ] || continue
  echo; echo "## ${kind}"; echo
  entries || fail
done

changes() {
[ $# -gt 0 ] || return 0
echo; echo "## changes"; echo
lines=$(awk '
BEGIN { m = split(ENVIRON["SETTLED"], z, "\n"); for (j = 1; j <= m; j++) { k = index(z[j], "\t"); if (k) ST[substr(z[j], 1, k - 1)] = 1 } }
function pre(x,   k) { k = x; sub(/[0-9].*/, "", k); return k }
function num_of(x,   v) { v = x; sub(/^[^0-9]*/, "", v); sub(/[^0-9].*/, "", v); return v + 0 }
function lt(a, b) { return pre(a) < pre(b) || (pre(a) == pre(b) && num_of(a) < num_of(b)) }
function ins(l, x,   a, k, m, out, done) {   # x into a space-separated list, kept in session order
  m = split(l, a, " "); out = ""; done = 0
  for (k = 1; k <= m; k++) { if (!done && lt(x, a[k])) { out = out " " x; done = 1 }; out = out " " a[k] }
  if (!done) out = out " " x
  return substr(out, 2)
}
function take(   u) {
  if (e == "" || w == "") return
  seen[e] = 1
  if (w == "first-seen") { fs[e] = (s != "") ? s : d; return }
  if (w == "fired" || w == "held" || w == "applied" || w == "cited" || w == "named" || w == "broken") {
    u = (s != "") ? s : fn                    # one count per session; a file naming none is its own
    if (!((e, w, u) in met)) {
      met[e, w, u] = 1; n[e, w]++
      if (s != "") ls[e, w] = ((e, w) in ls) ? ins(ls[e, w], s) : s
    }
    return
  }
  if (w ~ /^(amended|superseded|retired|corrected|redacted)$/) return   # a flag on the entry line itself, not a status; redacted is neither
  if (!(e in top) || d > top[e]) { top[e] = d; st[e] = w; into[e] = i; also[e] = "" }
  else if (d == top[e] && w != st[e] && index(" " also[e] " ", " " w " ") == 0) also[e] = also[e] " " w
}
FNR == 1 { take(); e = w = d = i = s = ""; fn = FILENAME }
{ sub(/\r$/, "") }
/^entry: / { e = substr($0, 8) }
/^what: / { w = substr($0, 7) }
/^date: / { d = substr($0, 7) }
/^into: / { i = substr($0, 7) }
/^sitting: / { s = substr($0, 10) }
END {
  take()
  split("fired held applied cited named broken", ev, " ")
  for (x in seen) {
    if (x in ST) continue                     # archived or merged: no line here either (s171)
    out = ""
    for (k = 1; k <= 6; k++) if ((x, ev[k]) in n)
      out = out (out == "" ? "" : "; ") ev[k] " " n[x, ev[k]] "x" (((x, ev[k]) in ls) ? " (" ls[x, ev[k]] ")" : "")
    if (out != "" && (x in fs) && !(x in top)) out = "first seen " fs[x] "; " out   # where an open count starts
    if (x in top) {
      t = (also[x] != "") ? "CLASH: " st[x] " and" also[x] : st[x]
      t = t " (" top[x] ")"
      if (st[x] == "merged" && into[x] != "" && also[x] == "") t = t " into " into[x]
      out = out (out == "" ? "" : "; ") t
    }
    if (out == "") continue
    key = x; sub(/[0-9].*/, "", key); num = substr(x, length(key) + 1); sub(/[^0-9].*/, "", num); if (num == "") num = 0
    printf "%s\t%s\t%s\t%s: %s\n", key, num, x, x, out
  }
}' "$@") || return 1
show
}
on "$r/changes" changes || fail
counts=$(awk 'BEGIN { m = split(ENVIRON["SETTLED"], z, "\n"); for (j = 1; j <= m; j++) { if (z[j] ~ /\tarchived$/) a++; if (z[j] ~ /\tmerged into /) b++ }
  print (a + b) ? a + 0 " archived, " b + 0 " merged" : "none" }') || fail
if [ "$counts" != none ]; then
  echo; echo "not listed: $counts; their files are in decisions/ and observations/, and changes/ says why"
fi
# END allostatik-build-index
