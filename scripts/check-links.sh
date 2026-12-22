#!/usr/bin/env bash
# check-links.sh [--all] <docs dir> [<page> ...]
#
# Check the internal links on docs pages: does the linked page exist, and
# does the linked anchor exist on it.
#
#   check-links.sh docs/2.0
#   check-links.sh docs/2.0 docs/2.0/configuration/secrets_manager.md
#   check-links.sh --all /abs/path/to/a/worktree/docs/2.0
#
# <docs dir> is a docs version folder (docs/<version>), relative to the
# duckdb-web checkout or absolute (e.g. in a branch worktree); its parent's
# parent is the repository root. Without <page> arguments every .md file in
# <docs dir> is checked; otherwise only the pages given, as paths relative to
# the repository root (or absolute, inside it).
#
# Links checked, outside front matter, ``` / ~~~ code blocks and HTML
# comments <!-- --> (html-comments.awk; the site does not render them):
#   anchor  [text](#anchor)                     an anchor on the same page
#   link    {% link <path> %} or {% link <path> %}#anchor, also inside HTML
#           (href="{% link <path> %}#anchor"): the anchor ends at a space, ),
#           ], ", < or >
# Anchors are looked up in the list-pages.sh output of the docs folder of the
# page that holds them, so they follow the same rule (heading-anchor.awk).
#
# Output (contract; tab-separated, with a header line), one line per link:
#   page    page that holds the link: relative to the repository root for a
#           relative <docs dir>, absolute for an absolute <docs dir>
#   line    line number
#   kind    anchor | link
#   target  linked path as written, or "-" for kind anchor
#   anchor  linked anchor, or "-"
#   status  ok         the page (and the anchor, if any) exists
#           no-anchor  the page exists, the anchor does not
#           no-page    the linked path does not exist
#           unchecked  a linked file under a _ folder (e.g. _includes/) or
#                      one that is not a .md page exists; its anchor cannot
#                      be looked up. Other linked .md pages outside
#                      docs/<version> are indexed like the docs pages.
# Only lines with a status other than ok are printed, unless --all is given.
# stderr gets one summary line with the count per status.
#
# Anchors are the headings' anchors (list-pages.sh: generated, or set with
# {#id} or a block IAL), HTML anchors (id="..." on any tag and name="..." on
# <a>, single or double quoted) and the ids of kramdown IALs on other blocks
# and on spans (kramdown-ial.awk), all outside front matter, code blocks and
# HTML comments.
#
# Known limits: links inside inline code, reference-style links, HTML
# <a href> with a plain URL instead of {% link %}, and external URLs are not
# checked. A block IAL whose id goes to no block (e.g. at the end of a page)
# still counts as an anchor.
#
# Exit status: 0 if no link has status no-anchor or no-page; 1 if any has;
# 2 on usage or setup errors.
#
# Environment:
#   DUCKDB_WEB     duckdb-web checkout (default: the parent of scripts/)

set -euo pipefail

die() { echo "error: $*" >&2; exit 2; }

ALL=0
if [ "${1:-}" = "--all" ]; then ALL=1; shift; fi

[ $# -ge 1 ] || die "usage: $(basename "$0") [--all] <docs dir> [<page> ...]   (e.g. docs/2.0)"
DIR_ARG="$1"; shift

SCRIPTS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DUCKDB_WEB="${DUCKDB_WEB:-$(dirname "$SCRIPTS")}"
# absolute, so it stays valid after a cd and in the scripts called from here
[ ! -d "$DUCKDB_WEB" ] || DUCKDB_WEB="$(cd "$DUCKDB_WEB" && pwd)"

case "$DIR_ARG" in
  /*)
    D="${DIR_ARG%/}"
    [[ "$D" =~ ^(.*)/(docs/[^/]+)$ ]] || die "docs folder must end in docs/<version>: $D"
    ROOT="${BASH_REMATCH[1]}"; REL="${BASH_REMATCH[2]}"; PREFIX="$ROOT/" ;;
  *)
    D="${DIR_ARG#./}"; D="${D#duckdb-web/}"; D="${D%/}"
    [[ "$D" =~ ^docs/[^/]+$ ]] || die "docs folder must look like docs/<version>: $D"
    ROOT="$DUCKDB_WEB"; REL="$D"; PREFIX="" ;;
esac
[ -d "$ROOT/$REL" ] || die "no such docs folder: $ROOT/$REL"
cd "$ROOT"

export LC_ALL=C
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

PAGES=()
if [ $# -gt 0 ]; then
  for p in "$@"; do
    p="${p#./}"; p="${p#duckdb-web/}"
    if [ -n "$PREFIX" ]; then p="${p#"$PREFIX"}"; fi
    case "$p" in /*) die "page outside the repository $ROOT: $p" ;; esac
    [ -f "$p" ] || die "no such page: $ROOT/$p"
    PAGES+=("$p")
  done
else
  while IFS= read -r f; do
    PAGES+=("$f")
  done < <(find "$REL" -type f -name '*.md' | sort)
fi

# 1. links: page, line, kind, target, anchor
: > "$TMP/links"
if [ "${#PAGES[@]}" -gt 0 ]; then
  awk -v OFS='\t' "$(cat "$SCRIPTS/html-comments.awk")"'
    FNR == 1 { fence = 0; fm = 0; html_comment_reset() }
    FNR == 1 && /^---[ \t]*$/ { fm = 1; next }
    fm { if (/^---[ \t]*$/) fm = 0; next }
    !html_in_comment && /^ ? ? ?(```|~~~)/ { fence = !fence; next }
    fence { next }
    {
      s = html_strip($0)
      while (1) {
        s1 = match(s, /[{]%[ \t]*link[ \t]+[^ \t%]+[ \t]*%[}](#[^] \t)"<>]*)?/); l1 = RLENGTH
        s2 = match(s, /[]][(]#[^ \t)]+[)]/); l2 = RLENGTH
        if (!s1 && !s2) break
        if (s1 && (!s2 || s1 < s2)) {
          m = substr(s, s1, l1)
          k = index(m, "%}")
          rest = substr(m, k + 2)
          a = (length(rest) > 1) ? substr(rest, 2) : "-"
          tg = substr(m, 1, k - 1)
          sub(/^[{]%[ \t]*link[ \t]+/, "", tg); sub(/[ \t]+$/, "", tg)
          print FILENAME, FNR, "link", tg, a
          s = substr(s, s1 + l1)
        } else {
          m = substr(s, s2, l2)
          print FILENAME, FNR, "anchor", "-", substr(m, 4, length(m) - 4)
          s = substr(s, s2 + l2)
        }
      }
    }' "${PAGES[@]}" > "$TMP/links"
fi

# 2. anchor index of every docs/<version> folder a checked page or a link
#    target lives in
{ printf '%s\n' "${PAGES[@]}"; cut -f4 "$TMP/links"; } \
  | sed -n 's#^\(docs/[^/][^/]*\)/.*#\1#p' | sort -u > "$TMP/folders"
: > "$TMP/index"
: > "$TMP/folder-pages"
while IFS= read -r d; do
  [ -d "$d" ] || continue
  DUCKDB_WEB="$ROOT" "$SCRIPTS/list-pages.sh" "$d" > "$TMP/pages" \
    || die "list-pages.sh failed for $d"
  tail -n +2 "$TMP/pages" >> "$TMP/index"
  find "$d" -type f -name '*.md' >> "$TMP/folder-pages"
done < "$TMP/folders"

# 2a. linked .md pages outside docs/<version> folders, each on its own
# (not under _includes/ and other _ folders: their anchors end up in the page
# that includes them, so they stay unchecked)
cut -f4 "$TMP/links" | grep -v -e '^docs/[^/][^/]*/' -e '^_' | grep '[.]md$' | sort -u > "$TMP/outside" || true
while IFS= read -r f; do
  [ -f "$f" ] || continue
  DUCKDB_WEB="$ROOT" "$SCRIPTS/list-pages.sh" "$f" > "$TMP/pages" \
    || die "list-pages.sh failed for $f"
  tail -n +2 "$TMP/pages" >> "$TMP/index"
  echo "$f" >> "$TMP/folder-pages"
done < "$TMP/outside"

# 2b. HTML anchors: id="..." on any tag and name="..." on <a> (e.g. the
#     generated Python API reference), and the ids of block and span IALs;
#     outside front matter, code blocks and HTML comments. A block IAL that
#     names a heading's anchor adds the same anchor again, which is harmless.
: > "$TMP/html"
if [ -s "$TMP/folder-pages" ]; then
  sort -u "$TMP/folder-pages" | tr '\n' '\0' | xargs -0 awk -v OFS='\t' -v q="'" "$(cat "$SCRIPTS/html-comments.awk" "$SCRIPTS/kramdown-ial.awk")"'
    FNR == 1 { fence = 0; fm = 0; html_comment_reset() }
    FNR == 1 && /^---[ \t]*$/ { fm = 1; next }
    fm { if (/^---[ \t]*$/) fm = 0; next }
    !html_in_comment && /^ ? ? ?(```|~~~)/ { fence = !fence; next }
    fence { next }
    {
      s = html_strip($0)
      if (ial_block(s)) { v = ial_id(s); if (v != "") print FILENAME, v; next }
      nv = split(ial_span_ids(s), ids, "\n")
      for (j = 1; j <= nv; j++) print FILENAME, ids[j]
      while (match(s, /<[A-Za-z][A-Za-z0-9-]*[^>]*>/)) {
        tag = substr(s, RSTART, RLENGTH); s = substr(s, RSTART + RLENGTH)
        isa = (tag ~ /^<[aA][ \t]/)
        t = tag
        while (match(t, /[ \t](id|name)=("[^"]*"|\047[^\047]*\047)/)) {
          attr = substr(t, RSTART + 1, RLENGTH - 1); t = substr(t, RSTART + RLENGTH)
          k = index(attr, "=")
          if (substr(attr, 1, k - 1) == "name" && !isa) continue
          v = substr(attr, k + 2, length(attr) - k - 2)
          if (v != "") print FILENAME, v
        }
      }
    }' > "$TMP/html"
fi

# 3. check
printf 'page\tline\tkind\ttarget\tanchor\tstatus\n'
awk -F'\t' -v OFS='\t' -v all="$ALL" -v prefix="$PREFIX" -v idxfile="$TMP/index" -v htmlfile="$TMP/html" '
  BEGIN {
    while ((getline l < idxfile) > 0) {
      split(l, c, "\t")
      pages[c[1]] = 1
      if (c[3] > 0) anch[c[1] SUBSEP c[5]] = 1
    }
    close(idxfile)
    while ((getline l < htmlfile) > 0) {
      split(l, c, "\t")
      anch[c[1] SUBSEP c[2]] = 1
    }
    close(htmlfile)
  }
  {
    t = ($3 == "anchor") ? $1 : $4
    if (t in pages) {
      st = ($5 == "-" || ((t SUBSEP $5) in anch)) ? "ok" : "no-anchor"
    } else if ((r = (getline x < t)) >= 0) {
      close(t)
      st = ($5 == "-") ? "ok" : "unchecked"
    } else {
      st = "no-page"
    }
    n++; cnt[st]++
    if (all || st != "ok") print prefix $1, $2, $3, $4, $5, st
  }
  END {
    printf "%d links checked: %d ok, %d no-anchor, %d no-page, %d unchecked\n", \
      n, cnt["ok"], cnt["no-anchor"], cnt["no-page"], cnt["unchecked"] > "/dev/stderr"
    exit (cnt["no-anchor"] + cnt["no-page"] > 0) ? 1 : 0
  }' "$TMP/links"
