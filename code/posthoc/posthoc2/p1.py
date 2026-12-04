#!/usr/bin/env python3
"""r2/posthoc2/p1: 事後の集計（事前に決めた比較ではない）。
r1/analysis.py の load/build/compute/retype/checks/score をそのまま使う（main() は呼ばない）。
区間は analysis.run() と同じ方式（事件を単位に復元抽出、B=2000、種 20261204、百分位 95%）。
name・variants 列は読まない・出さない。標準ライブラリだけ。"""
import json
import os
import random
import statistics
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
R1 = os.path.join(os.path.dirname(os.path.dirname(HERE)), "r1")
sys.path.insert(0, R1)
sys.dont_write_bytecode = True
import analysis as A  # noqa: E402

B, SEED = A.B, A.SEED
assert (B, SEED) == (2000, 20261204)

ATT = [  # (属性, 日本語名, 書式, 差のキー)
    ("age_median", "年齢の中央値", "age", "age_diff"),
    ("fsu_share", "旧ソ連の割合", "pct", "fsu_diff"),
    ("at_large_share", "未逮捕の割合", "pct", "at_large_diff"),
    ("solo_share", "単独の割合", "pct", "solo_diff"),
    ("top3", "国籍の上位 3 か国の割合", "pct", "top3_diff"),
    ("hhi", "国籍の HHI", "n3", "hhi_diff"),
    ("invest_share", "元手の印の割合", "pct", "invest_diff"),
    ("extradition_share", "条約のある国に住む割合", "pct", "extradition_diff"),
    ("state_share", "国家との関係の割合", "pct", None),
    ("named_mean", "同じ記録で氏名が挙がった人数の平均", "n2", "named_mean_diff"),
]
FMT = {a: k for a, _, k, _ in ATT}
FMT["fsu_log_or"] = "n2"
NAME = {a: n for a, n, _, _ in ATT}
NAME["fsu_log_or"] = "旧ソ連の対数オッズ比"


# ---------- 書式 ----------
def fv(kind, x):
    if x is None:
        return "—"
    return {"pct": f"{100 * x:.1f}%", "age": f"{x:.1f}", "n2": f"{x:.2f}", "n3": f"{x:.3f}"}[kind]


def fd(kind, x):
    if x is None:
        return "—"
    return {"pct": f"{100 * x:+.1f}pt", "age": f"{x:+.1f}歳", "n2": f"{x:+.2f}", "n3": f"{x:+.3f}"}[kind]


def fci(kind, c, diff=False):
    if c is None or c[0] is None:
        return "[—]"
    if kind == "pct":
        return f"[{100 * c[0]:.1f}, {100 * c[1]:.1f}]" + ("pt" if diff else "%")
    d = {"age": 1, "n2": 2, "n3": 3}[kind]
    return f"[{c[0]:.{d}f}, {c[1]:.{d}f}]"


# ---------- ブートストラップ（analysis.run() と同じ抽出・百分位） ----------
def pct(v):
    if len(v) >= B * 0.5:
        v = sorted(v)
        return [v[int(0.025 * (len(v) - 1))], v[int(0.975 * (len(v) - 1))]]
    return [None, None]


def boot(people, extract):
    for r in people:
        r["_ev"] = r["event"]
    point = extract(people)
    events = defaultdict(list)
    for r in people:
        events[r["event"]].append(r)
    keys = sorted(events)
    rng = random.Random(SEED)
    draws = defaultdict(list)
    for _ in range(B):
        sample = []
        for n, e in enumerate(rng.choices(keys, k=len(keys))):
            for r in events[e]:
                q = dict(r)
                q["_ev"] = f"{e}#{n}"
                sample.append(q)
        for k, v in extract(sample).items():
            if v is not None:
                draws[k].append(v)
    return {"point": point, "ci": {k: pct(draws[k]) for k in point}, "n_events": len(keys)}


def extract_std(people):
    res = A.compute(people)
    out = {}
    for a, _, _, dk in ATT:
        v = res[a]
        out[a + ".O"] = v["overt_only"]
        out[a + ".C"] = v["covert_only"]
        out[a + ".d"] = res[dk] if dk else A.diff(v["overt_only"], v["covert_only"])
    out["fsu_log_or.d"] = res["fsu_log_or"]
    out["cross_from_overt"] = res["cross_from_overt"]
    out["cross_from_covert"] = res["cross_from_covert"]
    return out


def relabel(people, mapping):
    out = []
    for r in people:
        t = mapping.get(r["t"])
        if t:
            q = dict(r)
            q["t"] = t
            out.append(q)
    return out


def n_by_group(people):
    g = Counter(r["t"] for r in people)
    return {"overt_only": g["overt_only"], "covert_only": g["covert_only"], "both": g["both"],
            "n_events": len({r["event"] for r in people})}


def table_rows(res, with_logor=True):
    """属性ごとの行: 名前、群 O、群 C、差。"""
    L = []
    p, c = res["point"], res["ci"]
    for a, name, kind, _ in ATT:
        L.append(f"| {name} | {fv(kind, p[a + '.O'])} {fci(kind, c[a + '.O'])} | {fv(kind, p[a + '.C'])} {fci(kind, c[a + '.C'])} | "
                 f"{fd(kind, p[a + '.d'])} {fci(kind, c[a + '.d'], True)} |")
        if a == "fsu_share" and with_logor:
            L.append(f"| {NAME['fsu_log_or']} | | | {fd('n2', p['fsu_log_or.d'])} {fci('n2', c['fsu_log_or.d'])} |")
    return L


def crosses_zero(c):
    return c is not None and c[0] is not None and c[0] <= 0 <= c[1]


def score_from(res):
    """score() を呼ぶ。ci を analysis の形（[lo, hi, n]）に直して渡す。"""
    ci = {"age_diff": res["ci"]["age_median.d"], "solo_diff": res["ci"]["solo_share.d"],
          "top3_diff": res["ci"]["top3.d"], "invest_diff": res["ci"]["invest_share.d"]}
    ci = {k: [v[0], v[1], B] for k, v in ci.items()}
    return ci


def main():
    rows = A.load(os.path.join(R1, "persons.csv"))
    base = A.build(rows)
    results = json.load(open(os.path.join(R1, "results.json"), encoding="utf-8"))
    out = {"label": "post hoc: 事後の集計。事前に決めた比較ではない", "B": B, "seed": SEED}

    # ---------- 検算 ----------
    for r in base:
        r["_ev"] = r["event"]
    pm = A.compute(base, full=True)
    rp = results["main"]["point"]
    for k in ("age_diff", "fsu_diff", "at_large_diff", "solo_diff", "top3_diff", "invest_diff", "extradition_diff",
              "cross_from_overt", "cross_from_covert", "state_share_overt_any"):
        assert abs(pm[k] - rp[k]) < 1e-12, k
    assert (pm["n_overt"], pm["n_covert"], pm["n_both"]) == (77, 507, 65)
    big = Counter(r["event"] for r in base if r["t"] == "both").most_common(1)[0][0]
    doj_rows = A.load(os.path.join(R1, "persons_doj.csv"))
    conds1 = {"main": base,
              "excl_largest_both_event": A.build(rows, keep=lambda r: r["event"] != big),
              "doj_only": A.build(doj_rows)}
    checks = A.checks(rows, base)
    cond20 = [("主な集計", base)] + checks + [("米司法省の記録だけ", A.build(doj_rows))]
    robust = results["robust"]
    assert len(cond20) == 1 + len(robust)
    allres = [results["main"]] + robust
    for (lab, ppl), rr in zip(cond20, allres):
        assert len(ppl) == rr["n_people"], lab
        assert lab == rr["label"] or lab == "主な集計", (lab, rr["label"])
    print("assert OK: 20 条件の人数が results.json と一致、main の点推定が一致")

    # ---------- 項目 1 ----------
    MAP1 = {"overt_only": "overt_only", "both": "overt_only", "covert_only": "covert_only"}
    out["item1"] = {}
    for name, ppl in conds1.items():
        rel = relabel(ppl, MAP1)
        res = boot(rel, extract_std)
        pt = A.compute(rel)
        main_like = {"point": pt, "ci": score_from(res), "overt_age_bimodal": None}
        sc = A.score(main_like, main_like)["user"]
        sc = {k: v for k, v in sc.items() if k in ("U1", "U2", "U3", "U4", "U5")}
        # 比較用: 元の 3 群の人数
        res["n"] = {"overt_any": sum(1 for r in rel if r["t"] == "overt_only"),
                    "covert_only": sum(1 for r in rel if r["t"] == "covert_only"),
                    "n_events": res["n_events"], "orig": n_by_group(ppl)}
        res["score_U1_U5"] = sc
        out["item1"][name] = res
        print("item1", name, sc, flush=True)
    # 事前に決めた比較（main の overt_only vs covert_only）の U1〜U5 と比べる
    out["item1_prereg_U"] = {k: v for k, v in results["score"]["user"].items() if k != "U6"}
    # 主な集計で区間が 0 を外れていたのに、0 をまたぐようになる項目
    flips = {}
    for name in ("excl_largest_both_event", "doj_only"):
        fl = []
        for a, _, _, _ in ATT:
            k = a + ".d"
            if not crosses_zero(out["item1"]["main"]["ci"][k]) and out["item1"]["main"]["ci"][k][0] is not None \
                    and crosses_zero(out["item1"][name]["ci"][k]):
                fl.append(a)
        k = "fsu_log_or.d"
        if not crosses_zero(out["item1"]["main"]["ci"][k]) and crosses_zero(out["item1"][name]["ci"][k]):
            fl.append("fsu_log_or")
        flips[name] = fl
    out["item1_flips_to_cross_zero"] = flips

    # ---------- 項目 2 ----------
    tab2 = []
    for (lab, ppl), rr in zip(cond20, allres):
        sc = A.score(rr, rr)["user"]
        ci, p = rr["ci"], rr["point"]
        age_hi = ci["age_diff"][1]
        solo_hi = None if ci["solo_diff"][0] is None else -ci["solo_diff"][0]
        tab2.append({"label": lab, "n": [p["n_overt"], p["n_covert"], p["n_both"]], "U": sc,
                     "age_diff_ci_hi": age_hi, "age_hi_ge3": age_hi is not None and age_hi >= 3,
                     "solo_cov_minus_ov": None if p["solo_diff"] is None else -p["solo_diff"],
                     "solo_cov_minus_ov_ci_hi": solo_hi,
                     "solo_hi_ge10": solo_hi is not None and solo_hi >= 0.10})
    assert tab2[0]["U"] == results["score"]["user"], (tab2[0]["U"], results["score"]["user"])
    print("assert OK: main の U1〜U6 の判定が results.json の score.user と一致")
    mainU = tab2[0]["U"]
    out["item2"] = {"rows": tab2,
                    "n_age_hi_ge3": sum(r["age_hi_ge3"] for r in tab2),
                    "n_solo_hi_ge10": sum(r["solo_hi_ge10"] for r in tab2),
                    "n_conditions": len(tab2),
                    "changed_vs_main": {u: [r["label"] for r in tab2[1:] if r["U"].get(u) != mainU.get(u)] for u in
                                        ("U1", "U2", "U3", "U4", "U5", "U6")},
                    "n_cond_any_change": len({r["label"] for r in tab2[1:] if r["U"] != mainU})}

    # ---------- 項目 3 ----------
    cov = [r for r in base if r["t"] == "covert_only"]
    ov = [r for r in base if r["t"] == "overt_only"]
    sub_ext = [r for r in ov if set(r["overt_sub"].split()) == {"extortion_only"}]
    sub_ran = [r for r in ov if "ransomware" in r["overt_sub"].split()]
    assert len(sub_ext) + len(sub_ran) == len(ov)
    out["item3"] = {}
    for name, sub in (("extortion_only", sub_ext), ("includes_ransomware", sub_ran)):
        ppl = [dict(r) for r in sub + cov]
        res = boot(ppl, extract_std)
        res["n"] = {"overt_sub": len(sub), "covert_only": len(cov), "n_events_overt_sub": len({r["event"] for r in sub}),
                    "n_events_all": res["n_events"]}
        out["item3"][name] = res
        print("item3", name, len(sub), flush=True)

    # ---------- 項目 4 ----------
    def src_cat(r):
        s = set(r["sources"].split())
        return {"doj_only": s == {"doj"}, "has_sanction": "sanction" in s, "has_nonus": "nonus" in s}

    period = lambda r: "to2020" if r["first_date"] < "2021-01-01" else "from2021"
    GN = ("overt_only", "covert_only", "both")
    cnt = {}
    for g in GN:
        cnt[g] = {}
        for pr in ("to2020", "from2021", "all"):
            cnt[g][pr] = {"total": 0, "doj_only": 0, "has_sanction": 0, "has_nonus": 0}
        for r in base:
            if r["t"] != g:
                continue
            for pr in (period(r), "all"):
                cnt[g][pr]["total"] += 1
                for k, v in src_cat(r).items():
                    cnt[g][pr][k] += int(v)
    perv = {}
    for pr, keep in (("to2020", lambda r: r["first_date"] < "2021-01-01"), ("from2021", lambda r: r["first_date"] >= "2021-01-01")):
        ppl = [dict(r, _ev=r["event"]) for r in base if keep(r)]
        c = A.compute(ppl)
        perv[pr] = {"n": [c["n_overt"], c["n_covert"], c["n_both"]],
                    "age_median": c["age_median"], "fsu_share": c["fsu_share"], "at_large_share": c["at_large_share"],
                    "invest_share": c["invest_share"]}
    out["item4"] = {"counts": cnt, "by_period": perv}

    # ---------- 項目 5 ----------
    def extract5(people):
        ev = defaultdict(list)
        for r in people:
            ev[r["_ev"]].append(r)
        S = {"A": [], "B": []}
        for rs in ev.values():
            ts = {r["t"] for r in rs}
            if ts & {"overt_only", "both"}:
                S["A"].append(rs[0]["event_size"])
            elif ts == {"covert_only"}:
                S["B"].append(rs[0]["event_size"])
        o = {}
        for k in "AB":
            o[k + "_mean"] = statistics.mean(S[k]) if S[k] else None
            o[k + "_median"] = statistics.median(S[k]) if S[k] else None
        o["d_mean"] = A.diff(o["A_mean"], o["B_mean"])
        o["d_median"] = A.diff(o["A_median"], o["B_median"])
        o["nA"], o["nB"] = len(S["A"]), len(S["B"])
        return o

    res5 = boot([dict(r) for r in base], extract5)
    out["item5"] = res5
    print("item5", res5["point"], flush=True)

    # ---------- 項目 6 ----------
    MAPK = {"at_large_diff": ("at_large_share", "未逮捕", lambda r: r["custody"] in A.DETAINED + ("at_large",)),
            "solo_diff": ("solo_share", "単独", lambda r: True),
            "solo_noacc_diff": ("solo_noacc_share", "単独（共犯がいると読める記載を使わない）", lambda r: True),
            "fsu_diff": ("fsu_share", "旧ソ連", lambda r: bool(r["sphere"])),
            "invest_diff": ("invest_share", "元手の印", lambda r: True),
            "extradition_diff": ("extradition_share", "条約のある国に住む", lambda r: r["extradition"] is not None)}
    cells = []
    for (lab, ppl), rr in zip(cond20, allres):
        for dk, (sk, nm, den) in MAPK.items():
            c = rr["ci"][dk]
            if c[0] is None or not (c[0] > 0 or c[1] < 0):
                continue
            sv = rr["point"][sk]
            zero = [g for g in ("overt_only", "covert_only") if sv[g] == 0]
            if not zero or len(zero) == 2:
                continue
            zg = zero[0]
            og = "covert_only" if zg == "overt_only" else "overt_only"
            pp = [dict(r, _ev=r["event"]) for r in ppl]
            d_pt = A.compute(pp)[dk]
            denom = lambda g: [r for r in pp if r["t"] == g and den(r)]
            evs = sorted({r["event"] for r in pp})
            ds = []
            for e in evs:
                q = [r for r in pp if r["event"] != e]
                v = A.compute(q)[dk]
                if v is not None:
                    ds.append(v)
            cells.append({"condition": lab, "metric": nm, "diff_key": dk, "zero_group": zg,
                          "diff_point": d_pt, "diff_ci": c[:2],
                          "n_zero_group": len(denom(zg)), "ev_zero_group": len({r["event"] for r in denom(zg)}),
                          "n_other_group": len(denom(og)), "ev_other_group": len({r["event"] for r in denom(og)}),
                          "other_value": sv[og], "loo_min": min(ds), "loo_max": max(ds), "n_loo": len(ds),
                          "loo_same_sign": all((x > 0) == (d_pt > 0) and x != 0 for x in ds)})
    out["item6"] = cells
    print("item6 cells", len(cells), flush=True)

    # ---------- 項目 7 ----------
    oc = [r for r in base if "other_covert" in r["covert_sub"].split()]
    tok = lambda col: Counter(s for r in oc for s in r[col].split())
    n_oc = len(oc)
    it7 = {"n_other_covert": n_oc, "n_other_covert_of_covert_any": sum(1 for r in base if r["t"] in ("covert_only", "both")),
           "n_other_covert_in_both": sum(1 for r in oc if r["t"] == "both"),
           "n_other_covert_only_token": sum(1 for r in oc if set(r["covert_sub"].split()) == {"other_covert"}),
           "roles": {k: v for k, v in tok("roles").most_common()},
           "motives": {k: v for k, v in tok("motives").most_common()},
           "state_link": {"1": sum(r["state_link"] for r in oc), "0": sum(1 - r["state_link"] for r in oc)}}
    out["item7"] = {"other_covert": it7}
    all_cov = {s for r in rows for s in r["covert_sub"].split()}
    keep_cov = {"card", "db_sale", "stealer", "access_broker", "market_admin"}
    drop = tuple(sorted(all_cov - keep_cov))
    rt = A.build(rows, drop_covert=drop)
    res7 = boot([dict(r) for r in rt], extract_std)
    res7["n"] = n_by_group(rt)
    res7["drop_covert"] = list(drop)
    out["item7"]["retyped"] = res7
    out["item7"]["main_cross"] = {"cross_from_overt": rp["cross_from_overt"], "cross_from_covert": rp["cross_from_covert"]}
    print("item7", res7["n"], flush=True)

    # ---------- 項目 8 ----------
    sc = results["score"]
    prob, cl = sc["claude_prob"], sc["claude"]
    brier = lambda d: statistics.mean((prob[k] - v) ** 2 for k, v in d.items() if v is not None)
    assert abs(brier(cl) - sc["brier"]) < 1e-12
    it8 = {"base": brier(cl), "outcomes_C6_C7_C12": {k: cl[k] for k in ("C6", "C7", "C12")}}
    for k in ("C6", "C7", "C12"):
        d = dict(cl)
        d[k] = 1 - d[k]
        it8["flip_" + k] = brier(d)
    d = dict(cl)
    for k in ("C6", "C7", "C12"):
        d[k] = 1 - d[k]
    it8["flip_all3"] = brier(d)
    out["item8"] = it8

    out["largest_both_event_excluded_index"] = "(event id は出さない)"
    json.dump(out, open(os.path.join(HERE, "p1.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(HERE, "p1.md"), "w", encoding="utf-8").write(report(out))
    print("done")


# ---------- 報告 ----------
def report(o):
    L = ["# 事後の集計（p1）", "",
         "**事後の集計。事前に決めた比較ではない。** 事前に決めた比較は overt_only 対 covert_only だけ。"
         "ここの集計は、恐喝の記録がある人の全体で見ると変わるか、採点が線の置き方で入れ替わるかを確かめるために、結果を見たあとに作った。",
         "",
         "- 区間は analysis.run() と同じ方式（事件を単位に復元抽出、B=2000、種 20261204、百分位 95%）。差は「前の群 − 後の群」。",
         "- 割合は %（小数 1 桁）、差は pt（割合の差）。比較の数が多く、多重性は補正していない。",
         "- 入力は r1/persons.csv・persons_doj.csv・results.json。氏名の列は読んでいない。", ""]

    # 1
    L += ["## 1. 対峙型の行為がある人（overt_only + both）対 隠密型だけの人", "",
          "対峙型 = overt_only と both をまとめた群。差は「対峙型の行為がある人 − 隠密型だけ」。", ""]
    names = {"main": "main（主な集計と同じ人の集合）",
             "excl_largest_both_event": "both が最も多い事件を除く",
             "doj_only": "米司法省の記録だけ（persons_doj.csv）"}
    for k, r in o["item1"].items():
        n = r["n"]
        og = n["orig"]
        L += [f"### {names[k]}", "",
              f"n: 対峙型の行為がある人 {n['overt_any']}（うち overt_only {og['overt_only']}、both {og['both']}）、"
              f"隠密型だけ {n['covert_only']}、事件 {n['n_events']} 件", "",
              "| 項目 | 対峙型の行為がある人 | 隠密型だけ | 差（95% 区間） |", "|---|---|---|---|"] + table_rows(r)
        L += ["", "事後の感度としての採点（同じ線、U1〜U5）: " + "、".join(f"{u} {v}" for u, v in sorted(r["score_U1_U5"].items())), ""]
    L += ["事前に決めた比較（overt_only 対 covert_only、main）の採点: " +
          "、".join(f"{u} {v}" for u, v in sorted(o["item1_prereg_U"].items())), "",
          "main で区間が 0 を外れていたのに、0 をまたぐようになる項目:",
          "- 最大の事件を除く: " + ("、".join(NAME[a] for a in o["item1_flips_to_cross_zero"]["excl_largest_both_event"]) or "なし"),
          "- 米司法省だけ: " + ("、".join(NAME[a] for a in o["item1_flips_to_cross_zero"]["doj_only"]) or "なし"), ""]

    # 2
    i2 = o["item2"]
    L += ["## 2. 20 条件 × U1〜U6 の判定", "",
          f"n = 条件ごとに人数を併記（対峙型だけ／隠密型だけ／両方）。判定は analysis.score() をそのまま呼んだ。main の判定は results.json の score.user と一致（assert 済み）。",
          "年齢の区間の上端が 3 歳以上、単独（隠密型 − 対峙型）の区間の上端が 10pt 以上の条件に印（○）。", "",
          "| 条件 | n（O／C／B） | U1 | U2 | U3 | U4 | U5 | U6 | 年齢差の上端 | 単独差（隠−対）の上端 |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in i2["rows"]:
        u = r["U"]
        L.append(f"| {r['label']} | {r['n'][0]}／{r['n'][1]}／{r['n'][2]} | " + " | ".join(u.get(k, "—") for k in ("U1", "U2", "U3", "U4", "U5", "U6")) +
                 f" | {fv('age', r['age_diff_ci_hi'])}{' ○' if r['age_hi_ge3'] else ''} | "
                 f"{fv('pct', r['solo_cov_minus_ov_ci_hi'])}{' ○' if r['solo_hi_ge10'] else ''} |")
    L += ["", f"- 年齢差の区間の上端が 3 歳以上の条件: {i2['n_age_hi_ge3']} / {i2['n_conditions']}（main を含む）",
          f"- 単独差（隠密型 − 対峙型）の区間の上端が 10pt 以上の条件: {i2['n_solo_hi_ge10']} / {i2['n_conditions']}（main を含む）",
          f"- main と判定が 1 つでも違う条件（main を除く 19 条件のうち）: {i2['n_cond_any_change']}",
          "- 判定が main と違う条件の内訳:"]
    for u, ls in i2["changed_vs_main"].items():
        L.append(f"  - {u}: " + (f"{len(ls)} 条件（" + "、".join(ls) + "）" if ls else "なし"))
    L.append("")

    # 3
    L += ["## 3. 恐喝だけの人 対 隠密型だけの人", "",
          "overt_only を overt_sub で分けた（extortion_only だけ、ransomware を含む）。それぞれを covert_only と比べる。差は「対峙型の部分群 − 隠密型だけ」。",
          "注意: extortion_only だけの群は 30 人・24 事件と小さく、条約のある国に住む割合（100%）と国家との関係（0%）は片方の群が端の値で、区間が [100, 100]・[0, 0] に潰れる。"
          "国籍の上位 3 か国の割合と HHI は、点推定が百分位の区間の外に出ている（事件を復元抽出すると集中度が上にずれるため）。この群には事件を抜く確認（項目 6）は付けていない。", ""]
    for k, nm in (("extortion_only", "extortion_only だけの overt_only"), ("includes_ransomware", "ransomware を含む overt_only")):
        r = o["item3"][k]
        n = r["n"]
        L += [f"### {nm}", "",
              f"n: {nm} {n['overt_sub']}（事件 {n['n_events_overt_sub']} 件）、隠密型だけ {n['covert_only']}、比較に使った事件 {n['n_events_all']} 件", "",
              "| 項目 | 対峙型の部分群 | 隠密型だけ | 差（95% 区間） |", "|---|---|---|---|"] + table_rows(r) + [""]

    # 4
    i4 = o["item4"]
    gname = {"overt_only": "overt_only", "covert_only": "covert_only", "both": "both"}
    L += ["## 4. 時期と出どころ", "",
          "最初の記録の年は first_date（2020 年まで／2021 年から）。出どころは sources 列。『制裁を含む』と『米国以外を含む』は重なる人がいる"
          "（sanction と nonus の両方を持つ人）ので、列の合計は人数に一致しない。", "",
          "| 群 | 時期 | n（人） | 米司法省だけ | 制裁を含む | 米国以外を含む |", "|---|---|---|---|---|---|"]
    for g in GN:
        for pr, pn in (("to2020", "2020 年まで"), ("from2021", "2021 年から"), ("all", "全体")):
            c = i4["counts"][g][pr]
            L.append(f"| {gname[g]} | {pn} | {c['total']} | {c['doj_only']} | {c['has_sanction']} | {c['has_nonus']} |")
    L += ["", "時期別の 3 群の値（点推定。n は群の人数）:", "",
          "| 時期 | 項目 | overt_only | covert_only | both |", "|---|---|---|---|---|"]
    for pr, pn in (("to2020", "2020 年まで"), ("from2021", "2021 年から")):
        v = i4["by_period"][pr]
        L.append(f"| {pn} | n（人） | {v['n'][0]} | {v['n'][1]} | {v['n'][2]} |")
        for a, nm, kind in (("age_median", "年齢の中央値", "age"), ("fsu_share", "旧ソ連", "pct"),
                            ("at_large_share", "未逮捕", "pct"), ("invest_share", "元手の印", "pct")):
            L.append(f"| {pn} | {nm} | {fv(kind, v[a]['overt_only'])} | {fv(kind, v[a]['covert_only'])} | {fv(kind, v[a]['both'])} |")
    L.append("")

    # 5
    r5 = o["item5"]
    p, c = r5["point"], r5["ci"]
    L += ["## 5. 事件の大きさ", "",
          "1 事件あたりの氏名のある人数（event_size。事件に含まれる人の列の値）。analysis.compute() の事件の大きさの出し方に合わせ、事件の人の event_size（最初の人の値）を事件 1 件につき 1 つ使う。"
          "A = 対峙型の行為がある人を 1 人でも含む事件、B = 隠密型だけの人だけの事件（事件はすべて A か B のどちらかに入る）。", "",
          f"n: A {p['nA']} 事件、B {p['nB']} 事件（事件 {r5['n_events']} 件）", "",
          "| 項目 | A | B | 差 A − B（95% 区間） |", "|---|---|---|---|",
          f"| 平均 | {fv('n2', p['A_mean'])} | {fv('n2', p['B_mean'])} | {fd('n2', p['d_mean'])} {fci('n2', c['d_mean'])} |",
          f"| 中央値 | {fv('n2', p['A_median'])} | {fv('n2', p['B_median'])} | {fd('n2', p['d_median'])} {fci('n2', c['d_median'])} |", ""]

    # 6
    L += ["## 6. 0 人の升", "",
          "results.json で区間が 0 を外れた差のうち、片方の群が 0% のもの。分母は、その項目の欠測を除いた人数。"
          "『事件を 1 つずつ抜く』は、その条件の人の集合から事件を 1 つずつ除いて差を再計算し、最小と最大を示す。", "",
          "| 条件 | 項目 | 0% の群 | 分母（0% の群：人／事件） | 分母（もう片方：人／事件） | もう片方の値 | 差（点・区間） | 事件を抜いた差の幅 | 符号は常に同じ |",
          "|---|---|---|---|---|---|---|---|---|"]
    for x in o["item6"]:
        k = [kk for kk in MAP_KIND if kk == x["diff_key"]][0]
        kind = "pct"
        L.append(f"| {x['condition']} | {x['metric']} | {x['zero_group']} | {x['n_zero_group']}／{x['ev_zero_group']} | "
                 f"{x['n_other_group']}／{x['ev_other_group']} | {fv(kind, x['other_value'])} | "
                 f"{fd(kind, x['diff_point'])} {fci(kind, x['diff_ci'], True)} | "
                 f"{fd(kind, x['loo_min'])} 〜 {fd(kind, x['loo_max'])}（{x['n_loo']} 事件） | {'はい' if x['loo_same_sign'] else 'いいえ'} |")
    if not o["item6"]:
        L.append("| （該当なし） | | | | | | | | |")
    L.append("")

    # 7
    i7 = o["item7"]
    oc = i7["other_covert"]
    L += ["## 7. 隠密型の中身", "", "### 7a. other_covert を持つ人（main の集合）", "",
          f"n = {oc['n_other_covert']} 人（隠密型の行為がある人 {oc['n_other_covert_of_covert_any']} 人のうち。うち both {oc['n_other_covert_in_both']} 人、"
          f"other_covert だけの人 {oc['n_other_covert_only_token']} 人）。役割・動機は複数付く人がいるので、人数は延べ。", "",
          "| 役割（roles） | 人数 | % |", "|---|---|---|"]
    n = oc["n_other_covert"]
    L += [f"| {k} | {v} | {100 * v / n:.1f}% |" for k, v in oc["roles"].items()]
    L += ["", "| 動機（motives） | 人数 | % |", "|---|---|---|"] + [f"| {k} | {v} | {100 * v / n:.1f}% |" for k, v in oc["motives"].items()]
    L += ["", "| 国家との関係（state_link） | 人数 | % |", "|---|---|---|",
          f"| あり | {oc['state_link']['1']} | {100 * oc['state_link']['1'] / n:.1f}% |",
          f"| なし | {oc['state_link']['0']} | {100 * oc['state_link']['0'] / n:.1f}% |", ""]
    r7 = i7["retyped"]
    n7 = r7["n"]
    L += ["### 7b. 隠密型を card・db_sale・stealer・access_broker・market_admin だけにした場合", "",
          "analysis.build(drop_covert=…) で型を付け直した（外した小区分: " + "、".join(r7["drop_covert"]) + "）。"
          "espionage・bank_trojan・other_covert（とスキミング）だけの隠密型の人は隠密型から外れる。その人に対峙型の行為があれば overt_only になる（retype() の規則どおり）。", "",
          f"n: overt_only {n7['overt_only']}、covert_only {n7['covert_only']}、both {n7['both']}（事件 {n7['n_events']} 件）", "",
          "| 項目 | overt_only | covert_only | 差（95% 区間） |", "|---|---|---|---|"] + table_rows(r7)
    p7, c7 = r7["point"], r7["ci"]
    m = i7["main_cross"]
    L += ["", "型またぎの割合（95% 区間）:", "",
          "| 割合 | この付け直し | main |", "|---|---|---|",
          f"| 対峙型の行為がある人のうち、隠密型の行為もある | {fv('pct', p7['cross_from_overt'])} {fci('pct', c7['cross_from_overt'])} | {fv('pct', m['cross_from_overt'])} |",
          f"| 隠密型の行為がある人のうち、対峙型の行為もある | {fv('pct', p7['cross_from_covert'])} {fci('pct', c7['cross_from_covert'])} | {fv('pct', m['cross_from_covert'])} |", ""]

    # 8
    i8 = o["item8"]
    L += ["## 8. Brier の幅", "",
          "results.json の score（C1〜C13、採点できた 13 件）で、C6・C7・C12 の結果（いずれも実際は 0）を入れ替えた場合。", "",
          "| 場合 | Brier |", "|---|---|",
          f"| 実際 | {i8['base']:.3f} |",
          f"| C6 だけ入れ替え | {i8['flip_C6']:.3f} |", f"| C7 だけ入れ替え | {i8['flip_C7']:.3f} |",
          f"| C12 だけ入れ替え | {i8['flip_C12']:.3f} |", f"| 3 本とも入れ替え | {i8['flip_all3']:.3f} |", ""]
    return "\n".join(L)


GN = ("overt_only", "covert_only", "both")
MAP_KIND = ("at_large_diff", "solo_diff", "solo_noacc_diff", "fsu_diff", "invest_diff", "extradition_diff")

if __name__ == "__main__":
    main()
