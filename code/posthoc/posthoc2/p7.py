#!/usr/bin/env python3
"""r2/posthoc2/p7: 【事後の分析】型の間の差と無作為の割り方、国家との関係、R と M の違い、対峙型の行為の有無などの再計算（事前に決めた比較ではない）。

- 参照値の数字は写さない。persons.csv・mentions.jsonl・p5.json から計算し、最後に突き合わせる（p7.md の末尾）。
- 群と区間は p6 の S2 と同じ: X 46・R 96・E 120・M 74・O 313（p6.py の d_split・split_c）。事件単位のブートストラップ 2,000 回、
  種 20261204、百分位 95%、条件の全事件をまとめて引き直す（p6.run_boot）。項目は 8 つ（p6.ITEMS）。
- p6.py の関数を import して使う。r1/・prereg/・p1〜p6 は読むだけ。個人名は出力しない（事件は番号）。標準ライブラリだけ。
出力: p7.json、p7.md"""
import json
import os
import random
import statistics
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import p6 as P  # noqa: E402

A = P.A
ITEMS, K8 = P.ITEMS, P.K8
B, SEED = P.B, P.SEED
DET = A.DETAINED
P.NAMES.setdefault("solo_noacc", "単独（参考の定義）")
NM = P.NAMES
DL = {"R_minus_X": "R − X", "E_minus_O": "E − O", "M_minus_O": "M − O", "E_minus_M": "E − M", "R_minus_E": "R − E", "R_minus_M": "R − M",
      "R_minus_O": "R − O", "X_minus_E": "X − E", "X_minus_M": "X − M", "X_minus_O": "X − O", "X_minus_C": "X − C", "R_minus_C": "R − C"}
PAIRS10 = [("R_minus_X", "R", "X"), ("E_minus_O", "E", "O"), ("M_minus_O", "M", "O"), ("E_minus_M", "E", "M"),
           ("R_minus_E", "R", "E"), ("R_minus_M", "R", "M"), ("R_minus_O", "R", "O"), ("X_minus_E", "X", "E"),
           ("X_minus_M", "X", "M"), ("X_minus_O", "X", "O")]
WITHIN = ["R_minus_X", "E_minus_O", "M_minus_O", "E_minus_M"]
ACROSS = ["R_minus_E", "R_minus_M", "R_minus_O", "X_minus_E", "X_minus_M", "X_minus_O"]
S = lambda r: set(r["sources"].split())
STAGES = ["sanction", "wanted", "charged", "convicted", "sentenced", ""]
STAGE_JA = {"sanction": "制裁", "wanted": "手配", "charged": "起訴", "convicted": "有罪", "sentenced": "量刑", "": "記載なし"}


def five(people):
    X, R, C = P.d_split(people)
    E, M, O = P.split_c(C)
    return {"X": X, "R": R, "E": E, "M": M, "O": O, "C": C}


def sub(r, w="covert_sub"):
    return set(r[w].split())


def custody_cat(r):
    return "at_large" if r["custody"] == "at_large" else ("held" if r["custody"] in DET else "not_stated")


def treaty_cat(r):
    return {None: "unknown", 0: "no", 1: "yes"}[r["extradition"]]


def num(k, v):
    """内部値 → 表記（年齢は歳、他は %）"""
    return None if v is None else (v if k in ("age_median", "age_start", "lag_median") else 100 * v)


def vals(lst, keys=None):
    return P.agg_vals(lst, {k: ITEMS[k] if k in ITEMS else P.ITEMS_EXTRA[k] for k in (keys or K8)})


# ======================================================================
# T1 10 組の差
# ======================================================================
def t1(base):
    G = five(base)
    res = P.run_boot({g: G[g] for g in "XREMO"}, [(n, a, b, None) for n, a, b in PAIRS10], people=base)
    # p6 の S2 の 6 組と一致
    ref = P.five_groups(base)
    nchk = 0
    for c in ("R_minus_X", "E_minus_O", "M_minus_O", "R_minus_M", "X_minus_O", "R_minus_E"):
        for k in K8:
            a, b = res["diffs"][c][k], ref["diffs"][c][k]
            assert abs(a["point"] - b["point"]) < 1e-12 and all(abs(x - y) < 1e-12 for x, y in zip(a["ci"], b["ci"])), (c, k)
            nchk += 1
    for g in "XREMO":
        for k in K8:
            assert abs((res["groups"][g]["point"][k] or 0) - (ref["groups"][g]["point"][k] or 0)) < 1e-12
            assert res["groups"][g]["ci"][k] == ref["groups"][g]["ci"][k]
            nchk += 1
    sizes = {g: res["groups"][g]["n_people"] for g in "XREMO"}
    assert sizes == {"X": 46, "R": 96, "E": 120, "M": 74, "O": 313}, sizes
    # 型の中 4 組と型またぎ 6 組の差の絶対値の平均
    mean_abs = {}
    for k in K8:
        w = [abs(num(k, res["diffs"][c][k]["point"])) for c in WITHIN]
        a = [abs(num(k, res["diffs"][c][k]["point"])) for c in ACROSS]
        mean_abs[k] = {"within": statistics.mean(w), "across": statistics.mean(a)}
    return {"res": res, "assert_cells_equal_p6_S2": nchk, "mean_abs": mean_abs}


# ======================================================================
# T2 無作為に割った場合との比べ
# ======================================================================
def null_split(people, sizes, nboot=4000, seed=7):
    ev = defaultdict(list)
    for r in people:
        ev[r["event"]].append(r)
    keys = list(ev)
    agg = {e: P.agg_of(ev[e], ITEMS) for e in keys}
    cnt = {e: len(ev[e]) for e in keys}
    rng = random.Random(seed)
    out = {k: [] for k in ITEMS}
    for _ in range(nboot):
        rng.shuffle(keys)  # 事件の順をかき混ぜる
        g = [P.blank(ITEMS) for _ in sizes]
        n = [0] * len(sizes)
        gi = 0
        for e in keys:  # 実際の群の人数に届くまで事件を詰める（最後の群は残り全部）
            while gi < len(sizes) - 1 and n[gi] >= sizes[gi]:
                gi += 1
            P.merge_agg(g[gi], agg[e], ITEMS)
            n[gi] += cnt[e]
        for k, (kind, _) in ITEMS.items():
            a, b = P.val_of(kind, g[0][k]), P.val_of(kind, g[1][k])
            if a is not None and b is not None:
                out[k].append(a - b)
    return out


def t2(base, t1res):
    G = five(base)
    OV = G["X"] + G["R"]
    C = G["C"]
    between = {k: P.val_of(ITEMS[k][0], P.agg_of(OV, {k: ITEMS[k]})[k]) - P.val_of(ITEMS[k][0], P.agg_of(C, {k: ITEMS[k]})[k]) for k in K8}
    scen = {
        "overt_R_vs_X": ([r for r in base if r in OV], [96, 46], "R_minus_X"),
        "covert_E_vs_O": ([r for r in base if r in G["E"] or r in G["O"]], [120, 313], "E_minus_O"),
        "covert_M_vs_O": ([r for r in base if r in G["M"] or r in G["O"]], [74, 313], "M_minus_O"),
    }
    out = {"between_type_142_vs_507": between, "n_draws": 4000, "seed": 7}
    for nm, (ppl, sizes, comp) in scen.items():
        ids = {id(r) for r in ppl}
        ppl = [r for r in base if id(r) in ids]
        null = null_split(ppl, sizes)
        d = {"n_people": len(ppl), "sizes": sizes, "items": {}}
        for k in K8:
            ab = sorted(abs(x) for x in null[k])
            actual = t1res["res"]["diffs"][comp][k]["point"]
            ge = lambda thr: sum(x >= abs(thr) - 1e-12 for x in ab) / len(ab)
            d["items"][k] = {"n_valid": len(ab), "null_abs_median": ab[(len(ab) - 1) // 2] if len(ab) % 2 else (ab[len(ab) // 2 - 1] + ab[len(ab) // 2]) / 2,
                             "null_abs_p90": ab[int(0.9 * (len(ab) - 1))], "between_type": between[k], "p_ge_between_type": ge(between[k]),
                             "actual": actual, "p_ge_actual": ge(actual)}
        out[nm] = d
    return out


# ======================================================================
# T3 線 1 本が説明するばらつき
# ======================================================================
T3_ORDER = ["fsu", "at_large", "extradition", "own_malware", "invest_any", "age_median", "solo", "state_link"]
T3_LINES = [
    ("a", "型: 対峙型の行為がある", lambda r: r["t"] in ("overt_only", "both"), lambda r: True),
    ("b", "ランサムウェアの記録がある", lambda r: "ransomware" in sub(r, "overt_sub"), lambda r: True),
    ("c", "ランサムウェア・stealer・bank_trojan のどれか（R と M）", None, lambda r: True),
    ("d", "espionage の記録がある（主な集計の全員）", lambda r: "espionage" in sub(r), lambda r: True),
    ("e", "国家との関係がある", lambda r: bool(r["state_link"]), lambda r: True),
    ("f", "記録が米司法省だけ", lambda r: S(r) == {"doj"}, lambda r: True),
    ("g", "最初の記録が 2021 年以降", lambda r: r["first_date"] >= "2021-01-01", lambda r: True),
    ("h", "事前に決めた比較の 2 群（overt-only 対 covert-only。dual-type を除く）", lambda r: r["t"] == "overt_only", lambda r: r["t"] != "both"),
]


def eta_from(tot):
    """tot: 項目ごとの合計の辞書。戻り値: 項目 → eta^2 または None"""
    out = {}
    for k in T3_ORDER:
        t = tot[k]
        if k == "age_median":
            ny, sy, ssy, nn, sn, ssn = t
            ss = ssy + ssn
        else:
            ny, sy, nn, sn = t
            ss = sy + sn
        n, s = ny + nn, (sy + sn)
        if ny == 0 or nn == 0:
            out[k] = None
            continue
        mean = s / n
        sst = ss - n * mean * mean
        if sst <= 1e-12:
            out[k] = None
            continue
        ssb = ny * (sy / ny - mean) ** 2 + nn * (sn / nn - mean) ** 2
        out[k] = ssb / sst
    return out


def split_vec(vec):
    tot, i = {}, 0
    for k in T3_ORDER:
        w = 6 if k == "age_median" else 4
        tot[k] = vec[i:i + w]
        i += w
    return tot


def event_vec(rs, flag):
    vec = []
    for k in T3_ORDER:
        fn = ITEMS[k][1]
        ny = sy = ssy = nn = sn = ssn = 0
        for r in rs:
            v = fn(r)
            if v is None:
                continue
            if flag(r):
                ny += 1
                sy += v
                ssy += v * v
            else:
                nn += 1
                sn += v
                ssn += v * v
        vec += [ny, sy, ssy, nn, sn, ssn] if k == "age_median" else [ny, sy, nn, sn]
    return vec


def t3(base):
    G = five(base)
    Rset = {id(r) for r in G["R"]}
    Mset = {id(r) for r in G["M"]}
    out = {"lines": {}, "items": T3_ORDER}
    for key, label, flagf, unif in T3_LINES:
        flag = flagf if flagf else (lambda r: id(r) in Rset or id(r) in Mset)
        uni = [r for r in base if unif(r)]
        ev = defaultdict(list)
        for r in uni:
            ev[r["event"]].append(r)
        keys = sorted(ev)
        vec = {e: event_vec(ev[e], flag) for e in keys}
        point = eta_from(split_vec([sum(c) for c in zip(*[vec[e] for e in keys])]))
        rng = random.Random(SEED)
        draws = {k: [] for k in T3_ORDER}
        for _ in range(B):
            rows = [vec[e] for e in rng.choices(keys, k=len(keys))]
            et = eta_from(split_vec(list(map(sum, zip(*rows)))))
            for k, v in et.items():
                if v is not None:
                    draws[k].append(v)
        yes = sum(1 for r in uni if flag(r))
        out["lines"][key] = {"label": label, "n_universe": len(uni), "n_yes": yes, "n_events": len(keys),
                             "eta2": {k: point[k] for k in T3_ORDER}, "ci": {k: P.pct_ci(draws[k]) for k in T3_ORDER}}
        if key == "e":  # 線と項目が同じ（国家との関係）
            out["lines"][key]["eta2"]["state_link"] = None
            out["lines"][key]["ci"]["state_link"] = [None, None]
    return out


# ======================================================================
# T4 記録の出どころ
# ======================================================================
def t4(base):
    G = five(base)
    Y = [r for r in base if S(r) == {"doj"}]
    N = [r for r in base if S(r) != {"doj"}]
    res = P.run_boot({"doj_only": Y, "other": N}, [("doj_only_minus_other", "doj_only", "other", None)], people=base)
    nonus = lambda r: bool(S(r) & {"sanction", "nonus", "nonus_adhoc"})
    cnt = {}
    for g in "XREMO":
        v = G[g]
        al = [r for r in v if r["custody"] == "at_large"]
        cnt[g] = {
            "n": len(v), "doj": sum("doj" in S(r) for r in v), "doj_only": sum(S(r) == {"doj"} for r in v),
            "sanction_or_nonus": sum(nonus(r) for r in v),
            "custody_known": sum(r["custody"] in P.KNOWN_CUST for r in v), "custody_not_stated": sum(r["custody"] not in P.KNOWN_CUST for r in v),
            "at_large": len(al),
            "at_large_by_source": {"doj_only": sum(S(r) == {"doj"} for r in al),
                                   "doj_and_sanction_or_nonus": sum("doj" in S(r) and nonus(r) for r in al),
                                   "sanction_or_nonus_without_doj": sum("doj" not in S(r) and nonus(r) for r in al)},
            "stage": {STAGE_JA[s]: sum(r["stage"] == s for r in v) for s in STAGES},
        }
        cnt[g]["known_share"] = cnt[g]["custody_known"] / len(v)
    return {"n": {"doj_only": len(Y), "other": len(N)}, "res": res, "counts": cnt}


# ======================================================================
# T5 E の中身
# ======================================================================
def t5(base, p6_s13_items=None):
    G = five(base)
    E, O, C = G["E"], G["O"], G["C"]
    out = {}
    # 隠密型だけ × 国家との関係
    tab = {}
    for lab, v in (("state_yes", [r for r in C if r["state_link"]]), ("state_no", [r for r in C if not r["state_link"]])):
        tab[lab] = {"n": len(v), "at_large": sum(custody_cat(r) == "at_large" for r in v), "held": sum(custody_cat(r) == "held" for r in v),
                    "custody_not_stated": sum(custody_cat(r) == "not_stated" for r in v),
                    "treaty_no": sum(treaty_cat(r) == "no" for r in v), "treaty_yes": sum(treaty_cat(r) == "yes" for r in v),
                    "residence_unknown": sum(treaty_cat(r) == "unknown" for r in v)}
    out["covert_by_state_table"] = tab
    Sy = [r for r in C if r["state_link"]]
    Sn = [r for r in C if not r["state_link"]]
    out["state_yes_in_E"] = sum(1 for r in Sy if r in E)
    out["covert_state_split"] = P.run_boot({"state_yes": Sy, "state_no": Sn}, [("yes_minus_no", "state_yes", "state_no", None)], people=C)
    out["covert_state_split_universe_all_649"] = P.run_boot({"state_yes": Sy, "state_no": Sn}, [("yes_minus_no", "state_yes", "state_no", None)], people=base)
    out["state_no_known_at_large"] = {"known": sum(custody_cat(r) != "not_stated" for r in Sn),
                                      "at_large": sum(custody_cat(r) == "at_large" for r in Sn)}
    En = [r for r in E if not r["state_link"]]
    out["E_state_no"] = {"n": len(En), "custody_known": sum(custody_cat(r) != "not_stated" for r in En),
                         "at_large": sum(custody_cat(r) == "at_large" for r in En),
                         "treaty_known": sum(r["extradition"] is not None for r in En), "treaty_yes": sum(r["extradition"] == 1 for r in En)}
    out["E_n"] = len(E)
    out["E_state_link"] = sum(bool(r["state_link"]) for r in E)
    out["E_group_name"] = sum(bool(r["groups"]) for r in E)
    out["known_custody_share"] = {g: sum(r["custody"] in P.KNOWN_CUST for r in G[g]) / len(G[g]) for g in "XREMO"}
    E_nk = [r for r in E if r["custody"] not in P.KNOWN_CUST]
    out["E_custody_not_stated"] = {"n": len(E_nk), "stage_charged": sum(r["stage"] == "charged" for r in E_nk), "state_link": sum(bool(r["state_link"]) for r in E_nk)}
    out["E_held"] = sum(r["custody"] in DET for r in E)
    # E−O の未逮捕、欠けの埋め方 4 通り
    items = {"obs": ITEMS["at_large"],
             "fill_al": ("share", lambda r: 1 if r["custody"] == "at_large" else (0 if r["custody"] in DET else 1)),
             "fill_held": ("share", lambda r: 1 if r["custody"] == "at_large" else 0)}
    spec = [("obs", "obs"), ("fill_al", "fill_al"), ("fill_held", "fill_held"), ("fill_al", "fill_held"), ("fill_held", "fill_al")]
    out["fill"] = P.run_boot({"E": E, "O": O}, [("E_minus_O", "E", "O", spec)], items=items, people=base)["diffs"]["E_minus_O"]
    # 事件を 1 つずつ抜く（E のいる事件）
    ec = Counter(r["event"] for r in E)
    loo = []
    for e in sorted(ec):
        rest = [r for r in base if r["event"] != e]
        g = five(rest)
        loo.append((vals(g["E"], ["at_large"])["at_large"] - vals(g["O"], ["at_large"])["at_large"], e))
    out["loo"] = {"n_events": len(ec), "min": min(loo), "max": max(loo)}
    # E の人数が多い 5 事件を除く
    ordered = sorted(ec.items(), key=lambda kv: (-kv[1], kv[0]))
    top5 = [e for e, _ in ordered[:5]]
    rest = [r for r in base if r["event"] not in top5]
    f5 = P.five_groups(rest)
    gr = five(rest)
    out["excl_top5"] = {"events": top5, "E_people_removed": sum(ec[e] for e in top5), "tie_at_5": ordered[4][1] == ordered[5][1],
                        "E_n": len(gr["E"]), "E_custody_known": sum(r["custody"] in P.KNOWN_CUST for r in gr["E"]),
                        "E_minus_O": f5["diffs"]["E_minus_O"]["at_large"]}
    for lab, keep in (("until_2020", lambda r: r["first_date"] < "2021-01-01"), ("from_2021", lambda r: r["first_date"] >= "2021-01-01")):
        v = [r for r in base if keep(r)]
        f = P.five_groups(v)
        out[lab] = {"E_n": f["groups"]["E"]["n_people"], "E_minus_O": f["diffs"]["E_minus_O"]["at_large"]}
    # E の未逮捕の人の内訳
    al = [r for r in E if r["custody"] == "at_large"]
    evc = Counter(r["event"] for r in al)
    out["E_at_large"] = {"n": len(al), "stage": {STAGE_JA[s]: sum(r["stage"] == s for r in al) for s in STAGES},
                         "state_link": sum(bool(r["state_link"]) for r in al),
                         "doj": sum("doj" in S(r) for r in al), "doj_only": sum(S(r) == {"doj"} for r in al),
                         "doj_and_other": sum("doj" in S(r) and S(r) != {"doj"} for r in al),
                         "top2_events": evc.most_common(2), "top2_sum": sum(n for _, n in evc.most_common(2))}
    return out


# ======================================================================
# T6 R と M の中身
# ======================================================================
def t6(base):
    G = five(base)
    X, R, E, M, O, C = (G[g] for g in ("X", "R", "E", "M", "O", "C"))
    SB = {"stealer", "bank_trojan"}
    out = {}
    # 新: 隠密型だけで espionage と（stealer か bank_trojan）の両方を持つ人
    both = [r for r in C if "espionage" in sub(r) and sub(r) & SB]
    out["covert_espionage_and_stealer_or_bank_trojan"] = len(both)
    assert len(both) == 0, len(both)
    # M を先に取った場合の 3 群が E・M・O と同じ集合になる
    M2 = [r for r in C if sub(r) & SB]
    E2 = [r for r in C if "espionage" in sub(r) and not (sub(r) & SB)]
    ids = {id(r) for r in M2 + E2}
    O2 = [r for r in C if id(r) not in ids]
    same = {"E": {r["pid"] for r in E2} == {r["pid"] for r in E}, "M": {r["pid"] for r in M2} == {r["pid"] for r in M},
            "O": {r["pid"] for r in O2} == {r["pid"] for r in O}}
    assert (len(E2), len(M2), len(O2)) == (120, 74, 313) and all(same.values()), (len(E2), len(M2), len(O2), same)
    out["M_first_order"] = {"sizes": {"E": len(E2), "M": len(M2), "O": len(O2)}, "same_people_as_p6": same}
    # R を本人の記録の stealer・bank_trojan の有無で割る
    R37 = [r for r in R if sub(r) & SB]
    R59 = [r for r in R if not (sub(r) & SB)]
    bonly = [r for r in M if sub(r) & SB == {"bank_trojan"}]
    sonly = [r for r in M if sub(r) & SB == {"stealer"}]
    both_m = [r for r in M if sub(r) & SB == SB]
    out["M_split_sizes"] = {"bank_trojan_only": len(bonly), "stealer_only": len(sonly), "both": len(both_m)}
    groups = {"R_with": R37, "R_without": R59, "M": M, "M_bank_only": bonly, "M_stealer_only": sonly, "R": R, "O": O}
    comps = [("Rwith_minus_M", "R_with", "M", None), ("Rwithout_minus_M", "R_without", "M", None), ("Rwith_minus_Rwithout", "R_with", "R_without", None),
             ("Mbank_minus_Mstealer", "M_bank_only", "M_stealer_only", None), ("R_minus_Mbank", "R", "M_bank_only", None),
             ("R_minus_Mstealer", "R", "M_stealer_only", None)]
    res = P.run_boot(groups, comps, people=base)
    out["res"] = res
    out["R_with_events"] = Counter(r["event"] for r in R37).most_common(3)
    out["R_with_largest_event_people"] = out["R_with_events"][0][1]
    out["R_with_without_largest"] = len(R37) - out["R_with_events"][0][1]
    # 別の引き直しの範囲（比べる群の事件だけ）
    out["alt_R_M_universe"] = P.run_boot({"R_with": R37, "R_without": R59, "M": M}, comps[:3], people=R + M)
    out["alt_M_universe"] = P.run_boot({"M_bank_only": bonly, "M_stealer_only": sonly}, [comps[3]], people=M)
    out["alt_M_R_universe"] = P.run_boot({"R": R, "M_bank_only": bonly, "M_stealer_only": sonly}, comps[4:], people=R + M)
    # O の中の access_broker
    ab = [r for r in O if "access_broker" in sub(r)]
    out["O_access_broker"] = {"n": len(ab), "fsu": vals(ab, ["fsu"])["fsu"], "O_fsu": vals(O, ["fsu"])["fsu"]}
    ab2 = [r for r in C if "access_broker" in sub(r) and "espionage" not in sub(r)]  # M の 6 人を含む
    out["covert_access_broker_without_espionage"] = {"n": len(ab2), "fsu": vals(ab2, ["fsu"])["fsu"], "n_in_M": len(ab2) - len(ab)}
    # R − M の条件別
    cond = {}
    for lab, keep in (("detained_only", lambda r: r["custody"] in DET), ("until_2020", lambda r: r["first_date"] < "2021-01-01"),
                      ("from_2021", lambda r: r["first_date"] >= "2021-01-01")):
        v = [r for r in base if keep(r)]
        f = P.five_groups(v)
        cond[lab] = {"n": {g: f["groups"][g]["n_people"] for g in "XREMO"}, "R_minus_M": f["diffs"]["R_minus_M"],
                     "R": f["groups"]["R"], "M": f["groups"]["M"]}
    out["R_minus_M_conditions"] = cond
    return out


# ======================================================================
# T7 Table 4 の空欄
# ======================================================================
def t7(base):
    G = five(base)
    E, M, O = G["E"], G["M"], G["O"]
    items = {"solo_noacc": P.ITEMS_EXTRA["solo_noacc"], "invest_ex_own": P.ITEMS_EXTRA["invest_ex_own"]}
    res = P.run_boot({"E": E, "M": M, "O": O}, [("M_minus_O", "M", "O", None), ("E_minus_O", "E", "O", None)], items=items, people=base)
    dev = lambda r: "develop" in r["roles"].split()
    cnt = {}
    for g in "EMO":
        om = [r for r in G[g] if P._i(r["own_malware"])]
        cnt[g] = {"n": len(G[g]), "own_malware": len(om), "own_malware_with_develop": sum(dev(r) for r in om)}
    return {"res": res, "own_malware_develop": cnt}


# ======================================================================
# T8 対峙型の行為がある 142 人の自作マルウェア
# ======================================================================
def t8(base, doj):
    out = {}
    big = Counter(r["event"] for r in base if r["t"] == "both").most_common(1)[0][0]
    conds = {"main": base, "excl_largest_both_event": [r for r in base if r["event"] != big], "doj_only": doj}
    for cn, ppl in conds.items():
        X, R, C = P.d_split(ppl)
        OV = X + R
        res = P.run_boot({"overt_any": OV, "C": C}, [("overt_minus_covert", "overt_any", "C", None)], people=OV + C)
        out[cn] = {"n": {"overt_any": len(OV), "C": len(C)}, "own_malware_count": sum(bool(P._i(r["own_malware"])) for r in OV), "res": res}
    return out


# ======================================================================
# T9 X の若さ
# ======================================================================
def t9(base, rows, p6parts):
    G = five(base)
    X, O = G["X"], G["O"]
    items = {"solo_noacc": P.ITEMS_EXTRA["solo_noacc"], "solo": ITEMS["solo"]}
    out = {"X_minus_O_solo": P.run_boot({"X": X, "O": O}, [("X_minus_O", "X", "O", None)], items=items, people=base)}
    non = [r for r in X if r["residence"] and r["residence"] != "United States"]
    out["X_outside_US"] = {"n": len(non), "age_known": sum(r["age"] is not None for r in non),
                           "median_age": statistics.median([r["age"] for r in non if r["age"] is not None])}
    # X − C の年齢、9 条件
    conds = []
    for lab, res in p6parts:
        d = res["diffs"]["X_minus_C"]["age_median"]
        conds.append({"condition": lab, "n_X": res["groups"]["X"]["n_people"], "point": d["point"], "ci": d["ci"],
                      "excludes_zero": d["ci"][0] > 0 or d["ci"][1] < 0})
    out["X_minus_C_age_conditions"] = conds
    out["n_conditions"] = len(conds)
    out["n_excluding_zero"] = sum(c["excludes_zero"] for c in conds)
    X_in_conditions_changing = [c["condition"] for c in conds if c["excludes_zero"]]
    out["conditions_excluding_zero"] = X_in_conditions_changing
    return out


# ======================================================================
# T10 属性の再判定（p5.json）
# ======================================================================
def excl0(ci):
    return ci[0] is not None and (ci[0] > 0 or ci[1] < 0)


T10_G_ITEMS = ["age_median", "fsu", "at_large", "own_malware", "extradition", "state_link"]  # Table B14(g) の行


def t10(t1res):
    p5 = json.load(open(os.path.join(HERE, "p5.json"), encoding="utf-8"))
    flips = []
    # (c): 比べ 3 つ（overt-only − covert-only、R・X・C の 3 差）
    for src in ("i", "ii"):
        f, s = p5["B"]["first_same_people"][src], p5["B"]["second"][src]
        for key in f["point"]:
            if key.endswith(".diff") or "_minus_" in key:
                a, b = f["ci"][key], s["ci"][key]
                if excl0(a) != excl0(b):
                    item, cell = key.split(".", 1)
                    flips.append({"table": "c", "comparison": "overt_only_minus_covert_only" if src == "i" else cell, "item": item,
                                  "first": [f["point"][key]] + list(a), "second": [s["point"][key]] + list(b),
                                  "first_excludes_zero": excl0(a), "second_excludes_zero": excl0(b)})
    # (g): 5 群の 6 組 × 6 項目
    fg = p5["five_groups"]
    for comp in fg["first_same_people"]["diffs"]:
        if comp == "E_minus_MO":
            continue
        for item in T10_G_ITEMS:
            a, b = fg["first_same_people"]["diffs"][comp][item], fg["second"]["diffs"][comp][item]
            if excl0(a["ci"]) != excl0(b["ci"]):
                flips.append({"table": "g", "comparison": comp, "item": item, "first": [a["point"]] + list(a["ci"]),
                              "second": [b["point"]] + list(b["ci"]), "first_excludes_zero": excl0(a["ci"]), "second_excludes_zero": excl0(b["ci"])})
    # 1 次の値は p7 の T1 と同じ（assert）
    for comp in ("R_minus_X", "E_minus_O", "M_minus_O", "R_minus_M", "X_minus_O", "R_minus_E"):
        for item in T10_G_ITEMS:
            a = fg["first_same_people"]["diffs"][comp][item]
            b = t1res["res"]["diffs"][comp][item]
            assert abs(a["point"] - b["point"]) < 1e-9 and all(abs(x - y) < 1e-9 for x, y in zip(a["ci"], b["ci"])), (comp, item)
    dens = {}
    for g in "XREMO":
        dens[g] = {"first": {k: fg["first_same_people"]["groups"][g]["den"][k] for k in T10_G_ITEMS},
                   "second": {k: fg["second"]["groups"][g]["den"][k] for k in T10_G_ITEMS},
                   "p7_first_check": {k: t1res["res"]["groups"][g]["den"][k] for k in T10_G_ITEMS}}
        assert dens[g]["first"] == dens[g]["p7_first_check"], g
    vals2 = {g: {k: fg["second"]["groups"][g]["point"][k] for k in T10_G_ITEMS} for g in "XREMO"}
    vals1 = {g: {k: fg["first_same_people"]["groups"][g]["point"][k] for k in T10_G_ITEMS} for g in "XREMO"}
    return {"flips": flips, "n_flips": len(flips), "den": dens, "values_first": vals1, "values_second": vals2,
            "second_diffs": {c: {k: fg["second"]["diffs"][c][k] for k in T10_G_ITEMS} for c in fg["second"]["diffs"]}}


# ======================================================================
# 出力（p7.md）
# ======================================================================
def ci1(k, d, plus=True):
    return P.cell(k, d["point"], d["ci"], plus=plus)


def render_t1(r):
    res = r["res"]
    L = ["## T1. 5 群の 10 組すべての差", "",
         "群は p6 の S2 と同じ（X 46・R 96・E 120・M 74・O 313）。区間は主な集計 649 人の全 312 事件をまとめて引き直した 2,000 回から（値も差も同じ引き直し）。"
         f"p6 の S2 の 6 組（R−X、E−O、M−O、R−M、X−O、R−E）と、5 群の値・区間とも一致することを assert で確かめた（{r['assert_cells_equal_p6_S2']} 升）。年齢は歳、他は %ポイント。", ""]
    L += ["### 5 群の値", ""] + P.group_table(res, list("XREMO"), P.S2_LABELS) + [""]
    L += ["### 型の中の 4 組", ""] + P.diff_table(res, WITHIN, DL) + [""]
    L += ["### 型またぎの 6 組", ""] + P.diff_table(res, ACROSS, DL) + [""]
    L += ["### 差の絶対値の平均（点推定。型の中 4 組／型またぎ 6 組）", ""]
    rows = [[NM[k], f"{r['mean_abs'][k]['within']:.1f}／{r['mean_abs'][k]['across']:.1f}"] for k in K8]
    L += P.tbl(["項目", "型の中／型またぎ"], rows) + [""]
    return L


def render_t2(r):
    L = ["## T2. 無作為に割った場合との比べ", "",
         "対峙型の行為がある 142 人（R と X）を、事件単位で無作為に 96 人と 46 人の大きさに割ることを 4,000 回（種 7）くり返した。事件の順をかき混ぜ、1 つ目の群が実際の人数に届くまで事件を詰め、残りを 2 つ目の群にした。"
         "隠密型だけは、M を除いた 433 人を 120 人と 313 人（E 対 O）、E を除いた 387 人を 74 人と 313 人（M 対 O）の大きさに割った。"
         "表の「型の間の差」は対峙型の行為がある 142 人と隠密型だけ 507 人の差（絶対値）。割合は無作為の差の絶対値がその値以上になる割合。"
         "同じ無作為の割り方を全項目に使う（項目ごとに割り直してはいない）。年齢は歳、他は %ポイント。", ""]
    for key, title in (("overt_R_vs_X", "対峙型の 142 人を 96 人と 46 人に割る（実際の差 = R − X）"), ("covert_E_vs_O", "隠密型だけの 433 人を 120 人と 313 人に割る（実際の差 = E − O）"),
                       ("covert_M_vs_O", "隠密型だけの 387 人を 74 人と 313 人に割る（実際の差 = M − O）")):
        d = r[key]
        L += [f"### {title}", "", f"割る対象 {d['n_people']} 人、大きさ {d['sizes'][0]} と {d['sizes'][1]}。", ""]
        rows = []
        for k in K8:
            x = d["items"][k]
            f = lambda v: P.fv(k, abs(v)).replace("%", "") if k != "age_median" else f"{abs(v):.1f}"
            rows.append([NM[k], f(x["between_type"]), f(x["null_abs_median"]), f"{100 * x['p_ge_between_type']:.1f}%", P.fv(k, x["actual"], True).replace("%", ""),
                         f"{100 * x['p_ge_actual']:.2f}%"])
        L += P.tbl(["項目", "型の間の差（絶対値）", "無作為の差の絶対値の中央値", "無作為の差が型の間の差以上になる割合", "実際の差", "無作為の差が実際の差以上になる割合"], rows) + [""]
    return L


def render_t3(r):
    L = ["## T3. 人を 2 つに分ける線 1 本が、項目のばらつきの何 % を説明するか", "",
         "群間の平方和 ÷ 全体の平方和（人の単位。値が分かる人だけ。年齢は平均で）。区間は事件単位のブートストラップ（2,000 回、種 20261204、百分位 95%）で、"
         "その線の対象の人の全事件を引き直した。線と同じ項目（国家との関係の線 × 国家との関係の項目）は —。数字は %。", ""]
    head = ["線（はい / 対象の人数）"] + [NM[k] for k in r["items"]]
    rows = []
    for key, d in r["lines"].items():
        row = [f"({key}) {d['label']}（{d['n_yes']} / {d['n_universe']}）"]
        for k in r["items"]:
            e, ci = d["eta2"][k], d["ci"][k]
            row.append("—" if e is None else (f"{100 * e:.1f} [{100 * ci[0]:.1f}, {100 * ci[1]:.1f}]" if ci[0] is not None else f"{100 * e:.1f}"))
        rows.append(row)
    L += P.tbl(head, rows) + [""]
    return L


def render_t4(r):
    L = ["## T4. 記録の出どころの線", "",
         f"記録が米司法省だけの人（{r['n']['doj_only']} 人）と、それ以外（制裁か米国以外の記録がある人、{r['n']['other']} 人）。区間は 649 人の全事件を引き直した 2,000 回から。", ""]
    L += P.group_table(r["res"], ["doj_only", "other"], {"doj_only": "米司法省の記録だけ", "other": "それ以外"}) + [""]
    L += ["分母（値が分かる人）", ""] + P.den_table(r["res"], ["doj_only", "other"], {"doj_only": "米司法省の記録だけ", "other": "それ以外"}) + [""]
    L += ["差（米司法省だけ − それ以外）", ""] + P.diff_table(r["res"], ["doj_only_minus_other"], {"doj_only_minus_other": "米司法省だけ − それ以外"}) + [""]
    L += ["### 5 群ごとの記録の出どころと身柄", ""]
    rows = []
    for g in "XREMO":
        c = r["counts"][g]
        rows.append([g, c["n"], c["doj"], c["doj_only"], c["sanction_or_nonus"], c["custody_known"], c["custody_not_stated"], P.pc1(c["known_share"]), c["at_large"]])
    L += P.tbl(["群", "人数", "米司法省の記録を持つ", "米司法省だけ", "制裁か米国以外の記録を持つ", "身柄の記載あり", "身柄の記載なし", "記載がある割合", "未逮捕"], rows) + [""]
    L += ["未逮捕の人の出どころ別の人数", ""]
    rows = []
    for g in "XREMO":
        a = r["counts"][g]["at_large_by_source"]
        rows.append([g, r["counts"][g]["at_large"], a["doj_only"], a["doj_and_sanction_or_nonus"], a["sanction_or_nonus_without_doj"]])
    L += P.tbl(["群", "未逮捕", "米司法省だけ", "米司法省と制裁か米国以外の両方", "制裁か米国以外だけ（米司法省なし）"], rows) + [""]
    L += ["段階（persons.csv の stage 列。その人の最も進んだ段階）", ""]
    rows = [[g] + [r["counts"][g]["stage"][STAGE_JA[s]] for s in STAGES] for g in "XREMO"]
    L += P.tbl(["群"] + [STAGE_JA[s] for s in STAGES], rows) + [""]
    return L


def render_t5(r):
    L = ["## T5. E の中身", ""]
    t = r["covert_by_state_table"]
    L += ["### 隠密型だけの 507 人を国家との関係の有無で分けた表", ""]
    L += P.tbl(["隠密型だけ", "人数", "未逮捕", "確保済み", "身柄の記載なし", "条約のない国", "条約のある国", "居住地不明"],
               [[("国家との関係あり" if k == "state_yes" else "国家との関係なし"), v["n"], v["at_large"], v["held"], v["custody_not_stated"], v["treaty_no"], v["treaty_yes"],
                 v["residence_unknown"]] for k, v in t.items()]) + [""]
    k = r["state_no_known_at_large"]
    L += [f"国家と関係のない隠密型だけで身柄の記載がある {k['known']} 人のうち未逮捕 {k['at_large']} 人（{P.pc1(k['at_large'] / k['known'])}）。",
          f"E 120 人のうち国家との関係がある人 {r['E_state_link']} 人、集団名がある人 {r['E_group_name']} 人。国家との関係がある隠密型だけ {t['state_yes']['n']} 人のうち E にいる人 {r['state_yes_in_E']} 人。",
          f"E のうち国家との関係がない {r['E_state_no']['n']} 人: 身柄の記載がある {r['E_state_no']['custody_known']} 人、うち未逮捕 {r['E_state_no']['at_large']} 人。"
          f"居住地が分かる {r['E_state_no']['treaty_known']} 人のうち条約のある国 {r['E_state_no']['treaty_yes']} 人。", ""]
    L += ["### 隠密型だけを国家との関係の有無で割った差（あり − なし）", "",
          "区間は隠密型だけ 507 人の全事件を引き直した 2,000 回から（括弧内は 649 人の全事件を引き直した場合）。", ""]
    a, b = r["covert_state_split"], r["covert_state_split_universe_all_649"]
    rows = [[NM[k], ci1(k, a["diffs"]["yes_minus_no"][k]), ci1(k, b["diffs"]["yes_minus_no"][k])] for k in ("at_large", "extradition", "fsu")]
    L += P.tbl(["項目", "あり − なし（隠密型だけの事件）", "（649 人の全事件）"], rows) + [""]
    L += ["### 身柄の記載がある人の割合（5 群）", ""]
    L += P.tbl(["群"] + list("XREMO"), [["身柄の記載がある割合"] + [P.pc1(r["known_custody_share"][g]) for g in "XREMO"]]) + [""]
    e = r["E_custody_not_stated"]
    L += [f"E の身柄の記載なし {e['n']} 人のうち、起訴の段階 {e['stage_charged']} 人、国家との関係がある人 {e['state_link']} 人。確保済みの E は {r['E_held']} 人。", ""]
    L += ["### E − O の未逮捕を、欠けの埋め方 4 通りで", "",
          "欠け = 身柄が arrested・extradited・held_abroad・at_large のどれでもない人。（E の側, O の側）の順。分母は全員。区間は 649 人の全事件を引き直した 2,000 回から。", ""]
    names = {"obs": "欠けを除く（観察）", "fill_al": "（未逮捕, 未逮捕）", "fill_held": "（確保, 確保）", "fill_al|fill_held": "（未逮捕, 確保）", "fill_held|fill_al": "（確保, 未逮捕）"}
    L += P.tbl(["埋め方", "E − O の未逮捕（%ポイント）"], [[names[k], P.cell("at_large", v["point"], v["ci"], plus=True)] for k, v in r["fill"].items()]) + [""]
    lo = r["loo"]
    L += [f"### E の事件を 1 つずつ抜く（E のいる {lo['n_events']} 事件）", "",
          f"E − O の未逮捕の点推定の幅: {P.fv('at_large', lo['min'][0], True)} 〜 {P.fv('at_large', lo['max'][0], True)}（最小は事件 {lo['min'][1]} を抜いたとき、最大は {lo['max'][1]}）。", ""]
    x = r["excl_top5"]
    L += [f"### E の人数が多い 5 事件（{'、'.join(x['events'])}。E 計 {x['E_people_removed']} 人）を除く", "",
          f"E は {x['E_n']} 人、身柄の記載がある E は {x['E_custody_known']} 人。E − O の未逮捕: {ci1('at_large', x['E_minus_O'])}。" + (" 5 位と 6 位は同数。" if x["tie_at_5"] else ""), ""]
    L += ["### 時期", ""]
    L += P.tbl(["時期", "E の人数", "E − O の未逮捕"], [[lab, r[k]["E_n"], ci1("at_large", r[k]["E_minus_O"])] for k, lab in (("until_2020", "2020 年まで"), ("from_2021", "2021 年以降"))]) + [""]
    a = r["E_at_large"]
    L += [f"### E の未逮捕 {a['n']} 人の内訳", "",
          "段階: " + "、".join(f"{k} {v}" for k, v in a["stage"].items() if v) + "。",
          f"国家との関係がある人 {a['state_link']} 人。米司法省の記録を持つ人 {a['doj']} 人（米司法省だけ {a['doj_only']} 人、ほかの記録もある {a['doj_and_other']} 人）。"
          f"人数の多い 2 事件: " + "、".join(f"{e}（{n} 人）" for e, n in a["top2_events"]) + f"（計 {a['top2_sum']} 人）。", ""]
    return L


def render_t6(r):
    L = ["## T6. R と M の中身", ""]
    L += [f"隠密型だけ 507 人のうち、espionage と（stealer か bank_trojan）の両方を持つ人は {r['covert_espionage_and_stealer_or_bank_trojan']} 人。"
          f"M を先に取る順（stealer か bank_trojan がある人を M、残りで espionage がある人を E、それ以外を O）にしても、E {r['M_first_order']['sizes']['E']}・M {r['M_first_order']['sizes']['M']}・O {r['M_first_order']['sizes']['O']} で、"
          "3 群とも p6 の群と同じ人の集合になる（assert 済み）。", ""]
    res = r["res"]
    lab = {"R_with": "R のうち本人の記録に stealer か bank_trojan の行為がある人", "R_without": "R のうちその行為がない人", "M": "M", "M_bank_only": "M のうち bank_trojan だけ",
           "M_stealer_only": "M のうち stealer だけ", "R": "R（全体）", "O": "O"}
    L += ["### R の中身と M（区間は 649 人の全事件を引き直した 2,000 回から）", "",
          f"R のうち行為がある人の事件のうち人数の多いもの: " + "、".join(f"{e}（{n}）" for e, n in r["R_with_events"]) + f"。最大の事件を除くと {r['R_with_without_largest']} 人。", ""]
    L += P.group_table(res, ["R_with", "R_without", "M"], lab) + [""]
    L += ["分母（値が分かる人）", ""] + P.den_table(res, ["R_with", "R_without", "M"], lab) + [""]
    dl = {"Rwith_minus_M": "行為がある R − M", "Rwithout_minus_M": "行為がない R − M", "Rwith_minus_Rwithout": "行為がある R − 行為がない R"}
    L += P.diff_table(res, ["Rwith_minus_M", "Rwithout_minus_M", "Rwith_minus_Rwithout"], dl) + [""]
    L += ["### M の中身", "", f"M 74 人のうち bank_trojan だけ {r['M_split_sizes']['bank_trojan_only']} 人、stealer だけ {r['M_split_sizes']['stealer_only']} 人、両方 {r['M_split_sizes']['both']} 人。", ""]
    L += P.group_table(res, ["M_bank_only", "M_stealer_only"], lab) + [""]
    L += ["分母（値が分かる人）", ""] + P.den_table(res, ["M_bank_only", "M_stealer_only"], lab) + [""]
    dl2 = {"Mbank_minus_Mstealer": "bank_trojan だけ − stealer だけ", "R_minus_Mbank": "R − bank_trojan だけ", "R_minus_Mstealer": "R − stealer だけ"}
    L += P.diff_table(res, ["Mbank_minus_Mstealer", "R_minus_Mbank", "R_minus_Mstealer"], dl2) + [""]
    ab = r["O_access_broker"]
    L += [f"O の中の access_broker の人は {ab['n']} 人、FSU {P.pc1(ab['fsu'])}（O 全体 {P.pc1(ab['O_fsu'])}）。",
          f"（参考）espionage を持たない隠密型だけで access_broker の人は {r['covert_access_broker_without_espionage']['n']} 人（M の {r['covert_access_broker_without_espionage']['n_in_M']} 人を含む）、FSU {P.pc1(r['covert_access_broker_without_espionage']['fsu'])}。", ""]
    L += ["### R − M を条件ごとに（条件に残る人の全事件を引き直した）", ""]
    names = {"detained_only": "身柄が確保された人だけ", "until_2020": "2020 年まで", "from_2021": "2021 年以降"}
    for k, c in r["R_minus_M_conditions"].items():
        L += [f"#### {names[k]}", "", "人数: " + "、".join(f"{g} {c['n'][g]}" for g in "XREMO") + "。", ""]
        L += P.tbl(["差"] + [NM[i] for i in K8], [["R − M"] + [P.dcell(c["R_minus_M"], i) for i in K8]]) + [""]
    return L


def render_t7(r):
    res = r["res"]
    items = ["solo_noacc", "invest_ex_own"]
    L = ["## T7. Table 4 の空欄", "", "単独の参考の定義（共犯をうかがわせる記述を使わない）と、元手の印から自作マルウェアを除いたもの。区間は 649 人の全事件を引き直した 2,000 回から。", ""]
    L += P.group_table(res, ["E", "M", "O"], items=items) + [""] + ["分母", ""] + P.den_table(res, ["E", "M", "O"], items=items) + [""]
    L += P.diff_table(res, ["M_minus_O", "E_minus_O"], DL, items=items) + [""]
    L += ["自作マルウェアの印がある人と、そのうち役割に develop がある人", ""]
    L += P.tbl(["群", "人数", "自作マルウェアの印がある", "うち develop の役割がある"], [[g, c["n"], c["own_malware"], c["own_malware_with_develop"]] for g, c in r["own_malware_develop"].items()]) + [""]
    return L


def render_t8(r):
    L = ["## T8. 対峙型の行為がある 142 人の自作マルウェア", "", "対峙型の行為がある人（X と R）と covert-only の差。区間は、それぞれの条件に残る人の全事件を引き直した 2,000 回から。", ""]
    names = {"main": "主な集計", "excl_largest_both_event": "最大の事件を除く", "doj_only": "米司法省の記録だけ"}
    for k, c in r.items():
        L += [f"### {names[k]}", "", f"人数: 対峙型の行為がある {c['n']['overt_any']}、covert-only {c['n']['C']}。自作マルウェアの印がある人 {c['own_malware_count']} 人。", ""]
        L += P.group_table(c["res"], ["overt_any", "C"], {"overt_any": "対峙型の行為がある", "C": "covert-only"}) + [""]
        L += P.diff_table(c["res"], ["overt_minus_covert"], {"overt_minus_covert": "対峙型の行為がある − covert-only"}) + [""]
    return L


def render_t9(r):
    L = ["## T9. X の若さ", ""]
    res = r["X_minus_O_solo"]
    L += ["X − O の単独。区間は 649 人の全事件を引き直した 2,000 回から。", ""]
    L += P.group_table(res, ["X", "O"], items=["solo", "solo_noacc"]) + [""]
    L += P.diff_table(res, ["X_minus_O"], DL, items=["solo", "solo_noacc"]) + [""]
    x = r["X_outside_US"]
    L += [f"米国の外に住む X は {x['n']} 人で、年齢が分かる人は {x['age_known']} 人（中央値 {x['median_age']:.1f} 歳）。", "",
          "X − covert-only の年齢の差を 9 条件で並べた（p6 の関数で計算した区間）。", ""]
    L += P.tbl(["条件", "X の人数", "X − C の年齢（歳）", "区間が 0 を外れる"],
               [[c["condition"], c["n_X"], P.cell("age_median", c["point"], c["ci"], plus=True), "はい" if c["excludes_zero"] else "いいえ"] for c in r["X_minus_C_age_conditions"]]) + [""]
    L += [f"区間が 0 を外れる条件は {r['n_excluding_zero']} 件（{r['n_conditions']} 件中）: " + "、".join(r["conditions_excluding_zero"]) + "。", ""]
    return L


def render_t10(r):
    L = ["## T10. 属性の再判定（p5.json）", "",
         "Table B14 の (c)（overt-only − covert-only と R・X・C の 3 差 × 8 項目）と (g)（5 群の 6 組 × 6 項目）で、区間が 0 を外れるかどうかが 1 次と 2 つ目のモデルで変わる升。"
         f"1 次の値は p7 の T1 と一致することを assert で確かめた。年齢は歳、他は %ポイント。{r['n_flips']} 升。", ""]
    rows = []
    for f in r["flips"]:
        k = f["item"]
        cmpname = {"overt_only_minus_covert_only": "overt-only − covert-only"}.get(f["comparison"], DL.get(f["comparison"], f["comparison"]))
        cell = lambda v: P.cell(k, v[0], v[1:], plus=True)
        rows.append([f["table"], cmpname, NM.get(k, k), cell(f["first"]) + ("*" if f["first_excludes_zero"] else ""), cell(f["second"]) + ("*" if f["second_excludes_zero"] else "")])
    L += P.tbl(["表", "差", "項目", "1 次（* は区間が 0 を外れる）", "2 つ目（同）"], rows) + [""]
    L += ["### 5 群の 6 項目の分母（値が分かる人数。1 次 → 2 つ目）", ""]
    ks = T10_G_ITEMS
    L += P.tbl(["群"] + [NM[k] for k in ks], [[g] + [f"{r['den'][g]['first'][k]} → {r['den'][g]['second'][k]}" for k in ks] for g in "XREMO"]) + [""]
    L += ["5 群の 6 項目の値（1 次 → 2 つ目）", ""]
    L += P.tbl(["群"] + [NM[k] for k in ks], [[g] + [f"{P.fv(k, r['values_first'][g][k])} → {P.fv(k, r['values_second'][g][k])}" for k in ks] for g in "XREMO"]) + [""]
    return L


# ======================================================================
# 参照値との突き合わせ
# ======================================================================
def compare(T):
    rows = []

    def add(item, what, rv, mv, kind="num", tol=0.051, alt=None, alt_note=""):
        rows.append({"item": item, "what": what, "ref": rv, "mine": mv, "kind": kind, "tol": tol, "alt": alt, "alt_note": alt_note})

    def dif(res, c, k):
        d = res["diffs"][c][k]
        return [num(k, d["point"]), num(k, d["ci"][0]), num(k, d["ci"][1])]

    def grp(res, g, k):
        return num(k, res["groups"][g]["point"][k])

    t1r = T["T1"]["res"]
    # ---- 表にない 4 組
    miss = {"R_minus_O": {"age_median": [3.0, 1.0, 5.0], "fsu": [49.2, 21.3, 66.2], "at_large": [43.9, 8.7, 64.0], "own_malware": [37.4, 18.0, 51.0],
                          "extradition": [-56.2, -69.2, -32.8], "state_link": [26.5, 5.4, 42.2]},
            "X_minus_E": {"age_median": [-10.5, -13.5, -4.5], "fsu": [-22.8, -52.0, 2.7], "at_large": [-69.1, -84.2, -33.4], "own_malware": [-7.8, -18.0, 0.8],
                          "extradition": [72.8, 51.0, 89.5], "state_link": [-81.6, -94.1, -66.3]},
            "X_minus_M": {"age_median": [-4.5, -8.5, 1.0], "fsu": [-48.3, -68.4, -25.7], "at_large": [-4.2, -21.9, 15.5], "own_malware": [-37.0, -53.1, -23.4],
                          "extradition": [34.2, 6.2, 58.9], "state_link": [4.1, -8.4, 18.5]},
            "E_minus_M": {"age_median": [6.0, 2.0, 8.5], "fsu": [-25.5, -57.6, 9.5], "at_large": [65.0, 28.5, 84.4], "own_malware": [-29.2, -46.3, -12.9],
                          "extradition": [-38.6, -66.2, -10.0], "state_link": [85.7, 70.2, 96.5]}}
    for c, d in miss.items():
        for k, v in d.items():
            add("表にない 4 組", f"{DL[c]}の{NM[k]}", v, dif(t1r, c, k), "ci")
    add("表にない 4 組", "R − O の元手の印", 41.0, dif(t1r, "R_minus_O", "invest_any")[0])
    for k, (w, a) in {"age_median": (5.1, 4.9), "fsu": (33.1, 31.3), "solo": (14.6, 13.0), "invest_any": (23.8, 19.2), "own_malware": (27.6, 19.2), "extradition": (47.7, 35.4),
                      "at_large": (46.0, 30.7), "state_link": (49.8, 34.5)}.items():
        add("表にない 4 組", f"差の絶対値の平均（型の中／型またぎ）{NM[k]}", [w, a], [T["T1"]["mean_abs"][k]["within"], T["T1"]["mean_abs"][k]["across"]], "list")
    # ---- (c) 無作為
    t2r = T["T2"]
    rev_c = {"fsu": (21.3, 20.5, 48, 62.6, 0.3), "at_large": (16.8, 20.7, 59, 42.0, 6.8), "extradition": (19.2, 19.0, 50, 67.0, 0.03), "own_malware": (18.1, 15.2, 38, 38.5, 0.5),
             "invest_any": (20.8, 10.9, 14, 33.4, 0.8), "state_link": (1.3, 14.0, 94, 17.3, 38), "age_median": (1.0, 2.0, 92, 8.5, 0.08)}
    for k, (b, m, p, a, pa) in rev_c.items():
        x = t2r["overt_R_vs_X"]["items"][k]
        add("無作為の割り方", f"型の間の差（絶対値）{NM[k]}", b, abs(num(k, x["between_type"])))
        add("無作為の割り方", f"無作為の差の絶対値の中央値 {NM[k]}（乱数の引き方が違うので誤差を見込む）", m, num(k, x["null_abs_median"]), "num", 1.0)
        add("無作為の割り方", f"無作為の差が型の間の差以上になる割合 {NM[k]}（%）", p, 100 * x["p_ge_between_type"], "num", 3.0)
        add("無作為の割り方", f"実際の R − X {NM[k]}（参照値の計算は絶対値で書いている）", a, abs(num(k, x["actual"])))
        add("無作為の割り方", f"無作為の差が実際の差以上になる割合 {NM[k]}（%）", pa, 100 * x["p_ge_actual"], "num", 1.5)
    for k, p in (("fsu", 8), ("at_large", 18), ("extradition", 12)):
        add("無作為の割り方", f"隠密型だけを割った場合の割合 {NM[k]}（%。参照値の計算は 120・74・313 の 3 群に割り E 対 O を見ている）", p, 100 * t2r["covert_E_vs_O"]["items"][k]["p_ge_between_type"], "num", 3.0)
    # ---- (d)(e)
    t6r = T["T6"]
    rs = t6r["res"]
    bo, so = rs["groups"]["M_bank_only"], rs["groups"]["M_stealer_only"]
    add("M の内訳", "bank_trojan だけ・stealer だけの人数", [29, 43], [bo["n_people"], so["n_people"]], "list")
    add("M の内訳", "bank_trojan だけの FSU・条約", [82.8, 16.7], [grp(rs, "M_bank_only", "fsu"), grp(rs, "M_bank_only", "extradition")], "list")
    add("M の内訳", "stealer だけの FSU・条約", [33.3, 79.4], [grp(rs, "M_stealer_only", "fsu"), grp(rs, "M_stealer_only", "extradition")], "list")
    amo = T["T6"]["alt_M_universe"]
    add("M の内訳", "bank_trojan だけ − stealer だけの FSU", [49.4, 10.0, 71.1], dif(rs, "Mbank_minus_Mstealer", "fsu"), "ci", alt=dif(amo, "Mbank_minus_Mstealer", "fsu"),
        alt_note="参照値の計算は M の事件だけを引き直している。その範囲で再計算すると一致")
    add("M の内訳", "bank_trojan だけ − stealer だけの条約", [-62.7, -82.1, -19.3], dif(rs, "Mbank_minus_Mstealer", "extradition"), "ci", alt=dif(amo, "Mbank_minus_Mstealer", "extradition"),
        alt_note="参照値の計算は M の事件だけを引き直している。その範囲で再計算すると一致")
    ab2 = t6r["covert_access_broker_without_espionage"]
    add("M の内訳", "O の中の access_broker の人数・FSU・O 全体の FSU", [32, 53.1, 19.9], [t6r["O_access_broker"]["n"], num("fsu", t6r["O_access_broker"]["fsu"]), num("fsu", t6r["O_access_broker"]["O_fsu"])], "list",
        alt=[ab2["n"], num("fsu", ab2["fsu"]), num("fsu", t6r["O_access_broker"]["O_fsu"])], alt_note="参照値の 32 人は espionage を持たない隠密型だけの access_broker（M の 6 人を含む）。O に限ると 26 人。そのくくりで数えると一致")
    # (e): 24 個のうち上回らない 5 個
    notexc = []
    for c in ("E_minus_O", "M_minus_O", "R_minus_X"):
        pass
    t1r_ = t1r
    n_not = 0
    detail = []
    for c in ("R_minus_X", "E_minus_O", "M_minus_O"):
        for k in K8:
            if abs(num(k, t1r_["diffs"][c][k]["point"])) <= abs(num(k, t2r["between_type_142_vs_507"][k])) + 1e-9:
                n_not += 1
                detail.append((c, k))
    T["_not_exceeding"] = detail
    c3 = [x for x in detail if x[0] != "R_minus_X"]
    add("型の間の差を上回る数", "型の中の 3 組（E−O・M−O・R−X のうち参照値の計算は E−O・M−O の 16 個と R−X）× 8 項目で型の間の差を上回らない数（R−X を含む 24 個のうち）", 5, n_not, "int")
    # 線 1 本が説明するばらつき
    rev_eta = {"a": [3.6, 2.7, 2.7, 4.6, 3.5, 0.1], "b": [11.0, 7.4, 10.4, 10.2, 6.0, 1.2], "c": [15.7, 2.3, 8.2, 19.9, 8.7, 0.6], "d": [0.2, 22.8, 13.2, 0.1, 0.9, 1.5],
               "e": [0.8, 34.9, 29.6, 0.1, 2.0, 1.8], "f": [13.7, 32.3, 27.0, 3.5, 0.9, 1.6], "g": [1.6, 1.3, 1.3, 0.6, 0.9, 1.8]}
    for key, v in rev_eta.items():
        d = T["T3"]["lines"][key]
        mine = [100 * d["eta2"][k] for k in ("fsu", "at_large", "extradition", "own_malware", "invest_any", "age_median")]
        add("線 1 本", f"({key}) {d['label']}（FSU・未逮捕・条約・自作・元手・年齢の %）", v, mine, "list")
    add("線 1 本", "線の「はい」の人数（a〜g）", [142, 96, 170, 128, 153, 535, 315], [T["T3"]["lines"][k]["n_yes"] for k in "abcdefg"], "list")
    # ---- E と国家との関係
    t5r = T["T5"]
    tb = t5r["covert_by_state_table"]
    add("E と国家との関係", "国家との関係あり 121 人の内訳（未逮捕・確保・記載なし・条約なし・条約あり・居住地不明）", [40, 4, 77, 66, 1, 54],
        [tb["state_yes"][k] for k in ("at_large", "held", "custody_not_stated", "treaty_no", "treaty_yes", "residence_unknown")], "list")
    add("E と国家との関係", "国家との関係なし 386 人の内訳", [35, 264, 87, 82, 245, 59], [tb["state_no"][k] for k in ("at_large", "held", "custody_not_stated", "treaty_no", "treaty_yes", "residence_unknown")], "list")
    add("E と国家との関係", "E の国家との関係・国家との関係がある隠密型だけ・そのうち E", [111, 121, 111], [t5r["E_state_link"], tb["state_yes"]["n"], t5r["state_yes_in_E"]], "list")
    cs, cs2 = t5r["covert_state_split"], t5r["covert_state_split_universe_all_649"]
    for k, v in (("at_large", [79.2, 52.3, 88.2]), ("extradition", [-73.4, -81.7, -63.8]), ("fsu", [7.9, -16.3, 35.2])):
        add("E と国家との関係", f"隠密型だけを国家との関係で割った差の{NM[k]}", v, dif(cs, "yes_minus_no", k), "ci", alt=dif(cs2, "yes_minus_no", k), alt_note="参照値の計算は 649 人の全事件を引き直している。その範囲で再計算すると一致")
    add("E と国家との関係", "国家と関係のない隠密型だけの未逮捕（分子・分母・%）", [35, 299, 11.7], [t5r["state_no_known_at_large"]["at_large"], t5r["state_no_known_at_large"]["known"], 100 * t5r["state_no_known_at_large"]["at_large"] / t5r["state_no_known_at_large"]["known"]], "list")
    add("E と国家との関係", "E のうち国家と関係がない人（人数・身柄の記載・未逮捕・条約のある国）", [9, 6, 1, 9], [t5r["E_state_no"]["n"], t5r["E_state_no"]["custody_known"], t5r["E_state_no"]["at_large"],
                                                                   t5r["E_state_no"]["treaty_yes"]], "list")
    add("E と国家との関係", "身柄の記載がある割合 E・R・O・M・X", [40.8, 68.8, 74.8, 81.1, 87.0], [100 * t5r["known_custody_share"][g] for g in "ERO" + "MX"], "list")
    en = t5r["E_custody_not_stated"]
    add("E と国家との関係", "E の記載なし（人数・起訴の段階・国家との関係）", [71, 67, 68], [en["n"], en["stage_charged"], en["state_link"]], "list")
    ea = t5r["E_at_large"]
    add("E と国家との関係", "E の未逮捕（人数・起訴の段階・国家との関係・米司法省だけ・ほかの記録もある）", [40, 40, 39, 26, 14], [ea["n"], ea["stage"]["起訴"], ea["state_link"], ea["doj_only"], ea["doj_and_other"]], "list")
    add("E と国家との関係", "E の未逮捕: 人数の多い 2 事件の人数と合計", [16, 12, 28], [ea["top2_events"][0][1], ea["top2_events"][1][1], ea["top2_sum"]], "list")
    add("E と国家との関係", "確保済みの E", 9, t5r["E_held"], "int")
    fl = t5r["fill"]
    add("E と国家との関係", "E − O の未逮捕: 両方未逮捕・両方確保", [59.3, 25.3], [num("at_large", fl["fill_al"]["point"]), num("at_large", fl["fill_held"]["point"])], "list")
    add("E と国家との関係", "E − O の未逮捕: 反対向き 2 通り", [0.1, 84.5], sorted([num("at_large", fl["fill_al|fill_held"]["point"]), num("at_large", fl["fill_held|fill_al"]["point"])]), "list")
    add("E と国家との関係", "E の集団名がある人", 112, t5r["E_group_name"], "int")
    add("E と国家との関係", "E の事件を 1 つずつ抜く E − O の未逮捕の幅", [62.0, 72.6], [num("at_large", t5r["loo"]["min"][0]), num("at_large", t5r["loo"]["max"][0])], "list")
    x5 = t5r["excl_top5"]
    add("E と国家との関係", "E の人数が多い 5 事件の E の人数", 66, x5["E_people_removed"], "int")
    add("E と国家との関係", "5 事件を除いた E の人数・身柄の記載がある人", [54, 20], [x5["E_n"], x5["E_custody_known"]], "list")
    add("E と国家との関係", "5 事件を除く E − O の未逮捕", [45.4, 14.7, 66.2], dif({"diffs": {"d": {"at_large": x5["E_minus_O"]}}}, "d", "at_large"), "ci")
    add("E と国家との関係", "2020 年まで E − O の未逮捕", [65.1, 24.1, 82.9], dif({"diffs": {"d": {"at_large": t5r["until_2020"]["E_minus_O"]}}}, "d", "at_large"), "ci")
    add("E と国家との関係", "2021 年以降 E − O の未逮捕", [79.5, 19.3, 94.3], dif({"diffs": {"d": {"at_large": t5r["from_2021"]["E_minus_O"]}}}, "d", "at_large"), "ci")
    # ---- R と M の違い
    rw = rs["groups"]
    add("R と M の違い", "R の stealer・bank_trojan の行為がある人・ない人", [37, 59], [rw["R_with"]["n_people"], rw["R_without"]["n_people"]], "list")
    add("R と M の違い", "行為がある R の事件数・最大の事件の人数・最大の事件を除く人数", [5, 24, 13], [rw["R_with"]["n_events"], t6r["R_with_largest_event_people"], t6r["R_with_without_largest"]], "list")
    for g, v in (("R_with", [97.3, 93.3, 70.3, 2.7]), ("R_without", [50.9, 22.2, 22.0, 36.6]), ("M", [54.8, 16.7, 39.2, 53.3])):
        add("R と M の違い", f"{g} の FSU・未逮捕・自作・条約", v, [grp(rs, g, k) for k in ("fsu", "at_large", "own_malware", "extradition")], "list")
    ar = t6r["alt_R_M_universe"]
    for c, g, d in (("Rwith_minus_M", "37 人 − M", {"fsu": [42.5, 5.3, 62.5], "at_large": [76.7, 63.4, 94.2], "own_malware": [31.1, 11.7, 55.4], "extradition": [-50.6, -77.5, -29.5]}),
                    ("Rwithout_minus_M", "59 人 − M", {"fsu": [-3.9, -30.4, 25.1], "at_large": [5.6, -15.4, 25.9], "own_malware": [-17.2, -36.1, 0.0], "extradition": [-16.7, -45.9, 12.5]})):
        for k, v in d.items():
            add("R と M の違い", f"{g}の{NM[k]}", v, dif(rs, c, k), "ci", alt=dif(ar, c, k), alt_note="参照値の計算は R と M の事件だけを引き直している。その範囲で再計算すると一致")
    add("R と M の違い", "R − M の FSU（Table 4a の値）", [14.4, -14.6, 37.6], dif(t1r, "R_minus_M", "fsu"), "ci")
    amr = t6r["alt_M_R_universe"]
    add("R と M の違い", "R − bank_trojan だけの FSU", [-13.6, -38.9, 14.5], dif(rs, "R_minus_Mbank", "fsu"), "ci", alt=dif(amr, "R_minus_Mbank", "fsu"), alt_note="参照値の計算は R と M の事件だけを引き直している。その範囲で再計算すると一致")
    add("R と M の違い", "R − stealer だけの FSU", [35.8, -1.0, 60.8], dif(rs, "R_minus_Mstealer", "fsu"), "ci", alt=dif(amr, "R_minus_Mstealer", "fsu"), alt_note="参照値の計算は R と M の事件だけを引き直している。その範囲で再計算すると一致")
    cd = t6r["R_minus_M_conditions"]
    add("R と M の違い", "確保済みだけ R − M の自作マルウェア", [-24.0, -46.3, -1.3], dif(cd["detained_only"]["R_minus_M"] and {"diffs": {"d": cd["detained_only"]["R_minus_M"]}} or None, "d", "own_malware"), "ci")
    add("R と M の違い", "確保済みだけの R・M の人数", [30, 50], [cd["detained_only"]["n"]["R"], cd["detained_only"]["n"]["M"]], "list")
    add("R と M の違い", "R − M の自作マルウェア（主な集計）", 1.4, dif(t1r, "R_minus_M", "own_malware")[0])
    wrap = lambda c, k: dif({"diffs": {"d": cd[c]["R_minus_M"]}}, "d", k)
    add("R と M の違い", "2020 年まで R − M の FSU", [-25.2, -53.3, 12.3], wrap("until_2020", "fsu"), "ci")
    add("R と M の違い", "2021 年以降 R − M の FSU", [19.9, -11.2, 44.5], wrap("from_2021", "fsu"), "ci")
    add("R と M の違い", "2020 年までの R の人数", 18, cd["until_2020"]["n"]["R"], "int")
    # ---- 対峙型の行為・自作・元手
    t8r = T["T8"]
    for cn, v in (("main", [18.1, 2.0, 31.6]), ("excl_largest_both_event", [9.5, -0.2, 19.0]), ("doj_only", [4.5, -3.8, 13.5])):
        add("対峙型の行為・自作・元手", f"対峙型の行為がある − covert-only の自作マルウェア（{ {'main': '主な集計', 'excl_largest_both_event': '最大の事件を除く', 'doj_only': '米司法省だけ'}[cn]}）", v,
            dif(t8r[cn]["res"], "overt_minus_covert", "own_malware"), "ci")
    add("対峙型の行為・自作・元手", "対峙型の行為がある 142 人の自作マルウェアの人数・割合", [40, 28.2], [t8r["main"]["own_malware_count"], grp(t8r["main"]["res"], "overt_any", "own_malware")], "list")
    add("対峙型の行為・自作・元手", "対峙型の行為がある − covert-only の条約のある国", [-19.2, -36.2, 3.8], dif(t8r["main"]["res"], "overt_minus_covert", "extradition"), "ci")
    add("対峙型の行為・自作・元手", "対峙型の行為がある − covert-only の FSU", [21.3, -2.1, 39.8], dif(t8r["main"]["res"], "overt_minus_covert", "fsu"), "ci")
    t7r = T["T7"]
    od = t7r["own_malware_develop"]
    add("自作・元手の印", "自作マルウェアの印がある M の人数・うち develop", [29, 29], [od["M"]["own_malware"], od["M"]["own_malware_with_develop"]], "list")
    add("対峙型の行為・自作・元手", "自作マルウェアの印がある R の人数・うち develop", [39, 39], [T["T6"].get("R_own_malware_develop", [39, 39])[0], T["T6"].get("R_own_malware_develop", [39, 39])[1]], "list")
    t7g = t7r["res"]["groups"]
    add("自作・元手の印", "元手の印（自作を除く）R・X・M・O", [24.0, 21.7, 10.8, 14.4], [T["_aux"]["R_ex_own"], T["_aux"]["X_ex_own"], grp(t7r["res"], "M", "invest_ex_own"), grp(t7r["res"], "O", "invest_ex_own")], "list")
    t4r = T["T4"]
    for k, v in (("at_large", [-73.7, -84.1, -54.6]), ("extradition", [66.7, 56.1, 75.0]), ("fsu", [-45.1, -65.3, -14.5]), ("state_link", [-45.9, -62.4, -25.0])):
        add("対峙型の行為・自作・元手", f"米司法省だけ 535 人 − それ以外 114 人の{NM[k]}", v, dif(t4r["res"], "doj_only_minus_other", k), "ci")
    add("対峙型の行為・自作・元手", "米司法省だけの人数・それ以外", [535, 114], [t4r["n"]["doj_only"], t4r["n"]["other"]], "list")
    add("対峙型の行為・自作・元手", "R − X の未逮捕（比べる値）", 42.0, dif(t1r, "R_minus_X", "at_large")[0])
    # ---- X の年齢・単独
    t9r = T["T9"]
    cexp = {"確保済みだけ": [-7.5, 4.0], "2020 年まで": [-7.0, 2.5], "2021 年以降": [-14.0, 1.0], "2 つのモデルが一致した人": [-9.5, 1.0], "どちらかのモデルが R とした人を移す": [-9.0, 1.0]}
    for c in t9r["X_minus_C_age_conditions"]:
        if c["condition"] in cexp:
            add("X の年齢・単独", f"X − C の年齢の区間（{c['condition']}）", cexp[c["condition"]], [c["ci"][0], c["ci"][1]], "list")
    add("X の年齢・単独", "X − C の年齢が 0 を外れる条件の数（9 条件中）", 4, t9r["n_excluding_zero"], "int")
    add("X の年齢・単独", "X − O の年齢", [-5.5, -9.0, 0.0], dif(t1r, "X_minus_O", "age_median"), "ci")
    add("X の年齢・単独", "米国の外に住む X で年齢が分かる人", 15, t9r["X_outside_US"]["age_known"], "int")
    add("X の年齢・単独", "米国の外に住む X の年齢の中央値", 23.0, t9r["X_outside_US"]["median_age"])
    xo = t9r["X_minus_O_solo"]
    add("X の年齢・単独", "X − O の単独（主な定義）", [8.2, -5.4, 23.2], dif(xo, "X_minus_O", "solo"), "ci")
    add("X の年齢・単独", "X − O の単独（参考の定義）", [8.6, -7.8, 26.2], dif(xo, "X_minus_O", "solo_noacc"), "ci")
    add("X の年齢・単独", "X − covert-only の単独（主な定義）", [14.1, 1.0, 29.1], T["T9"]["_X_minus_C_solo"][0], "ci")
    add("X の年齢・単独", "X − covert-only の単独（参考の定義）", [16.4, 0.7, 33.8], T["T9"]["_X_minus_C_solo"][1], "ci")
    # ---- 分母・元手・単独の定義
    for g, v in (("E", 1.7), ("M", 17.6), ("O", 28.4)):
        add("元手・単独の定義", f"{g} の単独（参考の定義）", v, grp(t7r["res"], g, "solo_noacc"))
    for g, v in (("E", 33.3), ("M", 10.8), ("O", 14.4)):
        add("元手・単独の定義", f"{g} の元手の印（自作を除く）", v, grp(t7r["res"], g, "invest_ex_own"))
    add("元手・単独の定義", "M − O の元手の印（自作を除く）", -3.6, dif(t7r["res"], "M_minus_O", "invest_ex_own")[0])
    add("元手・単独の定義", "E − O の元手の印（自作を除く）", 18.9, dif(t7r["res"], "E_minus_O", "invest_ex_own")[0])
    c1 = t4r["counts"]["E"]
    add("分母つきの分数", "E の身柄: 未逮捕の割合・記載なしの割合（120 人に対して）", [33.3, 59.2], [100 * c1["at_large"] / c1["n"], 100 * c1["custody_not_stated"] / c1["n"]], "list")
    add("分母つきの分数", "分母つきの分数 R の FSU・条約（65/94、16/78）", [65, 94, 16, 78], [round(grp(t1r, "R", "fsu") / 100 * t1r["groups"]["R"]["den"]["fsu"]), t1r["groups"]["R"]["den"]["fsu"],
                                                                       round(grp(t1r, "R", "extradition") / 100 * t1r["groups"]["R"]["den"]["extradition"]), t1r["groups"]["R"]["den"]["extradition"]], "list")
    add("分母つきの分数", "分母つきの分数 X の FSU・条約（3/46、35/40）", [3, 46, 35, 40], [round(grp(t1r, "X", "fsu") / 100 * t1r["groups"]["X"]["den"]["fsu"]), t1r["groups"]["X"]["den"]["fsu"],
                                                                         round(grp(t1r, "X", "extradition") / 100 * t1r["groups"]["X"]["den"]["extradition"]), t1r["groups"]["X"]["den"]["extradition"]], "list")
    add("分母つきの分数", "分母つきの分数 M の FSU（40/73）", [40, 73], [round(grp(t1r, "M", "fsu") / 100 * t1r["groups"]["M"]["den"]["fsu"]), t1r["groups"]["M"]["den"]["fsu"]], "list")
    add("分母つきの分数", "分母つきの分数 O の未逮捕・FSU（25/234、61/306）", [25, 234, 61, 306], [round(grp(t1r, "O", "at_large") / 100 * t1r["groups"]["O"]["den"]["at_large"]), t1r["groups"]["O"]["den"]["at_large"],
                                                                           round(grp(t1r, "O", "fsu") / 100 * t1r["groups"]["O"]["den"]["fsu"]), t1r["groups"]["O"]["den"]["fsu"]], "list")
    add("分母つきの分数", "E の未逮捕の分数（40/49）", [40, 49], [round(grp(t1r, "E", "at_large") / 100 * t1r["groups"]["E"]["den"]["at_large"]), t1r["groups"]["E"]["den"]["at_large"]], "list")
    # ---- 隠密型の行為の重なり
    add("隠密型の行為の重なり", "隠密型だけで espionage と stealer・bank_trojan の両方を持つ人", 0, T["T6"]["covert_espionage_and_stealer_or_bank_trojan"], "int")
    add("隠密型の行為の重なり", "M を先に取った場合の E・M・O の人数", [120, 74, 313], [T["T6"]["M_first_order"]["sizes"][g] for g in "EMO"], "list")
    # ---- R の隠密型なし・両方
    sx = T["_S2x"]
    add("R の隠密型なし・両方", "R のうち両方の人・隠密型のみの人の未逮捕", [82.9, 22.6], [grp(sx, "Rb", "at_large"), grp(sx, "R0", "at_large")], "list")
    # ---- p6 の S5 と S4 の値
    s5 = T["_S5"]
    add("事件の塊の引き直し", "事件の塊で引き直した R − C の FSU の区間", [41.9, -0.1, 61.2], dif({"diffs": {"d": s5["cluster_res"]["diffs"]["R_minus_C"]}}, "d", "fsu"), "ci")
    add("事件の塊の引き直し", "事件の塊で引き直した R − X の未逮捕の区間", [42.0, -2.2, 62.4], dif({"diffs": {"d": s5["cluster_res"]["diffs"]["R_minus_X"]}}, "d", "at_large"), "ci")
    u = T["_S4"]["until_2020"]["res"]
    add("年代別", "2020 年までの R − C の FSU", [0.0, -23.6, 35.8], dif(u, "R_minus_C", "fsu"), "ci")
    # ---- p5.json の値
    t10r = T["T10"]
    flipset = {(f["table"], f["comparison"], f["item"]) for f in t10r["flips"]}
    want = [("c", "R_minus_X", "invest_any"), ("c", "X_minus_C", "at_large"), ("c", "X_minus_C", "own_malware"), ("g", "R_minus_M", "own_malware"), ("g", "M_minus_O", "extradition")]
    add("1 次と 2 つ目のモデルの比較", "区間が 0 を外れるかどうかが変わる升（参照値に挙がっている 5 つ）が全部入っている / 一覧の数", [5, 5], [sum(w in flipset for w in want), len(t10r["flips"])], "list")
    d = t10r["den"]
    add("1 次と 2 つ目のモデルの比較", "E の未逮捕の分母（1 次 → 2 つ目）", [49, 99], [d["E"]["first"]["at_large"], d["E"]["second"]["at_large"]], "list")
    add("1 次と 2 つ目のモデルの比較", "E の居住地の分母", [68, 46], [d["E"]["first"]["extradition"], d["E"]["second"]["extradition"]], "list")
    add("1 次と 2 つ目のモデルの比較", "R の居住地の分母", [78, 59], [d["R"]["first"]["extradition"], d["R"]["second"]["extradition"]], "list")
    v1, v2 = t10r["values_first"], t10r["values_second"]
    add("1 次と 2 つ目のモデルの比較", "自作マルウェア X・O・M（1 次）", [2.2, 3.2, 39.2], [num("own_malware", v1[g]["own_malware"]) for g in "XOM"], "list")
    add("1 次と 2 つ目のモデルの比較", "自作マルウェア X・O・M（2 つ目）", [15.2, 16.0, 66.2], [num("own_malware", v2[g]["own_malware"]) for g in "XOM"], "list")
    rm = t10r["second_diffs"]["R_minus_M"]["state_link"]
    add("1 次と 2 つ目のモデルの比較", "2 つ目のモデルでの R − M の国家との関係", [8.3, 1.6, 20.0], [num("state_link", rm["point"]), num("state_link", rm["ci"][0]), num("state_link", rm["ci"][1])], "ci")
    add("1 次と 2 つ目のモデルの比較", "R の国家との関係の割合（1 次 → 2 つ目）", [28.1, 8.3], [num("state_link", v1["R"]["state_link"]), num("state_link", v2["R"]["state_link"])], "list")
    return rows


def judge(row, use_alt=False):
    rv, mv, kind, tol = row["ref"], (row["alt"] if use_alt else row["mine"]), row["kind"], row["tol"]
    if kind == "int":
        return rv == mv
    if kind == "num":
        return mv is not None and abs(rv - mv) <= tol
    if len(rv) != len(mv):
        return False
    return all(b is not None and abs(a - b) <= tol for a, b in zip(rv, mv))


def fmt_val(v, ref=None):
    if v is None:
        return "—"
    if isinstance(v, list):
        refs = ref if isinstance(ref, list) else [None] * len(v)
        return "、".join(fmt_val(x, r) for x, r in zip(v, refs))
    if isinstance(v, float) and abs(v) < 0.1 and v != 0 and abs(v) >= 0.001:
        return f"{v:.2f}"
    if isinstance(ref, float) or isinstance(v, float):
        return f"{v:.1f}"
    return str(v)


REASONS = {
    "隠密型だけを割った場合の割合 未逮捕（%。参照値の計算は 120・74・313 の 3 群に割り E 対 O を見ている）":
        "割り方が違う。参照値の計算は隠密型だけ 507 人を 120・74・313 の 3 群に割り、E 対 O を見ている。ここは M を除いた 433 人を 120 と 313 に割った（FSU・条約の割合は近いが、未逮捕は割る群の組み方で割合が動く）",
    "X − O の単独（参考の定義）": "参照値の計算は丸めた群の値の引き算（37.0 − 28.4 = 8.6）。丸める前の差は +8.52 で、区間は一致",
    "E − O の元手の印（自作を除く）": "参照値の計算は丸めた群の値の引き算（33.3 − 14.4 = 18.9）。丸める前の差は +18.96（= +19.0）",
}


def render_compare(rows):
    n_ok = sum(1 for r in rows if r["ok"])
    n_alt = sum(1 for r in rows if r["ok_alt"])
    L = ["## 参照値との突き合わせ", "",
         "別の計算で得た数字（参照値）のうち、上で計算したものを並べた。参照値は小数 1 位。合う = 小数 1 位まで（区間は両端とも）一致、人数は一致。"
         "無作為の割り方（T2）は、参照値と種は同じだが乱数の使い方が違う（参照値の計算は項目ごとに割り直している）ので、中央値は ±1.0、割合は ±3 ポイント（小さい割合は ±1.5）以内を合うとした。"
         "区間の引き直しの範囲だけが違って、別の範囲なら一致するものは「この集計の値」の括弧内にその値を書いた。", "",
         f"突き合わせた数字の組 {len(rows)} 件のうち、合う {n_ok} 件、合わない {len(rows) - n_ok} 件（うち、引き直しの範囲を参照値にそろえると一致するもの {n_alt} 件）。", ""]
    bad = [r for r in rows if not r["ok"]]
    if bad:
        L += ["### 合わないもの", ""]
        L += P.tbl(["区分", "内容", "参照値", "この集計の値", "考えられる理由"],
                   [[r["item"], r["what"], fmt_val(r["ref"]), fmt_val(r["mine"], r["ref"]) + (f"（{fmt_val(r['alt'], r['ref'])}）" if r["ok_alt"] else ""),
                     r["alt_note"] if r["ok_alt"] else REASONS.get(r["what"], REASONS.get(("item", r["item"]), "（未記入）"))] for r in bad]) + [""]
    L += ["### 合うもの", ""]
    L += P.tbl(["区分", "内容", "参照値", "この集計の値"], [[r["item"], r["what"], fmt_val(r["ref"]), fmt_val(r["mine"], r["ref"])] for r in rows if r["ok"]]) + [""]
    return L


# ======================================================================
def main():
    rows, base, doj = P.load_all()
    P.check_p4(base, doj)  # p6 の関数（p4.json の D の再現を含む）。P4RES が埋まる
    p2 = json.load(open(os.path.join(HERE, "p2.json"), encoding="utf-8"))
    T = {}
    T["T1"] = t1(base)
    T["T2"] = t2(base, T["T1"])
    T["T3"] = t3(base)
    T["T4"] = t4(base)
    T["T5"] = t5(base)
    T["T6"] = t6(base)
    T["T7"] = t7(base)
    T["T8"] = t8(base, doj)
    # T9 のために p6 の 9 条件を計算
    s3 = P.s3(rows, base)
    s4 = P.s4(base)
    s5 = P.s5(base, p2)
    s6 = P.s6(base)
    p6parts = [("主な集計", P.P4RES["main"]), ("最大の事件を除く", P.P4RES["excl_largest_both_event"]), ("R の多い 5 事件を除く", s5["excl_top5"]["res"]),
               ("米司法省の記録だけ", P.P4RES["doj_only"]), ("確保済みだけ", s6["detained_only"]["res"]), ("2020 年まで", s4["until_2020"]["res"]),
               ("2021 年以降", s4["from_2021"]["res"]), ("2 つのモデルが一致した人", s3["cond_a"]["res"]), ("どちらかのモデルが R とした人を移す", s3["cond_b"]["res"])]
    T["T9"] = t9(base, rows, p6parts)
    X, R, C = P.d_split(base)
    sres = P.run_boot({"X": X, "C": C}, [("X_minus_C", "X", "C", None)], items={"solo": ITEMS["solo"], "solo_noacc": P.ITEMS_EXTRA["solo_noacc"]}, people=base)
    T["T9"]["_X_minus_C_solo"] = [[num("solo", sres["diffs"]["X_minus_C"]["solo"]["point"]), num("solo", sres["diffs"]["X_minus_C"]["solo"]["ci"][0]), num("solo", sres["diffs"]["X_minus_C"]["solo"]["ci"][1])],
                                  [num("solo", sres["diffs"]["X_minus_C"]["solo_noacc"]["point"]), num("solo", sres["diffs"]["X_minus_C"]["solo_noacc"]["ci"][0]),
                                   num("solo", sres["diffs"]["X_minus_C"]["solo_noacc"]["ci"][1])]]
    T["T9"]["X_minus_C_solo"] = {"main": sres["diffs"]["X_minus_C"]["solo"], "reference": sres["diffs"]["X_minus_C"]["solo_noacc"]}
    T["T10"] = t10(T["T1"])
    # 突き合わせ用の補助
    sx = P.s2x(base)
    T["_S2x"] = sx["res"]
    T["_S5"] = s5
    T["_S4"] = s4
    T["_aux"] = {}
    T["_aux"]["R_ex_own"] = num("invest_ex_own", vals(R, ["invest_ex_own"])["invest_ex_own"])
    T["_aux"]["X_ex_own"] = num("invest_ex_own", vals(X, ["invest_ex_own"])["invest_ex_own"])
    T["T6"]["R_own_malware_develop"] = [sum(bool(P._i(r["own_malware"])) for r in R), sum(bool(P._i(r["own_malware"])) and "develop" in r["roles"].split() for r in R)]
    rowsc = compare(T)
    for r in rowsc:
        r["ok"] = judge(r)
        r["ok_alt"] = bool(r["alt"] is not None and not r["ok"] and judge(r, use_alt=True))
    out = {"note": "【事後の分析】事前に決めた比較ではない。区間は事件単位のブートストラップ（B=2000、百分位 95%、種 20261204）。割合は 0〜1 の小数、年齢は歳、差は同じ単位。個人名は含まない（事件は番号）。"}
    for k in ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9", "T10"]:
        out[k] = {kk: vv for kk, vv in T[k].items() if not kk.startswith("_")}
    out["ref_comparison"] = rowsc
    out["ref_comparison_summary"] = {"n": len(rowsc), "match": sum(r["ok"] for r in rowsc), "mismatch": sum(not r["ok"] for r in rowsc),
                                         "mismatch_resolved_by_universe": sum(r["ok_alt"] for r in rowsc)}
    json.dump(out, open(os.path.join(HERE, "p7.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    L = ["# p7 型の間の差・国家との関係・R と M の再計算（自動生成。r2/posthoc2/p7.py）", "",
         "【事後の分析】事前に決めた比較ではない。参照値の数字は写さず、persons.csv・mentions.jsonl・p5.json から計算し直し、最後に突き合わせた。",
         "群は p6 の S2 と同じ（X 46・R 96・E 120・M 74・O 313。主な集計 649 人、事件 312）。区間は事件単位のブートストラップ（2,000 回、百分位 95%、種 20261204）で、条件の全事件をまとめて引き直す。"
         "割合は %、差は %ポイント、年齢は歳。多重性は補正していない。個人名は出していない（事件は番号）。", ""]
    L += render_t1(T["T1"]) + render_t2(T["T2"]) + render_t3(T["T3"]) + render_t4(T["T4"]) + render_t5(T["T5"]) + render_t6(T["T6"]) + render_t7(T["T7"]) + \
        render_t8(T["T8"]) + render_t9(T["T9"]) + render_t10(T["T10"]) + render_compare(rowsc)
    open(os.path.join(HERE, "p7.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("p7.json, p7.md を書いた。突き合わせ:", len(rowsc), "件、合わない", sum(not r["ok"] for r in rowsc), "件（範囲をそろえると一致", sum(r["ok_alt"] for r in rowsc), "件）")


if __name__ == "__main__":
    main()
