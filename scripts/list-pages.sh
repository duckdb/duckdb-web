#!/usr/bin/env bash
# list-pages.sh <docs dir>
#
# List every page of a docs folder with its title and its headings, and the
# anchor of each heading.
#
#   list-pages.sh docs/2.0
#   list-pages.sh /abs/path/to/a/worktree/docs/2.0
#
# Output (contract; tab-separated, with a header line):
#   page     path of the page: relative to the duckdb-web repo for a relative
#            <docs dir>, absolute for an absolute <docs dir>
#   title    the front-matter title, or "-"
#   level    0 for the page itself, 1-6 for a heading
#   heading  heading text as written (Markdown kept, an explicit {#id}
#            removed), or "-" on level 0
#   anchor   anchor of the heading (see below), or "-" on level 0
# <docs dir> may also be a single .md page, which is then the only page listed
# (check-links.sh uses this for link targets outside docs/<version>).
# Pages are sorted by path; headings are in page order. Every page has a
# level-0 line, also a page without headings.
#
# Headings are ATX headings ("## Text", closing #'s removed) outside front
# matter, outside ``` and ~~~ code blocks and outside HTML comments <!-- -->
# (html-comments.awk), which the site does not render. Setext headings (text underlined
# with === or ---) are not listed.
#
# The anchor of a heading is the id kramdown gives it (kramdown 2.6.1 with
# kramdown-parser-gfm 1.1.0, the versions duckdb-web pins):
#   - the id of a block IAL (kramdown-ial.awk) directly below the heading,
#     or else of a block IAL before it that applies to the next block;
#   - or else an explicit id at the end of the heading line: a space, then
#     {#id} with id a letter followed by letters, digits, _, : or -, then only
#     spaces; closing #'s may come before it ("## Text ## {#id}"). Any other
#     {...} in the heading ({#id .class}, {: #id}, {#1id}, text{#id}) is
#     part of the heading text;
#   - or else the anchor generated from the heading text (heading-anchor.awk),
#     with -1, -2, ... for a repeat. Headings with an id from an IAL or {#id}
#     do not count as repeats.
# Other ids on a page (HTML id=, block IALs on other blocks, span IALs) are
# not listed: check-links.sh collects them.
#
# All pages are read in one awk run, with the functions of heading-anchor.awk
# html-comments.awk and kramdown-ial.awk (as
# check-links.sh).
#
# Exit status: 0 on success; 1 on usage errors or a missing folder.
#
# Environment:
#   DUCKDB_WEB     duckdb-web checkout (default: the parent of scripts/)

set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ $# -eq 1 ] || die "usage: $(basename "$0") <docs dir>   (e.g. docs/2.0)"
DIR_ARG="$1"

SCRIPTS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DUCKDB_WEB="${DUCKDB_WEB:-$(dirname "$SCRIPTS")}"
# absolute, so it stays valid after a cd and in the scripts called from here
[ ! -d "$DUCKDB_WEB" ] || DUCKDB_WEB="$(cd "$DUCKDB_WEB" && pwd)"

case "$DIR_ARG" in
  /*) DIR="${DIR_ARG%/}"
      [ -d "$DIR" ] || [ -f "$DIR" ] || die "no such docs folder: $DIR" ;;
  *)  D="${DIR_ARG#./}"; D="${D#duckdb-web/}"; DIR="${D%/}"
      [ -d "$DUCKDB_WEB/$DIR" ] || [ -f "$DUCKDB_WEB/$DIR" ] \
        || die "no such docs folder: $DUCKDB_WEB/$DIR"
      cd "$DUCKDB_WEB" ;;
esac

export LC_ALL=C

FILES=()
while IFS= read -r f; do
  FILES+=("$f")
done < <(find "$DIR" -type f -name '*.md' | sort)

printf 'page\ttitle\tlevel\theading\tanchor\n'

[ "${#FILES[@]}" -gt 0 ] || exit 0

# One awk run. Everything happens in BEGIN, reading each file with getline,
# so that empty files still get their level-0 line and awk never reads stdin.
# Anchors are computed after the page is read: a block IAL below a heading
# changes its anchor, and with it which later headings are repeats.
awk -v q="'" "$(cat "$SCRIPTS/heading-anchor.awk" "$SCRIPTS/html-comments.awk" "$SCRIPTS/kramdown-ial.awk")"'
BEGIN {
  for (i = 1; i < ARGC; i++) {
    f = ARGV[i]
    fm = 0; fence = 0; title = ""; nr = 0; n = 0
    prev = ""; pend = ""
    split("", hlevel); split("", htext); split("", hid)
    anchor_reset()
    html_comment_reset()
    while ((getline line < f) > 0) {
      nr++
      if (nr == 1 && line ~ /^---[ \t]*$/) { fm = 1; continue }
      if (fm) {
        if (line ~ /^---[ \t]*$/) { fm = 0; continue }
        if (line ~ /^title:/) {
          t = line; sub(/^title:[ \t]*/, "", t); sub(/[ \t]+$/, "", t)
          a = substr(t, 1, 1); z = substr(t, length(t), 1)
          if (length(t) >= 2 && a == z && (a == "\"" || a == q)) t = substr(t, 2, length(t) - 2)
          gsub(/\t/, " ", t); title = t
        }
        continue
      }
      # prev: kind of the last line that was not blank or a block IAL:
      # "" (none since a blank line), "h" (a heading) or "b" (another block)
      if (!html_in_comment && line ~ /^ ? ? ?(```|~~~)/) { fence = !fence; prev = "b"; pend = ""; continue }
      if (fence) continue
      line = html_strip(line)
      if (line ~ /^[ \t]*$/) { prev = ""; continue }
      if (ial_block(line)) {
        v = ial_id(line)
        if (v != "") {
          if (prev == "h") hid[n] = v
          else if (prev == "") pend = v
        }
        continue
      }
      if (line ~ /^#+[ \t]/) {
        match(line, /^#+/); level = RLENGTH
        if (level > 6) { prev = "b"; pend = ""; continue }
        h = substr(line, level + 1)
        sub(/^[ \t]+/, "", h); sub(/[ \t]+$/, "", h)
        id = ""
        if (match(h, /[ \t]\{#[A-Za-z][A-Za-z0-9_:-]*\}$/)) {
          id = substr(h, RSTART + 3, RLENGTH - 4); h = substr(h, 1, RSTART - 1)
        }
        sub(/[ \t]+#+[ \t]*$/, "", h); sub(/[ \t]+$/, "", h)
        gsub(/\t/, " ", h)
        n++; hlevel[n] = level; htext[n] = h; hid[n] = (pend != "" ? pend : id)
        pend = ""; prev = "h"
        continue
      }
      prev = "b"; pend = ""
    }
    close(f)
    tt = (title == "" ? "-" : title)
    print f "\t" tt "\t0\t-\t-"
    for (k = 1; k <= n; k++)
      print f "\t" tt "\t" hlevel[k] "\t" htext[k] "\t" (hid[k] != "" ? hid[k] : anchor_unique(htext[k]))
  }
  exit
}' "${FILES[@]}"
