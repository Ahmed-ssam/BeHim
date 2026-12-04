---
type: regex
target: {source: file, path: index.html}
match: contains
flags: i
---
<html[^>]*\slang=
