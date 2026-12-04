#!/usr/bin/env python3
"""r2/posthoc2: 事後の集計。事前に決めた比較ではない。
r1/analysis.py の load()・build()・compute() を使う（main() は呼ばない）。merge.py は関数だけ読み込む（main は動かさない）。
区間は analysis.run() と同じ方式（B=2000、種 20261204、百分位 95%、使えた回数が B の半分に満たなければ区間なし）。
個人名（name, variants）は出力しない。標準ライブラリだけ。"""
import csv
import glob
import json
import os
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict

# 集合の並び順（Python のハッシュの種）によって、同順位の並びと、一部のブートストラップ区間の端がわずかに変わる。
# 公開した出力はこの種で作ったものなので、ここで固定して流し直す。
if os.environ.get("PYTHONHASHSEED") != "228":
    os.environ["PYTHONHASHSEED"] = "228"
    os.execv(sys.executable, [sys.executable] + sys.argv)

HERE = os.path.dirname(os.path.abspath(__file__))
R1 = os.path.join(os.path.dirname(os.path.dirname(HERE)), "r1")
sys.path.insert(0, R1)
sys.dont_write_bytecode = True
import analysis as A  # noqa: E402
import merge as M  # noqa: E402  (関数だけ使う。main() は呼ばない)

B, SEED = A.B, A.SEED
assert (B, SEED) == (2000, 20261204)
GK = {"overt_only": "O", "covert_only": "C", "both": "B"}
GN = {"O": "overt_only", "C": "covert_only", "B": "both"}


# ---------- ブートストラップの共通部分（特徴量の和 → 割合） ----------
def pct(v):
    if len(v) >= B * 0.5:
        v = sorted(v)
        return [v[int(0.025 * (len(v) - 1))], v[int(0.975 * (len(v) - 1))]]
    return [None, None]


def ev(S, spec):
    """spec: ('r', 分子キー群, 分母キー群) か ('d', spec1, spec2)（差）。"""
    if spec[0] == "r":
        den = sum(S[k] for k in spec[2])
        return None if den == 0 else sum(S[k] for k in spec[1]) / den
    a, b = ev(S, spec[1]), ev(S, spec[2])
    return None if a is None or b is None else a - b


def R(num, den):
    return ("r", [num] if isinstance(num, str) else num, [den] if isinstance(den, str) else den)


def feats(r):
    g = GK[r["t"]]
    F = Counter()
    F[g + ":n"] += 1
    osub, csub = r["overt_sub"].split(), r["covert_sub"].split()
    for s in csub:
        F[f"cs:{s}:n"] += 1
        F[f"cs:{s}:x"] += 1 if osub else 0
    for s in osub:
        F[f"os:{s}:n"] += 1
        F[f"os:{s}:x"] += 1 if csub else 0
    nr = r["n_records"] if isinstance(r["n_records"], int) else int(r["n_records"])
    st = "1" if nr == 1 else "2" if nr == 2 else "3+"
    F[f"nr{st}:n"] += 1
    F[f"nr{st}:B"] += 1 if g == "B" else 0
    for p in (["a", "m"] if nr >= 2 else ["a"]):
        F[f"{p}{g}:n"] += 1
        kn = r["custody"] in A.DETAINED + ("at_large",)
        F[f"{p}{g}:alden"] += kn
        F[f"{p}{g}:al"] += r["custody"] == "at_large"
        F[f"{p}{g}:inv"] += r["invest_any"]
        if r["extradition"] is not None:
            F[f"{p}{g}:exden"] += 1
            F[f"{p}{g}:ex"] += r["extradition"]
    for k in ("own_malware", "bought", "exploited_vuln", "researched_target"):
        F[f"a{g}:{k}"] += int(r[k] or 0)
    if g == "C":
        h = "Cs" if set(csub) & {"stealer", "bank_trojan"} else "Co"
        F[h + ":n"] += 1
        F[h + ":om"] += int(r["own_malware"] or 0)
    ys = "e" if r["first_date"] < "2021-01-01" else "l"
    F[f"y{ys}{g}:alden"] += r["custody"] in A.DETAINED + ("at_large",)
    F[f"y{ys}{g}:al"] += r["custody"] == "at_large"
    F[f"y{ys}{g}:n"] += 1
    return F


def bootstrap(unitF, specs):
    keys = sorted(unitF)
    rng = random.Random(SEED)
    draws = {k: [] for k in specs}
    for _ in range(B):
        S = Counter()
        for e in rng.choices(keys, k=len(keys)):
            S.update(unitF[e])
        for k, sp in specs.items():
            v = ev(S, sp)
            if v is not None:
                draws[k].append(v)
    tot = Counter()
    for F in unitF.values():
        tot.update(F)
    return {k: {"point": ev(tot, sp), "ci": pct(draws[k]), "n_boot": len(draws[k])} for k, sp in specs.items()}, tot


# ---------- 入力 ----------
def read_mentions():
    return [json.loads(l) for l in open(os.path.join(R1, "mentions.jsonl"), encoding="utf-8") if l.strip()]


def host(url):
    m = re.match(r"https?://([^/]+)/", url or "")
    return m.group(1) if m else ""


def is_us(url):
    h = host(url)
    return h.endswith("justice.gov") or h.endswith("treasury.gov")


def norm_group(g):
    s = unicodedata.normalize("NFKD", g)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).split()


def contains(a, b):
    """トークン列 b が a の連続部分列か。"""
    n = len(b)
    return n > 0 and any(a[i:i + n] == b for i in range(len(a) - n + 1))


def clusters_by_groups(base):
    ev_groups = defaultdict(set)
    for r in base:
        for g in r["groups"].split(";"):
            t = norm_group(g)
            if t and not (len(t) == 1 and len(t[0]) < 3):
                ev_groups[r["event"]].add(tuple(t))
    events = sorted({r["event"] for r in base})
    parent = {e: e for e in events}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    names = defaultdict(set)  # 集団名 → 事件
    for e, gs in ev_groups.items():
        for g in gs:
            names[g].add(e)
    for g, es in names.items():
        es = sorted(es)
        for e in es[1:]:
            parent[find(e)] = find(es[0])
    ng = sorted(names)
    for i, a in enumerate(ng):
        for b in ng[i + 1:]:
            if contains(a, b) or contains(b, a):
                ea, eb = sorted(names[a])[0], sorted(names[b])[0]
                parent[find(ea)] = find(eb)
    return {e: find(e) for e in events}


def main():
    rows = A.load(os.path.join(R1, "persons.csv"))
    base = A.build(rows)
    results = json.load(open(os.path.join(R1, "results.json"), encoding="utf-8"))
    rp = results["main"]["point"]
    assert (rp["n_overt"], rp["n_covert"], rp["n_both"]) == (77, 507, 65) and len(base) == 649
    by_pid = {r["pid"]: r for r in base}
    O = [r for r in base if r["t"] == "overt_only"]
    C = [r for r in base if r["t"] == "covert_only"]
    Bo = [r for r in base if r["t"] == "both"]
    out = {"label": "事後の集計。事前に決めた比較ではない", "B": B, "seed": SEED, "n": {"overt_only": len(O), "covert_only": len(C), "both": len(Bo)}}
    events = defaultdict(list)
    for r in base:
        events[r["event"]].append(r)
    out["n_events"] = len(events)
    unitF = {}
    for e, rs in events.items():
        S = Counter()
        for r in rs:
            S.update(feats(r))
        unitF[e] = S

    # ===== 項目 1 =====
    csubs = sorted({s for r in base for s in r["covert_sub"].split()})
    osubs = sorted({s for r in base for s in r["overt_sub"].split()})
    specs = {}
    for s in csubs:
        specs[f"cs:{s}"] = R(f"cs:{s}:x", f"cs:{s}:n")
    for s in osubs:
        specs[f"os:{s}"] = R(f"os:{s}:x", f"os:{s}:n")
    cross = {"cross_from_overt": R("B:n", ["O:n", "B:n"]), "cross_from_covert": R("B:n", ["C:n", "B:n"])}
    # 項目 5・6 の指定
    for k in ("al", "inv", "ex"):
        den = {"al": "alden", "inv": "n", "ex": "exden"}[k]
        for p in ("a", "m"):
            for g in "OCB":
                specs[f"{p}:{k}:{g}"] = R(f"{p}{g}:{k}", f"{p}{g}:{den}")
            specs[f"{p}:{k}:B-O"] = ("d", specs[f"{p}:{k}:B"], specs[f"{p}:{k}:O"])
            specs[f"{p}:{k}:B-C"] = ("d", specs[f"{p}:{k}:B"], specs[f"{p}:{k}:C"])
    for k in ("own_malware", "bought", "exploited_vuln", "researched_target"):
        for g in "OCB":
            specs[f"inv:{k}:{g}"] = R(f"a{g}:{k}", f"a{g}:n")
        specs[f"inv:{k}:B-O"] = ("d", specs[f"inv:{k}:B"], specs[f"inv:{k}:O"])
        specs[f"inv:{k}:B-C"] = ("d", specs[f"inv:{k}:B"], specs[f"inv:{k}:C"])
    specs["om:C_stealer_or_bank_trojan"] = R("Cs:om", "Cs:n")
    specs["om:C_other"] = R("Co:om", "Co:n")
    for ys in "el":
        for g in "OCB":
            specs[f"y:{ys}:{g}"] = R(f"y{ys}{g}:al", f"y{ys}{g}:alden")
    for s in ("1", "2", "3+"):
        specs[f"nr:{s}"] = R(f"nr{s}:B", f"nr{s}:n")
    specs.update(cross)
    res, tot = bootstrap(unitF, specs)
    for k in ("cross_from_overt", "cross_from_covert"):  # results.json の区間との一致確認
        ci = results["main"]["ci"][k]
        assert abs(res[k]["ci"][0] - ci[0]) < 1e-12 and abs(res[k]["ci"][1] - ci[1]) < 1e-12, k
    print("assert OK: cross_from_* の区間が results.json と一致")
    cnt = lambda key: int(tot[key])
    it1 = {"covert_sub": {}, "overt_sub": {}}
    for s in csubs:
        it1["covert_sub"][s] = {"n": cnt(f"cs:{s}:n"), "with_overt": cnt(f"cs:{s}:x"), **res[f"cs:{s}"]}
    for s in osubs:
        it1["overt_sub"][s] = {"n": cnt(f"os:{s}:n"), "with_covert": cnt(f"os:{s}:x"), **res[f"os:{s}"]}
    it1["both_overt_x_covert"] = dict(Counter(" + ".join(sorted(r["overt_sub"].split())) + " x " + " + ".join(sorted(r["covert_sub"].split()))
                                             for r in Bo).most_common())
    out["item1"] = it1

    # ===== 項目 2 =====
    ms_all = read_mentions()
    ms_by_pid = defaultdict(list)
    for m in ms_all:
        if m.get("pid") in by_pid:
            ms_by_pid[m["pid"]].append(m)
    for pid in by_pid:  # persons.csv の記録数と突き合わせ
        assert len({m["rid"] for m in ms_by_pid[pid]}) == int(by_pid[pid]["n_records"]), pid
    ov_rows = list(csv.DictReader(open(os.path.join(R1, "merge_overrides.tsv"), encoding="utf-8"), delimiter="\t"))
    ov_pairs = {((o["rid_a"], o["name_a"]), (o["rid_b"], o["name_b"])) for o in ov_rows}
    ov_pairs |= {(b, a) for a, b in ov_pairs}
    grp_pids = {l.split("\t")[0] for l in open(os.path.join(R1, "merge_groups.txt"), encoding="utf-8") if "\t" in l}
    same, sep, sep_detail = [], [], Counter()
    cf = lambda s: s.casefold().strip()
    for r in Bo:
        per = [m for m in ms_by_pid[r["pid"]] if m["scope"] == "in" and m["basis"] == "person"]
        byrec = defaultdict(set)
        for m in per:
            for a in m["acts"]:
                byrec[m["rid"]].add(a["type"])
        if any(ts >= {"overt", "covert"} for ts in byrec.values()):
            same.append(r["pid"])
            continue
        sep.append(r["pid"])
        om = [m for m in per if any(a["type"] == "overt" for a in m["acts"])]
        cm = [m for m in per if any(a["type"] == "covert" for a in m["acts"])]
        pairs = [(a, b) for a in om for b in cm]
        manual = any(((str(a["rid"]), a["name"]), (str(b["rid"]), b["name"])) in ov_pairs for a, b in pairs)
        exact = any(cf(a["name"]) == cf(b["name"]) for a, b in pairs)
        in_mg = r["pid"] in grp_pids
        key = "手での統合の組を含む" if manual else ("綴り違いの名寄せだけでつながる（両側で氏名の表記が全て異なる）" if not exact else "同じ表記の氏名でつながる")
        sep_detail[key] += 1
        sep_detail["（参考）merge_groups.txt に載る人（大文字小文字だけの違いも含む）"] += in_mg
        sep_detail["（参考）merge_overrides.tsv の組が 2 つの記載にまたがる人"] += manual
        sep_detail["（参考）上の 2 つのどちらか"] += (in_mg or manual)
    out["item2"] = {"n_both": len(Bo), "same_record": len(same), "separate_records": len(sep), "separate_detail": dict(sep_detail)}

    # ===== 項目 3 =====
    def cr(people):
        o = sum(r["t"] == "overt_only" for r in people)
        c = sum(r["t"] == "covert_only" for r in people)
        b = sum(r["t"] == "both" for r in people)
        return (b / (o + b) if o + b else None), (b / (c + b) if c + b else None)
    full_o, full_c = cr(base)
    loo = {}
    for e in events:
        loo[e] = cr([r for r in base if r["event"] != e])
    lo_o = [v[0] for v in loo.values() if v[0] is not None]
    lo_c = [v[1] for v in loo.values() if v[1] is not None]
    mv = sorted(loo, key=lambda e: -max(abs(loo[e][0] - full_o), abs(loo[e][1] - full_c)))[:5]
    top = []
    for e in mv:
        gc = Counter(g for r in events[e] for g in set(r["groups"].split(";")) if g)
        top.append({"event": e, "n_people": len(events[e]), "n_both": sum(r["t"] == "both" for r in events[e]),
                    "top_groups": [[g, n] for g, n in gc.most_common(2)],
                    "cross_from_overt_without": loo[e][0], "cross_from_covert_without": loo[e][1]})
    out["item3"] = {"full": {"cross_from_overt": full_o, "cross_from_covert": full_c},
                    "cross_from_overt_min": min(lo_o), "cross_from_overt_max": max(lo_o),
                    "cross_from_covert_min": min(lo_c), "cross_from_covert_max": max(lo_c),
                    "top5_by_max_abs_change": top, "n_events_covert_view_under_10pct": sum(1 for v in lo_c if v < 0.10),
                    "n_events": len(events)}

    # ===== 項目 4 =====
    second = M.load_second()
    big = Counter(r["event"] for r in Bo).most_common(1)[0][0]

    def agree(mlist):
        ok = tot_ = unmatched = 0
        cm = Counter()
        for m in mlist:
            if m["scope"] != "in":
                continue
            f1 = M.name_forms(m["name"], [])
            qs = [q for q in (second.get(m["rid"]) or {}).get("persons") or []
                  if isinstance(q, dict) and isinstance(q.get("name"), str)
                  and any(M.same_person(x, y) for x in f1 for y in M.name_forms(q["name"], []))]
            qs = [q for q in qs if q.get("scope", "in") == "in"]
            if not qs:
                unmatched += 1
                continue
            tot_ += 1
            bs = {q.get("basis") for q in qs}
            ok += m["basis"] in bs
            cm[(m["basis"], "/".join(sorted(str(x) for x in bs)))] += 1
        return {"matched": tot_, "agree": ok, "agree_rate": ok / tot_ if tot_ else None, "unmatched": unmatched,
                "confusion": {f"1次={a} 2つ目={b}": n for (a, b), n in sorted(cm.items())}}
    allm = [m for pid in by_pid for m in ms_by_pid[pid]]
    bigm = [m for pid, r in by_pid.items() if r["event"] == big for m in ms_by_pid[pid]]
    big_both = [r for r in Bo if r["event"] == big]
    srcname = {"doj": "doj", "sanction": "sanction", "nonus": "nonus", "nonus_adhoc": "nonus"}
    bb = {"overt": defaultdict(set), "covert": defaultdict(set), "any": defaultdict(set)}
    for r in big_both:
        for m in ms_by_pid[r["pid"]]:
            if m["scope"] != "in" or m["basis"] != "person":
                continue
            for t in {a["type"] for a in m["acts"]}:
                bb[t][srcname.get(m["source"], m["source"])].add(m["rid"])
                bb["any"][srcname.get(m["source"], m["source"])].add(m["rid"])
    nonus_p, nonus_recs = set(), defaultdict(set)
    for r in Bo:
        for m in ms_by_pid[r["pid"]]:
            if m["scope"] == "in" and not is_us(m["url"]):
                nonus_p.add(r["pid"])
                nonus_recs[(m["rid"], host(m["url"]), m["source"])].add(r["pid"])
    nonus_src_p = {r["pid"] for r in Bo if any(m["source"].startswith("nonus") for m in ms_by_pid[r["pid"]] if m["scope"] == "in")}
    out["item4"] = {
        "largest_event": big, "agree_all": agree(allm), "agree_largest_event": agree(bigm),
        "largest_event_n_both": len(big_both),
        "largest_event_type_second": dict(Counter(r["type_second"] for r in big_both).most_common()),
        "largest_event_n_records_by_source": {t: {s: len(v) for s, v in sorted(d.items())} for t, d in bb.items()},
        "largest_event_n_records_by_source_total": {t: len(set().union(*d.values())) if d else 0 for t, d in bb.items()},
        "both_in_non_us_records": len(nonus_p), "both_in_nonus_source": len(nonus_src_p),
        "non_us_records": len(nonus_recs),
        "non_us_records_detail": sorted(([f"{rid} ({h}; {s})", len(p)] for (rid, h, s), p in nonus_recs.items()), key=lambda x: -x[1]),
        "non_us_people_per_record_distribution": dict(sorted(Counter(len(p) for p in nonus_recs.values()).items())),
    }

    # ===== 項目 5 =====
    def dist(people, f):
        c = Counter(f(r) for r in people)
        return {k: c.get(k, 0) for k in ("1", "2", "3+")}
    st = lambda n: "1" if n == 1 else "2" if n == 2 else "3+"
    out["item5"] = {
        "n_records": {GN[g]: dist([r for r in base if GK[r["t"]] == g], lambda r: st(int(r["n_records"]))) for g in "OCB"},
        "n_sources": {GN[g]: dist([r for r in base if GK[r["t"]] == g], lambda r: st(len(r["sources"].split()))) for g in "OCB"},
        "both_share_by_n_records": {s: {"n": cnt(f"nr{s}:n"), "n_both": cnt(f"nr{s}:B"), **res[f"nr:{s}"]} for s in ("1", "2", "3+")},
        "n_records_ge2": {GN[g]: cnt(f"m{g}:n") for g in "OCB"},
        "ge2": {k: {x: res[f"m:{k}:{x}"] for x in ("O", "C", "B", "B-O", "B-C")} for k in ("al", "inv", "ex")},
        "all_for_comparison": {k: {x: res[f"a:{k}:{x}"] for x in ("O", "C", "B", "B-O", "B-C")} for k in ("al", "inv", "ex")},
    }
    # ===== 項目 6 =====
    four = ("own_malware", "bought", "exploited_vuln", "researched_target")
    flag = lambda r: (r["custody"] == "at_large", r["extradition"] == 0, r["sphere"] == "fsu", bool(r["state_link"]))
    ov = Counter(sum(flag(r)) for r in Bo)
    out["item6"] = {
        "invest_items": {k: {x: res[f"inv:{k}:{x}"] for x in ("O", "C", "B", "B-O", "B-C")} for k in four},
        "own_malware_covert_split": {"stealer_or_bank_trojan": {"n": cnt("Cs:n"), **res["om:C_stealer_or_bank_trojan"]},
                                     "other": {"n": cnt("Co:n"), **res["om:C_other"]}},
        "both_overlap_at_large_notreaty_fsu_state": {str(k): ov.get(k, 0) for k in (4, 3, 2, 1, 0)},
        "both_flag_counts": {n: sum(flag(r)[i] for r in Bo) for i, n in enumerate(["at_large", "no_treaty", "fsu", "state_link"])},
        "at_large_by_first_year": {ys: {GN[g]: {"n_known": cnt(f"y{ys}{g}:alden"), **res[f"y:{ys}:{g}"]} for g in "OCB"} for ys in "el"},
    }

    # ===== 項目 7 =====
    cl = clusters_by_groups(base)
    ncl = len(set(cl.values()))
    csizes = Counter(cl.values())
    big_cl = csizes.most_common(3)
    # 塊の中身の確認用（集団名だけ）
    cl_groups = defaultdict(set)
    for r in base:
        for g in r["groups"].split(";"):
            if g:
                cl_groups[cl[r["event"]]].add(g)
    SC = ["cross_from_overt", "cross_from_covert", "age_diff", "fsu_diff", "at_large_diff", "invest_diff"]

    def boot_units(unit_of):
        units = defaultdict(list)
        for r in base:
            units[unit_of(r)].append(r)
        keys = sorted(units)
        rng = random.Random(SEED)
        draws = {k: [] for k in SC}
        for _ in range(B):
            sample = []
            for n, u in enumerate(rng.choices(keys, k=len(keys))):
                for r in units[u]:
                    q = dict(r)
                    q["_ev"] = f"{r['event']}#{n}"
                    sample.append(q)
            c = A.compute(sample)
            for k in SC:
                if c.get(k) is not None:
                    draws[k].append(c[k])
        return {k: {"ci": pct(draws[k]), "n_boot": len(draws[k])} for k in SC}, len(keys)
    pt = A.compute([dict(r, _ev=r["event"]) for r in base])
    ci_ev, n_ev = boot_units(lambda r: r["event"])
    ci_cl, n_cl = boot_units(lambda r: cl[r["event"]])
    for k in SC:
        assert abs(ci_ev[k]["ci"][0] - results["main"]["ci"][k][0]) < 1e-12, k
    out["item7"] = {"n_events": n_ev, "n_clusters": n_cl,
                    "largest_clusters": [{"n_events": n, "n_people": sum(1 for r in base if cl[r["event"]] == c),
                                          "groups": sorted(cl_groups[c])[:12]} for c, n in big_cl],
                    "cluster_size_distribution": dict(sorted(Counter(csizes.values()).items())),
                    "point": {k: pt[k] for k in SC}, "ci_event": ci_ev, "ci_cluster": ci_cl}

    # ===== 項目 8 =====
    adhoc = lambda r: set(r["sources"].split()) == {"nonus_adhoc"}
    grp_only = [r for r in rows if r["in_scope"] and not adhoc(r) and not r["has_person_basis"]]
    inc = {r["pid"] for r in A.build(rows, use_any=True)}
    rest = [r for r in grp_only if r["pid"] not in inc]
    reasons = Counter()
    for r in rest:
        if r["type_any"] == "":
            reasons["型が付かない（対象の行為が overt にも covert にも付いていない）"] += 1
        elif r["skimming_only"] or (not r["overt_sub_any"] and set(r["covert_sub_any"].split()) == {"skimming"}):
            reasons["スキミングだけ"] += 1
        else:
            reasons["その他（retype が空）"] += 1
    # doj の差
    doj_rows = A.load(os.path.join(R1, "persons_doj.csv"))
    doj_base = A.build(doj_rows)
    doj_both = [r for r in doj_base if r["t"] == "both"]
    both_doj = [r for r in Bo if "doj" in r["sources"].split()]
    need_nondoj = within_doj = 0
    for r in both_doj:
        types = set()
        for m in ms_by_pid[r["pid"]]:
            if m["scope"] == "in" and m["basis"] == "person" and m["source"] == "doj":
                types |= {a["type"] for a in m["acts"]}
        if types >= {"overt", "covert"}:
            within_doj += 1
        else:
            need_nondoj += 1
    names_doj_both = {r["name"] for r in doj_both}
    names_main = {r["name"]: r["t"] for r in base}
    doj_both_in_main = Counter(names_main.get(n, "not_in_main") for n in names_doj_both)
    # 切れた記録
    trunc, tdir = {}, {}
    for d in ("chunks", "chunks_n", "chunks_s"):
        for f in sorted(glob.glob(os.path.join(R1, d, "chunk_*.txt"))):
            for blk in re.split(r"\n(?=### ID )", open(f, encoding="utf-8").read()):
                mh = re.match(r"### ID (\d+)", blk)
                mb = re.search(r"^BODY: (.*)$", blk, re.M | re.S)
                if not mh or not mb:
                    continue
                b = mb.group(1).rstrip("\n")
                if b.endswith("[TRUNCATED]") or len(b) == 20000:
                    trunc[int(mh.group(1))] = (b.endswith("[TRUNCATED]"), len(b) == 20000)
                    tdir[int(mh.group(1))] = d
    pm = defaultdict(set)
    for m in ms_all:
        if m["scope"] == "in" and m["rid"] in trunc and m.get("pid"):
            pm[m["rid"]].add(m["pid"])
    allp = set().union(*pm.values()) if pm else set()
    out["item8"] = {
        "group_only_people": len(grp_only), "added_by_including": len(grp_only) - len(rest), "not_added": len(rest),
        "not_added_reasons": dict(reasons),
        "doj": {"both_in_persons_csv_with_doj_record": len(both_doj), "both_types_within_doj_records_alone": within_doj,
                "needs_non_doj_record": need_nondoj, "both_in_persons_doj_csv": len(doj_both),
                "difference": len(both_doj) - len(doj_both),
                "persons_doj_both_matched_by_name_to_main_type": dict(doj_both_in_main)},
        "truncated": {"n_records": len(trunc), "by_dir": dict(Counter(tdir.values())),
                      "ends_with_TRUNCATED": sum(v[0] for v in trunc.values()), "len_exactly_20000": sum(v[1] for v in trunc.values()),
                      "persons_in_scope_all_rows": len(allp), "persons_in_main_649": len(allp & set(by_pid)),
                      "both_in_main": len(allp & {r["pid"] for r in Bo}),
                      "records_with_persons": len(pm)},
    }
    out["spec_notes"] = {"item7_cluster": "集団名を小文字化し英数字以外を空白にそろえ、語単位の包含（Trickbot ⊂ Trickbot Group）か同名の集団を 1 つでも共有する事件をつないだ。3 字未満の 1 語の集団名は使わない"}
    json.dump(out, open(os.path.join(HERE, "p2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(HERE, "p2.md"), "w", encoding="utf-8").write(report(out))
    print("done")


def P(x, nd=1):
    return "—" if x is None else f"{100 * x:.{nd}f}%"


def CI(c, unit="pct"):
    if c[0] is None:
        return "[—]"
    return f"[{100 * c[0]:.1f}, {100 * c[1]:.1f}]" if unit == "pct" else f"[{c[0]:.1f}, {c[1]:.1f}]"


def cell(d):
    return f"{P(d['point'])} {CI(d['ci'])}"


def dcell(d):
    return "—" if d["point"] is None else f"{100 * d['point']:+.1f} {CI(d['ci'])}"


def report(o):
    n = o["n"]
    L = ["# 事後の集計", "",
         "事後の集計。事前に決めた比較ではない。",
         f"対象は主な集計と同じ 649 人（overt_only {n['overt_only']}、covert_only {n['covert_only']}、both {n['both']}）、事件 {o['n_events']} 件。"
         "区間は事件単位のブートストラップ（B=2000、種 20261204、百分位 95%、analysis.run() と同じ方式。項目 7 だけ単位が塊）。"
         "割合は %、差は %ポイント（括弧内は 95% 区間）。多重性は補正していない。個人名は出していない。", ""]
    i1 = o["item1"]
    L += ["## 1 下位区分ごとの重なり", "", "### 隠密型の下位区分ごと: その行為がある人のうち対峙型の行為もある人", "",
          "| 隠密型の下位区分 | n（その行為がある人） | うち対峙型もある | 割合 [95% 区間] |", "|---|---|---|---|"]
    for s, d in i1["covert_sub"].items():
        L.append(f"| {s} | {d['n']} | {d['with_overt']} | {cell(d)} |")
    L += ["", "### 対峙型の下位区分ごと: その行為がある人のうち隠密型の行為もある人", "",
          "| 対峙型の下位区分 | n（その行為がある人） | うち隠密型もある | 割合 [95% 区間] |", "|---|---|---|---|"]
    for s, d in i1["overt_sub"].items():
        L.append(f"| {s} | {d['n']} | {d['with_covert']} | {cell(d)} |")
    L += ["", f"### both の人の overt_sub × covert_sub（n={n['both']}）", "", "| 組み合わせ | 人数 |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in i1["both_overt_x_covert"].items()] + [""]
    i2 = o["item2"]
    L += ["## 2 同じ記録か別の記録か", "", f"both {i2['n_both']} 人（person 水準の記載の acts から）。", "",
          "| 区分 | 人数 |", "|---|---|",
          f"| (a) 対峙型と隠密型の行為が同じ 1 つの記録に両方ある | {i2['same_record']} |",
          f"| (b) 別々の記録にだけある | {i2['separate_records']} |"]
    L += [f"| (b) の内訳: {k} | {v} |" for k, v in i2["separate_detail"].items()] + [""]
    i3 = o["item3"]
    L += ["## 3 事件を 1 つずつ抜く", "", f"全体: 対峙型の行為がある人のうち隠密型もある割合 {P(i3['full']['cross_from_overt'])}、隠密型の行為がある人のうち対峙型もある割合 {P(i3['full']['cross_from_covert'])}（n=649、事件 {i3['n_events']} 件）。", "",
          "| 割合 | 最小 | 最大 |", "|---|---|---|",
          f"| 対峙型の行為がある人のうち隠密型もある | {P(i3['cross_from_overt_min'])} | {P(i3['cross_from_overt_max'])} |",
          f"| 隠密型の行為がある人のうち対峙型もある | {P(i3['cross_from_covert_min'])} | {P(i3['cross_from_covert_max'])} |", "",
          f"隠密型から見た割合（隠密型の行為がある人のうち対峙型もある割合）が 10% 未満になる事件: {i3['n_events_covert_view_under_10pct']} 件（{i3['n_events']} 件中）。", "",
          "動きが大きい上位 5 事件（2 つの割合の変化の絶対値の大きい方で順位づけ。人数は 649 人のうち）", "",
          "| 事件 ID | 人数（うち both） | groups 列の上位 2（人数） | 除いたときの 対峙型から見た割合 | 隠密型から見た割合 |", "|---|---|---|---|---|"]
    for t in i3["top5_by_max_abs_change"]:
        L.append(f"| {t['event']} | {t['n_people']} ({t['n_both']}) | " + "、".join(f"{g} ({c})" for g, c in t["top_groups"]) +
                 f" | {P(t['cross_from_overt_without'])} | {P(t['cross_from_covert_without'])} |")
    L.append("")
    i4 = o["item4"]
    L += ["## 4 根拠の水準と最大の事件", "",
          "1 次と 2 つ目のモデルの basis（person／group）の一致。1 次の記載（scope=in）に、同じ記録の 2 つ目のモデルの記載を名前（merge.py と同じ照合）で対応づけた。", "",
          "| 範囲 | 対応が取れた記載 n | 一致 | 一致率 | 対応が取れなかった |", "|---|---|---|---|---|"]
    for k, lab in (("agree_all", "649 人の全記載"), ("agree_largest_event", f"最大の事件 {i4['largest_event']}")):
        a = i4[k]
        L.append(f"| {lab} | {a['matched']} | {a['agree']} | {P(a['agree_rate'])} | {a['unmatched']} |")
    L += ["", f"### 最大の事件 {i4['largest_event']} の both {i4['largest_event_n_both']} 人", "",
          "type_second の内訳（n=%d）: " % i4["largest_event_n_both"] + "、".join(f"{k} {v}" for k, v in i4["largest_event_type_second"].items()), "",
          "その人たちの行為が書かれている記録の件数（出どころ別、重複なしの記録数）", "", "| 行為 | doj | sanction | nonus | 合計 |", "|---|---|---|---|---|"]
    for t, lab in (("overt", "対峙型の行為"), ("covert", "隠密型の行為")):
        d = i4["largest_event_n_records_by_source"].get(t, {})
        L.append(f"| {lab} | {d.get('doj', 0)} | {d.get('sanction', 0)} | {d.get('nonus', 0)} | {i4['largest_event_n_records_by_source_total'][t]} |")
    L += ["", f"### both {n['both']} 人のうち米国以外の記録に出る人", "",
          f"- 米国以外の記録（URL が米司法省・米財務省以外）に出る人: {i4['both_in_non_us_records']} 人（n={n['both']}）。出どころが nonus の記録に出る人: {i4['both_in_nonus_source']} 人。",
          f"- その記載がある記録: {i4['non_us_records']} 件。1 記録あたりの both の人数の分布（人数: 記録数）: " +
          "、".join(f"{k}人: {v}件" for k, v in i4["non_us_people_per_record_distribution"].items()), "",
          "| 記録（ID、ホスト、出どころ） | both の人数 |", "|---|---|"]
    L += [f"| {a} | {b} |" for a, b in i4["non_us_records_detail"][:10]] + [""]
    i5 = o["item5"]
    L += ["## 5 記録の厚み", "", "### 記録数（n_records）と出どころの数の分布（人数）", "",
          "| 群 | n | 記録 1 件 | 2 件 | 3 件以上 | 出どころ 1 | 2 | 3 以上 |", "|---|---|---|---|---|---|---|---|"]
    for g in ("overt_only", "covert_only", "both"):
        a, b = i5["n_records"][g], i5["n_sources"][g]
        L.append(f"| {g} | {n[g]} | {a['1']} | {a['2']} | {a['3+']} | {b['1']} | {b['2']} | {b['3+']} |")
    L += ["", "### 記録数で層別した both の割合（群の人の中で both が占める割合）", "", "| 記録数 | n | both | 割合 [95% 区間] |", "|---|---|---|---|"]
    for s, d in i5["both_share_by_n_records"].items():
        L.append(f"| {s} | {d['n']} | {d['n_both']} | {cell(d)} |")
    ng = i5["n_records_ge2"]
    L += ["", f"### 記録数が 2 以上の人に限った差（n: overt_only {ng['overt_only']}、covert_only {ng['covert_only']}、both {ng['both']}）", "",
          "| 項目 | overt_only | covert_only | both | both − overt_only | both − covert_only | （全員の差: both − overt_only） | （全員の差: both − covert_only） |", "|---|---|---|---|---|---|---|---|"]
    for k, lab in (("al", "未逮捕（身柄の記載がある人のうち）"), ("inv", "元手の印"), ("ex", "条約のある国に住む（居住国が分かる人のうち）")):
        a, al = i5["ge2"][k], i5["all_for_comparison"][k]
        L.append(f"| {lab} | {cell(a['O'])} | {cell(a['C'])} | {cell(a['B'])} | {dcell(a['B-O'])} | {dcell(a['B-C'])} | {dcell(al['B-O'])} | {dcell(al['B-C'])} |")
    L.append("")
    i6 = o["item6"]
    L += ["## 6 差の中身", "", "### 元手の印の 4 項目（n: overt_only %d、covert_only %d、both %d）" % (n["overt_only"], n["covert_only"], n["both"]), "",
          "| 項目 | overt_only | covert_only | both | both − overt_only | both − covert_only |", "|---|---|---|---|---|---|"]
    for k, d in i6["invest_items"].items():
        L.append(f"| {k} | {cell(d['O'])} | {cell(d['C'])} | {cell(d['B'])} | {dcell(d['B-O'])} | {dcell(d['B-C'])} |")
    s = i6["own_malware_covert_split"]
    L += ["", "### covert_only の own_malware の割合", "", "| 区分 | n | 割合 [95% 区間] |", "|---|---|---|",
          f"| stealer か bank_trojan を持つ人 | {s['stealer_or_bank_trojan']['n']} | {cell(s['stealer_or_bank_trojan'])} |",
          f"| それ以外 | {s['other']['n']} | {cell(s['other'])} |", "",
          f"### both の中で 未逮捕・条約のない国に住む・旧ソ連・国家との関係 が重なる人数（n={n['both']}）", "",
          "個別の該当人数: " + "、".join(f"{k} {v}" for k, v in i6["both_flag_counts"].items()) + "（居住国・国籍が不明な人は該当にしていない）", "",
          "| 重なる数 | 人数 |", "|---|---|"]
    L += [f"| {k} つ | {v} |" for k, v in i6["both_overlap_at_large_notreaty_fsu_state"].items()]
    L += ["", "### 最初の記録の年で層別した未逮捕の割合（身柄の記載がある人のうち）", "", "| 層 | overt_only | covert_only | both |", "|---|---|---|---|"]
    for ys, lab in (("e", "2020 年まで"), ("l", "2021 年から")):
        d = i6["at_large_by_first_year"][ys]
        L.append(f"| {lab} | " + " | ".join(f"{cell(d[g])}（n={d[g]['n_known']}）" for g in ("overt_only", "covert_only", "both")) + " |")
    L.append("")
    i7 = o["item7"]
    L += ["## 7 同じ集団の事件をまとめ直す", "",
          f"事件 {i7['n_events']} 件 → 塊 {i7['n_clusters']} 個（n=649 人）。つなぎ方: " + o["spec_notes"]["item7_cluster"] + "。", "",
          "塊の大きさの分布（事件数: 塊の数）: " + "、".join(f"{k}件: {v}個" for k, v in i7["cluster_size_distribution"].items()), "",
          "大きい塊 上位 3（集団名の一部）", "", "| 事件数 | 人数 | 集団名 |", "|---|---|---|"]
    L += [f"| {c['n_events']} | {c['n_people']} | {'、'.join(c['groups'])} |" for c in i7["largest_clusters"]]
    L += ["", "| 指標 | 点推定 | 区間（事件単位） | 区間（塊単位） | 幅（事件→塊） |", "|---|---|---|---|---|"]
    names = {"cross_from_overt": "対峙型の行為がある人のうち隠密型もある割合 (%)", "cross_from_covert": "隠密型の行為がある人のうち対峙型もある割合 (%)",
             "age_diff": "年齢の中央値の差 overt_only − covert_only (歳)", "fsu_diff": "旧ソ連の割合の差 overt_only − covert_only (%ポイント)",
             "at_large_diff": "未逮捕の割合の差 overt_only − covert_only (%ポイント)", "invest_diff": "元手の印の割合の差 overt_only − covert_only (%ポイント)"}
    for k, lab in names.items():
        sc = 1 if k == "age_diff" else 100
        a, b = i7["ci_event"][k]["ci"], i7["ci_cluster"][k]["ci"]
        p = i7["point"][k]
        wa, wb = (a[1] - a[0]) * sc, (b[1] - b[0]) * sc
        f = lambda c: f"[{c[0] * sc:.1f}, {c[1] * sc:.1f}]"
        L.append(f"| {lab} | {p * sc:.1f} | {f(a)} | {f(b)} | {wa:.1f} → {wb:.1f}（{wb / wa:.2f} 倍） |")
    L.append("")
    i8 = o["item8"]
    L += ["## 8 注記用の数", "",
          f"- 集団としての記載だけの人 {i8['group_only_people']} 人のうち、「含める」の確認で増えるのは {i8['added_by_including']} 人。残り {i8['not_added']} 人の内訳: " +
          "、".join(f"{k} {v}" for k, v in i8["not_added_reasons"].items()) + "。"]
    d = i8["doj"]
    L += [f"- persons.csv（649 人）で米司法省の記録に出る both: {d['both_in_persons_csv_with_doj_record']} 人。persons_doj.csv での both: {d['both_in_persons_doj_csv']} 人。差 {d['difference']} 人。",
          f"  - 差の理由の数: 米司法省の記録だけで両方の型がそろう人 {d['both_types_within_doj_records_alone']} 人、型がそろうのに他の出どころ（sanction・nonus）の記録が要る人 {d['needs_non_doj_record']} 人。",
          f"  - persons_doj.csv の both を氏名で主な集計に対応づけたときの主な集計での型: " + "、".join(f"{k} {v}" for k, v in d["persons_doj_both_matched_by_name_to_main_type"].items()) + "。"]
    t = i8["truncated"]
    L += [f"- 本文を 2 万字で切った記録（BODY が [TRUNCATED] で終わる、または 2 万字ちょうど）: {t['n_records']} 件（束ごと: " + "、".join(f"{k} {v}" for k, v in t["by_dir"].items()) +
          f"。[TRUNCATED] で終わる {t['ends_with_TRUNCATED']}、ちょうど 2 万字 {t['len_exactly_20000']}）。",
          f"  - その記録に（対象の行為がある記載として）出る人: persons.csv 全体で {t['persons_in_scope_all_rows']} 人、主な集計の 649 人のうち {t['persons_in_main_649']} 人（うち both {t['both_in_main']} 人）。人が出る記録は {t['records_with_persons']} 件。", ""]
    return "\n".join(L)


if __name__ == "__main__":
    main()
