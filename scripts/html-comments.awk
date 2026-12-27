# html-comments.awk
#
# awk function that removes HTML comments <!-- ... --> from Markdown lines,
# since the site does not render them: a heading, link or id inside a
# comment does not exist on the site. Not a script: list-pages.sh and
# check-links.sh prepend this file to their own awk program. Run awk with
# LC_ALL=C.
#
#   html_comment_reset()   start a new page (outside a comment)
#   html_strip(line)       line without the parts inside comments; a comment
#                          can span lines: html_in_comment is 1 after a line
#                          that opens a comment without closing it
#
# Callers handle ``` / ~~~ fences themselves, and only outside a comment
# (html_in_comment == 0): inside a fence <!-- is text, and inside a comment a
# fence line is part of the comment.
#
# Known limit: <!-- inside inline code (`<!--`) is taken as a comment.

function html_comment_reset() { html_in_comment = 0 }

function html_strip(s,   out, i) {
  out = ""
  while (s != "") {
    if (html_in_comment) {
      i = index(s, "-->")
      if (!i) return out
      html_in_comment = 0
      s = substr(s, i + 3)
    } else {
      i = index(s, "<!--")
      if (!i) return out s
      out = out substr(s, 1, i - 1)
      html_in_comment = 1
      s = substr(s, i + 4)
    }
  }
  return out
}
