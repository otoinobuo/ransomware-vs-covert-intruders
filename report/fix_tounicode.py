#!/usr/bin/env python3
"""Correct the text layer of a PDF built by build_pdf.sh or build_pdf_1col.sh.

Times New Roman uses one glyph for the semicolon (U+003B) and the Greek question mark (U+037E).
xdvipdfmx writes the second code point into the ToUnicode maps, so text copied or extracted from
the PDF has U+037E wherever the page shows a semicolon. This script rewrites that one entry in
each ToUnicode map to U+003B. Page content streams are not touched; the pages look the same.

Usage: fix_tounicode.py FILE.pdf   (rewrites the file in place; needs pikepdf)"""
import re
import sys

import pikepdf

path = sys.argv[1]
pat = re.compile(rb"^(<[0-9A-Fa-f]{4}>) <037[eE]>$", re.M)
pdf = pikepdf.open(path, allow_overwriting_input=True)
maps = fixed = 0
for obj in pdf.objects:
    if not isinstance(obj, pikepdf.Stream):
        continue
    try:
        data = obj.read_bytes()
    except Exception:
        continue
    if b"beginbfchar" not in data and b"beginbfrange" not in data:
        continue
    maps += 1
    new, n = pat.subn(rb"\1 <003B>", data)
    if re.search(rb"037[eE]", new):
        sys.exit(f"fix_tounicode: U+037E left in a ToUnicode map of {path} in a form this script does not handle")
    if n:
        obj.write(new)
        fixed += n
pdf.save(path)
print(f"fix_tounicode: {maps} ToUnicode maps read, {fixed} entries U+037E -> U+003B")
