#!/usr/bin/env python3
"""Assemble release/report/report_en.md (second version) from draft2/ and tables2.md.

- Sections 1 to 7 come from draft2/*.md; Section 4 and Appendix B are templates
  (04_results.tpl.md, appendix_b.tpl.md) with {{TABLE:id}} placeholders that are
  filled from the current tables2.md, so no table is typed by hand.
- References are built from refs/verified_refs.json and refs/extra_refs.json for
  the keys cited in the text.
- {{FILL:key}} placeholders are filled from fills.json when the key is present;
  otherwise they stay visible as a marked gap and the script reports them.

Usage: python3 assemble2.py
"""
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

R2 = Path(__file__).resolve().parent
D = R2 / "draft2"
OUT = R2 / "release" / "report" / "report_en.md"

TITLE = ("Do Ransomware and Extortion Actors Differ from Quiet Intruders? A Comparison "
         "of Individuals Named in Public Cybercrime Enforcement Records, 2014–2026")

ABSTRACT = (R2 / "draft2" / "00_abstract.md").read_text(encoding="utf-8").strip()

# ---- tables
def load_tables():
    L = (R2 / "tables2.md").read_text(encoding="utf-8").split("\n")
    starts = [i for i, l in enumerate(L) if l.startswith("### Table ")]
    out = {}
    for k, i in enumerate(starts):
        end = starts[k + 1] if k + 1 < len(starts) else len(L)
        tid = re.match(r"### Table ([0-9A-Za-z]+)\.", L[i]).group(1)
        out[tid] = "**" + L[i][4:] + "**\n\n" + "\n".join(L[i + 1:end]).strip("\n")
    return out

LANDSCAPE = {"3b", "4a", "B1a", "B1b", "B2", "B14", "B15", "B16", "B17", "B18", "B19", "B20", "B21"}  # tables with seven or more wide columns

def set_widths(block):
    """For tables with a line over 72 characters pandoc takes relative column widths from the
    dash counts of the separator row; write dash counts that follow the cell contents."""
    L = block.split("\n")
    out, i = [], 0
    while i < len(L):
        if L[i].startswith("|"):
            j = i
            while j < len(L) and L[j].startswith("|"):
                j += 1
            rows = L[i:j]
            if len(rows) >= 2 and max(len(r) for r in rows) > 72 and re.match(r"\|\s*:?-", rows[1]):
                cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
                n = len(cells[1])
                w = []
                for k in range(n):
                    longest = max((len(c[k]) for idx, c in enumerate(cells) if idx != 1 and k < len(c)), default=4)
                    cap = 34 if k == 0 else 17
                    w.append(max(5, min(cap, longest)))
                sep = []
                for k, c in enumerate(cells[1]):
                    left, right = c.startswith(":"), c.endswith(":")
                    sep.append((":" if left else "-") + "-" * w[k] + (":" if right else "-"))
                rows[1] = "|" + "|".join(sep) + "|"
            out += rows
            i = j
        else:
            out.append(L[i]); i += 1
    return "\n".join(out)

TABLES = {k: set_widths(v) for k, v in load_tables().items()}
for k in LANDSCAPE:
    TABLES[k] = "```{=latex}\n\\begin{landscape}\\footnotesize\n```\n\n" + TABLES[k] + "\n\n```{=latex}\n\\end{landscape}\n```"
used = set()

def fill_tables(text):
    def rep(m):
        tid = m.group(1)
        if tid not in TABLES:
            sys.exit(f"ERROR: table {tid} not in tables2.md")
        used.add(tid)
        return TABLES[tid]
    return re.sub(r"\{\{TABLE:([0-9A-Za-z]+)\}\}", rep, text)

# ---- fills (numbers that arrive late)
fills_path = R2 / "draft2" / "fills.json"
FILLS = json.loads(fills_path.read_text(encoding="utf-8")) if fills_path.exists() else {}
open_fills = []

def fill_late(text):
    def rep(m):
        k = m.group(1)
        if k in FILLS:
            return FILLS[k]
        open_fills.append(k)
        return "⟦" + k + "⟧"
    return re.sub(r"\{\{FILL:([A-Za-z0-9_]+)\}\}", rep, text)

# ---- references
spec = importlib.util.spec_from_file_location("make_refs", R2 / "draft" / "make_refs.py")
mr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mr)

def references(body):
    db = {}
    for f in ("verified_refs.json", "extra_refs.json"):
        for e in json.loads((R2 / "refs" / f).read_text(encoding="utf-8")):
            db[e["key"]] = e
    keys = sorted(set(mr.KEY_RE.findall(body)))
    missing = [k for k in keys if k not in db]
    bad = [k for k in keys if k in db and db[k].get("verified_by") == "unverified"]
    if missing or bad:
        sys.exit(f"ERROR: citation keys missing {missing} unverified {bad}")
    lines = ["## References", ""]
    for k in keys:
        e = db[k]
        s = mr.fmt(e)
        if not e.get("doi") and e.get("url"):
            s += " " + e["url"]
            if e.get("accessed"):
                s += f" (accessed {e['accessed']})"
        lines += [s, ""]
    return "\n".join(lines).rstrip("\n"), len(keys)

# ---- body
def read(name):
    return (D / name).read_text(encoding="utf-8").strip("\n")

parts = [read("01_intro.md"), read("02_related.md"), read("03_method.md"),
         fill_tables(read("04_results.tpl.md")), read("05_discussion.md"),
         read("06_limitations.md"), read("07_availability.md")]
appA = read("appendix_a_addenda.md")
appB = fill_tables(read("appendix_b.tpl.md"))

head = "\n".join([
    "# " + TITLE, "",
    "Nobuo Otoi  ", "ba-cybersecurity.com, Tokyo, Japan", "",
    "Preprint, version 1.0, December 2026", "",
    "## Abstract", "", ABSTRACT])

body = "\n\n".join([head] + parts)
refs, nrefs = references(body + "\n" + appA + "\n" + appB)
text = "\n\n".join([body, refs, appA, appB]) + "\n"

# ---- house rules applied to the whole text
text = fill_late(text)
text = text.replace("the analysis system", "the AI system").replace("The analysis system", "The AI system")
text = text.replace("../fig2/", "fig/")

unused = sorted(set(TABLES) - used)
if unused:
    sys.exit(f"ERROR: tables in tables2.md not placed in the report: {unused}")

OUT.write_text(text, encoding="utf-8")
figdir = OUT.parent / "fig"
figdir.mkdir(exist_ok=True)
for p in sorted((R2 / "fig2").glob("fig*.p*")):
    shutil.copy2(p, figdir / p.name)

words = len(re.findall(r"\S+", ABSTRACT))
print(f"written {OUT} ({len(text.split(chr(10)))} lines); tables placed {len(used)}; references {nrefs}; abstract {words} words")
print("open fills:", sorted(set(open_fills)) or "none")
