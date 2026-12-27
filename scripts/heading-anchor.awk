# heading-anchor.awk
#
# awk functions that turn Markdown heading texts into the anchors the docs
# site gives them. Not a script: list-pages.sh prepends this file to its own
# awk program. Run awk with LC_ALL=C.
#
#   anchor(text)          anchor of one heading text
#   anchor_unique(text)   anchor, with -1, -2, ... appended for an anchor seen
#                         before since the last anchor_reset()
#   anchor_reset()        start a new page
#
# Rule (kramdown with input GFM, as configured in _config.yml):
#   1. remove Liquid tags {% ... %}, keep the text of links [text](url),
#      remove HTML tags, backticks and *
#   2. lower-case
#   3. drop every character except letters, digits, _, - and space, as
#      kramdown-parser-gfm does (it keeps only word characters, - and space):
#      non-ASCII punctuation and symbols such as “ ” – — … ⇒ ⟨ ⟩ × are
#      dropped too; the ranges are listed in anchor() below
#   4. replace each space by -
#
# Known limits: non-ASCII letters are kept but not lower-cased (the site
# lower-cases them); non-ASCII symbols outside the ranges in anchor() (e.g.
# Letterlike Symbols, punctuation of other scripts) are kept (the site drops
# them); _emphasis_ is not handled. Explicit ids ({#id}, IALs) are handled
# by list-pages.sh, not here.

function anchor_strip_links(t,   out, s, k) {
  out = ""
  while (match(t, /\[[^]]*\]\([^)]*\)/)) {
    s = substr(t, RSTART, RLENGTH)
    k = index(s, "]")
    out = out substr(t, 1, RSTART - 1) substr(s, 2, k - 2)
    t = substr(t, RSTART + RLENGTH)
  }
  return out t
}

function anchor(text,   t, out, i, c) {
  t = text
  gsub(/[{]%[^%]*%[}]/, "", t)
  t = anchor_strip_links(t)
  gsub(/<[^>]*>/, "", t)
  gsub(/[`*]/, "", t)
  sub(/^[ \t]+/, "", t); sub(/[ \t]+$/, "", t)
  t = tolower(t)
  # Non-ASCII punctuation and symbols: the site (kramdown-parser-gfm) drops
  # every character that is not a word character (letter, mark, digit, _),
  # - or space. Dropped here, by UTF-8 byte pattern:
  #   U+0080-U+00BF except ª µ º, and × ÷        (Latin-1 punctuation, signs)
  #   U+2000-U+206F except ‿ ⁀ ⁔                 (General Punctuation)
  #   U+2070-U+208F except ⁱ ⁿ                   (super- and subscript digits, signs)
  #   U+20A0-U+20CF                              (Currency Symbols)
  #   U+2190-U+2BFF except U+24B6-U+24E9 ⓐ..ⓩ    (arrows, math operators,
  #       technical symbols such as ⟨ ⟩, box drawing, shapes, dingbats)
  # Kept although the site drops them: the symbols among U+2100-U+218F
  # (Letterlike Symbols, Number Forms) and outside these ranges.
  gsub(/\302[\200-\251\253-\264\266-\271\273-\277]/, "", t)
  gsub(/\303[\227\267]/, "", t)
  gsub(/\342\200[\200-\276]/, "", t)
  gsub(/\342\201[\201-\223\225-\260\262-\276]/, "", t)
  gsub(/\342\202[\200-\217\240-\277]/, "", t)
  gsub(/\342\203[\200-\217]/, "", t)
  gsub(/\342\206[\220-\277]/, "", t)
  gsub(/\342[\207-\221][\200-\277]/, "", t)
  gsub(/\342\222[\200-\265]/, "", t)
  gsub(/\342\223[\252-\277]/, "", t)
  gsub(/\342[\224-\257][\200-\277]/, "", t)
  out = ""
  for (i = 1; i <= length(t); i++) {
    c = substr(t, i, 1)
    if (c ~ /[a-z0-9_ -]/ || c > "\177") out = out c
  }
  gsub(/ /, "-", out)
  return out
}

function anchor_reset() { split("", anchor_seen) }

function anchor_unique(text,   a, n) {
  a = anchor(text)
  n = anchor_seen[a]++
  return (n ? a "-" n : a)
}
