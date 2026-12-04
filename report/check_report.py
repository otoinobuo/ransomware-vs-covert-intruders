#!/usr/bin/env python3
"""Checks for report_en.md. Run from anywhere: python3 check_report.py
(i) citations vs References, (ii) meta words, (iii) 'significant', (iv) personal names (counts and
line numbers only), (v) counts, (vi) % figures and [a, b] intervals against the sources
(writes check_numbers.md), plus section/table/figure cross-references, (vii) table references against captions, (viii) 'AI system' occurrences, (ix) the Brier score in Section 3.3."""
import csv, json, re, sys, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
R2 = HERE.parent.parent
REPORT = HERE / "report_en.md"
text = REPORT.read_text(encoding="utf-8")
lines = text.split("\n")
fails = 0

def head(t): print(f"\n== {t}")

# ---- split regions
def idx(prefix):
    return next(i for i, l in enumerate(lines) if l.startswith(prefix))
i_abs, i_ref, i_appA, i_appB = idx("## Abstract"), idx("## References"), idx("## Appendix A"), idx("## Appendix B")
body_lines = lines[i_abs:i_ref]
ref_lines = lines[i_ref:i_appA]
body_text = "\n".join(body_lines)

# (i) citations
head("(i) citations")
KEY = re.compile(r"\[([a-z]+(?:\d{4}[a-z]?|nd))\]")
cited = set(KEY.findall("\n".join(lines[:i_ref] + lines[i_appA:])))
listed = set()
for l in ref_lines:
    m = re.match(r"\[([a-z]+(?:\d{4}[a-z]?|nd))\] ", l)
    if m: listed.add(m.group(1))
print(f"cited keys {len(cited)}, listed references {len(listed)}")
for k in sorted(cited - listed): print("  CITED BUT NOT LISTED:", k); fails += 1
for k in sorted(listed - cited): print("  LISTED BUT NOT CITED:", k); fails += 1

# (ii) meta words
head("(ii) meta words")
for pat in [r"\bTODO\b", r"\bTBD\b", r"\bXXX\b", "案:", "※", r"as an AI", r"preregist", r"pre-regist", r"crossover", r"cross-over",
            r"asymmetr", r"data thie", r"\bpersons\b", r"sizes the hypothesis", r"first-version", r"\bpending\b", r"p\d\.json", r"\bso far\b",
            r"the analysis system", r"\{\{", r"not yet available", r"\bbundles?\b", r"scoring lines?\b", r"lies? between", r"\bbounds\b",
            r"\bp[1-6]\.(md|py)\b", r"\bS1?\d\b(?! \d)"]:
    for n, l in enumerate(lines, 1):
        if re.search(pat, l): print(f"  META {pat!r} line {n}"); fails += 1
n_pend = text.count("REPO_URL_PENDING")
print("REPO_URL_PENDING occurrences:", n_pend); fails += n_pend
gaps = [(n, m.group(0)) for n, l in enumerate(lines, 1) for m in re.finditer(r"⟦[^⟧]*⟧", l)]
print("open gaps ⟦ ⟧:", gaps or "none"); fails += len(gaps)
for pat in [r"\bindependent", r"\bmoved?\b", r"\bcore\b", r"\bprove[sd]?\b", r"\bclearly\b", r"\bnovel\b", r"freez|frozen", r"\bsecured\b", r"\bbarely\b", r"by definition"]:
    hit = [n for n, l in enumerate(lines, 1) if not (i_ref <= n - 1 < i_appA) and re.search(pat, l, re.I)]
    print(f"  to review {pat!r}: lines {hit or 'none'}")

# (iii) significant
head("(iii) 'significant'")
hits = [n for n, l in enumerate(lines, 1) if not (i_ref <= n - 1 < i_appA) and re.search(r"\bsignificant(ly)?\b", l, re.I)]  # References excluded: a cited title contains the word
print("lines:", hits or "none"); fails += len(hits)

# (iv) names
head("(iv) personal names from ../r1/persons.csv (counts and line numbers only)")
def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).upper()
    return " " + re.sub(r"[^A-Z0-9]+", " ", s).strip() + " "
cands = set()
with open(R2.parent / "r1" / "persons.csv", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        for fld in [row["name"]] + re.split(r"[;|/,]", row.get("variants") or ""):
            n = norm(fld)
            if len(n.split()) >= 2 and len(n.strip()) >= 5: cands.add(n)
nl = [(i, norm(l)) for i, l in enumerate(lines, 1)]
hit_lines = sorted({i for i, l in nl for c in cands if c in l})
print(f"{len(cands)} name strings checked; lines with a hit: {len(hit_lines)} {hit_lines}")
fails += len(hit_lines)

# (v) counts
head("(v) counts")
b = []
for l in body_lines:
    if l.startswith("|") or l.startswith("![Figure") or l.startswith("**Table") or l.startswith("#"):
        continue
    b.append(l)
words = len(re.findall(r"\S+", " ".join(b)))
j = idx("## Abstract")
abs_words = len(re.findall(r"\S+", lines[j + 2]))
print(f"body words, Abstract to Section 7 (tables, captions, headings excluded): {words}")
print(f"Abstract words: {abs_words} (limit 250)")
if abs_words > 250: fails += 1
nfig = len(re.findall(r"^!\[Figure \d", text, re.M))
main_tables = sorted(set(re.findall(r"^\*\*Table (\d[a-d]?)\.", text, re.M)))
b_tables = sorted(set(re.findall(r"^\*\*Table (B\d+[ab]?)\.", text, re.M)))
print(f"figures: {nfig}; main tables: {len(main_tables)} {main_tables}; appendix tables: {len(b_tables)} {b_tables}; references: {len(listed)}")

# cross-references
head("cross-references")
heads = set(re.findall(r"^#{2,3} (\d(?:\.\d)?)\.? ", text, re.M))
for n, l in enumerate(lines, 1):
    for m in re.finditer(r"Sections? ((?:\d(?:\.\d)?(?:,? (?:and |to )?)?)+)", l):
        for s in re.findall(r"\d(?:\.\d)?", m.group(1)):
            if s not in heads: print(f"  missing section {s} (line {n})"); fails += 1
    for m in re.finditer(r"\bTables? ((?:\d[a-d]?(?:, | and | to )?)+)", l):
        for t in re.findall(r"\d[a-d]?", m.group(1)):
            if t not in main_tables and t.rstrip("abc") not in main_tables: print(f"  missing Table {t} (line {n})"); fails += 1
    for m in re.finditer(r"\bFigures? (\d)\b", l):
        if int(m.group(1)) > nfig: print(f"  missing Figure {m.group(1)} (line {n})"); fails += 1
    for m in re.finditer(r"\bB(\d+[ab]?)\b", l):
        if "B" + m.group(1) not in b_tables and "B" + m.group(1).rstrip("abcde") not in b_tables: print(f"  missing Table B{m.group(1)} (line {n})"); fails += 1
print("sections found:", sorted(heads))

# (vii) table references: every Table N / Table Bn cited in the text is a real caption, every real caption is cited
head("(vii) table references against table captions")
titles = set(re.findall(r"^\*\*Table ([0-9A-Za-z]+)\.", text, re.M))
ITEM = r"(?:B?\d+[a-e]?(?:\([a-z]\))?)"
LIST = re.compile(r"\bTables? (" + ITEM + r"(?:(?:, and |, | and | to )(?:" + ITEM + r"|[a-e]\b))*)")
def tid_key(t):
    m = re.match(r"(B?)(\d+)", t); return (m.group(1), int(m.group(2)))
def resolve(t):
    """caption id for a cited id: exact; otherwise a trailing sub-table letter (Table 8a, B20d, B19(e)) names a part of the base table"""
    t = re.sub(r"\([a-z]\)$", "", t)
    if t in titles: return t
    base = t.rstrip("abcde")
    if base in titles and base != t: return base
    return None
cited, bad_refs, n_refs = {}, [], 0
for n, l in enumerate(lines, 1):
    if i_ref <= n - 1 < i_appA or l.startswith("**Table "): continue   # References; the caption lines themselves
    for m in LIST.finditer(l):
        parts = re.split(r", and |, | and | to ", m.group(1))
        seps = re.findall(r", and |, | and | to ", m.group(1))
        for k, part in enumerate(parts):
            if re.fullmatch(r"[a-e]", part): continue          # "Table B8b, c": a further part of the same table
            n_refs += 1
            r = resolve(part)
            if r is None: bad_refs.append((n, part)); continue
            cited.setdefault(r, []).append(n)
            if k > 0 and seps[k - 1] == " to ":               # a range: every caption between the two ends is cited
                a, z = tid_key(re.sub(r"\([a-z]\)$", "", parts[k - 1])), tid_key(part)
                for t in titles:
                    if tid_key(t)[0] == a[0] and a[1] <= tid_key(t)[1] <= z[1]: cited.setdefault(t, []).append(n)
for n, t in bad_refs: print(f"  cited but no such table: {t} (line {n})"); fails += 1
uncited = sorted(titles - set(cited), key=tid_key)
for t in uncited: print(f"  table never cited in the text: {t}"); fails += 1
body_cited = {t for t, ls in cited.items() if any(i_abs <= x - 1 < i_ref for x in ls)}
print(f"captions {len(titles)}; references read {n_refs}; unresolved {len(bad_refs)}; tables never cited {len(uncited)}")
print("(info) captions not cited in Abstract to Section 7:", sorted(titles - body_cited, key=tid_key) or "none")

# (viii) 'AI system' appears once in the report, in Section 3.3
head("(viii) 'AI system' occurrences")
ai_hits = [n for n, l in enumerate(lines, 1) for _ in re.finditer(r"\bAI systems?\b", l, re.I)]
i33 = next(i for i, l in enumerate(lines) if re.match(r"### 3\.3 ", l)); i34 = next(i for i, l in enumerate(lines) if re.match(r"### 3\.4 ", l))
in33 = [n for n in ai_hits if i33 < n - 1 < i34]
print(f"occurrences in the whole file: {len(ai_hits)} (lines {ai_hits}); in Section 3.3: {len(in33)}")
if len(ai_hits) != 1 or len(in33) != 1: print("  EXPECTED exactly one, in Section 3.3"); fails += 1

# (ix) the Brier score in Section 3.3 against the scored predictions in results.json (and p1.json)
head("(ix) Brier score named in Section 3.3")
res = json.loads((R2.parent / "r1" / "results.json").read_text(encoding="utf-8"))
p1 = json.loads((R2 / "posthoc2" / "p1.json").read_text(encoding="utf-8"))
sc = res["score"]
recomputed = sum((sc["claude_prob"][k] - sc["claude"][k]) ** 2 for k in sc["claude"]) / len(sc["claude"])
sec33 = "\n".join(lines[i33:i34])
mb = re.findall(r"Brier score (?:\[brier1950\] of )?(\d\.\d+)", sec33)
mn = re.findall(r"\b(\d+) predictions\b", sec33)
print(f"results.json: brier {sc['brier']!r}, recomputed from the 13 probabilities and outcomes {recomputed!r}, p1.json item8 base {p1['item8']['base']!r}")
print(f"text of Section 3.3: Brier {mb}, predictions {mn}")
ok9 = (len(mb) == 1 and len(mn) == 1 and abs(recomputed - sc["brier"]) < 1e-12 and abs(p1["item8"]["base"] - sc["brier"]) < 1e-12
       and mb[0] == f"{sc['brier']:.3f}" and int(mn[0]) == len(sc["claude"]) == 13)
print("Brier score and prediction count in the text match results.json:", "yes" if ok9 else "NO")
if not ok9: fails += 1

# (vi) numbers
head("(vi) % figures and intervals against the sources")
def fnum(s):
    s = s.replace("−", "-").replace("–", "-").replace(",", "").replace("+", "").replace("%", "").strip()
    return float(s)
NUM = re.compile(r"[-−]?\d[\d,]*\.?\d*")
def tokens(t):
    out = set()
    for m in NUM.finditer(t):
        try: v = fnum(m.group(0).rstrip("."))
        except ValueError: continue
        out.add(v)
        if "." in m.group(0) and abs(v) <= 1.0: out.add(v * 100)
    for m in re.finditer(r"(\d[\d,]*)\s*/\s*(\d[\d,]*)", t):
        a, d = fnum(m.group(1)), fnum(m.group(2))
        if d: out.add(a / d * 100)
    return out
INT = re.compile(r"\[\s*([-−+]?\d[\d,]*\.?\d*)%?\s*,\s*([-−+]?\d[\d,]*\.?\d*)%?\s*\]")
def intervals(t):
    out = []
    for m in INT.finditer(t):
        a, b2 = fnum(m.group(1)), fnum(m.group(2))
        out.append((a, b2))
        if abs(a) <= 1 and abs(b2) <= 1 and "." in m.group(1): out.append((a * 100, b2 * 100))
    return out
def load(paths):
    toks, ivs = set(), []
    for p in paths:
        t = Path(p).read_text(encoding="utf-8")
        toks |= tokens(t); ivs += intervals(t)
    return toks, ivs
tier1 = [R2 / "tables2.md", R2 / "posthoc.md"] + sorted((R2 / "posthoc2").glob("p*.md")) + sorted((R2 / "draft2").glob("*_sources.md"))
tier2 = [R2 / "posthoc.json", R2.parent / "r1" / "results.json", R2.parent / "r1" / "results.md", R2.parent / "r1" / "agreement.md", R2.parent / "r1" / "agreement.json"] + sorted((R2 / "posthoc2").glob("p*.json"))
t1, i1 = load(tier1)
t2, i2 = load([p for p in tier2 if p.exists()])
def near(v, S): return any(abs(v - s) <= 0.0501 for s in S)
def pair(a, b2, I): return any(abs(a - x) <= 0.0501 and abs(b2 - y) <= 0.0501 for x, y in I)

region = []
for n, l in enumerate(lines, 1):
    if i_ref < n - 1 < i_appA: continue
    region.append((n, l))
rows_missing, ok = [], 0
for n, l in region:
    for m in re.finditer(r"[-−+]?\d+(?:\.\d+)?\s?%", l):
        v = fnum(m.group(0))
        if near(v, t1) or near(-v, t1): ok += 1
        else: rows_missing.append((n, m.group(0), "percent", "secondary" if near(v, t2) else "none"))
    for m in INT.finditer(l):
        a, b2 = fnum(m.group(1)), fnum(m.group(2))
        if pair(a, b2, i1): ok += 1
        else:
            st = "secondary-pair" if pair(a, b2, i2) else ("ends found separately in primary" if near(a, t1) and near(b2, t1) else "none")
            rows_missing.append((n, m.group(0), "interval", st))
print(f"matched in primary sources: {ok}; not matched: {len(rows_missing)}")
out = ["# Numbers not found in the primary sources (machine check)", "",
       "Scope: every N% and [a, b] interval from Abstract to Appendix B (References excluded).",
       "Primary sources: tables2.md, posthoc.md, posthoc2/p*.md, draft2/*_sources.md. Tolerance 0.05 (fractions in posthoc.md read as x100; n/N pairs in the sources read as percentages).",
       "Secondary (used only for the not-found list): posthoc.json, posthoc2/p*.json, ../r1/results.json, results.md, agreement.md/json.", "",
       f"Matched: {ok}. Not matched: {len(rows_missing)}.", "",
       "| line | text | kind | status in secondary sources |", "|---:|---|---|---|"]
NOTES = {"secondary-pair": "not in the rounded primary text but present at full precision in the secondary source (rounding difference; manuscript value checked against it)"}
for n, s, k, st in rows_missing: out.append(f"| {n} | `{s}` | {k} | {NOTES.get(st, st)} |")
(HERE / "check_numbers.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("not matched, by status:", {s: sum(1 for r in rows_missing if r[3] == s) for s in {r[3] for r in rows_missing}})
print(f"\nFAILURES (excluding items to review in check_numbers.md): {fails}")
