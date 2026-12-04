#!/usr/bin/env python3
"""Recompute World Cybercrime Index (Bruce et al. 2024) from the OSF respondent-level CSV.

Usage: python3 wci_build.py [wci_data.csv] [out.csv] [--s1]   (--s1 downloads S1 Indices; needs pypdf)
Eq.1: type score = mean over nominations of (I+P+TS)/3
Eq.2: WCItype    = type score * (nominations / 92) * 10
Eq.3: WCIoverall = (country average score over ALL its nominations, pooled across the 5 types)
                   * (sum of nominations over types / 460) * 10
      This pooled reading reproduces Table 1; the literal "mean of the five Eq.1 type scores"
      reading (kept as overall_literal for comparison) does not.
Prints the comparison with Table 1 (hard-coded below).
"""
import csv, sys, collections

SRC = "/Users/otoinobuo/work/ransom-actors-paper/r0/raw/papers/wci_osf/wci_data.csv"
OUT = "/Users/otoinobuo/work/ransom-actors-paper/r1/wci/wci_scores.csv"
TYPES = [("Technical", "technical"), ("Attack", "attacks_extortion"), ("Data", "data_identity_theft"),
         ("Scams", "scams"), ("Cash", "cashing_out")]
N_RESP = 92
RENAME = {"Korea, North": "North Korea", "Korea North": "North Korea", "Korea, South": "South Korea"}

# Table 1 (p.8): country -> (I, P, TS, overall, tech, attacks, data, scams, cash); None = "-"
TABLE1 = {
 "Russia": (8.96, 8.81, 8.73, 58.39, 82.17, 81.34, 65.18, 21.70, 41.56),
 "Ukraine": (8.37, 8.29, 8.24, 36.44, 52.97, 50.76, 36.01, 11.20, 31.27),
 "China": (8.22, 7.70, 7.81, 27.86, 40.22, 24.24, 34.89, 15.83, 24.13),
 "United States": (7.99, 7.21, 7.21, 25.01, 27.64, 17.68, 30.36, 22.72, 26.63),
 "Nigeria": (8.25, 6.49, 5.80, 21.28, 7.93, 8.41, 23.04, 52.17, 14.86),
 "Romania": (7.12, 7.04, 7.15, 14.83, 17.83, 9.17, 22.50, 13.15, 11.49),
 "North Korea": (7.91, 7.23, 7.38, 10.61, 8.66, 25.33, 13.01, 2.17, 3.88),
 "United Kingdom": (7.86, 7.21, 6.75, 9.01, 5.04, 4.75, 5.80, 7.86, 21.63),
 "Brazil": (6.90, 6.35, 6.32, 8.93, 13.70, 8.77, 10.29, 7.28, 4.64),
 "India": (7.90, 6.60, 6.65, 6.13, 4.46, 3.62, 6.81, 12.75, 3.01),
 "Iran": (6.88, 6.45, 6.64, 4.78, 8.62, 10.00, 3.59, 0.94, 0.72),
 "Belarus": (6.84, 7.20, 7.32, 3.87, 11.92, 5.58, 1.85, None, None),
 "Ghana": (8.57, 6.83, 6.09, 3.58, 1.23, 0.76, 2.97, 10.36, 2.57),
 "South Africa": (6.95, 5.35, 5.50, 2.58, 1.20, 0.65, 0.58, 7.17, 3.30),
 "Moldova": (7.38, 7.19, 7.56, 2.57, 6.70, 0.98, 2.43, 0.83, 1.88),
}

def load(src):
    rows = list(csv.DictReader(open(src, newline="", encoding="utf-8")))
    assert len(rows) == N_RESP, len(rows)
    noms = {k: collections.defaultdict(list) for _, k in TYPES}  # type -> country -> [(i,p,t)]
    dropped = 0
    for r in rows:
        for pre, key in TYPES:
            for n in range(1, 6):
                c = r[f"{pre}{n}"].strip()
                c = RENAME.get(c, c)
                if c in ("", "--"):
                    if any(r[f"{pre}{n}_{s}"] for s in ("impact", "professional", "techskill")):
                        dropped += 1  # rating present but country name blank
                    continue
                try:
                    v = tuple(float(r[f"{pre}{n}_{s}"]) for s in ("impact", "professional", "techskill"))
                except ValueError:
                    dropped += 1
                    continue
                noms[key][c].append(v)
    return noms, dropped

def compute(noms):
    countries = sorted({c for k in noms for c in noms[k]})
    out = {}
    for c in countries:
        d = {}
        allv, tot, scs = [], 0, []
        for _, k in TYPES:
            v = noms[k].get(c, [])
            n = len(v)
            sc = sum(sum(x) / 3 for x in v) / n if n else 0.0          # Eq.1
            d[k] = sc * n / N_RESP * 10                                 # Eq.2
            scs.append(sc); tot += n; allv += v
        d["overall_literal"] = sum(scs) / 5 * tot / (5 * N_RESP) * 10   # literal reading of Eq.3 (not used)
        d["overall"] = (sum(sum(x) / 3 for x in allv) / len(allv)) * tot / 460 * 10  # Eq.3, pooled
        d["I"], d["P"], d["TS"] = (sum(x[j] for x in allv) / len(allv) for j in range(3))
        d["nom"] = tot
        out[c] = d
    return out

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    src = args[0] if len(args) > 0 else SRC
    dst = args[1] if len(args) > 1 else OUT
    noms, dropped = load(src)
    res = compute(noms)
    order = sorted(res, key=lambda c: -res[c]["overall"])
    cols = ["overall"] + [k for _, k in TYPES]
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["country"] + cols)
        for c in order:
            w.writerow([c] + [f"{res[c][k]:.2f}" for k in cols])
    print(f"countries={len(order)} dropped_nominations={dropped} -> {dst}")
    if "--s1" in sys.argv:
        compare_s1(res)
    # compare with Table 1
    names = ["I", "P", "TS", "overall"] + [k for _, k in TYPES]
    match = tot_cmp = 0
    allmatch = 0
    for c, t in TABLE1.items():
        d = res[c]
        mine = [d["I"], d["P"], d["TS"], d["overall"]] + [d[k] for _, k in TYPES]
        flags = []
        for nm, a, b in zip(names, mine, t):
            if b is None:
                flags.append(f"{nm}:-"); continue
            tot_cmp += 1
            ok = round(a, 2) == b
            match += ok
            flags.append(f"{nm}:{a:.2f}/{b:.2f}{'' if ok else '*'}")
        okall = all(round(a, 2) == b for a, b in zip(mine, t) if b is not None)
        allmatch += okall
        print(f"{'OK ' if okall else 'NG '}{c:15s} " + " ".join(flags) + f"  [literal-overall {d['overall_literal']:.2f}]")
    print(f"overall column match: {sum(round(res[c]['overall'],2)==t[3] for c,t in TABLE1.items())}/15; "
          f"rows all-match: {allmatch}/15; cells match: {match}/{tot_cmp}")

S1_URL = "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0297312.s001"
S1_ALIAS = {"USA": "United States", "UK": "United Kingdom", "UAE": "United Arab Emirates", "Sierra Leona": "Sierra Leone"}  # spellings used in S1
S1_TABLES = [("Table S1.", "overall"), ("Table S2.", "technical"), ("Table S3.", "attacks_extortion"),
             ("Table S4.", "data_identity_theft"), ("Table S5.", "scams"), ("Table S6.", "cashing_out")]

def compare_s1(res):
    """Download S1 Indices (open-access PLOS ONE supplement) and compare with res. Needs pypdf."""
    import re, io, urllib.request
    try:
        import pypdf
    except ImportError:
        print("S1 compare skipped: pypdf not installed"); return
    req = urllib.request.Request(S1_URL, headers={"User-Agent": "Mozilla/5.0 (compatible; research-script)"})
    data = urllib.request.urlopen(req, timeout=60).read()
    text = "\n".join(pg.extract_text() for pg in pypdf.PdfReader(io.BytesIO(data)).pages)
    rx = re.compile(r"^(\d+) (\d+) (.+?) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+)$")
    cur, tabs = None, {}
    for line in text.splitlines():
        for head, key in S1_TABLES:
            if line.startswith(head):
                cur = key; tabs[key] = {}
        m = rx.match(line.strip())
        if cur and m:
            name = S1_ALIAS.get(m.group(3), m.group(3))
            tabs[cur][name] = (int(m.group(1)), int(m.group(2)), float(m.group(8)))  # rank, noms, WCI
    for key in [k for _, k in S1_TABLES]:
        t = tabs.get(key, {})
        mine = {c: round(res[c][key], 2) for c in res if (key == "overall" and res[c]["nom"]) or res[c][key] > 0}
        both = set(t) & set(mine)
        eq = sum(abs(t[c][2] - mine[c]) < 0.005 for c in both)
        top_s1 = [c for c, _ in sorted(t.items(), key=lambda kv: kv[1][0])][:10]
        top_me = sorted(mine, key=lambda c: -mine[c])[:10]
        diffs = [f"{c}:{mine[c]}/{t[c][2]}" for c in sorted(both) if abs(t[c][2] - mine[c]) >= 0.005]
        print(f"S1 {key}: S1 countries={len(t)} mine={len(mine)} common={len(both)} WCI equal(2dp)={eq}/{len(both)} "
              f"top10 same set={set(top_s1) == set(top_me)} same order={top_s1 == top_me} "
              f"only-in-S1={sorted(set(t) - set(mine))} only-mine={sorted(set(mine) - set(t))} diffs={diffs}")

if __name__ == "__main__":
    main()
