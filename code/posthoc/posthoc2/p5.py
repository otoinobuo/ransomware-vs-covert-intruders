#!/usr/bin/env python3
"""r2/posthoc2/p5: 事後の分析（事前に決めた比較ではない）。
2 つ目のモデル（qwen）が付けた属性と 1 次の属性の一致（記載単位）と、2 つ目の属性で人の表を作り直した主な差。
使い方: python3 p5.py [2 つ目の属性の出力 jsonl]   既定は r2/extra/attr/out.jsonl、なければ out_partial.jsonl
入力は読むだけ（r1/、r2/extra/attr/）。r1/merge.py の人ごとのまとめ規則を rebuild() に写した
（1 次の属性で動かして persons.csv と一致するかを selftest に出す）。個人名は出力しない。標準ライブラリだけ。
2 つ目が覆えた人（scope in の記載が全部、2 つ目の出力に当たる人）だけで動く。途中版でも本番でも同じコード。
出力: p5.json、p5.md（環境変数 P5_OUTDIR があればそこへ。既定はこのファイルと同じフォルダ）"""
import csv
import json
import os
import random
import re
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
R1 = os.path.join(ROOT, "r1")
ATTR = os.path.join(ROOT, "r2", "extra", "attr")
sys.path.insert(0, R1)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import analysis as A  # noqa: E402
import agreement as G  # noqa: E402
import p4 as P4  # noqa: E402
import p6 as P6  # noqa: E402  (5 群の定義と事件単位のブートストラップ)
from merge import country, sphere  # noqa: E402

B, SEED = A.B, A.SEED
assert (B, SEED) == (2000, 20261204)
CUST6 = {"extradited", "arrested", "held_abroad", "at_large", "deceased", "not_stated"}
BOOLS = ["accomplices_stated", "state_link", "own_malware", "bought", "exploited_vuln", "researched_target"]
INV = ["own_malware", "bought", "exploited_vuln", "researched_target"]


# ---------- 入力 ----------
def nlines(path):
    return sum(1 for _ in open(path, encoding="utf-8"))


def read_second(path, inputs):
    """記録 id → {名前: 属性 dict}。読めなかった行・値の外れを数える。"""
    stats = {"lines": 0, "lines_unreadable": 0, "records_unique": 0, "bad_values": Counter()}
    got = {}
    for line in open(path, encoding="utf-8"):
        if not line.strip():
            continue
        stats["lines"] += 1
        try:
            r = json.loads(line)
        except Exception:
            stats["lines_unreadable"] += 1
            continue
        o = None
        if isinstance(r.get("raw"), str):
            try:
                o = json.loads(r["raw"])
            except Exception:
                o = None
        if o is None and isinstance(r.get("parsed"), dict):
            o = r["parsed"]
        if not isinstance(o, dict) or not isinstance(o.get("persons"), list):
            stats["lines_unreadable"] += 1
            continue
        got[r.get("id")] = o["persons"]
    out = {}
    names_returned = names_expected = names_missing = names_extra = 0
    for rid, plist in got.items():
        if rid not in inputs:
            continue
        exp = inputs[rid]["names"]
        d = {}
        for p in plist:
            if isinstance(p, dict) and isinstance(p.get("name"), str):
                d[p["name"]] = clean(p, stats["bad_values"])
        out[rid] = d
        names_expected += len(exp)
        names_returned += sum(1 for n in exp if n in d)
        names_missing += sum(1 for n in exp if n not in d)
        names_extra += sum(1 for n in d if n not in exp)
    stats["records_unique"] = len(got)
    stats["records_read_in_input"] = len(out)
    stats["names_expected_in_read_records"] = names_expected
    stats["names_returned"] = names_returned
    stats["names_missing"] = names_missing
    stats["names_extra"] = names_extra
    stats["bad_values"] = dict(stats["bad_values"])
    return out, stats


def clean(p, bad):
    a = p.get("age")
    if not (a is None or (isinstance(a, int) and not isinstance(a, bool))):
        bad["age"] += 1
        a = None
    nat = []
    nv = p.get("nationality")
    if isinstance(nv, list):
        for c in nv:
            c = country(c) if isinstance(c, str) else None
            if c and c not in nat:
                nat.append(c)
    else:
        bad["nationality"] += 1
    res = p.get("residence")
    if not isinstance(res, str):
        bad["residence"] += 1
        res = ""
    cu = p.get("custody")
    if cu not in CUST6:
        bad["custody"] += 1
        cu = "not_stated"
    d = {"age": a, "nationality": nat, "residence": country(res), "custody": cu}
    for k in BOOLS:
        v = p.get(k)
        if not isinstance(v, bool):
            bad[k] += 1
            v = False
        d[k] = v
    return d


def first_attrs(m):
    """1 次の記載の属性（second と同じ形）。"""
    inv = m.get("investment") or {}
    d = {"age": int(m["age"]) if m.get("age") is not None else None, "nationality": list(m.get("nationality") or []),
         "residence": m.get("residence"), "custody": m.get("custody") if m.get("custody") in CUST6 else "not_stated",
         "accomplices_stated": bool(m.get("accomplices")), "state_link": bool(m.get("state_link"))}
    for k in INV:
        d[k] = bool(inv.get(k))
    return d


# ---------- merge.py の人ごとのまとめ規則 ----------
def load_treaties():
    t = {"United States": 1}
    f = os.path.join(R1, "extradition", "extradition_treaties.csv")
    if os.path.exists(f):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            v = r["in_force"].strip().lower()
            t[country(r["country"])] = 1 if v == "yes" else 0 if v == "no" else None
        return t
    return None


def rebuild(ms, get, treaties):
    """ms: 1 人の記載（元の並び）。get(m) は scope in の記載の属性 dict。返り値は置き換える列。"""
    ms = sorted(ms, key=lambda m: (m["date"], m["rid"]))
    ins = [m for m in ms if m["scope"] == "in"]
    per = [m for m in ins if m["basis"] == "person"]
    base = ins
    own = per if per else ins
    at = {id(m): get(m) for m in ins}
    age = None
    for m in base:
        a = at[id(m)]["age"]
        if a is not None:
            age = int(a)
            break
        if m.get("dob") and re.match(r"\d{4}-\d{2}-\d{2}", str(m["dob"])) and m.get("date_ok", True):
            y, mo, d = (int(x) for x in str(m["dob"])[:10].split("-"))
            ry, rmo, rd = (int(x) for x in m["date"].split("-"))
            age = ry - y - ((rmo, rd) < (mo, d))
            break
    nats = []
    for m in base:
        for c in at[id(m)]["nationality"]:
            if c not in nats:
                nats.append(c)
    residence = next((at[id(m)]["residence"] for m in base if at[id(m)]["residence"]), None)
    custody = next((at[id(m)]["custody"] for m in reversed(base) if at[id(m)]["custody"] != "not_stated"), "not_stated")

    def acc(m):
        return at[id(m)]["accomplices_stated"] if id(m) in at else bool(m.get("accomplices"))
    solo = all(m["n_named"] == 1 and not acc(m) and not m["groups"] and not m["unnamed"] for m in ms)
    inv = {k: any(at[id(m)][k] for m in own) for k in INV}
    return {"age": age, "nats": nats, "nationality": ";".join(nats), "residence": residence or "",
            "sphere": sphere(nats, residence), "custody": custody, "solo": int(solo),
            "state_link": int(any(at[id(m)]["state_link"] for m in ins)),
            **{k: int(v) for k, v in inv.items()}, "invest_any": int(any(inv.values())),
            "extradition": (None if not residence or treaties is None or treaties.get(residence, 0) is None
                            else int(treaties.get(residence, 0)))}


# ---------- A ----------
def agreement_block(pairs_all, group_of):
    """pairs_all: [(pid, m, a1, a2)]。"""
    def stat(pr):
        return {"n": len(pr), "agree": G_agree(pr)}

    def G_agree(pr):
        return (sum(a == b for a, b in pr) / len(pr)) if pr else None
    kap = G.kappa
    res = {}
    n = len(pairs_all)
    res["n_mentions"] = n

    def share(vals):
        return (sum(1 for v in vals if v) / len(vals)) if vals else None

    # age
    a1 = [x[2]["age"] for x in pairs_all]
    a2 = [x[3]["age"] for x in pairs_all]
    both = [(u, v) for u, v in zip(a1, a2) if u is not None and v is not None]
    pres = [(u is not None, v is not None) for u, v in zip(a1, a2)]
    res["age"] = {"both_present": stat(both), "presence": {**stat(pres), "kappa": kap(pres)},
                  "present_share_first": share([u is not None for u in a1]), "present_share_second": share([v is not None for v in a2])}
    # nationality / residence
    n1 = [frozenset(x[2]["nationality"]) for x in pairs_all]
    n2 = [frozenset(x[3]["nationality"]) for x in pairs_all]
    pres = [(bool(u), bool(v)) for u, v in zip(n1, n2)]
    res["nationality"] = {"set_equal_all": stat(list(zip(n1, n2))), "set_equal_both_present": stat([(u, v) for u, v in zip(n1, n2) if u and v]),
                          "presence": {**stat(pres), "kappa": kap(pres)},
                          "present_share_first": share(n1), "present_share_second": share(n2)}
    r1_ = [x[2]["residence"] or None for x in pairs_all]
    r2_ = [x[3]["residence"] or None for x in pairs_all]
    pres = [(u is not None, v is not None) for u, v in zip(r1_, r2_)]
    res["residence"] = {"equal_all": stat(list(zip(r1_, r2_))), "equal_both_present": stat([(u, v) for u, v in zip(r1_, r2_) if u and v]),
                        "presence": {**stat(pres), "kappa": kap(pres)},
                        "present_share_first": share([u is not None for u in r1_]), "present_share_second": share([v is not None for v in r2_])}
    c3 = lambda c: "held" if c in ("extradited", "arrested", "held_abroad") else ("at_large" if c == "at_large" else "other")
    c6 = [(x[2]["custody"], x[3]["custody"]) for x in pairs_all]
    c3p = [(c3(u), c3(v)) for u, v in c6]
    res["custody6"] = {**stat(c6), "kappa": kap(c6)}
    res["custody3"] = {**stat(c3p), "kappa": kap(c3p),
                       "crosstab_first_second": {f"{a}|{b}": sum(1 for p in c3p if p == (a, b)) for a in ("held", "at_large", "other") for b in ("held", "at_large", "other")}}
    for k in BOOLS:
        pr = [(x[2][k], x[3][k]) for x in pairs_all]
        res[k] = {**stat(pr), "kappa": kap(pr), "true_share_first": share([u for u, _ in pr]), "true_share_second": share([v for _, v in pr])}
    # 群別（主な項目の一致率）
    prim = {"age": lambda x: (x[2]["age"], x[3]["age"]) if x[2]["age"] is not None and x[3]["age"] is not None else None,
            "nationality": lambda x: (frozenset(x[2]["nationality"]), frozenset(x[3]["nationality"])),
            "residence": lambda x: (x[2]["residence"] or None, x[3]["residence"] or None),
            "custody6": lambda x: (x[2]["custody"], x[3]["custody"]),
            "custody3": lambda x: (c3(x[2]["custody"]), c3(x[3]["custody"]))}
    for k in BOOLS:
        prim[k] = (lambda k: lambda x: (x[2][k], x[3][k]))(k)
    res["by_group"] = {}
    for gname in ("overt_only", "covert_only", "both", "X", "R", "C_only"):
        sub = [x for x in pairs_all if gname in group_of.get(x[0], ())]
        res["by_group"][gname] = {"n_mentions": len(sub)}
        for k, fn in prim.items():
            pr = [fn(x) for x in sub]
            pr = [p for p in pr if p is not None]
            res["by_group"][gname][k] = stat(pr)
    return res


# ---------- B ----------
def boot_generic(people, extract):
    ev = defaultdict(list)
    for r in people:
        ev[r["event"]].append(r)
    keys = sorted(ev)
    point = extract(people)
    rng = random.Random(SEED)
    draws = defaultdict(list)
    for _ in range(B):
        s = []
        for e in rng.choices(keys, k=len(keys)):
            s += ev[e]
        for k, v in extract(s).items():
            if v is not None:
                draws[k].append(v)
    ci = {}
    for k in point:
        d = sorted(draws[k])
        ci[k] = [d[int(0.025 * (len(d) - 1))], d[int(0.975 * (len(d) - 1))]] if len(d) >= B * 0.5 else [None, None]
    return {"point": point, "ci": ci, "n_events": len(keys)}


def extract_i(people):
    O = [r for r in people if r["t"] == "overt_only"]
    C = [r for r in people if r["t"] == "covert_only"]
    mo, mc = P4.c_metrics(O), P4.c_metrics(C)
    out = {}
    for k in P4.D_KEYS:
        out[f"{k}.O"], out[f"{k}.C"] = mo[k], mc[k]
        out[f"{k}.diff"] = None if mo[k] is None or mc[k] is None else mo[k] - mc[k]
    return out


def zero_out(ci):
    return ci is not None and ci[0] is not None and not (ci[0] <= 0 <= ci[1])


def analyse(people):
    ppl = [dict(r) for r in people]
    return {"i": boot_generic(ppl, extract_i), "ii": P4.d_boot(ppl)}


FIVE = ["X", "R", "E", "M", "O"]
FIVE_DIFFS = ["R_minus_X", "E_minus_O", "M_minus_O", "R_minus_M", "X_minus_O", "R_minus_E"]
FIVE_ITEMS = ["age_median", "fsu", "at_large", "own_malware", "extradition", "state_link"]
FIVE_SIZES = {"X": 46, "R": 96, "E": 120, "M": 74, "O": 313}


def _close(a, b):
    return (a is None and b is None) or (a is not None and b is not None and abs(a - b) < 1e-9)


def assert_vs_p6(res):
    """1 次の全員の 5 群の結果が p6.json の S2 の主な集計と一致するか。"""
    f = os.path.join(HERE, "p6.json")
    if not os.path.exists(f):
        return {"checked": False, "reason": "p6.json がない"}
    ref = json.load(open(f, encoding="utf-8"))["S2"]["main"]
    n = 0
    for g, size in FIVE_SIZES.items():
        assert res["groups"][g]["n_people"] == size, (g, res["groups"][g]["n_people"])
    for g in FIVE + ["MO"]:
        a, b = res["groups"][g], ref["groups"][g]
        assert a["n_people"] == b["n_people"] and a["n_events"] == b["n_events"], g
        for k in a["point"]:
            assert _close(a["point"][k], b["point"][k]) and a["den"][k] == b["den"][k], (g, k)
            assert all(_close(x, y) for x, y in zip(a["ci"][k], b["ci"][k])), (g, k)
            n += 1
    for cn in ref["diffs"]:
        for k, v in ref["diffs"][cn].items():
            a = res["diffs"][cn][k]
            assert _close(a["point"], v["point"]) and all(_close(x, y) for x, y in zip(a["ci"], v["ci"])), (cn, k)
            n += 1
    return {"checked": True, "ok": True, "cells": n, "sizes": FIVE_SIZES}


def five_groups_block(base, cov_first, cov_second, full):
    def split5(ppl):
        X, R, C = P6.d_split(ppl)
        E, M, O = P6.split_c(C)
        return {"X": X, "R": R, "E": E, "M": M, "O": O}
    out = {"groups_total": {g: len(v) for g, v in split5(base).items()},
           "persons_covered_by_group": {g: len(v) for g, v in split5(cov_first).items()}, "is_full": full}
    r_first = P6.five_groups(cov_first)
    out["assert_p6_S2_main"] = assert_vs_p6(r_first if full else P6.five_groups(base))
    out["first_same_people"] = r_first
    out["second"] = P6.five_groups(cov_second)
    if not full:
        out["first_full"] = P6.five_groups(base)
    return out


def render_five(o):
    F = o["five_groups"]
    A5 = o["A"]["five_groups_agreement"]
    GN = {"X": "X", "R": "R", "E": "E", "M": "M", "O": "O"}
    L = ["", "## C. 5 群（X・R・E・M・O）", "",
         "X = 暗号化なしの恐喝だけ（46）、R = ランサムウェアを含む（96）、E = espionage を持つ（120）、M = espionage なしで stealer か bank_trojan を持つ（74）、O = それ以外（313）。"
         "定義と差の出し方は p6.py の S2 と同じ（その条件の全事件をまとめて引き直す）。"
         f"p6.json の S2 の主な集計との一致の検査: {'通った（' + str(F['assert_p6_S2_main'].get('cells')) + ' セル）' if F['assert_p6_S2_main'].get('checked') else '未実施'}。", "",
         "### C1. 群別の一致（主な集計の人の記載。セルは 一致率（κ）n）", "",
         "κ は区分・真偽の項目だけ。age・nationality・residence の κ は、値の有無の一致の κ。", "",
         "| 項目 | " + " | ".join(FIVE) + " |", "|---|" + "---|" * 5,
         "| 記載数 | " + " | ".join(str(A5["n_mentions"][g]) for g in FIVE) + " |"]

    def c(g, f_):
        return f_(A5[g])
    rows = [("age（両方に値がある記載の一致、κ は有無）", lambda b: f"{pc(b['age']['both_present']['agree'])}（{kf(b['age']['presence']['kappa'])}）{b['age']['both_present']['n']}"),
            ("nationality（集合の一致、κ は有無）", lambda b: f"{pc(b['nationality']['set_equal_all']['agree'])}（{kf(b['nationality']['presence']['kappa'])}）{b['nationality']['set_equal_all']['n']}"),
            ("residence（国名の一致、κ は有無）", lambda b: f"{pc(b['residence']['equal_all']['agree'])}（{kf(b['residence']['presence']['kappa'])}）{b['residence']['equal_all']['n']}"),
            ("custody（6 区分）", lambda b: f"{pc(b['custody6']['agree'])}（{kf(b['custody6']['kappa'])}）{b['custody6']['n']}"),
            ("custody（3 区分）", lambda b: f"{pc(b['custody3']['agree'])}（{kf(b['custody3']['kappa'])}）{b['custody3']['n']}")]
    rows += [(k, (lambda k: lambda b: f"{pc(b[k]['agree'])}（{kf(b[k]['kappa'])}）{b[k]['n']}")(k)) for k in BOOLS]
    for nm, fn_ in rows:
        L.append(f"| {nm} | " + " | ".join(c(g, fn_) for g in FIVE) + " |")
    L += ["", "覆えた人（2 つ目の再判定が届いた人 / 群の人数）: " + "、".join(f"{g} {F['persons_covered_by_group'][g]} / {F['groups_total'][g]}" for g in FIVE) + "。", "",
          "### C2. 作り直した 5 群の値（点推定。(c) 同じ人・1 次の属性 / (d) 同じ人・2 つ目の属性。区間は p5.json の five_groups）", "",
          "| 項目 | " + " | ".join(FIVE) + " |", "|---|" + "---|" * 5]
    fmt = lambda k, x: "—" if x is None else (f"{x:.1f}" if k == "age_median" else pc(x))
    fd = lambda k, x: "—" if x is None else (f"{x:+.1f}" if k == "age_median" else f"{100 * x:+.1f}pt")
    f1, s2 = F["first_same_people"], F["second"]
    for k in FIVE_ITEMS:
        L.append(f"| {P4.D_NAMES.get(k, k)} | " + " | ".join(f"{fmt(k, f1['groups'][g]['point'][k])} / {fmt(k, s2['groups'][g]['point'][k])}" for g in FIVE) + " |")
    L += ["", "人数（(c) と (d) は同じ人）: " + "、".join(f"{g} {s2['groups'][g]['n_people']}" for g in FIVE) + "。", "",
          "### C3. 6 つの差（(c) 1 次の属性 → (d) 2 つ目の属性。[95% 区間]、0 をまたぐものは注記）", ""]
    L += ["| 項目 | R − X | E − O | M − O | R − M | X − O | R − E |", "|---|---|---|---|---|---|---|"]

    def dc(res, cn, k):
        d = res["diffs"][cn][k]
        if d["point"] is None:
            return "—"
        ci = d["ci"]
        z = ci[0] is not None and ci[0] <= 0 <= ci[1]
        return f"{fd(k, d['point'])} [{fd(k, ci[0])}, {fd(k, ci[1])}]" + ("（0）" if z else "")
    for k in FIVE_ITEMS:
        L.append(f"| {P4.D_NAMES.get(k, k)} | " + " | ".join(f"{dc(f1, cn, k)} → {dc(s2, cn, k)}" for cn in FIVE_DIFFS) + " |")
    L += ["", "（0）は区間が 0 をまたぐ印。"]
    return "\n".join(L) + "\n"


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else None
    if out_path is None:
        out_path = os.path.join(ATTR, "out.jsonl")
        if not os.path.exists(out_path):
            out_path = os.path.join(ATTR, "out_partial.jsonl")
    inputs = {}
    for line in open(os.path.join(ATTR, "input.jsonl"), encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            inputs[r["rid"]] = {"names": r["names"], "source": r["source"]}
    second, rstats = read_second(out_path, inputs)
    mentions = [json.loads(l) for l in open(os.path.join(R1, "mentions.jsonl"), encoding="utf-8") if l.strip()]
    rows = A.load(os.path.join(R1, "persons.csv"))
    base = A.build(rows)
    assert len(base) == 649
    treaties = load_treaties()
    by_pid = defaultdict(list)
    for m in mentions:
        by_pid[m["pid"]].append(m)

    # selftest: 1 次の属性で rebuild() が persons.csv と一致するか
    fields = ["age", "nationality", "residence", "sphere", "custody", "solo", "state_link", "own_malware", "bought",
              "exploited_vuln", "researched_target", "invest_any", "extradition"]
    mism = Counter()
    for r in rows:
        if not r["in_scope"]:
            continue
        nr = rebuild(by_pid[r["pid"]], first_attrs, treaties)
        for f in fields:
            a, b = r[f], nr[f]
            if f in ("own_malware", "bought", "exploited_vuln", "researched_target"):
                a = int(a or 0)
            if a != b and not (a in ("", None) and b in ("", None)):
                mism[f] += 1
    selftest = {"persons_checked": sum(1 for r in rows if r["in_scope"]), "mismatch_by_field": dict(mism)}

    # 覆えた人
    def m_cov(m):
        return m["scope"] == "in" and m["rid"] in second and m["name"] in second[m["rid"]]
    covered_pids = set()
    for r in base:
        ins = [m for m in by_pid[r["pid"]] if m["scope"] == "in"]
        if ins and all(m_cov(m) for m in ins):
            covered_pids.add(r["pid"])
    n_cov_rec = len(second)
    # A: 記載単位
    group_of = defaultdict(set)
    X, R_, C_ = P4.d_split(base)
    for r in base:
        group_of[r["pid"]].add(r["t"])
    for r in X:
        group_of[r["pid"]].add("X")
    for r in R_:
        group_of[r["pid"]].add("R")
    for r in C_:
        group_of[r["pid"]].add("C_only")
    E5, M5, O5 = P6.split_c(C_)
    for g_, lst_ in (("E", E5), ("M", M5), ("O", O5)):
        for r in lst_:
            group_of[r["pid"]].add(g_)
    pairs = [(m["pid"], m, first_attrs(m), second[m["rid"]][m["name"]]) for m in mentions if m_cov(m)]
    pairs_main = [x for x in pairs if x[0] in group_of]
    A_res = {"all_scope_in_mentions": agreement_block(pairs, group_of),
             "main_set_persons_mentions": agreement_block(pairs_main, group_of)}
    five_agree = {"n_mentions": {}}
    for g_ in ("X", "R", "E", "M", "O"):
        sub_ = [x for x in pairs_main if g_ in group_of.get(x[0], ())]
        blk = agreement_block(sub_, group_of)
        blk.pop("by_group")
        five_agree[g_] = blk
        five_agree["n_mentions"][g_] = len(sub_)
    A_res["five_groups_agreement"] = five_agree
    A_res["coverage"] = {**rstats, "scope_in_mentions_in_input_records": sum(1 for m in mentions if m["scope"] == "in" and m["rid"] in inputs),
                         "mentions_compared": len(pairs)}

    # B: 人の表の置き換え
    def swap(r):
        ms = by_pid[r["pid"]]
        get = lambda m: second[m["rid"]][m["name"]]
        nr = rebuild(ms, get, treaties)
        q = dict(r)
        q.update({"age": nr["age"], "nats": nr["nats"], "nationality": nr["nationality"], "residence": nr["residence"],
                  "sphere": nr["sphere"], "custody": nr["custody"], "solo": nr["solo"], "state_link": nr["state_link"],
                  "own_malware": nr["own_malware"], "bought": nr["bought"], "exploited_vuln": nr["exploited_vuln"],
                  "researched_target": nr["researched_target"], "invest_any": nr["invest_any"], "extradition": nr["extradition"]})
        return q
    cov_first = [r for r in base if r["pid"] in covered_pids]
    cov_second = [swap(r) for r in cov_first]
    full = len(cov_first) == len(base)
    res = {"first_same_people": analyse(cov_first), "second": analyse(cov_second)}
    if not full:
        res["first_full"] = analyse(base)
    five = five_groups_block(base, cov_first, cov_second, full)
    # 整合: 1 次の全員の値が results.json・p4.json の D と合うか
    chk = {}
    full_an = res["first_full"] if not full else res["first_same_people"]
    rj = os.path.join(R1, "results.json")
    if os.path.exists(rj):
        pt = json.load(open(rj, encoding="utf-8"))["main"]["point"]
        chk["results_json_age_diff"] = [pt["age_diff"], full_an["i"]["point"]["age_median.diff"]]
        chk["results_json_fsu_diff"] = [pt["fsu_diff"], full_an["i"]["point"]["fsu.diff"]]
        chk["results_json_at_large_diff"] = [pt["at_large_diff"], full_an["i"]["point"]["at_large.diff"]]
        chk["results_json_solo_diff"] = [pt["solo_diff"], full_an["i"]["point"]["solo.diff"]]
    p4j = os.path.join(HERE, "p4.json")
    if os.path.exists(p4j):
        dm = json.load(open(p4j, encoding="utf-8")).get("D", {}).get("main")
        if dm:
            bad = [k for k, v in dm["point"].items() if v is not None and abs(v - full_an["ii"]["point"][k]) > 1e-9]
            chk["p4_D_main_point_mismatch_keys"] = bad
    # 区間が 0 を外れるかが変わる升
    flips = []
    f_, s_ = res["first_same_people"], res["second"]
    for k in P4.D_KEYS:
        c1, c2 = f_["i"]["ci"][f"{k}.diff"], s_["i"]["ci"][f"{k}.diff"]
        z1, z2 = zero_out(c1), zero_out(c2)
        if z1 != z2:
            flips.append({"table": "i", "metric": k, "cell": "overt_only - covert_only", "first_excludes_zero": z1, "second_excludes_zero": z2})
        for nm, _, _ in P4.D_PAIRS:
            c1, c2 = f_["ii"]["ci"][f"{k}.{nm}"], s_["ii"]["ci"][f"{k}.{nm}"]
            z1, z2 = zero_out(c1), zero_out(c2)
            if z1 != z2:
                flips.append({"table": "ii", "metric": k, "cell": nm, "first_excludes_zero": z1, "second_excludes_zero": z2})
    cover = {"records_in_input": len(inputs), "records_with_second_output": n_cov_rec,
             "persons_main_set": len(base), "persons_covered": len(covered_pids), "persons_not_covered": len(base) - len(covered_pids),
             "X_R_C_covered": {g: sum(1 for r in v if r["pid"] in covered_pids) for g, v in (("X", X), ("R", R_), ("C_only", C_))},
             "is_full": full}
    head = {"files_read": {"second_output": {"file": os.path.basename(out_path), "lines": nlines(out_path)},
                           "input.jsonl": nlines(os.path.join(ATTR, "input.jsonl")),
                           "mentions.jsonl": len(mentions), "persons.csv_rows": len(rows)},
            "coverage": cover, "kind": "本番（全員ぶん）" if full else "途中版（覆えた人だけ）"}
    outj = {"head": head, "selftest_rebuild_vs_persons_csv": selftest, "consistency_with_first": chk, "A": A_res, "B": res, "flips": flips, "five_groups": five}
    od = os.environ.get("P5_OUTDIR", HERE)
    json.dump(outj, open(os.path.join(od, "p5.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=list)
    open(os.path.join(od, "p5.md"), "w", encoding="utf-8").write(render(outj) + render_five(outj))
    print("done", head["kind"], cover["records_with_second_output"], len(pairs), cover["persons_covered"], "flips", len(flips))


# ---------- md ----------
def pc(x):
    return "—" if x is None else f"{100 * x:.1f}%"


def kf(x):
    return "—" if x is None else f"{x:.3f}"


def render(o):
    h, cov, A_ = o["head"], o["head"]["coverage"], o["A"]
    L = ["# p5 2 つ目のモデルの属性と 1 次の属性（自動生成。r2/posthoc2/p5.py）", "",
         "事後の分析。事前に決めた比較ではない。",
         f"- 読んだ出力: {h['files_read']['second_output']['file']}（{h['files_read']['second_output']['lines']} 行）。{h['kind']}。"
         f"2 つ目の出力のある記録 {cov['records_with_second_output']} / {cov['records_in_input']}、覆えた人 {cov['persons_covered']} / {cov['persons_main_set']}（覆えていない人 {cov['persons_not_covered']}）。",
         "- 読み方: (1) 一致は記載（記録 × 名前、scope in）単位。(2) 人単位は、scope in の記載が全部 2 つ目に当たる人だけ。"
         "(3) 型・事件・下位区分・集団名は 1 次のまま。(4) 年齢は、2 つ目が null の記載に 1 次の生年があれば 1 次の生年から出す（merge.py と同じ）。"
         "(5) 途中版では 1 次の列も同じ人だけで出し、差の区間が 0 を外れるかの比較はその同じ人どうし。", ""]
    cv = A_["coverage"]
    L += ["## A. 記載単位の一致（1 次 対 2 つ目）", "",
          f"記録 {cv['records_read_in_input']} 件で、2 つ目の出力の行 {cv['lines']}（読めなかった行 {cv['lines_unreadable']}、値の外れ {sum(cv['bad_values'].values())} か所）。"
          f"入力の名前のうち、2 つ目が返した {cv['names_returned']}、返さなかった {cv['names_missing']}（余分に返した {cv['names_extra']}）。比べた記載 {cv['mentions_compared']}。", ""]
    for key, title in (("all_scope_in_mentions", "覆えた記録の scope in の全記載"), ("main_set_persons_mentions", "主な集計の人の記載だけ")):
        b = A_[key]
        L += [f"### {title}（n = {b['n_mentions']} 記載）", "",
              "| 項目 | n | 一致率 | κ | あり（1 次） | あり（2 つ目） |", "|---|---|---|---|---|---|"]
        a = b["age"]
        L.append(f"| age（両方に値がある記載） | {a['both_present']['n']} | {pc(a['both_present']['agree'])} | — | {pc(a['present_share_first'])} | {pc(a['present_share_second'])} |")
        L.append(f"| age（値の有無） | {a['presence']['n']} | {pc(a['presence']['agree'])} | {kf(a['presence']['kappa'])} | | |")
        for k, nm, e, pe in (("nationality", "nationality", "set_equal_all", "set_equal_both_present"), ("residence", "residence", "equal_all", "equal_both_present")):
            v = b[k]
            L.append(f"| {nm}（{'集合' if k == 'nationality' else '国名'}の一致、全記載） | {v[e]['n']} | {pc(v[e]['agree'])} | — | {pc(v['present_share_first'])} | {pc(v['present_share_second'])} |")
            L.append(f"| {nm}（両方に値がある記載） | {v[pe]['n']} | {pc(v[pe]['agree'])} | — | | |")
            L.append(f"| {nm}（有無） | {v['presence']['n']} | {pc(v['presence']['agree'])} | {kf(v['presence']['kappa'])} | | |")
        L.append(f"| custody（6 区分） | {b['custody6']['n']} | {pc(b['custody6']['agree'])} | {kf(b['custody6']['kappa'])} | | |")
        L.append(f"| custody（3 区分） | {b['custody3']['n']} | {pc(b['custody3']['agree'])} | {kf(b['custody3']['kappa'])} | | |")
        for k in BOOLS:
            v = b[k]
            L.append(f"| {k}（真の割合） | {v['n']} | {pc(v['agree'])} | {kf(v['kappa'])} | {pc(v['true_share_first'])} | {pc(v['true_share_second'])} |")
        ct = b["custody3"]["crosstab_first_second"]
        L += ["", "custody 3 区分のクロス表（行 = 1 次、列 = 2 つ目。確保 = extradited・arrested・held_abroad、その他 = not_stated・deceased）:", "",
              "| 1 次＼2 つ目 | 確保 | at_large | その他 |", "|---|---|---|---|"]
        for r_, nm in (("held", "確保"), ("at_large", "at_large"), ("other", "その他")):
            L.append(f"| {nm} | " + " | ".join(str(ct[f"{r_}|{c_}"]) for c_ in ("held", "at_large", "other")) + " |")
        L.append("")
    b = A_["main_set_persons_mentions"]["by_group"]
    gn = ["overt_only", "covert_only", "both", "X", "R", "C_only"]
    L += ["### 1 次の型の群別の一致率（主な集計の人の記載。X・R は対峙型の行為がある人の下位区分、C_only は covert_only）", "",
          "セルは 一致率（n）。age は両方に値がある記載、nationality は集合の一致、residence は国名の一致（全記載）。", "",
          "| 項目 | " + " | ".join(gn) + " |", "|---|" + "---|" * len(gn),
          "| 記載数 | " + " | ".join(str(b[g]["n_mentions"]) for g in gn) + " |"]
    for k in ["age", "nationality", "residence", "custody6", "custody3"] + BOOLS:
        L.append(f"| {k} | " + " | ".join(f"{pc(b[g][k]['agree'])}（{b[g][k]['n']}）" for g in gn) + " |")

    # B
    R = o["B"]
    f1, s2 = R["first_same_people"], R["second"]
    L += ["", "## B. 2 つ目の属性で作り直した人の表（事件単位のブートストラップ 2,000 回、百分位 95%、種 20261204）", "",
          f"人 {cov['persons_covered']} / {cov['persons_main_set']}（X {cov['X_R_C_covered']['X']}、R {cov['X_R_C_covered']['R']}、covert_only {cov['X_R_C_covered']['C_only']}）。"
          f"rebuild() の検査: 1 次の属性で persons.csv と合わない箇所 {sum(o['selftest_rebuild_vs_persons_csv']['mismatch_by_field'].values())}（{o['selftest_rebuild_vs_persons_csv']['persons_checked']} 人）。", "",
          "### (i) 事前に決めた比較（overt_only − covert_only）", "",
          "| 項目 | 1 次（同じ人） | 2 つ目 |" + (" 1 次（全員） |" if "first_full" in R else ""), "|---|---|---|" + ("---|" if "first_full" in R else "")]
    fmt = lambda k, x: "—" if x is None else (f"{x:.1f}" if k == "age_median" else pc(x))
    fd = lambda k, x: "—" if x is None else (f"{x:+.1f}" if k == "age_median" else f"{100 * x:+.1f}pt")

    def dcell(an, tab, key, k):
        p, ci = an[tab]["point"][key], an[tab]["ci"][key]
        if p is None:
            return "—"
        return f"{fd(k, p)} [{fd(k, ci[0])}, {fd(k, ci[1])}]" + ("" if zero_out(ci) else "（0 をまたぐ）")
    for k in P4.D_KEYS:
        row = f"| {P4.D_NAMES[k]} | {dcell(f1, 'i', k + '.diff', k)} | {dcell(s2, 'i', k + '.diff', k)} |"
        if "first_full" in R:
            row += f" {dcell(R['first_full'], 'i', k + '.diff', k)} |"
        L.append(row)
    L += ["", "### (ii) X・R・covert_only の値（点推定。1 次（同じ人）/ 2 つ目。区間は p5.json）", "",
          "| 項目 | X | R | covert_only |", "|---|---|---|---|"]
    for k in P4.D_KEYS:
        cells = []
        for g in "XRC":
            a, b_ = f1["ii"]["point"][f"{k}.{g}"], s2["ii"]["point"][f"{k}.{g}"]
            cells.append(f"{fmt(k, a)} / {fmt(k, b_)}")
        L.append(f"| {P4.D_NAMES[k]} | " + " | ".join(cells) + " |")
    L += ["", "人数（X / R / covert_only）: " + " / ".join(str(s2["ii"]["n"][g]["people"]) for g in "XRC") +
          "。事件数: " + " / ".join(str(s2["ii"]["n"][g]["events"]) for g in "XRC") + "。", "",
          "### (ii) 3 つの差（1 次（同じ人）→ 2 つ目）", "",
          "| 項目 | R − X | X − covert_only | R − covert_only |", "|---|---|---|---|"]
    for k in P4.D_KEYS:
        cells = []
        for nm, _, _ in P4.D_PAIRS:
            cells.append(f"{dcell(f1, 'ii', f'{k}.{nm}', k)} → {dcell(s2, 'ii', f'{k}.{nm}', k)}")
        L.append(f"| {P4.D_NAMES[k]} | " + " | ".join(cells) + " |")
    L += ["", f"### 区間が 0 を外れるかどうかが 1 次と変わる升（{len(o['flips'])} 個）", ""]
    if o["flips"]:
        L += ["| 表 | 項目 | 差 | 1 次で 0 を外れる | 2 つ目で 0 を外れる |", "|---|---|---|---|---|"]
        for f in o["flips"]:
            L.append(f"| {f['table']} | {P4.D_NAMES[f['metric']]} | {f['cell']} | {'はい' if f['first_excludes_zero'] else 'いいえ'} | {'はい' if f['second_excludes_zero'] else 'いいえ'} |")
    else:
        L.append("なし。")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
