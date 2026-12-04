#!/usr/bin/env python3
"""Build r2/release/tables/records_public.csv (no personal names, no titles)."""
import csv, glob, json, os, re
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R1 = os.path.join(ROOT, "r1")
OUT = os.path.join(ROOT, "r2", "release", "tables", "records_public.csv")

def jl(pattern):
    for f in sorted(glob.glob(pattern)):
        for line in open(f, encoding="utf-8"):
            if line.strip():
                yield json.loads(line)

# --- index of records -------------------------------------------------
recs = {}
for x in json.load(open(f"{R1}/chunks/index.json")):
    recs[int(x["id"])] = dict(source="doj", kind="", date=x.get("date", ""), url=x.get("url", ""))
for x in json.load(open(f"{R1}/chunks_n/index.json")):
    recs[int(x["id"])] = dict(source="non_us" if x["source"] == "nonus" else "non_us_targeted",
                              kind="", date=x.get("date", ""), url=x.get("url", ""))
KIND = {"T": "treasury_release", "U": "uk_designation_date", "R": "list_entry_only"}
for x in json.load(open(f"{R1}/chunks_s/index.json")):
    recs[int(x["id"])] = dict(source="sanction", kind=KIND[x["kind"]], date=x.get("date", ""), url=x.get("url", ""))

# --- primary model ----------------------------------------------------
prim = {}
for x in jl(f"{R1}/coded/out_*.jsonl"):
    prim[int(x["id"])] = (x["in_scope"], sum(1 for p in x["persons"] if p.get("scope") == "in"))

# --- second model (later row wins) ------------------------------------
sec = {}
for x in jl(f"{R1}/coded2/qwen_*.jsonl"):
    if isinstance(x.get("parsed"), dict):
        sec[int(x["id"])] = x["parsed"].get("in_scope", "")

# --- persons.csv: only record_ids / event / in_scope are used for output
pers = list(csv.DictReader(open(f"{R1}/persons.csv", encoding="utf-8")))
case_ids = defaultdict(set)
for r in pers:
    if r["in_scope"] == "1" and r["event"]:
        for rid in r["record_ids"].split():
            case_ids[int(rid)].add(r["event"])

# --- build rows -------------------------------------------------------
COLS = ["record_id", "source", "record_kind", "date", "url", "in_scope_primary",
        "in_scope_second", "n_persons_in_scope_primary", "case_ids"]
rows = []
for rid in sorted(recs):
    r = recs[rid]
    rows.append([rid, r["source"], r["kind"], r["date"], r["url"], prim[rid][0],
                 sec.get(rid, ""), prim[rid][1], ";".join(sorted(case_ids.get(rid, [])))])

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(COLS); w.writerows(rows)

# --- checks -----------------------------------------------------------
assert set(prim) == set(recs), "primary coding ids differ from index ids"
assert set(sec) == set(recs), "second coding ids differ from index ids"
assert len(rows) == 1891, len(rows)
assert len({r[0] for r in rows}) == 1891
c = Counter(r[5] for r in rows)
assert (c["yes"], c["no"], c["unclear"]) == (1029, 851, 11), c

def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[-_/.,]", " ", s.lower())).strip()

names = set()
for p in pers:
    for n in [p["name"]] + p["variants"].split("/"):
        n = norm(n)
        if len(n.split()) >= 2:
            names.add(n)
non_url = [norm(str(v)) for r in rows for i, v in enumerate(r) if i != 4]
hits = [n for n in names if any(n in cell for cell in non_url)]
assert not hits, f"{len(hits)} names found in non-url cells"
url_hits = sum(1 for r in rows if any(n in norm(r[4]) for n in names))
empty_url = sum(1 for r in rows if not r[4])

print("rows", len(rows), "scope_primary", dict(c), "scope_second", dict(Counter(r[6] for r in rows)))
print("source", dict(Counter(r[1] for r in rows)))
print("empty_url", empty_url, "records_with_name_in_url", url_hits)
print("records_with_case_ids", sum(1 for r in rows if r[8]),
      "second_in_scope_missing", sum(1 for r in rows if not r[6]))
print("ASSERTS OK")
