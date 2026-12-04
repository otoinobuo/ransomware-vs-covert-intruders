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
pdfinfo report_en_1col.pdf | grep Pages
