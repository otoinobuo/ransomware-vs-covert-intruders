#!/usr/bin/env python3
"""r2: 事後の比較（both 群と他の 2 群の差）。事前登録の集計を見たあとに決めた。
r1/analysis.py の build()・compute() をそのまま使う（main() は呼ばない）。区間は analysis.run() と同じ方式。
個人名（name, variants）は出力しない。"""
import json
import os
import random
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
R1 = os.path.join(os.path.dirname(HERE), "r1")
sys.path.insert(0, R1)
sys.dont_write_bytecode = True
import analysis as A  # noqa: E402

B, SEED = A.B, A.SEED
assert (B, SEED) == (2000, 20261204)
ATTRS = ["age_median", "fsu_share", "at_large_share", "solo_share", "top3", "hhi",
         "invest_share", "extradition_share", "state_share", "named_mean"]
GROUPS = ["overt_only", "covert_only", "both"]
DIFFS = {"both_minus_overt": "overt_only", "both_minus_covert": "covert_only"}


def pct(v):
    """analysis.run() と同じ百分位の取り方。使えた回数が B の半分に満たなければ区間なし。"""
    if len(v) >= B * 0.5:
        v = sorted(v)
        return [v[int(0.025 * (len(v) - 1))], v[int(0.975 * (len(v) - 1))]]
    return [None, None]


def analyse(people):
    for r in people:
        r["_ev"] = r["event"]
    point = A.compute(people)
    events = defaultdict(list)
    for r in people:
        events[r["event"]].append(r)
    keys = sorted(events)
    rng = random.Random(SEED)
    gd = {a: {g: [] for g in GROUPS} for a in ATTRS}
    dd = {a: {d: [] for d in DIFFS} for a in ATTRS}
    for _ in range(B):
        sample = []
        for n, e in enumerate(rng.choices(keys, k=len(keys))):
            for r in events[e]:
                q = dict(r)
                q["_ev"] = f"{e}#{n}"
                sample.append(q)
        res = A.compute(sample)
        for a in ATTRS:
            v = res[a]
            for g in GROUPS:
                if v[g] is not None:
                    gd[a][g].append(v[g])
            for d, o in DIFFS.items():
                if v["both"] is not None and v[o] is not None:
                    dd[a][d].append(v["both"] - v[o])
    out = {"n": {g: point["n_" + ("overt" if g == "overt_only" else "covert" if g == "covert_only" else "both")] for g in GROUPS},
           "n_events": len(keys), "group": {}, "diff": {}}
    for a in ATTRS:
        out["group"][a] = {g: {"point": point[a][g], "ci": pct(gd[a][g]), "n_boot": len(gd[a][g])} for g in GROUPS}
        out["diff"][a] = {}
        for d, o in DIFFS.items():
            p = None if point[a]["both"] is None or point[a][o] is None else point[a]["both"] - point[a][o]
            out["diff"][a][d] = {"point": p, "ci": pct(dd[a][d]), "n_boot": len(dd[a][d])}
    return out, point


def composition(base):
    bo = [r for r in base if r["t"] == "both"]
    ev = Counter(r["event"] for r in bo)
    big, bign = ev.most_common(1)[0]
    dist = Counter(ev.values())
    fmt = lambda c: dict(sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))
    grp = Counter(g for r in bo if r["event"] == big for g in r["groups"].split(";") if g)
    n = len(bo)
    return {
        "n_both": n, "n_events": len(ev), "largest_event_id": big,
        "largest_event_n": bign, "largest_event_share": bign / n,
        "people_per_event_distribution": {str(k): v for k, v in sorted(dist.items())},
        "sources": fmt(Counter("+".join(sorted(r["sources"].split())) for r in bo)),
        "overt_sub_x_covert_sub": fmt(Counter("+".join(sorted(r["overt_sub"].split())) + " x " +
                                                "+".join(sorted(r["covert_sub"].split())) for r in bo)),
        "state_link": fmt(Counter(str(r["state_link"]) for r in bo)),
        "direction": fmt(Counter(r["direction"] for r in bo)),
        "largest_event_groups_top5": [[g, c] for g, c in grp.most_common(5)],
        "largest_event_groups_n_people": bign,
    }


def main():
    rows = A.load(os.path.join(R1, "persons.csv"))
    base = A.build(rows)
    results = json.load(open(os.path.join(R1, "results.json"), encoding="utf-8"))
    rp = results["main"]["point"]
    big = Counter(r["event"] for r in base if r["t"] == "both").most_common(1)[0][0]
    conds = {"main": base,
             "excl_largest_event": A.build(rows, keep=lambda r: r["event"] != big),
             "doj_only": A.build(A.load(os.path.join(R1, "persons_doj.csv")))}
    out = {"label": "post hoc (computed after the preregistered results were seen)", "B": B, "seed": SEED,
           "conditions": {}}
    for name, people in conds.items():
        o, point = analyse(people)
        out["conditions"][name] = o
        if name == "main":
            for a in ATTRS:
                for g in GROUPS:
                    x, y = point[a][g], rp[a][g]
                    assert (x is None and y is None) or abs(x - y) < 1e-12, (a, g, x, y)
            assert o["n"] == {"overt_only": rp["n_overt"], "covert_only": rp["n_covert"], "both": rp["n_both"]}
            print("assert OK: main の群ごとの点推定 10 属性 x 3 群 + n が results.json と一致")
    out["largest_event_excluded"] = big
    out["composition"] = composition(base)
    json.dump(out, open(os.path.join(HERE, "posthoc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(HERE, "posthoc.md"), "w", encoding="utf-8").write(report(out))
    print("done")


def f(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def interval(c):
    return f"[{f(c[0])}, {f(c[1])}]"


def report(out):
    L = ["# 事後の分析: both 群と他の 2 群の差", "",
         "事後の分析。事前登録の集計を見たあとに決めた比較。事前登録した比較は overt_only と covert_only の差だけで、"
         "ここでの both − overt_only、both − covert_only は含まれない。",
         "",
         "比較の数: 属性 10 × 差 2 × 条件 3 = 60。区間の多重性は補正していない。",
         "区間は事件単位のブートストラップ（B=2000、種 20261204、百分位 95%）で、r1/analysis.py の run() と同じ方式。"
         "欠測で値が出ない回は除いて百分位を取り、使えた回数を n_boot に記す。",
         "割合は 0〜1 の小数、age_median は歳、named_mean は人数。", ""]
    names = {"main": "main（主な集計と同じ人の集合）",
             "excl_largest_event": f"excl_largest_event（both が最も多い事件 {out['largest_event_excluded']} を除く）",
             "doj_only": "doj_only（米司法省の記録だけ）"}
    for c, o in out["conditions"].items():
        n = o["n"]
        L += [f"## {names[c]}", "",
              f"人数: overt_only {n['overt_only']}、covert_only {n['covert_only']}、both {n['both']}（事件 {o['n_events']} 件）", "",
              "### 群ごとの値（95% 区間）", "",
              "| 属性 | overt_only | covert_only | both |", "|---|---|---|---|"]
        for a in ATTRS:
            g = o["group"][a]
            L.append(f"| {a} | " + " | ".join(f"{f(g[k]['point'])} {interval(g[k]['ci'])}" for k in GROUPS) + " |")
        L += ["", "### 差（95% 区間、使えた回数）", "",
              "| 属性 | both − overt_only | n_boot | both − covert_only | n_boot |", "|---|---|---|---|---|"]
        for a in ATTRS:
            d = o["diff"][a]
            x, y = d["both_minus_overt"], d["both_minus_covert"]
            L.append(f"| {a} | {f(x['point'])} {interval(x['ci'])} | {x['n_boot']} | "
                     f"{f(y['point'])} {interval(y['ci'])} | {y['n_boot']} |")
        L.append("")
    c = out["composition"]
    L += ["## both の人の内訳（main）", "",
          f"both は {c['n_both']} 人、{c['n_events']} 事件。最大の事件 {c['largest_event_id']} は {c['largest_event_n']} 人"
          f"（{c['largest_event_share']:.1%}）。", "",
          "事件ごとの人数の分布（人数: 事件数）: " + "、".join(f"{k}人: {v}件" for k, v in c["people_per_event_distribution"].items()), ""]
    for title, key in [("出どころ（sources）の組み合わせ", "sources"), ("overt_sub × covert_sub", "overt_sub_x_covert_sub"),
                       ("state_link", "state_link"), ("direction", "direction")]:
        L += [f"### {title}", "", "| 区分 | 人数 |", "|---|---|"] + [f"| {k} | {v} |" for k, v in c[key].items()] + [""]
    L += [f"### 最大の事件 {c['largest_event_id']} の groups 列（上位 5、{c['largest_event_groups_n_people']} 人中の人数）", "",
          "| 集団名 | 人数 |", "|---|---|"] + [f"| {g} | {n} |" for g, n in c["largest_event_groups_top5"]] + [""]
    return "\n".join(L)


if __name__ == "__main__":
    main()
