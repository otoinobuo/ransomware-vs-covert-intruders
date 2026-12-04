#!/bin/bash
# Build report_en_1col.pdf, the one-column layout, from report_en.md. Needs pandoc and XeLaTeX.
# build_pdf.sh builds the released layout (two-column text, full-width tables).
set -e
export PATH=/opt/homebrew/bin:$HOME/Library/TinyTeX/bin/universal-darwin:$PATH
cd "$(dirname "$0")"
nice -n 15 pandoc report_en.md -o report_en_1col.pdf --pdf-engine=xelatex \
  -H pdf_header.tex \
  -V geometry:margin=1in -V mainfont="Times New Roman" -V monofont="Menlo" \
  -V fontsize=10pt -V colorlinks=true --resource-path=.
# Text layer: map the semicolon glyph to U+003B (fix_tounicode.py). Skipped if pikepdf is missing.
PY=$(command -v python3.10 || command -v python3)
if "$PY" -c 'import pikepdf' 2>/dev/null; then "$PY" fix_tounicode.py report_en_1col.pdf; else echo "fix_tounicode: skipped (pikepdf not found)"; fi
pdfinfo report_en_1col.pdf | grep Pages
