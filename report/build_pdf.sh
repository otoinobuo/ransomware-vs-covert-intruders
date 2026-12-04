#!/bin/bash
# Build report_en.pdf from report_en.md. Needs pandoc and XeLaTeX (pikepdf is optional, for the text layer).
# Layout: title and abstract across the page, Sections 1 to 7 and the references in two columns,
# tables and figures across the page, Appendices A and B in one column (twocol.lua).
set -e
export PATH=/opt/homebrew/bin:$HOME/Library/TinyTeX/bin/universal-darwin:$PATH
cd "$(dirname "$0")"
B=_build
rm -rf "$B"; mkdir "$B"
TITLE=$(head -1 report_en.md | sed 's/^# //')
nice -n 15 pandoc report_en.md -s -o "$B/report_en.tex" \
  --lua-filter=twocol.lua -H pdf_header_2col.tex \
  -V geometry:margin=0.75in -V mainfont="Times New Roman" -V monofont="Menlo" \
  -V fontsize=10pt -V colorlinks=true -V title-meta="$TITLE" -V author-meta="Nobuo Otoi" \
  --resource-path=.
for i in 1 2 3; do
  nice -n 15 xelatex -interaction=nonstopmode -halt-on-error -output-directory="$B" "$B/report_en.tex" >/dev/null
done
cp "$B/report_en.pdf" report_en.pdf
# Text layer: map the semicolon glyph to U+003B (fix_tounicode.py). Skipped if pikepdf is missing.
PY=$(command -v python3.10 || command -v python3)
if "$PY" -c 'import pikepdf' 2>/dev/null; then "$PY" fix_tounicode.py report_en.pdf; else echo "fix_tounicode: skipped (pikepdf not found)"; fi
echo "Overfull hbox > 5pt: $(grep 'Overfull .hbox' "$B/report_en.log" | sed 's/.*(\(.*\)pt too.*/\1/' | awk '$1>5' | wc -l)"
rm -rf "$B"
pdfinfo report_en.pdf | grep Pages
