#!/usr/bin/env python3
"""r2/posthoc2/p4: 事後の集計（事前に決めた比較ではない）。
A. 混ぜた束の読み直し（r2/extra/shuffle）、B. 読んでいない発表の抜き取り（r2/extra/unread）、
C. 対峙型の側の 4 つの升（主な集計の人）。
r1/analysis.py の load/build、r1/agreement.py の kappa/type_label、r1/merge.py の正規化関数を import して使う
（main() は呼ばない）。入力は読むだけ。個人名は出力しない。標準ライブラリだけ。
2 つ目のモデルの抜き取り分（coded2）が途中でも動く。そろったら動かし直せば全件になる。
出力: p4.json、p4.md"""
import csv
import glob
import json
import math
import os
import random
import statistics
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
R1 = os.path.join(ROOT, "r1")
SH = os.path.join(ROOT, "r2", "extra", "shuffle")
UN = os.path.join(ROOT, "r2", "extra", "unread")
sys.path.insert(0, R1)
sys.dont_write_bytecode = True
import analysis as A  # noqa: E402
import agreement as G  # noqa: E402
from merge import name_forms, same_person, norm_tokens, country, load_index  # noqa: E402

B, SEED = A.B, A.SEED
assert (B, SEED) == (2000, 20261204)
N_UNREAD_TOTAL = 8784
GROUPS = ["A", "B", "C"]
TYPES = ["overt_only", "covert_only", "both", "none"]
TJ = {"overt_only": "対峙型だけ", "covert_only": "隠密型だけ", "both": "両方", "none": "行為なし"}
CUST6 = {"extradited", "arrested", "held_abroad", "at_large", "deceased", "not_stated"}


# ---------- 共通 ----------
def jl(path):
    out = []
    for line in open(path, encoding="utf-8"):
        if line.strip():
            try:
                out.append(json.loads(line))
            except Exception:
                pass
    return out


def agree(pairs):
    return (sum(a == b for a, b in pairs) / len(pairs)) if pairs else None


def stat(pairs, with_kappa=True):
    d = {"n": len(pairs), "agree": agree(pairs)}
    if with_kappa:
        d["kappa"] = G.kappa(pairs)
    return d


def wilson(k, n, z=1.959964):
    if n == 0:
        return [None, None]
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [max(0.0, c - h), min(1.0, c + h)]


def pc(x, nd=1):
    return "—" if x is None else f"{100 * x:.{nd}f}%"


def kf(x):
    return "—" if x is None else f"{x:.3f}"


def persons_of(rec):
    return [p for p in (rec.get("persons") or []) if isinstance(p, dict) and isinstance(p.get("name"), str)]


def match(Ap, Bp, alias_b):
    """agreement.py と同じ対応の取り方。alias_b が True なら Bp 側の別名も使う。"""
    used, pairs, only1 = set(), [], 0
    for p in Ap:
        fa = name_forms(p["name"], p.get("aliases"))
        hit = None
        for j, q in enumerate(Bp):
            if j in used:
                continue
            fb = name_forms(q["name"], q.get("aliases") if alias_b else [])
            if fa and fb and (fa[0] == fb[0] or any(same_person(x, y) for x in fa for y in fb)):
                hit = j
                break
        if hit is None:
            only1 += 1
            continue
        used.add(hit)
        pairs.append((p, Bp[hit]))
    return pairs, only1, len(Bp) - len(used)


def cust3(c):
    if c == "at_large":
        return "at_large"
    if c in ("arrested", "extradited", "held_abroad"):
        return "held"
    return "not_stated"


def cust6(c):
    return c if c in CUST6 else "not_stated"


def nat_set(p):
    s = set()
    for c in p.get("nationality") or []:
        c = country(c)
        if c:
            s.add(c)
    return frozenset(s)


def age_of(p):
    a = p.get("age")
    return int(a) if isinstance(a, (int, float)) and not isinstance(a, bool) else None


# ---------- A ----------
def part_a():
    first = {}
    for f in sorted(glob.glob(os.path.join(R1, "coded", "out_*.jsonl"))):
        for r in jl(f):
            first[r["id"]] = r
    idx = json.load(open(os.path.join(SH, "index.json"), encoding="utf-8"))
    grp = {x["id"]: x["group"] for x in idx}
    re_ = {}
    for f in sorted(glob.glob(os.path.join(SH, "coded", "out_x*.jsonl"))):
        for r in jl(f):
            re_[r["id"]] = r
    second = {}
    for f in sorted(glob.glob(os.path.join(R1, "coded2", "*.jsonl"))):
        for r in jl(f):
            if isinstance(r.get("parsed"), dict):
                second[r["id"]] = r["parsed"]
    ids = sorted(grp)
    out = {"n_index": len(ids), "n_reread": len([i for i in ids if i in re_]),
           "n_by_group": dict(Counter(grp.values()))}
    ids = [i for i in ids if i in re_ and i in first]
    out["n_used"] = len(ids)

    # A1
    sc = {g: Counter() for g in GROUPS}
    for i in ids:
        sc[grp[i]][(first[i].get("in_scope"), re_[i].get("in_scope"))] += 1
    out["a1_in_scope"] = {g: {f"{a}|{b}": n for (a, b), n in c.items()} for g, c in sc.items()}
    pairs = [(first[i].get("in_scope"), re_[i].get("in_scope")) for i in ids]
    out["a1_total"] = {**stat(pairs), "changed": sum(a != b for a, b in pairs),
                       "changed_by_group": {g: sum(n for (a, b), n in sc[g].items() if a != b) for g in GROUPS},
                       "n_by_group": {g: sum(sc[g].values()) for g in GROUPS}}

    def run_match(other, alias_b, only_other_ids=False):
        res, o1, o2 = [], 0, 0
        per_g = {g: [0, 0, 0] for g in GROUPS}
        for i in ids:
            if only_other_ids and i not in other:
                continue
            pr, a_, b_ = match(persons_of(first[i]), persons_of(other[i]), alias_b)
            o1 += a_
            o2 += b_
            per_g[grp[i]][0] += len(pr)
            per_g[grp[i]][1] += a_
            per_g[grp[i]][2] += b_
            res += [(i, grp[i], p, q) for p, q in pr]
        return res, o1, o2, per_g

    m, o1, o2, per_g = run_match(re_, True)
    out["a2_match"] = {"both": len(m), "only_orig": o1, "only_reread": o2,
                       "by_group": {g: {"both": v[0], "only_orig": v[1], "only_reread": v[2]} for g, v in per_g.items()}}
    S1 = [x for x in m if x[2].get("scope", "in") == "in"]  # 元の側が in
    S2 = [x for x in S1 if x[3].get("scope", "in") == "in"]  # 両方が in
    out["a2_n_S1_orig_in"], out["a2_n_S2_both_in"] = len(S1), len(S2)

    KEYS = ("overt_only->both", "covert_only->both", "both->overt_only", "both->covert_only")

    def type_block(S):
        tl = lambda x: (G.type_label(x[2]), G.type_label(x[3]))
        tp = [tl(x) for x in S]
        d = {"all": stat(tp), "by_group": {}, "matrix": {f"{a}|{b}": n for (a, b), n in sorted(Counter(tp).items())}}
        for g in GROUPS:
            pg = [tl(x) for x in S if x[1] == g]
            d["by_group"][g] = stat(pg)
            d["by_group"][g]["off_diagonal"] = {f"{a}->{b}": n for (a, b), n in sorted(Counter(x for x in pg if x[0] != x[1]).items())}
        cnt = Counter(tp)
        d["key_counts"] = {k: cnt[tuple(k.split("->"))] for k in KEYS}
        return d

    out["a2_type_primary_orig_in"] = type_block(S1)
    out["a2_type_both_in"] = type_block(S2)

    bs = [(x[2].get("basis"), x[3].get("basis")) for x in S2]
    out["a3_basis"] = {"all": stat(bs), "matrix": {f"{a}|{b}": n for (a, b), n in sorted(Counter(bs).items(), key=str)},
                       "by_group": {g: stat([(x[2].get("basis"), x[3].get("basis")) for x in S2 if x[1] == g]) for g in GROUPS}}

    def attr(name, fn, with_kappa=False, sub=None):
        pr = [(fn(x[2]), fn(x[3])) for x in S2]
        if sub:
            pr = [x for x in pr if sub(x)]
        return {"name": name, **stat(pr, with_kappa)}

    inv = lambda k: (lambda p: bool((p.get("investment") or {}).get(k)))
    out["a4_attrs"] = [
        attr("age（両方 null も一致に数える）", age_of),
        attr("age（どちらかに値がある記載だけ）", age_of, sub=lambda x: x[0] is not None or x[1] is not None),
        attr("nationality（集合が同じ）", nat_set),
        attr("residence", lambda p: country(p.get("residence"))),
        attr("custody（6 区分）", lambda p: cust6(p.get("custody")), True),
        attr("custody（未逮捕／確保／記載なし）", lambda p: cust3(p.get("custody")), True),
        attr("accomplices_stated", lambda p: bool(p.get("accomplices_stated")), True),
        attr("state_link", lambda p: bool(p.get("state_link")), True),
        attr("own_malware", inv("own_malware"), True),
        attr("bought", inv("bought"), True),
        attr("exploited_vuln", inv("exploited_vuln"), True),
        attr("researched_target", inv("researched_target"), True),
    ]

    m2, q1, q2, _ = run_match(second, False, only_other_ids=True)
    T1 = [x for x in m2 if x[2].get("scope", "in") == "in"]
    T2 = [x for x in T1 if x[3].get("scope", "in") == "in"]
    tl = lambda x: (G.type_label(x[2]), G.type_label(x[3]))
    out["a5_second"] = {
        "n_records": len([i for i in ids if i in second]),
        "match": {"both": len(m2), "only_orig": q1, "only_second": q2},
        "primary_orig_in": {"all": stat([tl(x) for x in T1]),
                            "by_group": {g: stat([tl(x) for x in T1 if x[1] == g]) for g in GROUPS}},
        "both_in": {"all": stat([tl(x) for x in T2])},
    }
    return out


# ---------- B ----------
def person_type_info(p):
    acts = [a for a in p.get("acts") or [] if isinstance(a, dict) and a.get("type") in ("overt", "covert")]
    ts = {a["type"] for a in acts}
    t = {frozenset(["overt"]): "overt_only", frozenset(["covert"]): "covert_only",
         frozenset(["overt", "covert"]): "both"}.get(frozenset(ts), "")
    osub = sorted({str(a.get("subtype")) for a in acts if a["type"] == "overt"})
    csub = sorted({str(a.get("subtype")) for a in acts if a["type"] == "covert"})
    skim = (t == "covert_only" and csub == ["skimming"])
    return t, osub, csub, skim


def classify_record(rec):
    r = {"scope_in": 0, "basis": Counter(), "types": Counter(), "osub": Counter(), "csub": Counter(),
         "skim": 0, "no_type": 0, "main": 0}
    for p in persons_of(rec):
        if p.get("scope", "in") != "in":
            continue
        r["scope_in"] += 1
        r["basis"][p.get("basis")] += 1
        if p.get("basis") != "person":
            continue
        t, osub, csub, skim = person_type_info(p)
        if not t:
            r["no_type"] += 1
            continue
        r["types"][t] += 1
        r["osub"].update(osub)
        r["csub"].update(csub)
        if skim:
            r["skim"] += 1
        else:
            r["main"] += 1
    return r


def part_b():
    idx = json.load(open(os.path.join(UN, "index.json"), encoding="utf-8"))
    meta = {x["id"]: x for x in idx}
    first = {}
    for f in sorted(glob.glob(os.path.join(UN, "coded", "out_u*.jsonl"))):
        for r in jl(f):
            first[r["id"]] = r
    second = {}
    for f in sorted(glob.glob(os.path.join(UN, "coded2", "qwen_u*.jsonl"))):
        for r in jl(f):
            if isinstance(r.get("parsed"), dict):
                second[r["id"]] = r["parsed"]
    out = {"n_index": len(meta), "n_first": len(first), "n_second": len(second)}
    ids = sorted(meta)
    ids1 = [i for i in ids if i in first]
    c1 = Counter(first[i].get("in_scope") for i in ids1)
    out["b1_in_scope"] = dict(c1)
    out["b1_no_reasons"] = dict(Counter(first[i].get("out_reason") for i in ids1 if first[i].get("in_scope") == "no").most_common())
    yes = [i for i in ids1 if first[i].get("in_scope") == "yes"]
    agg = {"scope_in": 0, "basis": Counter(), "types": Counter(), "osub": Counter(), "csub": Counter(), "skim": 0, "no_type": 0, "main": 0}
    rec_main = rec_in = 0
    for i in yes:
        c = classify_record(first[i])
        for k in agg:
            if isinstance(agg[k], Counter):
                agg[k].update(c[k])
            else:
                agg[k] += c[k]
        rec_main += int(c["main"] >= 1)
        rec_in += int(c["scope_in"] >= 1)
    out["b1_yes_persons"] = {"n_yes_records": len(yes), "n_records_with_scope_in_person": rec_in,
                             "persons_scope_in": agg["scope_in"],
                             "basis": dict(agg["basis"]), "type_person_basis": dict(agg["types"]),
                             "no_type_person_basis": agg["no_type"],
                             "overt_subtypes": dict(agg["osub"]), "covert_subtypes": dict(agg["csub"]),
                             "skimming_only": agg["skim"], "main_set_persons": agg["main"],
                             "records_with_main_set_person": rec_main}
    both_ids = [i for i in ids1 if i in second]
    pairs = [(first[i].get("in_scope"), second[i].get("in_scope")) for i in both_ids]
    cats = ["yes", "no", "unclear"]
    out["b2"] = {"n_second": len(second), "second_in_scope": dict(Counter(second[i].get("in_scope") for i in second)),
                 "n_both": len(both_ids),
                 "table_first_second": {f"{a}|{b}": sum(1 for x in pairs if x == (a, b)) for a in cats for b in cats},
                 **stat(pairs)}

    def est_of(k, n):
        lo, hi = wilson(k, n)
        p = k / n if n else None
        return {"k": k, "n": n, "p": p, "ci": [lo, hi],
                "est": None if p is None else p * N_UNREAD_TOTAL,
                "est_ci": [None if lo is None else lo * N_UNREAD_TOTAL, None if hi is None else hi * N_UNREAD_TOTAL]}

    est = {"first_yes": est_of(sum(1 for i in ids1 if first[i].get("in_scope") == "yes"), len(ids1)),
           "first_main_record": est_of(rec_main, len(ids1)),
           "both_yes": est_of(sum(1 for i in both_ids if first[i].get("in_scope") == "yes" and second[i].get("in_scope") == "yes"), len(both_ids)),
           "either_yes": est_of(sum(1 for i in both_ids if first[i].get("in_scope") == "yes" or second[i].get("in_scope") == "yes"), len(both_ids)),
           "first_yes_same_n_as_second": est_of(sum(1 for i in both_ids if first[i].get("in_scope") == "yes"), len(both_ids))}
    idx_r1 = load_index()
    r1first = {}
    for f in sorted(glob.glob(os.path.join(R1, "coded", "out_*.jsonl"))):
        for r in jl(f):
            r1first[r["id"]] = r
    doj = [i for i, v in idx_r1.items() if v.get("source", "doj") == "doj" and i in r1first]
    read_yes = sum(1 for i in doj if r1first[i].get("in_scope") == "yes")
    read_main = sum(1 for i in doj if r1first[i].get("in_scope") == "yes" and classify_record(r1first[i])["main"] >= 1)
    out["b3_read"] = {"n_doj_read": len(doj), "read_yes": read_yes, "read_main_records": read_main}

    def recall(Y, e):
        if e["est"] is None:
            return None
        lo_e, hi_e = e["est_ci"]
        return {"point": Y / (Y + e["est"]), "low": Y / (Y + hi_e), "high": Y / (Y + lo_e) if (Y + lo_e) else None}
    out["b3_estimates"] = est
    out["b3_recall"] = {"first_yes": recall(read_yes, est["first_yes"]),
                        "first_main_record": recall(read_main, est["first_main_record"])}

    known = []
    for r in csv.DictReader(open(os.path.join(R1, "persons.csv"), encoding="utf-8")):
        fs = [norm_tokens(r["name"])] + [norm_tokens(v) for v in (r.get("variants") or "").split(" / ")]
        known.append([f for f in fs if len(f) >= 2])
    exact_set = {tuple(f) for fs in known for f in fs}
    n_pers = n_exact = n_any = 0
    for i in yes:
        for p in persons_of(first[i]):
            if p.get("scope", "in") != "in":
                continue
            n_pers += 1
            fa = name_forms(p["name"], p.get("aliases"))
            if not fa:
                continue
            if any(tuple(f) in exact_set for f in fa):
                n_exact += 1
                n_any += 1
            elif any(same_person(f, g) for f in fa for fs in known for g in fs):
                n_any += 1
    out["b4_known"] = {"scope_in_persons": n_pers, "exact_normalized_in_persons_csv": n_exact,
                       "exact_or_same_person_rule": n_any}
    out["b4_term"] = dict(Counter(meta[i].get("term") for i in yes).most_common())
    out["b4_term_all300"] = dict(Counter(meta[i].get("term") for i in ids).most_common())
    out["b4_year_yes"] = dict(sorted(Counter((meta[i].get("date") or "")[:4] for i in yes).items()))
    out["b4_year_all300"] = dict(sorted(Counter((meta[i].get("date") or "")[:4] for i in ids).items()))
    return out


# ---------- C ----------
def c_metrics(v):
    ages = [r["age"] for r in v if r["age"] is not None]
    fs = [r["sphere"] == "fsu" for r in v if r["sphere"]]
    kn = [r["custody"] == "at_large" for r in v if r["custody"] in A.DETAINED + ("at_large",)]
    ex = [r["extradition"] for r in v if r["extradition"] is not None]
    sh = lambda xs: (sum(xs) / len(xs)) if xs else None
    return {"age_median": statistics.median(ages) if ages else None, "fsu": sh(fs), "at_large": sh(kn),
            "solo": sh([r["solo"] for r in v]), "invest_any": sh([r["invest_any"] for r in v]),
            "own_malware": sh([int(r["own_malware"] or 0) for r in v]), "extradition": sh(ex),
            "state_link": sh([r["state_link"] for r in v])}


def c_boot(v):
    point = c_metrics(v)
    ev = defaultdict(list)
    for r in v:
        ev[r["event"]].append(r)
    keys = sorted(ev)
    rng = random.Random(SEED)
    draws = defaultdict(list)
    for _ in range(B):
        s = []
        for e in rng.choices(keys, k=len(keys)):
            s += ev[e]
        for k, x in c_metrics(s).items():
            if x is not None:
                draws[k].append(x)
    ci = {}
    for k in point:
        d = sorted(draws[k])
        ci[k] = [d[int(0.025 * (len(d) - 1))], d[int(0.975 * (len(d) - 1))]] if len(d) >= B * 0.5 else [None, None]
    cnt = {"known_custody": sum(1 for r in v if r["custody"] in A.DETAINED + ("at_large",)),
           "known_sphere": sum(1 for r in v if r["sphere"]), "known_age": sum(1 for r in v if r["age"] is not None),
           "known_extradition": sum(1 for r in v if r["extradition"] is not None)}
    return {"n_people": len(v), "n_events": len(keys), "point": point, "ci": ci, "n_known": cnt}


def part_c():
    rows = A.load(os.path.join(R1, "persons.csv"))
    base = A.build(rows)
    ext = lambda r: set(r["overt_sub"].split()) == {"extortion_only"}
    ran = lambda r: "ransomware" in r["overt_sub"].split()
    O = [r for r in base if r["t"] == "overt_only"]
    Bo = [r for r in base if r["t"] == "both"]
    G6 = [("covert_only", [r for r in base if r["t"] == "covert_only"]),
          ("overt_only_extortion_only", [r for r in O if ext(r)]),
          ("overt_only_includes_ransomware", [r for r in O if ran(r)]),
          ("both_overt_extortion_only", [r for r in Bo if ext(r)]),
          ("both_overt_includes_ransomware", [r for r in Bo if ran(r)]),
          ("both_all", Bo)]
    out = {"n_main": len(base), "n_overt_sub_unclassified": sum(1 for r in O + Bo if not ext(r) and not ran(r))}
    out["groups"] = {k: c_boot(v) for k, v in G6}
    return out


# ---------- D ----------
D_KEYS = ["age_median", "fsu", "at_large", "solo", "invest_any", "own_malware", "extradition", "state_link"]
D_NAMES = {"age_median": "年齢の中央値", "fsu": "旧ソ連", "at_large": "未逮捕", "solo": "単独", "invest_any": "元手の印（どれか）",
           "own_malware": "own_malware", "extradition": "条約のある国", "state_link": "国家との関係"}
D_PAIRS = [("R_minus_X", "R", "X"), ("X_minus_C", "X", "C"), ("R_minus_C", "R", "C")]


def d_split(people):
    ext = lambda r: set(r["overt_sub"].split()) == {"extortion_only"}
    ran = lambda r: "ransomware" in r["overt_sub"].split()
    X = [r for r in people if r["t"] in ("overt_only", "both") and ext(r)]
    R = [r for r in people if r["t"] in ("overt_only", "both") and ran(r)]
    C = [r for r in people if r["t"] == "covert_only"]
    return X, R, C


def d_extract(people):
    X, R, C = d_split(people)
    m = {"X": c_metrics(X), "R": c_metrics(R), "C": c_metrics(C)}
    out = {}
    for k in D_KEYS:
        for g in "XRC":
            out[f"{k}.{g}"] = m[g][k]
        for nm, a_, b_ in D_PAIRS:
            va, vb = m[a_][k], m[b_][k]
            out[f"{k}.{nm}"] = None if va is None or vb is None else va - vb
    return out


def d_boot(people):
    X, R, C = d_split(people)
    ppl = X + R + C
    point = d_extract(ppl)
    ev = defaultdict(list)
    for r in ppl:
        ev[r["event"]].append(r)
    keys = sorted(ev)
    rng = random.Random(SEED)
    draws = defaultdict(list)
    for _ in range(B):
        smp = []
        for e in rng.choices(keys, k=len(keys)):
            smp += ev[e]
        for k, v in d_extract(smp).items():
            if v is not None:
                draws[k].append(v)
    ci = {}
    for k in point:
        d = sorted(draws[k])
        ci[k] = [d[int(0.025 * (len(d) - 1))], d[int(0.975 * (len(d) - 1))]] if len(d) >= B * 0.5 else [None, None]
    n = {g: {"people": len(v), "events": len({r["event"] for r in v})} for g, v in (("X", X), ("R", R), ("C", C))}
    return {"n": n, "n_events_all": len(keys), "point": point, "ci": ci}


def part_d():
    rows = A.load(os.path.join(R1, "persons.csv"))
    base = A.build(rows)
    X, R, C = d_split(base)
    assert len(X) == 46 and len(R) == 96, (len(X), len(R))
    big = Counter(r["event"] for r in base if r["t"] == "both").most_common(1)[0][0]
    doj = A.build(A.load(os.path.join(R1, "persons_doj.csv")))
    conds = {"main": base, "excl_largest_both_event": [r for r in base if r["event"] != big], "doj_only": doj}
    out = {"assert_n": {"X": len(X), "R": len(R)}}
    for k, v in conds.items():
        out[k] = d_boot(v)
    return out


# ---------- 出力 ----------
def render(a, b, c):
    L = ["# p4 読み直しと抜き取りの集計（自動生成。r2/posthoc2/p4.py）", "",
         "事後の集計。事前に決めた比較ではない。B の区間は Wilson の 95%。C の区間は事件単位のブートストラップ（B=2000、種 20261204、百分位 95%、群の中だけで引き直す）。", "",
         "## A. 混ぜた束の読み直し（元の判定 対 同じ 1 次のモデルの読み直し）", "",
         f"記録 {a['n_used']} 件（A 群 {a['n_by_group'].get('A')}、B 群 {a['n_by_group'].get('B')}、C 群 {a['n_by_group'].get('C')}）。名前の対応は agreement.py と同じ規則（読み直し側は別名も使う）。", "",
         "### A1. 対象かどうか（in_scope）", "",
         "元は全件 yes（選び方による）。n は記録。", "",
         "| 群 | n | 読み直しが yes | no | unclear | 変わった記録 |", "|---|---|---|---|---|---|"]
    for g in GROUPS:
        t = a["a1_in_scope"][g]
        L.append(f"| {g} | {a['a1_total']['n_by_group'][g]} | {t.get('yes|yes', 0)} | {t.get('yes|no', 0)} | {t.get('yes|unclear', 0)} | {a['a1_total']['changed_by_group'][g]} |")
    L.append(f"| 計 | {a['a1_total']['n']} | | | | {a['a1_total']['changed']}（一致 {pc(a['a1_total']['agree'])}） |")
    m = a["a2_match"]
    L += ["", "### A2. 名前の対応と型", "",
          f"記録の中で対応づけた記載（scope を問わない、n は記載）: 両方が拾った {m['both']}、元だけ {m['only_orig']}、読み直しだけ {m['only_reread']}。", "",
          "| 群 | 両方が拾った | 元だけ | 読み直しだけ |", "|---|---|---|---|"]
    for g in GROUPS:
        v = m["by_group"][g]
        L.append(f"| {g} | {v['both']} | {v['only_orig']} | {v['only_reread']} |")
    for key, title, nn in (("a2_type_primary_orig_in", "主: 両方が拾い、元の側が scope in（読み直しで scope が in でなければ「行為なし」）", a["a2_n_S1_orig_in"]),
                           ("a2_type_both_in", "参考: 両方が拾い、両方とも scope in", a["a2_n_S2_both_in"])):
        t = a[key]
        L += ["", f"#### 型の一致 — {title}（n = {nn}）", "",
              "| 群 | n | 一致率 | κ |", "|---|---|---|---|",
              f"| 全体 | {t['all']['n']} | {pc(t['all']['agree'])} | {kf(t['all']['kappa'])} |"]
        for g in GROUPS:
            v = t["by_group"][g]
            L.append(f"| {g} | {v['n']} | {pc(v['agree'])} | {kf(v['kappa'])} |")
        L += ["", "食い違いの向き（元 → 読み直し）。n は人（記載）。", "", "| 向き | A | B | C | 計 |", "|---|---|---|---|---|"]
        offs = set()
        for g in GROUPS:
            offs |= set(t["by_group"][g]["off_diagonal"])
        keys = ["overt_only->both", "covert_only->both", "both->overt_only", "both->covert_only"]
        keys += sorted(k for k in offs if k not in keys)
        for k in keys:
            vals = [t["by_group"][g]["off_diagonal"].get(k, 0) for g in GROUPS]
            x, y = k.split("->")
            L.append(f"| {TJ[x]} → {TJ[y]} | {vals[0]} | {vals[1]} | {vals[2]} | {sum(vals)} |")
        L += ["", "全体の対応表（行 = 元、列 = 読み直し、n = %d）。" % t["all"]["n"], "",
              "| 元＼読み直し | " + " | ".join(TJ[x] for x in TYPES) + " |", "|---|---|---|---|---|"]
        for x in TYPES:
            L.append(f"| {TJ[x]} | " + " | ".join(str(t["matrix"].get(f"{x}|{y}", 0)) for y in TYPES) + " |")
    bs = a["a3_basis"]
    L += ["", f"### A3. 根拠の水準（person／group）。両方が拾い両方とも scope in（n = {bs['all']['n']}）", "",
          "| 群 | n | 一致率 | κ |", "|---|---|---|---|", f"| 全体 | {bs['all']['n']} | {pc(bs['all']['agree'])} | {kf(bs['all']['kappa'])} |"]
    for g in GROUPS:
        v = bs["by_group"][g]
        L.append(f"| {g} | {v['n']} | {pc(v['agree'])} | {kf(v['kappa'])} |")
    L += ["", "元|読み直し: " + "、".join(f"{k} {v}" for k, v in bs["matrix"].items()), "",
          f"### A4. 属性の一致（両方が拾い両方とも scope in、n = {a['a2_n_S2_both_in']} 記載）", "",
          "custody の 3 区分では deceased を「記載なし」に入れた。κ は区分・真偽の項目だけ。", "",
          "| 項目 | n | 一致率 | κ |", "|---|---|---|---|"]
    for x in a["a4_attrs"]:
        L.append(f"| {x['name']} | {x['n']} | {pc(x['agree'])} | {kf(x['kappa']) if 'kappa' in x else '—'} |")
    s = a["a5_second"]
    L += ["", "### A5. 参考: 元の判定と 2 つ目のモデルの型（同じ 176 件、同じ対応の取り方）", "",
          f"2 つ目が判定した記録 {s['n_records']} 件。対応（記載）: 両方 {s['match']['both']}、元だけ {s['match']['only_orig']}、2 つ目だけ {s['match']['only_second']}。",
          "", "| 群 | n | 一致率 | κ |", "|---|---|---|---|",
          f"| 全体（元の側が scope in） | {s['primary_orig_in']['all']['n']} | {pc(s['primary_orig_in']['all']['agree'])} | {kf(s['primary_orig_in']['all']['kappa'])} |"]
    for g in GROUPS:
        v = s["primary_orig_in"]["by_group"][g]
        L.append(f"| {g} | {v['n']} | {pc(v['agree'])} | {kf(v['kappa'])} |")
    v = s["both_in"]["all"]
    L.append(f"| 全体（両方とも scope in） | {v['n']} | {pc(v['agree'])} | {kf(v['kappa'])} |")

    L += ["", "## B. 読んでいない発表の抜き取り（300 件）", "",
          f"1 次の判定 {b['n_first']} 件。2 つ目のモデルは {b['n_second']} 件がそろっている（300 件中。実行中のため途中なら、2 つ目に関わる数字はその件数だけで出した）。"
          f"読んでいない発表の総数 {N_UNREAD_TOTAL:,} 件。人は記録の中の記載の数（記録をまたいだ名寄せはしていない）。", "",
          "### B1. 1 次", ""]
    c1 = b["b1_in_scope"]
    L += [f"yes {c1.get('yes', 0)}、no {c1.get('no', 0)}、unclear {c1.get('unclear', 0)}（n = {b['n_first']} 記録）。", "",
          "no の理由（n = %d 記録）:" % c1.get("no", 0), "", "| 理由 | 件数 |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in b["b1_no_reasons"].items()]
    y = b["b1_yes_persons"]
    L += ["", f"yes の記録 {y['n_yes_records']} 件のうち、対象の人が 1 人以上いる記録 {y['n_records_with_scope_in_person']} 件。", "",
          "| 項目 | 人数（n は人の記載） |", "|---|---|", f"| 対象の人（scope in） | {y['persons_scope_in']} |"]
    L += [f"| 根拠の水準 {k}（対象の人のうち） | {v} |" for k, v in sorted(y["basis"].items(), key=str)]
    L += [f"| 型 {TJ[k]}（basis person の人） | {y['type_person_basis'].get(k, 0)} |" for k in ("overt_only", "covert_only", "both")]
    L += [f"| 型が付かない（basis person で行為なし） | {y['no_type_person_basis']} |",
          f"| スキミングだけの人 | {y['skimming_only']} |",
          f"| 主な集計に入る人（scope in、basis person、スキミングだけでない） | {y['main_set_persons']} |",
          f"| 主な集計に入る人が 1 人以上いる記録 | {y['records_with_main_set_person']}（記録） |", "",
          "下位区分（basis person の人。両方の人は両側に数える）: 対峙型 " + "、".join(f"{k} {v}" for k, v in y["overt_subtypes"].items()) +
          "。隠密型 " + "、".join(f"{k} {v}" for k, v in y["covert_subtypes"].items()) + "。", "",
          "### B2. 2 つ目のモデル", ""]
    q = b["b2"]
    L += [f"2 つ目の判定 {q['n_second']} 件: " + "、".join(f"{k} {v}" for k, v in q["second_in_scope"].items()) + "。",
          f"1 次との 3×3（n = {q['n_both']} 記録）。一致率 {pc(q['agree'])}、κ {kf(q['kappa'])}。", "",
          "| 1 次＼2 つ目 | yes | no | unclear |", "|---|---|---|---|"]
    for r_ in ("yes", "no", "unclear"):
        L.append(f"| {r_} | " + " | ".join(str(q["table_first_second"][f"{r_}|{c_}"]) for c_ in ("yes", "no", "unclear")) + " |")
    L += ["", "### B3. 見積もり", "",
          f"読んだ米司法省の記録 {b['b3_read']['n_doj_read']} 件のうち 1 次が yes {b['b3_read']['read_yes']} 件、主な集計に入る人がいる記録 {b['b3_read']['read_main_records']} 件。"
          "見積もり件数 = 割合 × 8,784。再現率 = 読んだ ÷（読んだ ＋ 見積もり）。幅は、見積もりの Wilson 区間の両端から。再現率は 1 次の判定どうしだけで出した（読んだ側に 2 つ目の判定の全件がないため）。", "",
          "| 見積もり | k / n | 割合 | 95% 区間 | 8,784 件での件数 | 件数の区間 |", "|---|---|---|---|---|---|"]
    nm = {"first_yes": "1 次が yes", "first_main_record": "1 次: 主な集計に入る人がいる記録", "both_yes": "両方が yes",
          "either_yes": "どちらかが yes", "first_yes_same_n_as_second": "（参考）1 次が yes、2 つ目と同じ記録だけ"}
    for k, e in b["b3_estimates"].items():
        if e["p"] is None:
            continue
        L.append(f"| {nm[k]} | {e['k']} / {e['n']} | {pc(e['p'])} | [{pc(e['ci'][0])}, {pc(e['ci'][1])}] | {e['est']:.0f} | [{e['est_ci'][0]:.0f}, {e['est_ci'][1]:.0f}] |")
    L += ["", "| 再現率（n は 1 次の 300 記録の抜き取り） | 点推定 | 幅（低い側〜高い側） |", "|---|---|---|"]
    for k in ("first_yes", "first_main_record"):
        r_ = b["b3_recall"][k]
        if r_:
            L.append(f"| {nm[k]} | {pc(r_['point'])} | {pc(r_['low'])} 〜 {pc(r_['high'])} |")
    k_ = b["b4_known"]
    L += ["", "### B4. 拾った人と検索語", "",
          f"yes の記録で拾った対象の人 {k_['scope_in_persons']} 人のうち、正規化した氏名が persons.csv に既にある人: 完全一致 {k_['exact_normalized_in_persons_csv']} 人、"
          f"merge.py の対応規則（完全一致または綴り違い）で {k_['exact_or_same_person_rule']} 人。", "",
          "yes の記録（n = %d）の検索語と年:" % b["b1_yes_persons"]["n_yes_records"], "",
          "| 検索語 | yes の記録 | 300 件全体 |", "|---|---|---|"]
    L += [f"| {k} | {v} | {b['b4_term_all300'].get(k, 0)} |" for k, v in b["b4_term"].items()]
    L += ["", "| 年 | yes の記録 | 300 件全体 |", "|---|---|---|"]
    L += [f"| {k} | {b['b4_year_yes'].get(k, 0)} | {v} |" for k, v in b["b4_year_all300"].items()]

    names = {"covert_only": "隠密型だけ", "overt_only_extortion_only": "対峙型だけ（extortion_only だけ）",
             "overt_only_includes_ransomware": "対峙型だけ（ransomware を含む）",
             "both_overt_extortion_only": "両方（対峙型側が extortion_only だけ）",
             "both_overt_includes_ransomware": "両方（対峙型側が ransomware を含む）", "both_all": "両方（全体）"}
    L += ["", f"## C. 主な集計の {c['n_main']} 人を 6 つの群に分けた値", "",
          "群の中の値だけ。群の間の差は出さない。値の出し方は analysis.compute() と同じ（年齢は値のある人の中央値、旧ソ連は言語圏が付く人の中、未逮捕は身柄の状況が分かる人の中、条約は居住国が分かる人の中、そのほかは群の全員）。角括弧は群の事件を単位に引き直した 95% 区間。", "",
          "| 群 | 人数 | 事件数 | 年齢の中央値 | 旧ソ連 | 未逮捕 | 単独 | 元手の印（どれか） | own_malware | 条約のある国 | 国家との関係 |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]

    def cell(g, k, kind):
        p, ci = g["point"][k], g["ci"][k]
        if p is None:
            return "—"
        if kind == "age":
            return f"{p:.1f} [{ci[0]:.1f}, {ci[1]:.1f}]" if ci[0] is not None else f"{p:.1f}"
        return f"{pc(p)} [{pc(ci[0])}, {pc(ci[1])}]" if ci[0] is not None else pc(p)
    for k, g in c["groups"].items():
        L.append(f"| {names[k]} | {g['n_people']} | {g['n_events']} | {cell(g, 'age_median', 'age')} | {cell(g, 'fsu', 'p')} | {cell(g, 'at_large', 'p')} | {cell(g, 'solo', 'p')} | "
                 f"{cell(g, 'invest_any', 'p')} | {cell(g, 'own_malware', 'p')} | {cell(g, 'extradition', 'p')} | {cell(g, 'state_link', 'p')} |")
    L += ["", "値の分母（分かる人の数）:", "", "| 群 | 年齢 | 旧ソ連 | 未逮捕（身柄が分かる） | 条約（居住国が分かる） |", "|---|---|---|---|---|"]
    for k, g in c["groups"].items():
        n = g["n_known"]
        L.append(f"| {names[k]} | {n['known_age']} | {n['known_sphere']} | {n['known_custody']} | {n['known_extradition']} |")
    L += ["", f"「extortion_only だけ」と「ransomware を含む」は重ならない。どちらにも当たらない人: {c['n_overt_sub_unclassified']}。",
          "注意: 小さい群（extortion_only だけの 30 人・16 人など）では、端の値（0% や 100%）の区間が [0, 0]・[100, 100] に潰れる。ブートストラップの限界であり、確かさの表示とは読まない。"]
    return "\n".join(L) + "\n"


def render_d(d):
    CN = {"main": "main（主な集計）", "excl_largest_both_event": "both が最も多い事件を除く", "doj_only": "米司法省の記録だけ（persons_doj.csv で型を付け直した集合）"}
    L = ["", "## D. 対峙型の下位区分どうしの比較（事後の集計。事前に決めた比較ではない）", "",
         f"対峙型の行為がある人（overt_only と both を合わせる）を、X = extortion_only だけ（{d['assert_n']['X']} 人）、R = ransomware を含む（{d['assert_n']['R']} 人）に分け、covert_only（C）と並べた。"
         "区間は事件単位のブートストラップ（B=2000、種 20261204、百分位 95%）。X・R・C の人から事件を引き直した。差は pt（年齢は歳）。", ""]
    fmt = lambda k, x: "—" if x is None else (f"{x:.1f}" if k == "age_median" else pc(x))
    fdiff = lambda k, x: "—" if x is None else (f"{x:+.1f}" if k == "age_median" else f"{100 * x:+.1f}pt")

    def collapsed(r, k):
        ps = [r["point"][f"{k}.{g}"] for g in "XRC"]
        return any(p is not None and r["ci"][f"{k}.{g}"][0] is not None and r["ci"][f"{k}.{g}"][0] == r["ci"][f"{k}.{g}"][1] for p, g in zip(ps, "XRC"))
    for cond, r in ((c_, d[c_]) for c_ in ("main", "excl_largest_both_event", "doj_only")):
        n = r["n"]
        L += [f"### 条件: {CN[cond]}", "",
              f"X {n['X']['people']} 人・{n['X']['events']} 事件、R {n['R']['people']} 人・{n['R']['events']} 事件、covert_only {n['C']['people']} 人・{n['C']['events']} 事件。", "",
              "| 項目 | X | R | covert_only |", "|---|---|---|---|"]
        for k in D_KEYS:
            cells = []
            for g in "XRC":
                p, ci = r["point"][f"{k}.{g}"], r["ci"][f"{k}.{g}"]
                cells.append("—" if p is None else f"{fmt(k, p)} [{fmt(k, ci[0])}, {fmt(k, ci[1])}]")
            L.append(f"| {D_NAMES[k]} | " + " | ".join(cells) + " |")
        L += ["", "| 項目 | R − X | X − covert_only | R − covert_only |", "|---|---|---|---|"]
        notes = []
        for k in D_KEYS:
            cells = []
            for nm, _, _ in D_PAIRS:
                p, ci = r["point"][f"{k}.{nm}"], r["ci"][f"{k}.{nm}"]
                if p is None:
                    cells.append("—")
                    continue
                z = ci[0] is not None and ci[0] <= 0 <= ci[1]
                cells.append(f"{fdiff(k, p)} [{fdiff(k, ci[0])}, {fdiff(k, ci[1])}]" + ("（0 をまたぐ）" if z else ""))
            L.append(f"| {D_NAMES[k]} | " + " | ".join(cells) + " |")
            if collapsed(r, k):
                notes.append(D_NAMES[k])
        if notes:
            L += ["", "注記: 次の項目は、ある群の値が端（0% か 100%）で、その群の区間が 1 点に潰れる。差の区間はもう一方の群の幅だけを映す: " + "、".join(notes) + "。"]
        L.append("")
    return "\n".join(L)


def main():
    a = part_a()
    b = part_b()
    c = part_c()
    d = part_d()
    json.dump({"note": "事後の集計。事前に決めた比較ではない", "A": a, "B": b, "C": c, "D": d},
              open(os.path.join(HERE, "p4.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(HERE, "p4.md"), "w", encoding="utf-8").write(render(a, b, c) + render_d(d))
    print("done", a["n_used"], b["n_first"], b["n_second"], c["n_main"])


if __name__ == "__main__":
    main()
