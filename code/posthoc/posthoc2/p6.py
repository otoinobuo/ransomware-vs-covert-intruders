#!/usr/bin/env python3
"""r2/posthoc2/p6: 【事後の分析】主な集計の頑健性の確認（群の組み替え・年代別・事件を除く・身柄や居住国の欠けの扱いなど）。事前に決めた比較ではない。

- 参照値の数字は写さない。persons.csv・mentions.jsonl・coded/・coded2/・extra/unread/ から
  自分で計算し、最後に参照値（別の計算で得た数字）と突き合わせる（p6.md の末尾）。
- 区間は事件単位のブートストラップ（B=2000、百分位 95%、種 20261204）。差の区間は p4.py の d_boot と同じく、
  その条件の人の全事件をまとめて引き直し、同じ引き直しから値と差の区間を出す。
- 主な集計の 649 人は r1/analysis.py の load・build で作る。r1/・prereg/ は読むだけ。個人名は出力しない。標準ライブラリだけ。
- p4.json の D（X・R・C の値と差と区間）を、この作り方で再現できることを assert で確かめる。
出力: p6.json、p6.md"""
import csv
import glob
import json
import math
import os
import random
import re
import statistics
import sys
import unicodedata
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
R1 = os.path.join(ROOT, "r1")
UN = os.path.join(ROOT, "r2", "extra", "unread")
sys.path.insert(0, R1)
sys.dont_write_bytecode = True
import analysis as A  # noqa: E402
import agreement as G  # noqa: E402  (kappa だけ使う)
from merge import name_forms, same_person, norm_tokens, country  # noqa: E402

B, SEED = A.B, A.SEED
assert (B, SEED) == (2000, 20261204)
KNOWN_CUST = A.DETAINED + ("at_large",)

# ======================================================================
# 項目の定義（p4.py の c_metrics と同じ。分母は「値が分かる人」）
# ======================================================================
def _i(x):
    return int(x or 0)


ITEMS = {
    "age_median": ("median", lambda r: r["age"]),
    "fsu": ("share", lambda r: (1 if r["sphere"] == "fsu" else 0) if r["sphere"] else None),
    "at_large": ("share", lambda r: (1 if r["custody"] == "at_large" else 0) if r["custody"] in KNOWN_CUST else None),
    "solo": ("share", lambda r: r["solo"]),
    "invest_any": ("share", lambda r: r["invest_any"]),
    "own_malware": ("share", lambda r: _i(r["own_malware"])),
    "extradition": ("share", lambda r: r["extradition"]),
    "state_link": ("share", lambda r: r["state_link"]),
}
K8 = list(ITEMS)
NAMES = {"age_median": "年齢（中央値）", "fsu": "FSU", "at_large": "未逮捕", "solo": "単独", "invest_any": "元手の印",
         "own_malware": "自作マルウェア", "extradition": "条約のある国", "state_link": "国家との関係",
         "solo_noacc": "単独（参考の定義）", "invest_ex_own": "元手の印（自作を除く）", "age_start": "行為の始まりの時点の年齢（中央値）",
         "lag_median": "行為の始まりから記録までの年数（中央値）"}
ITEMS_EXTRA = {
    "solo_noacc": ("share", lambda r: r["solo_noacc"]),
    "invest_ex_own": ("share", lambda r: int(bool(_i(r["bought"]) or _i(r["exploited_vuln"]) or _i(r["researched_target"])))),
}


def sub(r, which):
    return set(r[which].split())


def d_split(people):
    ext = lambda r: sub(r, "overt_sub") == {"extortion_only"}
    ran = lambda r: "ransomware" in sub(r, "overt_sub")
    X = [r for r in people if r["t"] in ("overt_only", "both") and ext(r)]
    R = [r for r in people if r["t"] in ("overt_only", "both") and ran(r)]
    C = [r for r in people if r["t"] == "covert_only"]
    return X, R, C


def split_c(C):
    """covert_only を重ならない 3 群に分ける: E = espionage、M = espionage なしで stealer か bank_trojan、O = それ以外。"""
    E = [r for r in C if "espionage" in sub(r, "covert_sub")]
    M = [r for r in C if "espionage" not in sub(r, "covert_sub") and sub(r, "covert_sub") & {"stealer", "bank_trojan"}]
    ids = {id(r) for r in E + M}
    O = [r for r in C if id(r) not in ids]
    return E, M, O


# ======================================================================
# ブートストラップの共通部品
# ======================================================================
def pct_ci(d):
    d = sorted(d)
    if len(d) < B * 0.5:
        return [None, None]
    return [d[int(0.025 * (len(d) - 1))], d[int(0.975 * (len(d) - 1))]]


def agg_of(lst, items):
    out = {}
    for k, (kind, fn) in items.items():
        vals = [v for v in (fn(r) for r in lst) if v is not None]
        out[k] = vals if kind == "median" else (sum(vals), len(vals))
    return out


def val_of(kind, a):
    if kind == "median":
        return statistics.median(a) if a else None
    return (a[0] / a[1]) if a[1] else None


def merge_agg(dst, src, items):
    for k, (kind, _) in items.items():
        if kind == "median":
            dst[k].extend(src[k])
        else:
            dst[k][0] += src[k][0]
            dst[k][1] += src[k][1]


def blank(items):
    return {k: ([] if kind == "median" else [0, 0]) for k, (kind, _) in items.items()}


def run_boot(groups, comps, items=None, unit_of=None, people=None):
    """groups: {名前: 人のリスト}（重なってよい）。comps: [(名前, 群 a, 群 b, 項目の指定 or None)]。
    項目の指定は項目名のリスト。要素が (項目 a, 項目 b) の組なら a 側と b 側で別の項目を使う。
    人の集合 = people（なければ groups の和）。事件（unit_of で別の単位にもできる）を全群まとめて 2,000 回引き直す。"""
    items = items or ITEMS
    if people is None:
        seen, people = set(), []
        for lst in groups.values():
            for r in lst:
                if id(r) not in seen:
                    seen.add(id(r))
                    people.append(r)
    unit_of = unit_of or (lambda r: r["event"])
    units = defaultdict(list)
    for r in people:
        units[unit_of(r)].append(r)
    keys = sorted(units)
    gnames = list(groups)
    gid = {n: {id(r) for r in groups[n]} for n in gnames}
    per_unit = {}
    for u in keys:
        d = {}
        for n in gnames:
            mem = [r for r in units[u] if id(r) in gid[n]]
            if mem:
                d[n] = agg_of(mem, items)
        per_unit[u] = d
    comps_full = []
    for cn, ga, gb, spec in comps:
        spec = spec or list(items)
        comps_full.append((cn, ga, gb, [(s, s) if isinstance(s, str) else tuple(s) for s in spec]))

    def values(gagg):
        gv = {}
        for n in gnames:
            a = gagg[n]
            gv[n] = {k: val_of(items[k][0], a[k]) for k in items}
        return gv

    def diffs(gv):
        out = {}
        for cn, ga, gb, spec in comps_full:
            for ia, ib in spec:
                va, vb = gv[ga][ia], gv[gb][ib]
                out[(cn, ia if ia == ib else f"{ia}|{ib}")] = None if va is None or vb is None else va - vb
        return out

    # 点推定
    tot = {n: blank(items) for n in gnames}
    for u in keys:
        for n, a in per_unit[u].items():
            merge_agg(tot[n], a, items)
    pgv = values(tot)
    pdf = diffs(pgv)
    # 引き直し
    rng = random.Random(SEED)
    gdraw = {(n, k): [] for n in gnames for k in items}
    ddraw = {k: [] for k in pdf}
    for _ in range(B):
        acc = {n: blank(items) for n in gnames}
        for u in rng.choices(keys, k=len(keys)):
            for n, a in per_unit[u].items():
                merge_agg(acc[n], a, items)
        gv = values(acc)
        for n in gnames:
            for k in items:
                if gv[n][k] is not None:
                    gdraw[(n, k)].append(gv[n][k])
        for k, v in diffs(gv).items():
            if v is not None:
                ddraw[k].append(v)
    res = {"n_units": len(keys), "groups": {}, "diffs": {}}
    for n in gnames:
        lst = groups[n]
        res["groups"][n] = {
            "n_people": len(lst), "n_events": len({r["event"] for r in lst}),
            "point": {k: pgv[n][k] for k in items},
            "ci": {k: pct_ci(gdraw[(n, k)]) for k in items},
            "den": {k: (len(tot[n][k]) if items[k][0] == "median" else tot[n][k][1]) for k in items},
        }
    for (cn, k), v in pdf.items():
        res["diffs"].setdefault(cn, {})[k] = {"point": v, "ci": pct_ci(ddraw[(cn, k)])}
    return res


def three_diffs(X, R, C, items=None, unit_of=None, people=None):
    comps = [("R_minus_X", "R", "X", None), ("X_minus_C", "X", "C", None), ("R_minus_C", "R", "C", None)]
    return run_boot({"X": X, "R": R, "C": C}, comps, items=items, unit_of=unit_of, people=people)


def five_groups(people):
    X, R, C = d_split(people)
    E, M, O = split_c(C)
    MO = M + O
    comps = [("R_minus_X", "R", "X", None), ("E_minus_O", "E", "O", None), ("M_minus_O", "M", "O", None),
             ("R_minus_M", "R", "M", None), ("X_minus_O", "X", "O", None), ("R_minus_E", "R", "E", None),
             ("E_minus_MO", "E", "MO", None)]
    res = run_boot({"X": X, "R": R, "E": E, "M": M, "O": O, "MO": MO}, comps, people=X + R + C)
    # 参考: 隠密型だけの中の差は、C の事件だけを引き直した区間も出す（引き直しの範囲が違う）
    res["within_C"] = run_boot({"E": E, "M": M, "O": O, "MO": MO}, [c for c in comps if c[0] in ("E_minus_O", "M_minus_O", "E_minus_MO")], people=C)
    return res


# ======================================================================
# 表示用
# ======================================================================
def fv(k, v, plus=False):
    if v is None:
        return "—"
    if k in ("age_median", "age_start", "lag_median"):
        return f"{v:+.1f}" if plus else f"{v:.1f}"
    return f"{100 * v:+.1f}" if plus else f"{100 * v:.1f}%"


def cell(k, v, ci, plus=False):
    if v is None:
        return "—"
    if ci is None or ci[0] is None:
        return fv(k, v, plus)
    f = lambda x: (f"{x:+.1f}" if k in ("age_median", "age_start", "lag_median") else f"{100 * x:+.1f}") if plus else \
        (f"{x:.1f}" if k in ("age_median", "age_start", "lag_median") else f"{100 * x:.1f}")
    return f"{fv(k, v, plus)} [{f(ci[0])}, {f(ci[1])}]"


def gcell(g, k):
    return cell(k, g["point"][k], g["ci"][k])


def dcell(d, k):
    x = d[k]
    return cell(k.split("|")[0], x["point"], x["ci"], plus=True)


def tbl(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]


def group_table(res, order, labels=None, items=None, with_n=True):
    items = items or K8
    head = ["群"] + (["人数（事件）"] if with_n else []) + [NAMES[k] for k in items]
    rows = []
    for n in order:
        g = res["groups"][n]
        rows.append([(labels or {}).get(n, n)] + ([f"{g['n_people']}（{g['n_events']}）"] if with_n else []) + [gcell(g, k) for k in items])
    return tbl(head, rows)


def den_table(res, order, labels=None, items=None):
    items = items or K8
    return tbl(["群"] + [NAMES[k] for k in items], [[(labels or {}).get(n, n)] + [res["groups"][n]["den"][k] for k in items] for n in order])


def diff_table(res, comps, labels=None, items=None):
    items = items or K8
    return tbl(["差"] + [NAMES[k.split("|")[0]] if "|" not in k else k for k in items],
               [[(labels or {}).get(c, c)] + [dcell(res["diffs"][c], k) for k in items] for c in comps])


def fl(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def pc1(x):
    return "—" if x is None else f"{100 * x:.1f}%"


# ======================================================================
# 入力
# ======================================================================
def load_all():
    rows = A.load(os.path.join(R1, "persons.csv"))
    base = A.build(rows)
    assert len(base) == 649 and Counter(r["t"] for r in base) == {"covert_only": 507, "overt_only": 77, "both": 65}
    assert len({r["event"] for r in base}) == 312
    doj = A.build(A.load(os.path.join(R1, "persons_doj.csv")))
    return rows, base, doj


def jl(path):
    out = []
    for line in open(path, encoding="utf-8"):
        if line.strip():
            try:
                out.append(json.loads(line))
            except Exception:
                pass
    return out


# ======================================================================
# D の再現（p4.json）
# ======================================================================
P4RES = {}


def check_p4(base, doj):
    p4 = json.load(open(os.path.join(HERE, "p4.json"), encoding="utf-8"))["D"]
    big = Counter(r["event"] for r in base if r["t"] == "both").most_common(1)[0][0]
    conds = {"main": base, "excl_largest_both_event": [r for r in base if r["event"] != big], "doj_only": doj}
    out = {"largest_both_event": big}
    for cn, ppl in conds.items():
        X, R, C = d_split(ppl)
        res = three_diffs(X, R, C)
        P4RES[cn] = res
        ref = p4[cn]
        nchk = 0
        for g in "XRC":
            assert res["groups"][g]["n_people"] == ref["n"][g]["people"], (cn, g)
            assert res["groups"][g]["n_events"] == ref["n"][g]["events"], (cn, g)
            for k in K8:
                for key, v, ci in ((f"{k}.{g}", res["groups"][g]["point"][k], res["groups"][g]["ci"][k]),):
                    assert (v is None) == (ref["point"][key] is None) and (v is None or abs(v - ref["point"][key]) < 1e-9), (cn, key)
                    assert all(abs(a - b) < 1e-9 for a, b in zip(ci, ref["ci"][key]) if a is not None), (cn, key, ci, ref["ci"][key])
                    nchk += 1
        for dn in ("R_minus_X", "X_minus_C", "R_minus_C"):
            for k in K8:
                key = f"{k}.{dn}"
                d = res["diffs"][dn][k]
                assert abs(d["point"] - ref["point"][key]) < 1e-9, (cn, key)
                assert all(abs(a - b) < 1e-9 for a, b in zip(d["ci"], ref["ci"][key])), (cn, key, d["ci"], ref["ci"][key])
                nchk += 1
        out[cn] = {"checked_cells": nchk, "n": ref["n"]}
    return out


# ======================================================================
# S1 下位区分ごとの属性
# ======================================================================
OVERT_SUBS = ["ransomware", "extortion_only"]
COVERT_SUBS = ["espionage", "bank_trojan", "stealer", "access_broker", "market_admin", "skimming", "card", "db_sale", "other_covert"]


def s1(base):
    groups, meta = {}, {}
    for s in OVERT_SUBS:
        a = [r for r in base if s in sub(r, "overt_sub")]
        b = [r for r in a if r["t"] == "overt_only"]
        groups[f"{s}|all"], groups[f"{s}|ii"] = a, b
        meta[s] = {"kind": "overt", "ii": "overt_only（隠密型の行為がない人。covert_only は定義上 0 人のため、この対応する区分を出した）"}
    for s in COVERT_SUBS:
        a = [r for r in base if s in sub(r, "covert_sub")]
        b = [r for r in a if r["t"] == "covert_only"]
        groups[f"{s}|all"], groups[f"{s}|ii"] = a, b
        meta[s] = {"kind": "covert", "ii": "covert_only"}
    res = run_boot(groups, [], people=base)
    return res, meta


# ======================================================================
# S3 2 つのモデルの一致
# ======================================================================
def load_second_machinery(rows):
    mentions = defaultdict(list)
    for m in jl(os.path.join(R1, "mentions.jsonl")):
        mentions[m["pid"]].append(m)
    alias = {}
    for f in sorted(glob.glob(os.path.join(R1, "coded", "out_*.jsonl"))):
        for r in jl(f):
            for p in r.get("persons") or []:
                if isinstance(p.get("name"), str):
                    alias.setdefault((r["id"], p["name"].strip()), p.get("aliases"))
    second = {}
    for f in sorted(glob.glob(os.path.join(R1, "coded2", "*.jsonl"))):
        for r in jl(f):
            if isinstance(r.get("parsed"), dict):
                second[r["id"]] = r["parsed"]
    return mentions, alias, second


def second_acts(ms, alias, second):
    """merge.py の second_type と同じ名前の対応で、2 つ目のモデルが同じ人に付けた対象内の行為を集める。"""
    acts, found = [], False
    for m in ms:
        o = second.get(m["rid"])
        if not o:
            continue
        forms = name_forms(m["name"], alias.get((m["rid"], m["name"])))
        for q in o.get("persons") or []:
            if not isinstance(q, dict) or not isinstance(q.get("name"), str):
                continue
            f2 = name_forms(q["name"], [])
            if f2 and any(same_person(x, y) for x in forms for y in f2):
                found = True
                if q.get("scope", "in") == "in":
                    acts += [a for a in q.get("acts") or [] if isinstance(a, dict) and a.get("type") in ("overt", "covert")]
    return found, acts


def acts_type(acts):
    ts = {a["type"] for a in acts}
    return {frozenset(["overt"]): "overt_only", frozenset(["covert"]): "covert_only", frozenset(["overt", "covert"]): "both"}.get(frozenset(ts), "")


def second_sub_label(found, acts):
    if not found:
        return "not_found"
    subs = {a.get("subtype") for a in acts if a["type"] == "overt"}
    if not subs:
        return "no_overt"
    if "ransomware" in subs:
        return "R"
    if subs == {"extortion_only"}:
        return "X"
    return "other_overt"


def s3(rows, base):
    mentions, alias, second = load_second_machinery(rows)
    lab = {}
    # 検算: merge.py が persons.csv に書いた type_second を、この作り方で全員再現できる
    nchk = 0
    for r in rows:
        if not r["in_scope"]:
            continue
        ms = sorted([m for m in mentions[r["pid"]] if m["scope"] == "in"], key=lambda m: (m["date"], m["rid"]))
        found, acts = second_acts(ms, alias, second)
        ts = (acts_type(acts) or "none") if found else "not_found"
        assert ts == r["type_second"], (r["pid"], ts, r["type_second"])
        nchk += 1
        lab[r["pid"]] = second_sub_label(found, acts)
    X, R, C = d_split(base)
    first = {r["pid"]: ("X" if r in X else "R") for r in X + R}
    cats = ["R", "X", "other_overt", "no_overt", "not_found"]
    table = {g: {c: 0 for c in cats} for g in "RX"}
    for r in X + R:
        table[first[r["pid"]]][lab[r["pid"]]] += 1
    pairs_all = [(first[p], "R" if lab[p] == "R" else "X" if lab[p] == "X" else "other") for p in first]
    pairs_both = [(a, b) for a, b in pairs_all if b in ("R", "X")]
    out = {"n_check_second_type": nchk, "table": table, "n_overt_persons": len(first),
           "all": {"n": len(pairs_all), "agree": G_agree(pairs_all), "kappa": G.kappa(pairs_all)},
           "both_read_overt": {"n": len(pairs_both), "agree": G_agree(pairs_both), "kappa": G.kappa(pairs_both)}}
    # (a) 下位区分が一致した人だけ
    Xa = [r for r in X if lab[r["pid"]] == "X"]
    Ra = [r for r in R if lab[r["pid"]] == "R"]
    out["cond_a"] = {"n": {"X": len(Xa), "R": len(Ra), "C": len(C)}, "res": three_diffs(Xa, Ra, C),
                     "res_universe_all_649_events": three_diffs(Xa, Ra, C, people=base)}
    # (b) どちらかのモデルがランサムウェアとした人を R、残りを X
    Rb = R + [r for r in X if lab[r["pid"]] == "R"]
    Xb = [r for r in X if lab[r["pid"]] != "R"]
    out["cond_b"] = {"n": {"X": len(Xb), "R": len(Rb), "C": len(C)}, "res": three_diffs(Xb, Rb, C)}  # 人の集合が 649 人全員なので引き直しの範囲は同じ
    return out


def G_agree(pairs):
    return sum(a == b for a, b in pairs) / len(pairs) if pairs else None


# ======================================================================
# S5 事件への依存
# ======================================================================
def norm_group(g):
    s = unicodedata.normalize("NFKD", g)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).split()


def contains(a, b):
    n = len(b)
    return n > 0 and any(a[i:i + n] == b for i in range(len(a) - n + 1))


def cluster_events(base):
    """p2.py のまとめ直しと同じ: 集団名を小文字化・英数字以外を空白にそろえ、語単位の包含か同名の集団を共有する事件をつなぐ。
    3 字未満の 1 語の集団名は使わない。"""
    names = defaultdict(set)
    for r in base:
        for g in r["groups"].split(";"):
            t = norm_group(g)
            if t and not (len(t) == 1 and len(t[0]) < 3):
                names[tuple(t)].add(r["event"])
    events = sorted({r["event"] for r in base})
    parent = {e: e for e in events}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for g, es in names.items():
        es = sorted(es)
        for e in es[1:]:
            parent[find(e)] = find(es[0])
    ng = sorted(names)
    for i, a in enumerate(ng):
        for b in ng[i + 1:]:
            if contains(a, b) or contains(b, a):
                parent[find(sorted(names[a])[0])] = find(sorted(names[b])[0])
    return {e: find(e) for e in events}


def org_members(R, base, big_event):
    """R のうち、最大の事件と同じ組織の集団名を持つ人。3 つの定義を並べる。"""
    gcount = Counter()
    for r in base:
        if r["event"] == big_event:
            for g in set(x for x in r["groups"].split(";") if x):
                gcount[g] += 1
    top2 = [g for g, _ in gcount.most_common(2)]
    ge10 = [g for g, n in gcount.items() if n >= 10]
    allg = list(gcount)

    def has(r, names):
        toks = [norm_group(n) for n in names]
        for g in r["groups"].split(";"):
            t = norm_group(g)
            if t and any(t == x for x in toks):
                return True
        return False
    defs = {"top2": ("p2.md の最大の事件の集団名の上位 2（人数の多い 2 つ）", top2), "ge10": ("最大の事件で 10 人以上に付く集団名", ge10),
            "all": ("最大の事件に出る集団名の全部", allg)}
    out = {"event_group_counts": dict(gcount.most_common())}
    for k, (desc, names) in defs.items():
        sel = [r for r in R if has(r, names)]
        rest = [r for r in R if not has(r, names)]
        m = agg_vals(rest)
        out[k] = {"desc": desc, "n_names": len(names), "n_removed": len(sel), "events_removed": len({r["event"] for r in sel}),
                  "R_rest_n": len(rest), "R_rest_events": len({r["event"] for r in rest}), "R_rest": m, "den": agg_den(rest)}
    return out


def agg_vals(lst, items=None):
    items = items or ITEMS
    return {k: val_of(kind, a) for k, (kind, a) in ((k, (items[k][0], agg_of(lst, {k: items[k]})[k])) for k in items)}


def agg_den(lst, items=None):
    items = items or ITEMS
    out = {}
    for k in items:
        a = agg_of(lst, {k: items[k]})[k]
        out[k] = len(a) if items[k][0] == "median" else a[1]
    return out


def s5(base, p2):
    X, R, C = d_split(base)
    out = {}
    # 5 事件を除く
    rc = Counter(r["event"] for r in R)
    ordered = sorted(rc.items(), key=lambda kv: (-kv[1], kv[0]))
    top5 = [e for e, _ in ordered[:5]]
    out["R_top_events"] = ordered[:8]
    out["top5"] = top5
    out["top5_R_people"] = sum(rc[e] for e in top5)
    # 5 位と 6 位が同数でないか
    out["tie_at_5"] = ordered[4][1] == ordered[5][1]
    rest = [r for r in base if r["event"] not in top5]
    Xr, Rr, Cr = d_split(rest)
    out["excl_top5"] = {"n": {"X": len(Xr), "R": len(Rr), "C": len(Cr)}, "res": three_diffs(Xr, Rr, Cr)}
    # 1 事件ずつ抜く（649 人の全 312 事件。参考に R のいる事件だけ抜いた場合の幅も出す）
    allev = sorted({r["event"] for r in base})
    loo = {"R_minus_C": defaultdict(list), "R_minus_X": defaultdict(list)}
    for e in allev:
        rest = [r for r in base if r["event"] != e]
        Xr, Rr, Cr = d_split(rest)
        vr, vx, vc = agg_vals(Rr), agg_vals(Xr), agg_vals(Cr)
        for k in ("age_median", "fsu", "extradition"):
            loo["R_minus_C"][k].append((vr[k] - vc[k], e))
            loo["R_minus_X"][k].append((vr[k] - vx[k], e))
    rev = set(rc)
    rng_ = lambda v, only: [x for x in v if (x[1] in rev or not only)]
    out["leave_one_out"] = {c: {k: {"min": min(v)[0], "max": max(v)[0], "argmin": min(v)[1], "argmax": max(v)[1],
                                    "R_events_only_min": min(rng_(v, True))[0], "R_events_only_max": max(rng_(v, True))[0]}
                                for k, v in d.items()} for c, d in loo.items()}
    out["leave_one_out_n_events"] = len(allev)
    out["leave_one_out_n_R_events"] = len(rc)
    # 集団名でまとめ直す
    cl = cluster_events(base)
    out["clusters"] = {"n_events": len(set(cl)), "n_clusters": len(set(cl.values()))}
    out["cluster_res"] = three_diffs(X, R, C, unit_of=lambda r: cl[r["event"]])
    out["event_res_main"] = three_diffs(X, R, C)
    # 最大の事件と同じ組織の集団名を持つ人を除いた R
    big = Counter(r["event"] for r in base).most_common(1)[0][0]
    out["largest_event"] = big
    out["org"] = org_members(R, base, big)
    return out


# ======================================================================
# S6 名前の挙がり方
# ======================================================================
def src_set(r):
    return set(r["sources"].split())


def s6(base):
    X, R, C = d_split(base)
    out = {"counts": {}}
    nonus = lambda r: bool(src_set(r) & {"sanction", "nonus", "nonus_adhoc"})
    for g, v in (("X", X), ("R", R), ("C", C)):
        out["counts"][g] = {
            "n": len(v),
            "doj": sum("doj" in src_set(r) for r in v),
            "doj_only": sum(src_set(r) == {"doj"} for r in v),
            "sanction_or_nonus": sum(nonus(r) for r in v),
            "custody_not_stated": sum(r["custody"] == "not_stated" for r in v),
            "custody_deceased": sum(r["custody"] == "deceased" for r in v),
            "custody_known": sum(r["custody"] in KNOWN_CUST for r in v),
            "at_large": sum(r["custody"] == "at_large" for r in v),
            "at_large_by_source": {
                "doj_only": sum(r["custody"] == "at_large" and src_set(r) == {"doj"} for r in v),
                "doj_and_sanction_or_nonus": sum(r["custody"] == "at_large" and "doj" in src_set(r) and nonus(r) for r in v),
                "sanction_or_nonus_without_doj": sum(r["custody"] == "at_large" and "doj" not in src_set(r) and nonus(r) for r in v),
            },
        }
    det = [r for r in base if r["custody"] in A.DETAINED]
    Xd, Rd, Cd = d_split(det)
    out["detained_only"] = {"n": {"X": len(Xd), "R": len(Rd), "C": len(Cd)}, "res": three_diffs(Xd, Rd, Cd)}
    # X の年齢を居住国別
    us = lambda r: r["residence"] == "United States"
    non = lambda r: bool(r["residence"]) and r["residence"] != "United States"
    groups = {"X_us": [r for r in X if us(r)], "X_non_us": [r for r in X if non(r)], "C_us": [r for r in C if us(r)],
              "C_non_us": [r for r in C if non(r)]}
    comps = [("X_us_minus_C_us", "X_us", "C_us", ["age_median"]), ("X_non_us_minus_C_non_us", "X_non_us", "C_non_us", ["age_median"])]
    out["x_age_by_residence"] = run_boot(groups, comps, items={"age_median": ITEMS["age_median"]}, people=X + R + C)
    out["x_age_by_residence_universe_X_C"] = run_boot(groups, comps, items={"age_median": ITEMS["age_median"]}, people=X + C)
    out["x_residence_known"] = sum(bool(r["residence"]) for r in X)
    out["x_nationality_missing"] = sum(not r["nats"] for r in X)
    return out


# ======================================================================
# S7 S8
# ======================================================================
def s7(base):
    X, R, C = d_split(base)
    items = {"solo": ITEMS["solo"], "solo_noacc": ITEMS_EXTRA["solo_noacc"]}
    out = {"group_name_counts": {g: {"n": len(v), "with_group_name": sum(bool(r["groups"]) for r in v)} for g, v in (("X", X), ("R", R), ("C", C))}}
    out["res"] = three_diffs(X, R, C, items=items)
    out["solo_noacc_ge_solo"] = all(r["solo_noacc"] >= r["solo"] for r in base)
    out["R_no_group_name"] = {"n": sum(not r["groups"] for r in R),
                              "solo_noacc_but_not_solo": sum((not r["groups"]) and r["solo_noacc"] == 0 for r in R)}
    return out


def s8(base):
    X, R, C = d_split(base)
    dev = lambda r: "develop" in r["roles"].split()
    out = {"counts": {}}
    for g, v in (("X", X), ("R", R), ("C", C)):
        om = [r for r in v if _i(r["own_malware"])]
        out["counts"][g] = {"n": len(v), "develop": sum(dev(r) for r in v), "own_malware": len(om),
                            "own_malware_with_develop": sum(dev(r) for r in om),
                            "develop_without_own_malware": sum(dev(r) and not _i(r["own_malware"]) for r in v),
                            "no_develop_with_own_malware": sum((not dev(r)) and _i(r["own_malware"]) for r in v)}
    out["res"] = three_diffs(X, R, C, items={"invest_any": ITEMS["invest_any"], "invest_ex_own": ITEMS_EXTRA["invest_ex_own"],
                                             "own_malware": ITEMS["own_malware"]})
    return out


# ======================================================================
# S9 重なりの下位区分への依存
# ======================================================================
def s9(base, p2):
    top = [x["event"] for x in p2["item3"]["top5_by_max_abs_change"][:2]]
    big = Counter(r["event"] for r in base if r["t"] == "both").most_common(1)[0][0]
    assert top[0] == big
    out = {"events_B7_top2": top, "largest_event": big}
    for s in ("stealer", "bank_trojan"):
        has = [r for r in base if s in sub(r, "covert_sub")]
        bo = [r for r in has if r["t"] == "both"]
        byev = Counter(r["event"] for r in bo)

        def share(excl):
            rest = [r for r in has if r["event"] not in excl]
            k = sum(r["t"] == "both" for r in rest)
            return {"num": k, "den": len(rest), "share": k / len(rest) if rest else None}
        out[s] = {"all": share(set()), "both_by_event": byev.most_common(), "excl_largest": share({big}), "excl_B7_top2": share(set(top))}
    return out


# ======================================================================
# S10 読んでいない発表の抜き取り
# ======================================================================
def s10(rows, base):
    first = {}
    for f in sorted(glob.glob(os.path.join(UN, "coded", "out_u*.jsonl"))):
        for r in jl(f):
            first[r["id"]] = r
    yes = [i for i in sorted(first) if first[i].get("in_scope") == "yes"]
    main_pids = {r["pid"] for r in base}
    known = []
    for r in rows:
        fs = [norm_tokens(r["name"])] + [norm_tokens(v) for v in (r.get("variants") or "").split(" / ")]
        known.append(([f for f in fs if len(f) >= 2], r))
    ptype = lambda p: acts_type([a for a in p.get("acts") or [] if isinstance(a, dict) and a.get("type") in ("overt", "covert")])
    ents = []
    for i in yes:
        for p in first[i].get("persons") or []:
            if not isinstance(p, dict) or not isinstance(p.get("name"), str) or p.get("scope", "in") != "in":
                continue
            fa = name_forms(p["name"], p.get("aliases"))
            hits = [r for fs, r in known if any(tuple(f) == tuple(g) for f in fa for g in fs) or any(same_person(f, g) for f in fa for g in fs)]
            ents.append({"rid": i, "basis": p.get("basis"), "type": ptype(p) if p.get("basis") == "person" else "(group)",
                         "hits": hits})
    out = {"n_records_scope_yes": len(yes), "n_entries": len(ents)}
    new = [e for e in ents if not e["hits"]]
    kn = [e for e in ents if e["hits"]]
    out["new"] = {"n": len(new), "by_type": dict(Counter(e["type"] for e in new)), "records": sorted({e["rid"] for e in new})}
    out["known"] = {"n": len(kn), "in_main": sum(e["hits"][0]["pid"] in main_pids for e in kn),
                    "not_in_main": sum(e["hits"][0]["pid"] not in main_pids for e in kn),
                    "n_multi_hit": sum(len(e["hits"]) > 1 for e in kn), "n_records": len({e["rid"] for e in kn}),
                    "records_only_known": sum(1 for i in yes if all(e["hits"] for e in ents if e["rid"] == i))}
    out["known_per_record"] = dict(sorted(Counter(e["rid"] for e in kn).items()))
    ch = []
    for e in kn:
        r = e["hits"][0]
        if e["basis"] != "person" or not e["type"]:
            continue
        tab = {"": set(), "overt_only": {"overt"}, "covert_only": {"covert"}, "both": {"overt", "covert"}}[r["type_person"]]
        new_t = {"overt_only": {"overt"}, "covert_only": {"covert"}, "both": {"overt", "covert"}}[e["type"]]
        comb = tab | new_t
        if comb != tab:
            to = {frozenset(["overt"]): "overt_only", frozenset(["covert"]): "covert_only", frozenset(["overt", "covert"]): "both"}[frozenset(comb)]
            ch.append({"record_id": e["rid"], "from": r["type_person"] or "(表の型なし)", "to": to, "in_main": r["pid"] in main_pids,
                       "sample_type": e["type"]})
    out["type_changes"] = ch
    out["type_changes_in_main"] = sum(c["in_main"] for c in ch)
    out["known_type_counts_in_main"] = dict(Counter(e["hits"][0]["type_person"] for e in kn if e["hits"][0]["pid"] in main_pids))
    return out


# ======================================================================
# S11 旧ソ連と条約
# ======================================================================
def s11(base):
    X, R, C = d_split(base)
    ok = [r for r in base if r["sphere"] and r["extradition"] is not None]
    lab = {"anglo": "英語圏", "fsu": "旧ソ連", "other": "その他"}
    tab = {}
    for s in ("anglo", "fsu", "other"):
        v = [r for r in ok if r["sphere"] == s]
        tab[s] = {"n": len(v), "treaty": sum(r["extradition"] == 1 for r in v), "no_treaty": sum(r["extradition"] == 0 for r in v)}
    out = {"n_both_known": len(ok), "table": tab,
           "determined_by_sphere": tab["anglo"]["treaty"] + tab["fsu"]["no_treaty"],
           "anglo_fsu_n": tab["anglo"]["n"] + tab["fsu"]["n"]}
    fsu = lambda v: [r for r in v if r["sphere"] == "fsu"]
    Xf, Rf, Cf = fsu(X), fsu(R), fsu(C)
    out["fsu_only"] = {"n": {"X": len(Xf), "R": len(Rf), "C": len(Cf)},
                       "res": three_diffs(Xf, Rf, Cf, items={"extradition": ITEMS["extradition"]})}
    return out


# ======================================================================
# S12 行為の始まりの時点の年齢
# ======================================================================
def s12(rows, base):
    mentions = defaultdict(list)
    for m in jl(os.path.join(R1, "mentions.jsonl")):
        mentions[m["pid"]].append(m)
    X, R, C = d_split(base)
    info = {}
    for r in base:
        ms = sorted([m for m in mentions[r["pid"]] if m["scope"] == "in"], key=lambda m: (m["date"], m["rid"]))
        rec_year, src = None, ""
        for m in ms:  # merge.py と同じ。最初に年齢か生年月日が取れる記載
            if m["age"] is not None:
                rec_year, src = int(m["date"][:4]), "stated"
                break
            if m["dob"] and re.match(r"\d{4}-\d{2}-\d{2}", str(m["dob"])) and m.get("date_ok", True):
                rec_year, src = int(m["date"][:4]), "dob"
                break
        assert src == r["age_src"], (r["pid"], src, r["age_src"])
        ys = [a.get("start_year") for m in ms if m["basis"] == "person" for a in m["acts"] if isinstance(a.get("start_year"), int)]
        s = min(ys) if ys else None
        if r["age"] is not None and rec_year is not None and s is not None:
            info[r["pid"]] = {"age_start": r["age"] - (rec_year - s), "lag": rec_year - s}
        r["_a"] = info.get(r["pid"])
    items = {"age_start": ("median", lambda r: r["_a"]["age_start"] if r["_a"] else None),
             "lag_median": ("median", lambda r: r["_a"]["lag"] if r["_a"] else None)}
    res = three_diffs(X, R, C, items=items, people=base)
    out = {"res": res, "age_src": {}}
    for g, v in (("X", X), ("R", R), ("C", C)):
        wa = [r for r in v if r["age"] is not None]
        out["age_src"][g] = {"n": len(v), "with_age": len(wa), "stated": sum(r["age_src"] == "stated" for r in wa),
                             "dob": sum(r["age_src"] == "dob" for r in wa), "with_age_and_start": sum(r["_a"] is not None for r in v),
                             "dob_among_with_start": sum(r["_a"] is not None and r["age_src"] == "dob" for r in v)}
    return out


# ======================================================================
# S13 身柄の欠け
# ======================================================================
def s13(base):
    O = [r for r in base if r["t"] == "overt_only"]
    Cc = [r for r in base if r["t"] == "covert_only"]
    unk = lambda r: r["custody"] not in KNOWN_CUST
    items = {
        "obs": ITEMS["at_large"],
        "fill_al": ("share", lambda r: 1 if r["custody"] == "at_large" else (0 if r["custody"] in A.DETAINED else 1)),
        "fill_held": ("share", lambda r: 1 if r["custody"] == "at_large" else 0),
    }
    spec = [("obs", "obs"), ("fill_al", "fill_al"), ("fill_held", "fill_held"), ("fill_al", "fill_held"), ("fill_held", "fill_al")]
    res = run_boot({"overt_only": O, "covert_only": Cc}, [("overt_minus_covert", "overt_only", "covert_only", spec)], items=items, people=base)
    out = {"n": {"overt_only": len(O), "covert_only": len(Cc)},
           "unknown": {"overt_only": sum(unk(r) for r in O), "covert_only": sum(unk(r) for r in Cc)},
           "unknown_deceased": sum(r["custody"] == "deceased" for r in base),
           "shares": {g: res["groups"][g]["point"] for g in ("overt_only", "covert_only")}, "diffs": res["diffs"]["overt_minus_covert"]}
    # 検算: 既存の results.json の at_large_diff と一致
    try:
        rj = json.load(open(os.path.join(R1, "results.json"), encoding="utf-8"))
        main = rj["main"] if "main" in rj else None
        if main:
            out["results_json_at_large_diff"] = [main["point"]["at_large_diff"], main["ci"]["at_large_diff"][:2]]
    except Exception as e:  # noqa
        out["results_json_at_large_diff"] = repr(e)
    return out


# ======================================================================
# S14 S15
# ======================================================================
def s14(base):
    X, R, C = d_split(base)
    O = [r for r in base if r["t"] == "overt_only"]
    Bo = [r for r in base if r["t"] == "both"]
    out = {}
    for g, v in (("X", X), ("R", R), ("C", C), ("overt_only", O), ("both", Bo)):
        out[g] = {"n": len(v), "age_under_25": sum(r["age"] is not None and r["age"] < 25 for r in v), "with_age": sum(r["age"] is not None for r in v),
                  "thecom": sum(r["thecom"] for r in v), "victim_individual": sum(r["victim_individual"] == "1" or r["victim_individual"] == 1 for r in v)}
    return out


def s15():
    p3 = json.load(open(os.path.join(HERE, "p3.json"), encoding="utf-8"))["item3"]
    return {"type_by_pos": p3["type_by_pos"], "scope_by_pos": p3["scope_by_pos"],
            "note": "p3.json の item3 から写した値（5 分位。名前で対応が取れた記載、米司法省の記録だけ）。"}


# ======================================================================
# S2 S4 の呼び出し
# ======================================================================
def s2(base, doj):
    big = Counter(r["event"] for r in base if r["t"] == "both").most_common(1)[0][0]
    return {"largest_both_event": big, "main": five_groups(base),
            "excl_largest": five_groups([r for r in base if r["event"] != big]), "doj_only": five_groups(doj)}


def s2x(base):
    """R を「隠密型の行為がない人（overt_only）」と「両方」に割り、X も同様に割って C と比べる（隠密型の行為がない人の確認用）。"""
    X, R, C = d_split(base)
    R0 = [r for r in R if r["t"] == "overt_only"]
    Rb = [r for r in R if r["t"] == "both"]
    X0 = [r for r in X if r["t"] == "overt_only"]
    Xb = [r for r in X if r["t"] == "both"]
    comps = [("R0_minus_C", "R0", "C", None), ("X0_minus_C", "X0", "C", None), ("Rb_minus_C", "Rb", "C", None), ("R0_minus_Rb", "R0", "Rb", None)]
    groups = {"R0": R0, "Rb": Rb, "X0": X0, "Xb": Xb, "C": C}
    out = {"res": run_boot(groups, comps, people=base)}
    out["R_both"] = {"n": len(Rb), "events": len({r["event"] for r in Rb}), "doj_only": sum(src_set(r) == {"doj"} for r in Rb),
                     "largest_event_people": Counter(r["event"] for r in Rb).most_common(1)[0]}
    return out


def s4(base):
    out = {}
    for lab, keep in (("until_2020", lambda r: r["first_date"] < "2021-01-01"), ("from_2021", lambda r: r["first_date"] >= "2021-01-01")):
        v = [r for r in base if keep(r)]
        X, R, C = d_split(v)
        out[lab] = {"n": {"X": len(X), "R": len(R), "C": len(C)}, "res": three_diffs(X, R, C)}
    X, R, C = d_split(base)
    out["share_from_2021"] = {g: [sum(r["first_date"] >= "2021-01-01" for r in v), len(v)] for g, v in (("X", X), ("R", R), ("C", C))}
    return out


# ======================================================================
# 出力（p6.md）
# ======================================================================
DIFF_LABELS = {"R_minus_X": "R − X", "X_minus_C": "X − C", "R_minus_C": "R − C", "E_minus_O": "E − O", "M_minus_O": "M − O",
               "R_minus_M": "R − M", "X_minus_O": "X − O", "R_minus_E": "R − E", "E_minus_MO": "E −（M と O）"}
S2_LABELS = {"X": "X（暗号化なしの恐喝だけ）", "R": "R（ランサムウェアの記録あり）", "E": "E（espionage）", "M": "M（espionage なし・stealer か bank_trojan）",
             "O": "O（それ以外）", "MO": "（参考）M と O を合わせた群"}


def render_s1(r1):
    res, meta = r1
    L = ["## S1. 下位区分ごとの属性", "",
         "主な集計の 649 人。1 人が複数の下位区分を持つ場合は両方に数える。区間は全 649 人の事件（312）をまとめて引き直した 2,000 回から。"
         "（i）はその下位区分を持つ人の全員、（ii）はそのうち covert_only の人だけ（対峙型の 2 区分は covert_only が定義上 0 人のため、対応する overt_only を出した）。", ""]
    for part, title in (("all", "（i）その下位区分を持つ人の全員"), ("ii", "（ii）そのうち covert_only の人だけ（対峙型は overt_only）")):
        L += [f"### {title}", ""]
        head = ["下位区分", "人数（事件）"] + [NAMES[k] for k in K8]
        rows = []
        for s in OVERT_SUBS + COVERT_SUBS:
            g = res["groups"][f"{s}|{part}"]
            rows.append([f"{'対峙型 ' if meta[s]['kind'] == 'overt' else '隠密型 '}{s}", f"{g['n_people']}（{g['n_events']}）"] + [gcell(g, k) for k in K8])
        L += tbl(head, rows) + [""]
    L += ["### 分母（値が分かる人。（i））", ""]
    rows = [[s] + [res["groups"][f"{s}|all"]["den"][k] for k in K8] for s in OVERT_SUBS + COVERT_SUBS]
    L += tbl(["下位区分"] + [NAMES[k] for k in K8], rows) + [""]
    return L


def render_s2(r2):
    L = ["## S2. 隠密型だけを 3 群に分けた 5 群の比較", "",
         "E = espionage を持つ人、M = espionage を持たず stealer か bank_trojan を持つ人、O = それ以外（E・M・O は covert_only の 507 人を重ならずに分ける）。"
         "区間は、その条件の X・R・C の全事件をまとめて引き直した 2,000 回から（値も差も同じ引き直し）。", ""]
    conds = [("main", "主な集計（649 人）"), ("excl_largest", f"最大の事件（{r2['largest_both_event']}）を除く"), ("doj_only", "米司法省の記録だけ（persons_doj.csv）")]
    for key, title in conds:
        res = r2[key]
        L += [f"### {title}", "", "#### 5 群の値", ""]
        L += group_table(res, ["X", "R", "E", "M", "O"], S2_LABELS) + [""]
        L += ["#### 項目ごとの分母（値が分かる人）", ""] + den_table(res, ["X", "R", "E", "M", "O"], S2_LABELS) + [""]
        L += ["#### 差（点推定と 95% 区間。年齢は歳、他は %ポイント）", ""]
        L += diff_table(res, ["R_minus_X", "E_minus_O", "M_minus_O", "R_minus_M", "X_minus_O", "R_minus_E", "E_minus_MO"], DIFF_LABELS) + [""]
        L += ["参考: 隠密型だけの中の差（E − O、M − O、E −（M と O））を、C の事件だけ引き直した区間", ""]
        L += diff_table(res["within_C"], ["E_minus_O", "M_minus_O", "E_minus_MO"], DIFF_LABELS) + [""]
    return L


def render_s2x(r):
    res = r["res"]
    lab = {"R0": "R のうち隠密型の行為がない人（overt_only）", "Rb": "R のうち両方の人（both）", "X0": "X のうち隠密型の行為がない人（overt_only）",
           "Xb": "X のうち両方の人（both）", "C": "C（隠密型だけ）"}
    L = ["### 参考: R と X を、隠密型の行為がない人と両方の人に割る", "",
         "区間は主な集計 649 人の全事件を引き直した 2,000 回から。", ""]
    L += group_table(res, ["R0", "Rb", "X0", "Xb", "C"], lab) + [""]
    L += ["分母（値が分かる人）", ""] + den_table(res, ["R0", "Rb", "X0", "Xb", "C"], lab) + [""]
    L += diff_table(res, ["R0_minus_C", "X0_minus_C", "Rb_minus_C", "R0_minus_Rb"],
                    {"R0_minus_C": "R（隠密型なし）− C", "X0_minus_C": "X（隠密型なし）− C", "Rb_minus_C": "R（両方）− C", "R0_minus_Rb": "R（隠密型なし）− R（両方）"}) + [""]
    b = r["R_both"]
    L += [f"R のうち両方の人は {b['n']} 人（{b['events']} 事件）。最大の事件に {b['largest_event_people'][1]} 人（{b['largest_event_people'][0]}）。米司法省の記録だけの人 {b['doj_only']} 人。", ""]
    return L


def render_s3(r3):
    L = ["## S3. X か R かの 2 つのモデルの一致", "",
         f"対峙型の行為がある {r3['n_overt_persons']} 人（1 次の群 X または R）について、2 つ目のモデルが同じ人に付けた対峙型の下位区分を、merge.py が type_second を付けるのと同じ名前の対応（name_forms と same_person）で当てた。"
         f"対応の作り方は、persons.csv の type_second 列を {r3['n_check_second_type']} 人分すべて再現できることで確かめた。"
         "2 つ目の下位区分は、対象内の対峙型の行為に ransomware があれば R、extortion_only だけなら X、対峙型の行為がなければ「対峙型の行為なし」、名前が当たらなければ「見つけなかった」。", ""]
    cats = [("R", "R"), ("X", "X"), ("other_overt", "その他の対峙型"), ("no_overt", "対峙型の行為なし"), ("not_found", "見つけなかった")]
    rows = []
    for g in ("R", "X"):
        t = r3["table"][g]
        rows.append([f"1 次 {g}"] + [t[c] for c, _ in cats] + [sum(t.values())])
    L += tbl(["1 次＼2 つ目"] + [n for _, n in cats] + ["計"], rows) + [""]
    L += [f"- 142 人全体の一致率 {pc1(r3['all']['agree'])}（{r3['all']['n']} 人）、κ {fl(r3['all']['kappa'])}（2 つ目が R・X 以外の人は「その他」として 1 つの札にまとめた）。",
          f"- 両方が対峙型の下位区分（R か X）と読んだ人だけ: 一致率 {pc1(r3['both_read_overt']['agree'])}（{r3['both_read_overt']['n']} 人）、κ {fl(r3['both_read_overt']['kappa'])}。", ""]
    for key, title in (("cond_a", "（a）2 つのモデルが下位区分で一致した人だけ"), ("cond_b", "（b）どちらかのモデルがランサムウェアとした人を R、残りを X")):
        c = r3[key]
        L += [f"### {title}", "", f"人数: X {c['n']['X']}、R {c['n']['R']}、C {c['n']['C']}。", ""]
        L += group_table(c["res"], ["X", "R", "C"]) + [""]
        L += diff_table(c["res"], ["R_minus_X", "X_minus_C", "R_minus_C"], DIFF_LABELS) + [""]
        if "res_universe_all_649_events" in c:
            L += ["参考: 引き直しの範囲を 649 人全員の事件（除いた人の事件も含む）にしたときの差の区間", ""]
            L += diff_table(c["res_universe_all_649_events"], ["R_minus_X", "X_minus_C", "R_minus_C"], DIFF_LABELS) + [""]
    return L


def render_s4(r4):
    L = ["## S4. 時期（最初の記録が 2020 年まで／2021 年以降）", "",
         "最初の記録の日付（first_date）が 2021-01-01 より前か後かで 649 人を分け、それぞれの中で X・R・C を作って全事件を引き直した。", "",
         "2021 年以降の人数 / 群の人数: " + "、".join(f"{g} {a}/{b}" for g, (a, b) in r4["share_from_2021"].items()), ""]
    for key, title in (("until_2020", "2020 年まで"), ("from_2021", "2021 年以降")):
        c = r4[key]
        L += [f"### {title}", "", f"人数: X {c['n']['X']}、R {c['n']['R']}、C {c['n']['C']}。", ""]
        L += group_table(c["res"], ["X", "R", "C"]) + [""]
        L += ["分母（値が分かる人）", ""] + den_table(c["res"], ["X", "R", "C"]) + [""]
        L += diff_table(c["res"], ["R_minus_X", "X_minus_C", "R_minus_C"], DIFF_LABELS) + [""]
    return L


def render_s5(r5):
    L = ["## S5. 事件への依存", ""]
    L += ["R の人数が多い順の事件（事件 ID、R の人数）: " + "、".join(f"{e}（{n}）" for e, n in r5["R_top_events"]) +
          f"。5 位と 6 位は{'同数' if r5['tie_at_5'] else '同数でない'}。上位 5 事件の R は {r5['top5_R_people']} 人。", ""]
    c = r5["excl_top5"]
    L += [f"### 上位 5 事件（{'、'.join(r5['top5'])}）を除く", "", f"人数: X {c['n']['X']}、R {c['n']['R']}、C {c['n']['C']}。", ""]
    L += group_table(c["res"], ["X", "R", "C"]) + [""] + diff_table(c["res"], ["R_minus_X", "X_minus_C", "R_minus_C"], DIFF_LABELS) + [""]
    lo = r5["leave_one_out"]
    L += [f"### 事件を 1 つずつ抜いたときの差の幅（点推定の最小〜最大。全 {r5['leave_one_out_n_events']} 事件を 1 つずつ抜く。括弧内は R のいる {r5['leave_one_out_n_R_events']} 事件だけを抜く場合）", ""]
    rows = []
    for c_ in ("R_minus_C", "R_minus_X"):
        rows.append([DIFF_LABELS[c_]] + [f"{fv(k, lo[c_][k]['min'], True)} 〜 {fv(k, lo[c_][k]['max'], True)}（{fv(k, lo[c_][k]['R_events_only_min'], True)} 〜 {fv(k, lo[c_][k]['R_events_only_max'], True)}）" for k in ("age_median", "fsu", "extradition")])
    L += tbl(["差", "年齢", "FSU", "条約のある国"], rows) + [""]
    L += [f"### 集団名でまとめ直した場合の区間（事件 {r5['clusters']['n_events']} → 塊 {r5['clusters']['n_clusters']}）", "",
          "p2.py と同じまとめ方（集団名を小文字化し英数字以外を空白にそろえ、語単位の包含か同名の集団を共有する事件をつなぐ。3 字未満の 1 語の集団名は使わない）。"
          "区間は塊を単位に引き直した。下の事件単位の区間と並べる。", ""]
    cl, ev = r5["cluster_res"], r5["event_res_main"]
    rows = []
    for c_ in ("R_minus_X", "X_minus_C", "R_minus_C"):
        rows.append([DIFF_LABELS[c_] + "（塊単位）"] + [dcell(cl["diffs"][c_], k) for k in K8])
        rows.append([DIFF_LABELS[c_] + "（事件単位）"] + [dcell(ev["diffs"][c_], k) for k in K8])
    L += tbl(["差"] + [NAMES[k] for k in K8], rows) + [""]
    o = r5["org"]
    L += [f"### 最大の事件（{r5['largest_event']}）と同じ組織の集団名を持つ人を除いた R", "",
          "最大の事件に出る集団名（人数）: " + "、".join(f"{g}（{n}）" for g, n in o["event_group_counts"].items()) + "。集団名の対応は小文字化・英数字以外の除去後の全一致。", ""]
    rows = []
    for k in ("top2", "ge10", "all"):
        d = o[k]
        rows.append([d["desc"], d["n_removed"], d["events_removed"], f"{d['R_rest_n']}（{d['R_rest_events']}）"] + [fv(i, d["R_rest"][i]) for i in K8])
    L += tbl(["定義", "除いた人数", "除いた事件数", "残る R 人数（事件）"] + [NAMES[k] for k in K8], rows) + [""]
    L += ["残る R の分母（値が分かる人）: " + "；".join(f"{k}: " + "、".join(f"{NAMES[i]} {o[k]['den'][i]}" for i in K8) for k in ("ge10",)), ""]
    return L


def render_s6(r6):
    L = ["## S6. 名前の挙がり方", "", "出どころ（persons.csv の sources 列）。「制裁か米国以外」は sanction・nonus・nonus_adhoc のどれかを持つ人。", ""]
    rows = []
    for g in "XRC":
        c = r6["counts"][g]
        rows.append([g, c["n"], c["doj"], c["doj_only"], c["sanction_or_nonus"], c["custody_not_stated"], c["custody_deceased"], c["custody_known"], c["at_large"]])
    L += tbl(["群", "人数", "米司法省の記録を持つ", "米司法省の記録だけ", "制裁か米国以外の記録を持つ", "身柄の記載なし（not_stated）", "死亡", "身柄が分かる", "未逮捕"], rows) + [""]
    L += ["未逮捕の人の出どころ別の人数（X・R・C）", ""]
    rows = []
    for g in "XRC":
        a = r6["counts"][g]["at_large_by_source"]
        rows.append([g, r6["counts"][g]["at_large"], a["doj_only"], a["doj_and_sanction_or_nonus"], a["sanction_or_nonus_without_doj"]])
    L += tbl(["群", "未逮捕", "米司法省の記録だけ", "米司法省と制裁か米国以外の両方", "制裁か米国以外だけ（米司法省なし）"], rows) + [""]
    c = r6["detained_only"]
    L += [f"### 身柄が確保された人だけ（arrested・extradited・held_abroad）", "", f"人数: X {c['n']['X']}、R {c['n']['R']}、C {c['n']['C']}。", ""]
    L += group_table(c["res"], ["X", "R", "C"]) + [""] + ["分母", ""] + den_table(c["res"], ["X", "R", "C"]) + [""]
    L += diff_table(c["res"], ["R_minus_X", "X_minus_C", "R_minus_C"], DIFF_LABELS) + [""]
    x = r6["x_age_by_residence"]
    L += ["### X の年齢（居住国が米国か米国以外か）と、同じ居住の C との差", "",
          f"居住国が分かる X は {r6['x_residence_known']} 人（46 人中）。区間は X・R・C の全事件をまとめて引き直した 2,000 回から。", ""]
    rows = []
    for g, lab in (("X_us", "X（米国に居住）"), ("C_us", "C（米国に居住）"), ("X_non_us", "X（米国以外に居住）"), ("C_non_us", "C（米国以外に居住）")):
        gg = x["groups"][g]
        rows.append([lab, gg["n_people"], gg["den"]["age_median"], gcell(gg, "age_median")])
    L += tbl(["群", "人数", "年齢が分かる人", "年齢（中央値）"], rows) + [""]
    x2 = r6["x_age_by_residence_universe_X_C"]
    L += tbl(["差", "年齢の差（歳。区間は X・R・C の全事件を引き直し）", "参考: X と C の事件だけを引き直し"],
             [["X − C（米国に居住）", dcell(x["diffs"]["X_us_minus_C_us"], "age_median"), dcell(x2["diffs"]["X_us_minus_C_us"], "age_median")],
              ["X − C（米国以外に居住）", dcell(x["diffs"]["X_non_us_minus_C_non_us"], "age_median"), dcell(x2["diffs"]["X_non_us_minus_C_non_us"], "age_median")]]) + [""]
    L += [f"X の国籍が欠けている人数: {r6['x_nationality_missing']}（46 人中）。", ""]
    return L


def render_s7(r7):
    L = ["## S7. 単独", "", "集団名（persons.csv の groups 列）がある人の数。", ""]
    L += tbl(["群", "人数", "集団名がある人"], [[g, c["n"], c["with_group_name"]] for g, c in r7["group_name_counts"].items()]) + [""]
    L += [f"R のうち集団名がない人 {r7['R_no_group_name']['n']} 人のうち、参考の定義（solo_noacc）では単独でない人 {r7['R_no_group_name']['solo_noacc_but_not_solo']} 人（同じ記録に氏名つきの共同被告が出る、または氏名のない共同被告の記載がある）。", ""]
    L += ["参考の定義 = 共犯をうかがわせる記述を使わない単独（persons.csv の solo_noacc 列）。", ""]
    res = r7["res"]
    items = ["solo", "solo_noacc"]
    L += group_table(res, ["X", "R", "C"], items=items) + [""] + ["分母", ""] + den_table(res, ["X", "R", "C"], items=items) + [""]
    L += diff_table(res, ["R_minus_X", "X_minus_C", "R_minus_C"], DIFF_LABELS, items=items) + [""]
    return L


def render_s8(r8):
    L = ["## S8. 自作マルウェア", "", "develop = 役割（roles 列）に develop がある人。own_malware = 自作マルウェアの印がある人。", ""]
    rows = []
    for g in "XRC":
        c = r8["counts"][g]
        rows.append([g, c["n"], c["develop"], c["own_malware"], c["own_malware_with_develop"], c["develop_without_own_malware"], c["no_develop_with_own_malware"]])
    L += tbl(["群", "人数", "develop を持つ", "自作マルウェアの印がある", "印がある人のうち develop を持つ", "develop を持つが印がない", "印があるが develop を持たない"], rows) + [""]
    res = r8["res"]
    items = ["invest_any", "invest_ex_own", "own_malware"]
    L += ["元手の印から自作マルウェアを除いた値 = bought・exploited_vuln・researched_target のどれかがある人の割合。", ""]
    L += group_table(res, ["X", "R", "C"], items=items) + [""] + ["分母", ""] + den_table(res, ["X", "R", "C"], items=items) + [""]
    L += diff_table(res, ["R_minus_X", "X_minus_C", "R_minus_C"], DIFF_LABELS, items=items) + [""]
    return L


def render_s9(r9):
    L = ["## S9. 重なりの下位区分への依存", "",
         f"その下位区分を持つ人（主な集計の 649 人から。covert_only と both）のうち対峙型もある人（both）の割合。最大の事件は {r9['largest_event']}、"
         f"最大の事件と同じ組織の 2 事件は Table B6 の 1 位・2 位（p2.json の動きが大きい上位 5 事件の上位 2）の {r9['events_B7_top2'][0]} と {r9['events_B7_top2'][1]}。", ""]
    rows = []
    for s in ("stealer", "bank_trojan"):
        d = r9[s]
        f = lambda x: f"{x['num']}/{x['den']}（{pc1(x['share'])}）"
        rows.append([s, f(d["all"]), f(d["excl_largest"]), f(d["excl_B7_top2"]), "、".join(f"{e} {n}" for e, n in d["both_by_event"])])
    L += tbl(["下位区分", "全体", "最大の事件を除く", "1 位と 2 位の事件を除く", "両方の人の事件別の人数（多い順）"], rows) + [""]
    return L


def render_s10(r10):
    L = ["## S10. 読んでいない発表の抜き取り", "",
         f"1 次が対象内（in_scope=yes）とした {r10['n_records_scope_yes']} 記録に出る、scope=in の人（のべ）{r10['n_entries']} 人を、merge.py の名前の対応（氏名・別名の語の一致か same_person）で persons.csv に当てた。", ""]
    n, k = r10["new"], r10["known"]
    L += [f"- 新しい人（persons.csv にいない）: {n['n']} 人。型: " + "、".join(f"{t} {c}" for t, c in n["by_type"].items()) + f"。出る記録 {len(n['records'])} 件。",
          f"- 既に表（persons.csv）にいる人: {k['n']} 人（{k['n_records']} 記録に出る）。うち主な集計の 649 人に入る人 {k['in_main']} 人、入らない人 {k['not_in_main']} 人。複数の行に当たった人 {k['n_multi_hit']} 人。"
          f"主な集計の 649 人に入る人の表での型: " + "、".join(f"{t} {c}" for t, c in r10["known_type_counts_in_main"].items()) + "。",
          f"- 既に表にいる人だけが出る記録: {k['records_only_known']} 記録（対象内 {r10['n_records_scope_yes']} 記録のうち）。",
          f"- 抜き取りの記録を足すと型が変わる人（その人の行為についての記載で、表の型に無い型が足される場合）: {len(r10['type_changes'])} 人、うち主な集計の 649 人に入る人 {r10['type_changes_in_main']} 人。", ""]
    if r10["type_changes"]:
        L += tbl(["記録の ID", "表の型", "足したあとの型", "抜き取りの記録が付けた型", "主な集計の 649 人"],
                 [[c["record_id"], c["from"], c["to"], c["sample_type"], "入る" if c["in_main"] else "入らない"] for c in r10["type_changes"]]) + [""]
    return L


def render_s11(r11):
    L = ["## S11. 旧ソ連と条約", "", f"言語圏（sphere 列）と居住国の条約の有無（extradition 列）の両方が分かる人: {r11['n_both_known']} 人（649 人のうち）。", ""]
    lab = {"anglo": "英語圏", "fsu": "旧ソ連", "other": "その他"}
    L += tbl(["言語圏", "人数", "条約のある国に住む", "条約のない国に住む"], [[lab[s], t["n"], t["treaty"], t["no_treaty"]] for s, t in r11["table"].items()]) + [""]
    L += [f"英語圏で条約あり＋旧ソ連で条約なしの合計は {r11['determined_by_sphere']} 人（英語圏と旧ソ連の {r11['anglo_fsu_n']} 人のうち）。", ""]
    c = r11["fsu_only"]
    L += [f"### 旧ソ連の人だけの条約の差（X {c['n']['X']}、R {c['n']['R']}、C {c['n']['C']}）", "", "区間は旧ソ連の人の全事件を引き直した 2,000 回から。", ""]
    L += group_table(c["res"], ["X", "R", "C"], items=["extradition"]) + [""] + ["分母", ""] + den_table(c["res"], ["X", "R", "C"], items=["extradition"]) + [""]
    L += diff_table(c["res"], ["R_minus_X", "X_minus_C", "R_minus_C"], DIFF_LABELS, items=["extradition"]) + [""]
    return L


def render_s12(r12):
    L = ["## S12. 行為の始まりの時点の年齢", "",
         "行為の始まりの時点の年齢 = 年齢 −（年齢を取った記録の年 − その人の行為の始まりの最も早い年）。年齢を取った記録は merge.py と同じ（年齢が書かれた最初の記録、なければ生年月日が書かれた最初の記録）。"
         "行為の始まりの年は、その人についての記載（basis=person）の acts の start_year の最小。年齢と始まりの年の両方がある人だけ。", ""]
    res = r12["res"]
    items = ["age_start", "lag_median"]
    L += group_table(res, ["X", "R", "C"], items=items) + [""] + ["分母", ""] + den_table(res, ["X", "R", "C"], items=items) + [""]
    L += diff_table(res, ["R_minus_X", "X_minus_C", "R_minus_C"], DIFF_LABELS, items=items) + [""]
    L += ["年齢が記載の年齢か生年月日からの計算かの内訳（年齢がある人）", ""]
    rows = []
    for g in "XRC":
        c = r12["age_src"][g]
        rows.append([g, c["n"], c["with_age"], c["stated"], c["dob"], c["with_age_and_start"], c["dob_among_with_start"]])
    L += tbl(["群", "人数", "年齢がある", "記載の年齢", "生年月日から計算", "年齢と始まりの年の両方がある", "うち生年月日から計算"], rows) + [""]
    return L


def render_s13(r13):
    L = ["## S13. 身柄の欠け", "",
         "overt_only と covert_only（both は含めない）の未逮捕の割合の差。欠け = custody が arrested・extradited・held_abroad・at_large のどれでもない人（not_stated と deceased）。"
         "欠けを未逮捕で埋めるか確保で埋めるかを、(overt_only の側, covert_only の側) の 4 通りで出す。区間は 649 人の全事件を引き直した 2,000 回から。", "",
         f"人数: overt_only {r13['n']['overt_only']}（欠け {r13['unknown']['overt_only']}）、covert_only {r13['n']['covert_only']}（欠け {r13['unknown']['covert_only']}）。死亡の人は全体で {r13['unknown_deceased']} 人。", ""]
    d = r13["diffs"]
    names = {"obs": "欠けを除く（観察の差）", "fill_al|fill_al": "（未逮捕, 未逮捕）", "fill_held|fill_held": "（確保, 確保）",
             "fill_al|fill_held": "（未逮捕, 確保）", "fill_held|fill_al": "（確保, 未逮捕）"}
    rows = []
    for key in ("obs", "fill_al|fill_al", "fill_held|fill_held", "fill_al|fill_held", "fill_held|fill_al"):
        k = key if key in d else key.split("|")[0]
        x = d[k]
        rows.append([names[key], cell("at_large", x["point"], x["ci"], plus=True)])
    L += tbl(["埋め方（overt_only の側, covert_only の側）", "overt_only − covert_only（%ポイント）"], rows) + [""]
    sh = r13["shares"]
    L += [f"観察の割合: overt_only {pc1(sh['overt_only']['obs'])}、covert_only {pc1(sh['covert_only']['obs'])}。", ""]
    if "results_json_at_large_diff" in r13 and isinstance(r13["results_json_at_large_diff"], list):
        a = r13["results_json_at_large_diff"]
        L += [f"（検算）r1/results.json の at_large_diff: {100 * a[0]:+.1f} [{100 * a[1][0]:+.1f}, {100 * a[1][1]:+.1f}]。", ""]
    return L


def render_s14(r14):
    L = ["## S14. 確認条件の印の数", "", "thecom = 若者集団の印、victim_individual = 被害者が個人の印。", ""]
    L += tbl(["群", "人数", "若者集団（thecom）", "被害者が個人（victim_individual）", "参考: 年齢が分かる人", "参考: 25 歳未満の人"],
             [[g, c["n"], c["thecom"], c["victim_individual"], c["with_age"], c["age_under_25"]] for g, c in r14.items()]) + [""]
    return L


def render_s15(r15):
    L = ["## S15. 束の中の位置別の 2 モデルの型の一致", "", r15["note"], ""]
    rows = [[k, v["n"], pc1(v["agree"]), fl(v["kappa"])] for k, v in r15["type_by_pos"].items()]
    L += ["型の一致（名前で対応が取れた記載）", ""] + tbl(["位置（5 分位）", "n", "一致率", "κ"], rows) + [""]
    rows = [[k, v["n"], pc1(v["agree"]), fl(v["kappa"])] for k, v in r15["scope_by_pos"].items()]
    L += ["対象かどうかの一致（記録単位）", ""] + tbl(["位置（5 分位）", "n", "一致率", "κ"], rows) + [""]
    return L


# ======================================================================
# 参照値との突き合わせ
# ======================================================================
def D(res, c, k):
    return res["diffs"][c][k]


def compare(S):
    """参照値として用意した数字のうち、上で計算したものと対応するものを並べる。
    参照値は 1 位の小数まで。合う = 小数 1 位で一致（区間も両端が一致）。"""
    rows = []
    S2m, S2x, S2d = S["S2"]["main"], S["S2"]["excl_largest"], S["S2"]["doj_only"]

    def add(item, what, rv, mv, kind="num", tol=0.051, alt=None, alt_note=""):
        rows.append({"item": item, "what": what, "ref": rv, "mine": mv, "kind": kind, "tol": tol, "alt": alt, "alt_note": alt_note})

    def pt(k, v):  # 内部値 → 参照値の表記（歳 / %ポイント）
        return None if v is None else (v if k in ("age_median", "age_start", "lag_median") else 100 * v)

    def grp(res, g, k):
        return pt(k, res["groups"][g]["point"][k])

    def dif(res, c, k):
        d = res["diffs"][c][k]
        return [pt(k, d["point"]), pt(k, d["ci"][0]), pt(k, d["ci"][1])]

    # 5 群の表
    r1 = {"X": (26.5, 6.5, 12.5, 26.1, 23.9, 2.2, 87.5, 10.9), "R": (35.0, 69.1, 54.5, 0.0, 57.3, 40.6, 20.5, 28.1),
          "C": (33.0, 27.3, 21.9, 12.0, 25.6, 10.1, 62.4, 23.9), "E": (37.0, 29.3, 81.6, 1.7, 36.7, 10.0, 14.7, 92.5),
          "M": (31.0, 54.8, 16.7, 4.1, 47.3, 39.2, 53.3, 6.8), "O": (32.0, 19.9, 10.7, 17.9, 16.3, 3.2, 76.7, 1.6)}
    ns = {"X": (46, 36), "R": (96, 39), "C": (507, 249), "E": (120, 26), "M": (74, 37), "O": (313, 194)}
    for g, vals in r1.items():
        gg = S2m["groups"]["MO" if False else g] if g != "C" else None
        if g == "C":
            # C は 5 群の表にないので X・R・C の 3 群から
            c3 = S["P4_C"]
            for k, v in zip(K8, vals):
                add("5 群の表", f"{g} の{NAMES[k]}", v, pt(k, c3["point"][k]))
            add("5 群の表", f"{g} の人数（事件）", list(ns[g]), [c3["n_people"], c3["n_events"]], "list")
            continue
        for k, v in zip(K8, vals):
            add("5 群の表", f"{g} の{NAMES[k]}", v, grp(S2m, g, k))
        add("5 群の表", f"{g} の人数（事件）", list(ns[g]), [S2m["groups"][g]["n_people"], S2m["groups"][g]["n_events"]], "list")
    for c, k, v in (("E_minus_MO", "age_median", [5.0, 2.5, 7.0]), ("E_minus_MO", "at_large", [69.7, 32.8, 82.6]), ("E_minus_MO", "extradition", [-57.7, -73.2, -38.1]),
                    ("M_minus_O", "fsu", [34.9, 14.2, 53.0]), ("M_minus_O", "invest_any", [31.0, 15.5, 50.0]), ("M_minus_O", "own_malware", [36.0, 22.2, 52.5])):
        add("5 群の表", f"{DIFF_LABELS[c]}の{NAMES[k]}（参照値の計算: espionage あり − なし／stealer・bank_trojan − それ以外）", v, dif(S2m, c, k), "ci",
            alt=dif(S2m["within_C"], c, k), alt_note="参照値の計算は C（隠密型だけ）の事件だけを引き直している。その範囲で再計算すると一致")
    for k, v in (("at_large", 42.0), ("extradition", -67.0), ("invest_any", 33.4), ("own_malware", 38.5)):
        add("5 群の表", f"R − X の{NAMES[k]}", v, dif(S2m, "R_minus_X", k)[0])
    # 群ごとの差の確認
    # 対峙型の行為の読み直し
    t = S["S3"]["table"]
    for g, exp in (("R", [76, 0, 19, 1, 96]), ("X", [12, 29, 0, 5, 46])):
        add("対峙型の行為の読み直し", f"1 次 {g} の行（R, X, 対峙型の行為なし, 見つけなかった, 計）", exp, [t[g]["R"], t[g]["X"], t[g]["no_overt"], t[g]["not_found"], sum(t[g].values())], "list")
    add("対峙型の行為の読み直し", "両方が対峙型と読んだ人の一致（人数, 一致率, κ）", [117, 89.7, 0.758], [S["S3"]["both_read_overt"]["n"], 100 * S["S3"]["both_read_overt"]["agree"], S["S3"]["both_read_overt"]["kappa"]], "list3")
    add("対峙型の行為の読み直し", "142 人全体の一致率とκ", [73.9, 0.494], [100 * S["S3"]["all"]["agree"], S["S3"]["all"]["kappa"]], "list3")
    ca, cb = S["S3"]["cond_a"], S["S3"]["cond_b"]
    add("対峙型の行為の読み直し", "（a）の人数 X・R", [29, 76], [ca["n"]["X"], ca["n"]["R"]], "list")
    ALT_A = "参照値の計算は 649 人全員の事件（除いた人の事件も含む）を引き直している。その範囲で再計算すると一致"
    ua = ca["res_universe_all_649_events"]
    add("対峙型の行為の読み直し", "（a）R − X の FSU", [60.6, 34.3, 80.1], dif(ca["res"], "R_minus_X", "fsu"), "ci", alt=dif(ua, "R_minus_X", "fsu"), alt_note=ALT_A)
    add("対峙型の行為の読み直し", "（a）R − X の条約のある国", [-59.0, -79.2, -30.0], dif(ca["res"], "R_minus_X", "extradition"), "ci", alt=dif(ua, "R_minus_X", "extradition"), alt_note=ALT_A)
    add("対峙型の行為の読み直し", "（a）R − X の年齢", [6.0, 0.0, 11.0], dif(ca["res"], "R_minus_X", "age_median"), "ci", alt=dif(ua, "R_minus_X", "age_median"), alt_note=ALT_A)
    add("対峙型の行為の読み直し", "（a）X − C の年齢（参照値の計算は X − 隠密型だけ）", [-5.0, -10.0, 1.0], dif(ca["res"], "X_minus_C", "age_median"), "ci", alt=dif(ua, "X_minus_C", "age_median"), alt_note=ALT_A)
    add("対峙型の行為の読み直し", "（a）X − C の単独", [15.6, -0.8, 36.9], dif(ca["res"], "X_minus_C", "solo"), "ci", alt=dif(ua, "X_minus_C", "solo"), alt_note=ALT_A)
    add("対峙型の行為の読み直し", "（b）の人数 X・R", [34, 108], [cb["n"]["X"], cb["n"]["R"]], "list")
    add("対峙型の行為の読み直し", "（b）X − C の年齢", [-6.0, -9.0, 1.0], dif(cb["res"], "X_minus_C", "age_median"), "ci")
    # 年代別（2020 年まで・以降）
    u, f_ = S["S4"]["until_2020"], S["S4"]["from_2021"]
    add("年代別（2020 年まで・以降）", "2020 年までの人数 X・R・C", [22, 18, 294], [u["n"]["X"], u["n"]["R"], u["n"]["C"]], "list")
    add("年代別（2020 年まで・以降）", "2020 年までの R の FSU と C の FSU", [27.8, 27.8], [grp(u["res"], "R", "fsu"), grp(u["res"], "C", "fsu")], "list")
    add("年代別（2020 年まで・以降）", "2020 年まで R − C の FSU", [0.0, -23.6, 35.8], dif(u["res"], "R_minus_C", "fsu"), "ci")
    add("年代別（2020 年まで・以降）", "2020 年まで R − X の年齢", [5.0, -5.0, 9.5], dif(u["res"], "R_minus_X", "age_median"), "ci")
    add("年代別（2020 年まで・以降）", "2020 年まで R − X の FSU", [23.2, -2.3, 60.4], dif(u["res"], "R_minus_X", "fsu"), "ci")
    add("年代別（2020 年まで・以降）", "2020 年まで R − X の条約のある国", [-44.3, -78.6, 6.9], dif(u["res"], "R_minus_X", "extradition"), "ci")
    add("年代別（2020 年まで・以降）", "2020 年まで X − C の年齢", [-3.0, -7.0, 2.5], dif(u["res"], "X_minus_C", "age_median"), "ci")
    add("年代別（2020 年まで・以降）", "2021 年以降の人数 X・R・C", [24, 78, 213], [f_["n"]["X"], f_["n"]["R"], f_["n"]["C"]], "list")
    add("年代別（2020 年まで・以降）", "2021 年以降 R − X の FSU", [70.6, 39.4, 87.4], dif(f_["res"], "R_minus_X", "fsu"), "ci")
    add("年代別（2020 年まで・以降）", "2021 年以降 R − X の条約のある国", [-82.0, -92.6, -53.8], dif(f_["res"], "R_minus_X", "extradition"), "ci")
    add("年代別（2020 年まで・以降）", "2021 年以降 R − X の年齢", [10.5, 0.0, 15.0], dif(f_["res"], "R_minus_X", "age_median"), "ci")
    add("年代別（2020 年まで・以降）", "2021 年以降 R − C の年齢", [0.0, -2.5, 3.0], dif(f_["res"], "R_minus_C", "age_median"), "ci")
    # 事件を除く確認
    s5 = S["S5"]
    e5 = s5["excl_top5"]
    add("事件を除く確認", "上位 5 事件の R の人数（事件ごと）", [25, 7, 7, 6, 5], [n for _, n in s5["R_top_events"][:5]], "list")
    add("事件を除く確認", "5 事件を除いた R の人数", 46, e5["n"]["R"], "int")
    for c, k, v in (("R_minus_C", "fsu", [20.8, -0.3, 42.3]), ("R_minus_C", "extradition", [-18.2, -41.9, 7.5]), ("R_minus_C", "age_median", [1.0, -3.0, 4.0]),
                    ("R_minus_C", "at_large", [-7.5, -23.9, 9.9]), ("R_minus_C", "own_malware", [15.8, 2.6, 31.2]), ("R_minus_C", "invest_any", [19.2, 1.6, 37.3]),
                    ("R_minus_X", "age_median", [7.5, 1.0, 11.0]), ("R_minus_X", "fsu", [38.9, 19.1, 60.1]), ("R_minus_X", "extradition", [-40.8, -65.3, -14.6]),
                    ("R_minus_X", "at_large", [1.3, -16.2, 20.3])):
        add("事件を除く確認", f"5 事件を除く {DIFF_LABELS[c]} の{NAMES[k]}", v, dif(e5["res"], c, k), "ci")
    lo = s5["leave_one_out"]["R_minus_C"]
    add("事件を除く確認", "事件を 1 つずつ抜く R − C の FSU の幅", [31.1, 45.7], [100 * lo["fsu"]["min"], 100 * lo["fsu"]["max"]], "list")
    add("事件を除く確認", "事件を 1 つずつ抜く R − C の条約の幅", [-45.1, -34.6], [100 * lo["extradition"]["min"], 100 * lo["extradition"]["max"]], "list")
    add("事件を除く確認", "事件を 1 つずつ抜く R − C の年齢の幅", [1.0, 3.0], [lo["age_median"]["min"], lo["age_median"]["max"]], "list")
    og = s5["org"]["ge10"]
    add("事件を除く確認", "Trickbot・Conti・Wizard Spider の集団名を持つ R（人数, 事件数）", [32, 4], [og["n_removed"], og["events_removed"]], "list")
    add("事件を除く確認", "それを除いた R の人数", 64, og["R_rest_n"], "int")
    for k, v in (("fsu", 53.2), ("at_large", 35.0), ("extradition", 30.4), ("own_malware", 29.7)):
        add("事件を除く確認", f"それを除いた R の{NAMES[k]}", v, pt(k, og["R_rest"][k]))
    # 身柄・居住国別
    s6_ = S["S6"]["counts"]
    add("身柄・居住国別", "X の米司法省の記録を持つ人・米司法省だけの人", [46, 45], [s6_["X"]["doj"], s6_["X"]["doj_only"]], "list")
    add("身柄・居住国別", "R の米司法省だけの人・制裁か米国以外を持つ人", [38, 58], [s6_["R"]["doj_only"], s6_["R"]["sanction_or_nonus"]], "list")
    add("身柄・居住国別", "未逮捕の R 人数・うち制裁か米国以外の記録を持つ人", [36, 35], [s6_["R"]["at_large"], S["P6_R_atlarge_nonus"]], "list")
    add("身柄・居住国別", "R の身柄の記載がない人", 30, s6_["R"]["custody_not_stated"] + s6_["R"]["custody_deceased"], "int")
    dd = S["S6"]["detained_only"]
    add("身柄・居住国別", "身柄が確保された人の人数 X・R・C", [35, 30, 268], [dd["n"]["X"], dd["n"]["R"], dd["n"]["C"]], "list")
    add("身柄・居住国別", "確保された人: R の条約のある国（割合）・R − C の差", [78.9, -4.2, -25.4, 13.6], [grp(dd["res"], "R", "extradition")] + dif(dd["res"], "R_minus_C", "extradition"), "list_ci")
    add("身柄・居住国別", "確保された人: R − C の自作マルウェア", [8.4, -7.2, 25.3], dif(dd["res"], "R_minus_C", "own_malware"), "ci")
    add("身柄・居住国別", "確保された人: R − X の年齢", [7.5, -2.0, 12.0], dif(dd["res"], "R_minus_X", "age_median"), "ci")
    add("身柄・居住国別", "確保された人: X − C の年齢", [-5.0, -7.5, 4.0], dif(dd["res"], "X_minus_C", "age_median"), "ci")
    add("身柄・居住国別", "確保された人: R − X の FSU", [57.6, 33.3, 81.4], dif(dd["res"], "R_minus_X", "fsu"), "ci")
    add("身柄・居住国別", "確保された人: R − C の FSU", [43.0, 18.0, 66.0], dif(dd["res"], "R_minus_C", "fsu"), "ci")
    xr = S["S6"]["x_age_by_residence"]
    add("身柄・居住国別", "X（居住国が分かる 40 人）と米国居住の X 人数・年齢", [40, 24, 29.5], [S["S6"]["x_residence_known"], xr["groups"]["X_us"]["n_people"], xr["groups"]["X_us"]["point"]["age_median"]], "list")
    add("身柄・居住国別", "米国居住 C の年齢・人数", [31.0, 173], [xr["groups"]["C_us"]["point"]["age_median"], xr["groups"]["C_us"]["n_people"]], "list")
    x2 = S["S6"]["x_age_by_residence_universe_X_C"]
    ALT_X = "参照値の計算は X と C の事件だけを引き直している。その範囲で再計算すると一致"
    add("身柄・居住国別", "米国居住 X − C の年齢", [-1.5, -7.0, 10.0], dif(xr, "X_us_minus_C_us", "age_median"), "ci", alt=dif(x2, "X_us_minus_C_us", "age_median"), alt_note=ALT_X)
    add("身柄・居住国別", "米国以外に住む X の人数・年齢中央値", [16, 23.0], [xr["groups"]["X_non_us"]["n_people"], xr["groups"]["X_non_us"]["point"]["age_median"]], "list")
    add("身柄・居住国別", "米国以外に住む X − C の年齢", [-10.0, -12.0, -4.0], dif(xr, "X_non_us_minus_C_non_us", "age_median"), "ci", alt=dif(x2, "X_non_us_minus_C_non_us", "age_median"), alt_note=ALT_X)
    add("身柄・居住国別", "X の国籍の欠け", 26, S["S6"]["x_nationality_missing"], "int")
    # 単独・集団名
    s7_ = S["S7"]
    add("単独・集団名", "R の集団名がある人", 83, s7_["group_name_counts"]["R"]["with_group_name"], "int")
    add("単独・集団名", "単独（参考の定義）R", 7.3, grp(s7_["res"], "R", "solo_noacc"))
    add("単独・集団名", "単独（参考の定義）X", 37.0, grp(s7_["res"], "X", "solo_noacc"))
    add("単独・集団名", "単独（参考の定義）C", 20.5, grp(s7_["res"], "C", "solo_noacc"))
    add("単独・集団名", "R − X の単独（参考）", [-29.7, -47.4, -12.2], dif(s7_["res"], "R_minus_X", "solo_noacc"), "ci")
    add("単独・集団名", "R − C の単独（参考）", [-13.2, -20.7, -3.5], dif(s7_["res"], "R_minus_C", "solo_noacc"), "ci")
    add("単独・集団名", "X − C の単独（参考）", [16.4, 0.7, 33.8], dif(s7_["res"], "X_minus_C", "solo_noacc"), "ci")
    # 自作マルウェア・元手
    s8_ = S["S8"]
    add("自作マルウェア・元手", "R の自作マルウェアの印がある人・develop を持つ人", [39, 43], [s8_["counts"]["R"]["own_malware"], s8_["counts"]["R"]["develop"]], "list")
    add("自作マルウェア・元手", "R の印がある人のうち develop を持つ人", 39, s8_["counts"]["R"]["own_malware_with_develop"], "int")
    add("自作マルウェア・元手", "develop を持つ人 X・C", [1, 52], [s8_["counts"]["X"]["develop"], s8_["counts"]["C"]["develop"]], "list")
    add("自作マルウェア・元手", "元手の印（自作を除く）X・R・C", [21.7, 24.0, 18.3], [grp(s8_["res"], g, "invest_ex_own") for g in "XRC"], "list")
    # stealer・bank_trojan の事件内訳
    s9_ = S["S9"]
    add("stealer・bank_trojan の事件内訳", "stealer で両方の人（全体）", [26, 71], [s9_["stealer"]["all"]["num"], s9_["stealer"]["all"]["den"]], "list")
    add("stealer・bank_trojan の事件内訳", "stealer 両方の人の内訳（最大の事件, 同じ組織のもう 1 事件）", [18, 7], [n for _, n in s9_["stealer"]["both_by_event"][:2]], "list")
    add("stealer・bank_trojan の事件内訳", "bank_trojan 両方の人の内訳（最大の事件, 別の 1 事件）", [11, 4], [n for _, n in s9_["bank_trojan"]["both_by_event"][:2]], "list")
    add("stealer・bank_trojan の事件内訳", "最大の事件を除く stealer（分子, 分母）", [8, 53], [s9_["stealer"]["excl_largest"]["num"], s9_["stealer"]["excl_largest"]["den"]], "list")
    add("stealer・bank_trojan の事件内訳", "最大の事件を除く bank_trojan（分子, 分母）", [5, 33], [s9_["bank_trojan"]["excl_largest"]["num"], s9_["bank_trojan"]["excl_largest"]["den"]], "list")
    add("stealer・bank_trojan の事件内訳", "1 位と 2 位の事件を除く stealer（分子, 分母）", [1, 46], [s9_["stealer"]["excl_B7_top2"]["num"], s9_["stealer"]["excl_B7_top2"]["den"]], "list")
    # 新しい人・型の変更
    s10_ = S["S10"]
    add("新しい人・型の変更", "新しい人・既に表にいる人", [10, 20], [s10_["new"]["n"], s10_["known"]["n"]], "list")
    add("新しい人・型の変更", "既に表にいる人のうち主な集計の人・型が変わる人", [17, 2], [s10_["known"]["in_main"], s10_["type_changes_in_main"]], "list")
    add("新しい人・型の変更", "型が変わる記録の ID（40075, 40245）", [40075, 40245], sorted(c["record_id"] for c in s10_["type_changes"] if c["in_main"]), "list")
    # 群ごとの差の確認
    s11_ = S["S11"]
    add("群ごとの差の確認", "英語圏で条約あり／英語圏の人数", [216, 217], [s11_["table"]["anglo"]["treaty"], s11_["table"]["anglo"]["n"]], "list")
    add("群ごとの差の確認", "旧ソ連で条約なし／旧ソ連の人数", [141, 153], [s11_["table"]["fsu"]["no_treaty"], s11_["table"]["fsu"]["n"]], "list")
    add("群ごとの差の確認", "言語圏と居住国の両方が分かる人（参照値の 370 は英語圏と旧ソ連の合計）", [370, 357], [s11_["anglo_fsu_n"], s11_["determined_by_sphere"]], "list")
    add("群ごとの差の確認", "旧ソ連の人だけの R − C の条約", [2.4, -6.9, 21.7], dif(s11_["fsu_only"]["res"], "R_minus_C", "extradition"), "ci")
    # 若者集団・被害者・年齢
    s14_ = S["S14"]
    add("若者集団・被害者・年齢", "若者集団の印 X・R・C", [1, 1, 1], [s14_["X"]["thecom"], s14_["R"]["thecom"], s14_["C"]["thecom"]], "list")
    add("若者集団・被害者・年齢", "被害者が個人の印 X・R・C", [4, 10, 0], [s14_["X"]["victim_individual"], s14_["R"]["victim_individual"], s14_["C"]["victim_individual"]], "list")
    # 始まりの年齢
    s12_ = S["S12"]
    r12 = s12_["res"]
    add("始まりの年齢", "年齢と始まりの年の両方がある人 X・R・C", [32, 78, 303], [r12["groups"][g]["den"]["age_start"] for g in "XRC"], "list")
    add("始まりの年齢", "行為の始まりの時点の年齢の中央値 X・R・C", [21.5, 31.0, 27.0], [r12["groups"][g]["point"]["age_start"] for g in "XRC"], "list")
    add("始まりの年齢", "行為の始まりから記録までの年数の中央値 X・R・C", [3, 4, 5], [r12["groups"][g]["point"]["lag_median"] for g in "XRC"], "list")
    add("始まりの年齢", "R − X の始まりの時点の年齢", [9.5, 5.0, 12.0], dif(r12, "R_minus_X", "age_start"), "ci")
    add("始まりの年齢", "X − C の始まりの時点の年齢", [-5.5, -7.0, -1.5], dif(r12, "X_minus_C", "age_start"), "ci")
    add("始まりの年齢", "R − C の始まりの時点の年齢", [4.0, 1.0, 6.0], dif(r12, "R_minus_C", "age_start"), "ci")
    # 年齢の出どころ
    d3 = S["P4_main"]
    add("分母", "R の分母（年齢・言語圏・身柄・居住国）", [93, 94, 66, 78], [d3["groups"]["R"]["den"][k] for k in ("age_median", "fsu", "at_large", "extradition")], "list")
    add("分母", "X の分母", [44, 46, 40, 40], [d3["groups"]["X"]["den"][k] for k in ("age_median", "fsu", "at_large", "extradition")], "list")
    add("分母", "C の分母", [432, 495, 343, 394], [d3["groups"]["C"]["den"][k] for k in ("age_median", "fsu", "at_large", "extradition")], "list")
    add("年齢の出どころ", "R の年齢（93 人）のうち生年月日から計算・C のうち生年月日から計算（432 人中）", [43, 31], [s12_["age_src"]["R"]["dob"], s12_["age_src"]["C"]["dob"]], "list")
    # 群ごとの差（主な集計・最大の事件を除く・米司法省だけ）
    P4 = S["P4_conds"]
    add("群ごとの差の確認", "R − C の年齢（主な集計）", [2.0, 0.0, 4.0], dif(P4["main"], "R_minus_C", "age_median"), "ci")
    add("群ごとの差の確認", "R − C の年齢（最大の事件を除く）", [1.0, -0.5, 3.5], dif(P4["excl_largest_both_event"], "R_minus_C", "age_median"), "ci")
    add("群ごとの差の確認", "R − C の年齢（米司法省だけ）", [2.5, -1.5, 5.0], dif(P4["doj_only"], "R_minus_C", "age_median"), "ci")
    add("群ごとの差の確認", "X − C の元手の印", [-1.7, -16.4, 14.8], dif(P4["main"], "X_minus_C", "invest_any"), "ci")
    add("群ごとの差の確認", "最大の事件を除く R − C・X − C の国家との関係", [-5.1, -12.5], [pt("state_link", P4["excl_largest_both_event"]["diffs"][c]["state_link"]["point"]) for c in ("R_minus_C", "X_minus_C")], "list")
    add("群ごとの差の確認", "米司法省だけ R − C・X − C の未逮捕", [-2.5, -9.4], [pt("at_large", P4["doj_only"]["diffs"][c]["at_large"]["point"]) for c in ("R_minus_C", "X_minus_C")], "list")
    add("群ごとの差の確認", "米司法省だけ R − C・X − C の国家との関係", [-20.6, -11.6], [pt("state_link", P4["doj_only"]["diffs"][c]["state_link"]["point"]) for c in ("R_minus_C", "X_minus_C")], "list")
    sx = S["S2x"]["res"]
    ALT_0 = "参照値の計算は比べる 2 群（隠密型なしの R と C）の事件だけを引き直している。その範囲で再計算すると一致"
    sx_alt = run_boot({"R0": [r for r in S["_R"] if r["t"] == "overt_only"], "C": S["_C"]}, [("d", "R0", "C", None)], people=[r for r in S["_R"] if r["t"] == "overt_only"] + S["_C"])
    for k, v in (("age_median", [1.0, -2.0, 4.0]), ("at_large", [0.7, -22.0, 20.6]), ("extradition", [-18.7, -40.5, 6.4]), ("invest_any", [16.9, -3.4, 34.3]), ("fsu", [26.1, 0.6, 49.2])):
        add("群ごとの差の確認", f"R（隠密型の行為なし、47 人）− C の{NAMES[k]}", v, dif(sx, "R0_minus_C", k), "ci", alt=dif(sx_alt, "d", k), alt_note=ALT_0)
    add("群ごとの差の確認", "X（隠密型の行為なし、30 人）− C の年齢", [-7.0, -9.0, 2.0], dif(sx, "X0_minus_C", "age_median"), "ci")
    add("群ごとの差の確認", "隠密型の行為がない R・X の人数", [47, 30], [sx["groups"]["R0"]["n_people"], sx["groups"]["X0"]["n_people"]], "list")
    # 事件を除く確認
    rb = S["S2x"]["R_both"]
    add("事件を除く確認", "R のうち両方の人（人数, 事件数, 最大の事件の人数, 米司法省だけ）", [49, 13, 24, 11], [rb["n"], rb["events"], rb["largest_event_people"][1], rb["doj_only"]], "list")
    for k, a, b in (("at_large", 22.6, 82.9), ("extradition", 43.8, 4.3), ("own_malware", 23.4, 57.1)):
        add("事件を除く確認", f"R の隠密型なし・両方の{NAMES[k]}", [a, b], [grp(sx, "R0", k), grp(sx, "Rb", k)], "list")
    # 年代別（2020 年まで・以降）
    add("年代別（2020 年まで・以降）", "2021 年以降の X の元手の印・C の元手の印", [33.3, 25.4], [grp(f_["res"], "X", "invest_any"), grp(f_["res"], "C", "invest_any")], "list")
    add("年代別（2020 年まで・以降）", "2021 年以降の R の年齢・C の年齢", [35.0, 35.0], [grp(f_["res"], "R", "age_median"), grp(f_["res"], "C", "age_median")], "list")
    # stealer・bank_trojan の事件内訳
    add("stealer・bank_trojan の事件内訳", "bank_trojan 両方の人の内訳（3 つの事件）", [11, 4, 1], [n for _, n in s9_["bank_trojan"]["both_by_event"][:3]], "list")
    add("stealer・bank_trojan の事件内訳", "stealer 両方の人の内訳（3 つの事件）", [18, 7, 1], [n for _, n in s9_["stealer"]["both_by_event"][:3]], "list")
    # 新しい人・型の変更
    kpr = s10_["known_per_record"]
    add("新しい人・型の変更", "新しい人が出る記録の数・既に表にいる人だけの記録の数（対象内 14 記録のうち）", [7, 7], [len(s10_["new"]["records"]), s10_["known"]["records_only_known"]], "list")
    add("新しい人・型の変更", "1 つの記録に出る既知の人の最大", 14, max(kpr.values()), "int")
    # 束の位置別の一致率
    q = S["S15"]["type_by_pos"]
    add("束の位置別の一致率", "束の中の位置別の型の一致率（5 分位）", [94.0, 92.4, 91.1, 91.0, 95.3], [100 * q[str(i)]["agree"] for i in range(1, 6)], "list")
    # 身柄の欠けの埋め方
    d13 = S["S13"]["diffs"]
    add("身柄の欠けの埋め方", "同じ向きに埋めた 2 通り（未逮捕, 未逮捕）・（確保, 確保）", [-13.4, -4.4], [pt("at_large", d13["fill_al"]["point"]), pt("at_large", d13["fill_held"]["point"])], "list")
    add("身柄の欠けの埋め方", "反対向きに埋めた 2 通り（未逮捕, 確保）・（確保, 未逮捕）", [19.0, -36.7], [pt("at_large", d13["fill_al|fill_held"]["point"]), pt("at_large", d13["fill_held|fill_al"]["point"])], "list")
    # 若者集団・被害者・年齢
    xx = S["S14"]["X"]
    add("若者集団・被害者・年齢", "X の年齢が分かる人のうち 25 歳未満", [17, 44], [xx["age_under_25"], xx["with_age"]], "list")
    add("若者集団・被害者・年齢", "X で集団名がある人", 14, S["S7"]["group_name_counts"]["X"]["with_group_name"], "int")
    return rows


def judge(row, use_alt=False):
    rv, mv, kind, tol = row["ref"], (row["alt"] if use_alt else row["mine"]), row["kind"], row["tol"]
    ok = True
    if kind == "int":
        ok = rv == mv
    elif kind == "num":
        ok = mv is not None and abs(rv - mv) <= tol
    else:
        if len(rv) != len(mv):
            return False
        for a, b in zip(rv, mv):
            if b is None or abs(a - b) > (0.0005 if kind == "list3" and isinstance(a, float) and abs(a) < 1 else tol):
                ok = False
    return ok


def fmt_val(v, kind, ref=None):
    if v is None:
        return "—"
    if isinstance(v, list):
        refs = ref if isinstance(ref, list) else [None] * len(v)
        return "、".join(fmt_val(x, kind, r) for x, r in zip(v, refs))
    if kind == "list3" and isinstance(v, float) and abs(v) < 1 and v != 0:
        return f"{v:.3f}"
    if isinstance(ref, float) or (ref is None and isinstance(v, float)):
        return f"{v:.1f}"
    if isinstance(v, float):
        return f"{v:.1f}"
    return str(v)


def render_compare(rows, reasons):
    L = ["## 参照値との突き合わせ", "",
         "別の計算で得た数字（参照値。分母と年齢の出どころの注記を含む）のうち、上で計算したものを並べた。"
         "合う = 小数 1 位まで（区間は両端とも）一致、人数は一致。年齢は歳、他は %ポイント（κ は小数 3 位）。"
         "区間の引き直しの範囲だけが違って別の範囲なら一致するものは、合わないものの表の「この集計の値」の括弧内にその値を書いた。", ""]
    n_ok = sum(1 for r in rows if r["ok"])
    n_alt = sum(1 for r in rows if r["ok_alt"])
    L += [f"突き合わせた数字の組 {len(rows)} 件のうち、合う {n_ok} 件、合わない {len(rows) - n_ok} 件（うち、引き直しの範囲を参照値にそろえると一致するもの {n_alt} 件）。", ""]
    bad = [r for r in rows if not r["ok"]]
    if bad:
        L += ["### 合わないもの", ""]
        L += tbl(["区分", "内容", "参照値", "この集計の値", "考えられる理由"],
                 [[r["item"], r["what"], fmt_val(r["ref"], r["kind"]), fmt_val(r["mine"], r["kind"], r["ref"]) + (f"（{fmt_val(r['alt'], r['kind'], r['ref'])}）" if r["ok_alt"] else ""),
                   (r["alt_note"] if r["ok_alt"] else reasons.get(r["what"], reasons.get(("item", r["item"]), "（未記入）")))] for r in bad]) + [""]
    L += ["### 合うもの", ""]
    L += tbl(["区分", "内容", "参照値", "この集計の値", "判定"],
             [[r["item"], r["what"], fmt_val(r["ref"], r["kind"]), fmt_val(r["mine"], r["kind"], r["ref"]), "合う"] for r in rows if r["ok"]]) + [""]
    return L


# ======================================================================
def main():
    rows, base, doj = load_all()
    p4chk = check_p4(base, doj)
    p2 = json.load(open(os.path.join(HERE, "p2.json"), encoding="utf-8"))
    X, R, C = d_split(base)
    S = {"S0_p4_reproduction": p4chk}
    s1res = s1(base)
    S["S1"] = {"res": s1res[0], "meta": s1res[1]}
    S["S2"] = s2(base, doj)
    S["S2x"] = s2x(base)
    S["S3"] = s3(rows, base)
    S["S4"] = s4(base)
    S["S5"] = s5(base, p2)
    S["S6"] = s6(base)
    S["S7"] = s7(base)
    S["S8"] = s8(base)
    S["S9"] = s9(base, p2)
    S["S10"] = s10(rows, base)
    S["S11"] = s11(base)
    S["S12"] = s12(rows, base)
    S["S13"] = s13(base)
    S["S14"] = s14(base)
    S["S15"] = s15()
    # 突き合わせ用の補助
    main3 = three_diffs(X, R, C)
    S["P4_main"] = main3
    S["P4_conds"] = P4RES
    S["_R"], S["_C"] = R, C
    S["P4_C"] = main3["groups"]["C"]
    nonus = lambda r: bool(src_set(r) & {"sanction", "nonus", "nonus_adhoc"})
    S["P6_R_atlarge_nonus"] = sum(r["custody"] == "at_large" and nonus(r) for r in R)
    rowsc = compare(S)
    for r in rowsc:
        r["ok"] = judge(r)
        r["ok_alt"] = bool(r["alt"] is not None and not r["ok"] and judge(r, use_alt=True))
    S["COMPARE"] = rowsc
    # JSON（キーは S1〜S15）
    out = {"note": "【事後の分析】事前に決めた比較ではない。区間は事件単位のブートストラップ（B=2000、百分位 95%、種 20261204）。割合は 0〜1 の小数、年齢は歳、差は同じ単位。個人名は含まない。",
           "P4_reproduction": p4chk}
    for k in ["S1", "S2", "S2x", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10", "S11", "S12", "S13", "S14", "S15"]:
        out[k] = S[k]
    out["ref_comparison"] = rowsc
    json.dump(out, open(os.path.join(HERE, "p6.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    L = ["# p6 主な集計の頑健性の再計算（自動生成。r2/posthoc2/p6.py）", "",
         "【事後の分析】事前に決めた比較ではない。参照値の数字は写さず、persons.csv・mentions.jsonl・coded/・coded2/・extra/unread/ から計算し直し、最後に突き合わせた。",
         "対象は主な集計と同じ 649 人（overt_only 77、covert_only 507、both 65）、事件 312。X = 暗号化なしの恐喝（extortion_only）だけの対峙型の人 46 人、R = ランサムウェアの記録がある人 96 人、C = covert_only 507 人。",
         "区間は事件単位のブートストラップ（2,000 回、百分位 95%、種 20261204）。差の区間は p4.py の d_boot と同じく全事件をまとめて引き直す。割合は %、差は %ポイント、年齢は歳。多重性は補正していない。個人名は出していない。", "",
         "p4.json の D（主な集計・最大の事件を除く・米司法省だけの 3 条件の X・R・C の値、差、区間）をこの作り方で再現できることを assert で確かめた（" +
         "、".join(f"{k}: {v['checked_cells']} 升" for k, v in p4chk.items() if isinstance(v, dict) and "checked_cells" in v) + "）。", ""]
    L += render_s1((S["S1"]["res"], S["S1"]["meta"])) + render_s2(S["S2"]) + render_s2x(S["S2x"]) + render_s3(S["S3"]) + render_s4(S["S4"]) + render_s5(S["S5"]) + render_s6(S["S6"]) + \
        render_s7(S["S7"]) + render_s8(S["S8"]) + render_s9(S["S9"]) + render_s10(S["S10"]) + render_s11(S["S11"]) + render_s12(S["S12"]) + \
        render_s13(S["S13"]) + render_s14(S["S14"]) + render_s15(S["S15"]) + render_compare(rowsc, reasons_map(REASONS))
    open(os.path.join(HERE, "p6.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("p6.json, p6.md を書いた。突き合わせ:", len(rowsc), "件、合わない", sum(1 for r in rowsc if not r["ok"]), "件（範囲をそろえると一致", sum(r["ok_alt"] for r in rowsc), "件）")


REASONS = {}


def reasons_map(reasons):
    """REASONS は {"内容": "理由"} と {"item:5": "理由"}（項目ごとの既定）の 2 種類。"""
    m = {}
    for k, v in reasons.items():
        if k.startswith("item:"):
            m[("item", k[5:])] = v
        else:
            m[k] = v
    return m


if __name__ == "__main__":
    main()
