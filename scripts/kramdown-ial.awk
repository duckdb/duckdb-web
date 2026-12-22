# kramdown-ial.awk
#
# awk functions for kramdown inline attribute lists (IALs), which give an
# element an id: {: #id}, {:#id}, {: .class #id}, {: id="id"}. Not a script:
# list-pages.sh and check-links.sh prepend this file to their own awk
# program. Run awk with LC_ALL=C.
#
#   ial_block(line)     1 if the line is a block IAL: only {: ...} on the
#                       line, at most 3 spaces of indent; 0 otherwise. An
#                       attribute list definition {:name: ...} is not one.
#   ial_id(ial)         the id an IAL sets: the last #id or id="..." (or
#                       id='...') in it, or "" when it sets none. A #id
#                       starts with a letter, followed by letters, digits,
#                       _, : or - ("#e.f" is id e and class f); kramdown
#                       ignores "#9x" and "#_x". An id="..." value is taken
#                       as written, spaces included.
#   ial_span_ids(line)  the ids of the span IALs on a line, separated by
#                       newlines: {: ...} directly after a span (*...*,
#                       _..._, `...` or a [link](...)), outside inline code
#
# How kramdown applies them (kramdown 2.6.1 with kramdown-parser-gfm 1.1.0,
# the versions duckdb-web pins): a block IAL directly below a block (no
# blank line between) applies to that block; any other block IAL applies to
# the next block, also across blank lines. Callers decide which block that
# is. A block IAL before a heading wins over the heading's own {#id}. A span
# IAL after plain text is ignored, by kramdown and here.

function ial_block(s) {
  return (s ~ /^ ? ? ?\{:[^}]*\}[ \t]*$/ && s !~ /^ ? ? ?\{:[A-Za-z][A-Za-z0-9_-]*:/)
}

function ial_id(s,   t, m, v) {
  v = ""
  t = s
  sub(/^[ \t]*\{:/, "", t); sub(/\}[ \t]*$/, "", t)
  while (match(t, /(^|[ \t])(#[A-Za-z][A-Za-z0-9_:-]*|id="[^"]*"|id=\047[^\047]*\047)/)) {
    m = substr(t, RSTART, RLENGTH); t = substr(t, RSTART + RLENGTH)
    sub(/^[ \t]/, "", m)
    if (m ~ /^#/) v = substr(m, 2)
    else v = substr(m, 5, length(m) - 5)
  }
  return v
}

# s with every inline code span (a run of backticks up to the next run of
# the same length) replaced by `c`: its content is not searched, and an IAL
# directly after it still follows a backtick. A run without a closing run
# is text.
function ial_code_spans(s,   out, run, rest) {
  out = ""
  while (match(s, /`+/)) {
    out = out substr(s, 1, RSTART - 1)
    run = substr(s, RSTART, RLENGTH)
    s = substr(s, RSTART + RLENGTH)
    rest = s
    while (match(rest, /`+/) && RLENGTH != length(run)) rest = substr(rest, RSTART + RLENGTH)
    if (match(rest, /`+/)) {
      out = out "`c`"
      s = substr(rest, RSTART + RLENGTH)
    } else {
      out = out run
    }
  }
  return out s
}

function ial_span_ids(s,   out, before, seg, c, v) {
  out = ""; before = ""
  s = ial_code_spans(s)
  while (match(s, /\{:[^}]*\}/)) {
    before = before substr(s, 1, RSTART - 1)
    seg = substr(s, RSTART, RLENGTH)
    s = substr(s, RSTART + RLENGTH)
    c = substr(before, length(before), 1)
    if (c ~ /[*_`)]/) {
      v = ial_id(seg)
      if (v != "") out = out (out == "" ? "" : "\n") v
    }
    before = before seg
  }
  return out
}
