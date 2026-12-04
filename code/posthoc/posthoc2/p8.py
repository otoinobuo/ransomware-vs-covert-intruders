#!/usr/bin/env python3
"""r2/posthoc2/p8: 【事後の分析】型の線が説明する割合、無作為の線との比較、身柄の記載がない人の数え方、2 つ目のモデルでの再計算など（事前に決めた比較ではない）。

- 参照値の数字は写さない。persons.csv・mentions.jsonl・2 つ目のモデルの出力・p5.json から計算し、最後に参照値（別の計算で得た数字）と突き合わせる（p8.md の末尾）。
- 群と区間は p6 の S2・p7 と同じ（X 46・R 96・E 120・M 74・O 313。649 人、312 事件）。区間は事件単位のブートストラップ 2,000 回、種 20261204、百分位 95%、
  条件の全事件をまとめて引き直す。無作為の割り方は p7 T2 と同じ決まり（事件の順をかき混ぜ、1 つ目の群が実際の人数に届くまで詰める）。
- p5.py・p6.py・p7.py の関数を import して使う（読むだけ）。p1〜p7・r1/・prereg/ は変えない。個人名は出力しない（事件は番号）。標準ライブラリだけ。
出力: p8.json、p8.md"""
import json
import os
import random
import re
import statistics
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import accumulate, chain

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import p6 as P  # noqa: E402
import p7 as P7  # noqa: E402
import p5 as P5  # noqa: E402

A = P.A
ITEMS, K8 = P.ITEMS, P.K8
B, SEED = P.B, P.SEED
DET = A.DETAINED
NM = P.NAMES
ORD = P7.T3_ORDER  # 表の項目の並び: FSU・未逮捕・条約・自作・元手・年齢・単独・国家
S = P7.S
STAGES, STAGE_JA = P7.STAGES, P7.STAGE_JA
FN8 = {k: ITEMS[k][1] for k in ORD}
PAIRS6 = ["R_minus_X", "E_minus_O", "M_minus_O", "R_minus_M", "X_minus_O", "R_minus_E"]
DL = P7.DL
RN = 7  # 無作為の割り方の種


def pct(x, nd=1):
    return "—" if x is None else f"{100 * x:.{nd}f}"


def pcs(x, nd=1):
    return "—" if x is None else f"{100 * x:.{nd}f}%"


def ci_str(e, ci, nd=1):
    return "—" if e is None else f"{100 * e:.{nd}f} [{100 * ci[0]:.{nd}f}, {100 * ci[1]:.{nd}f}]"


def five(people):
    return P7.five(people)


# ======================================================================
# ばらつきの割合（群間平方和 ÷ 全体平方和）。群は 2 つ以上でもよい
# ======================================================================
def eta_events(uni, groupfn, ng, fns):
    ev = defaultdict(list)
    for r in uni:
        ev[r["event"]].append(r)
    keys = sorted(ev)
    names = list(fns)
    vec = {}
    for e in keys:
        v = []
        for k in names:
            fn = fns[k]
            ss = 0
            n = [0] * ng
            s = [0] * ng
            for r in ev[e]:
                x = fn(r)
                if x is None:
                    continue
                g = groupfn(r)
                n[g] += 1
                s[g] += x
                ss += x * x
            v.append(ss)
            for g in range(ng):
                v += [n[g], s[g]]
        vec[e] = v
    return keys, vec, names


def eta_of(tot, names, ng):
    out = {}
    w = 1 + 2 * ng
    for i, k in enumerate(names):
        t = tot[i * w:(i + 1) * w]
        ss, ns, sm = t[0], t[1::2], t[2::2]
        ne = [(n, s) for n, s in zip(ns, sm) if n > 0]
        if len(ne) < 2:
            out[k] = None
            continue
        N = sum(n for n, _ in ne)
        Ssum = sum(s for _, s in ne)
        sst = ss - Ssum * Ssum / N
        if sst <= 1e-12:
            out[k] = None
            continue
        out[k] = (sum(s * s / n for n, s in ne) - Ssum * Ssum / N) / sst
    return out


def eta_run(uni, groupfn, ng, fns, boot=True):
    keys, vec, names = eta_events(uni, groupfn, ng, fns)
    point = eta_of(list(map(sum, zip(*[vec[e] for e in keys]))), names, ng)
    res = {"eta2": point, "n_events": len(keys), "n_people": len(uni)}
    if not boot:
        return res
    rng = random.Random(SEED)
    draws = {k: [] for k in names}
    for _ in range(B):
        rows = [vec[e] for e in rng.choices(keys, k=len(keys))]
        et = eta_of(list(map(sum, zip(*rows))), names, ng)
        for k, v in et.items():
            if v is not None:
                draws[k].append(v)
    res["ci"] = {k: P.pct_ci(draws[k]) for k in names}
    return res


def two(flag):
    return lambda r: 1 if flag(r) else 0


# ======================================================================
# 無作為の割り方（事件を単位に）
# ======================================================================
class Ev:
    def __init__(self, ppl):
        ev = defaultdict(list)
        for r in ppl:
            ev[r["event"]].append(r)
        self.ids = list(ev)  # 初めに出てきた順（p7 T2 と同じ並び）
        self.sz = [len(ev[e]) for e in self.ids]
        self.rows, self.ages = [], []
        for e in self.ids:
            v = []
            for k in K8:
                fn = ITEMS[k][1]
                n = s = ss = 0
                for r in ev[e]:
                    x = fn(r)
                    if x is None:
                        continue
                    n += 1
                    s += x
                    ss += x * x
                v += [n, s, ss]
            self.rows.append(v)
            self.ages.append([r["age"] for r in ev[e] if r["age"] is not None])
        self.tot = list(map(sum, zip(*self.rows)))
        self.N = sum(self.sz)
        self.ne = len(self.ids)
        self.pos = {e: i for i, e in enumerate(self.ids)}

    def stats(self, g1ev, g2ev, want, size_tot=None):
        rows = self.rows
        g1 = list(map(sum, zip(*[rows[i] for i in g1ev]))) if g1ev else [0] * len(self.tot)
        g2 = [t - a for t, a in zip(self.tot, g1)]
        need_age = 0 in want
        if need_age:
            a1 = list(chain.from_iterable(self.ages[i] for i in g1ev))
            a2 = list(chain.from_iterable(self.ages[i] for i in g2ev))
        d, e = [], []
        for i in want:
            n1, s1, ss1 = g1[3 * i:3 * i + 3]
            n2, s2, ss2 = g2[3 * i:3 * i + 3]
            if n1 == 0 or n2 == 0:
                d.append(None)
                e.append(None)
                continue
            if i == 0:
                d.append(statistics.median(a1) - statistics.median(a2))
            else:
                d.append(s1 / n1 - s2 / n2)
            N = n1 + n2
            Ssum = s1 + s2
            sst = ss1 + ss2 - Ssum * Ssum / N
            e.append(None if sst <= 1e-12 else (s1 * s1 / n1 + s2 * s2 / n2 - Ssum * Ssum / N) / sst)
        return d, e


def run_null(ev, n1, n2, ndraws, rule, want, seed=RN, big=None, tol=3):
    """rule: first = 1 つ目の群から詰める（Table B19 の決まり）、second = 2 つ目の群から詰める、indep = 事件ごとに独立に振り 1 つ目が n1±tol の回だけ使う。
    戻り値: 項目ごとの差と ばらつきの割合の列（1 回ごと。値が決まらない回は None）。indep は ndraws を「使う回」の数として、それに届くまで振る。"""
    rng = random.Random(seed)
    sz, ne = ev.sz, ev.ne
    order = list(range(ne))
    nm = [K8[i] for i in want]
    D = {k: [] for k in nm}
    Et = {k: [] for k in nm}
    size1, bigin = [], []
    bigi = ev.pos[big] if big is not None else None
    draws = 0
    if rule == "indep":
        p = n1 / (n1 + n2)
        rnd = rng.random
        maxd = 6_000_000
        while len(size1) < ndraws and draws < maxd:
            draws += 1
            g1ev = [i for i in range(ne) if rnd() < p]
            sd = sum(sz[i] for i in g1ev)
            if abs(sd - n1) > tol:
                continue
            if 0 in want:
                m = set(g1ev)
                g2ev = [i for i in range(ne) if i not in m]
            else:
                g2ev = None
            d, e = ev.stats(g1ev, g2ev, want)
            for k, x, y in zip(nm, d, e):
                D[k].append(x)
                Et[k].append(y)
            size1.append(sd)
            if bigi is not None:
                bigin.append(bigi in g1ev)
        return {"d": D, "eta": Et, "size1": size1, "bigin": bigin, "draws": draws, "used": len(size1)}
    for _ in range(ndraws):
        rng.shuffle(order)
        cum = list(accumulate(sz[i] for i in order))
        if rule == "first":
            k = bisect_left(cum, n1) + 1
            g1ev, g2ev = order[:k], order[k:]
            sd = cum[k - 1]
        else:
            k = bisect_left(cum, n2) + 1
            g2ev, g1ev = order[:k], order[k:]
            sd = ev.N - cum[k - 1]
        d, e = ev.stats(g1ev, g2ev, want)
        for kk, x, y in zip(nm, d, e):
            D[kk].append(x)
            Et[kk].append(y)
        size1.append(sd)
        if bigi is not None:
            bigin.append(order.index(bigi) < k)
    return {"d": D, "eta": Et, "size1": size1, "bigin": bigin, "draws": ndraws, "used": ndraws}


def share_ge(lst, thr, n=None):
    v = [abs(x) for x in (lst[:n] if n else lst) if x is not None]
    return sum(x >= abs(thr) - 1e-12 for x in v) / len(v) if v else None


def share_ge_eta(lst, thr):
    v = [x for x in lst if x is not None]
    return sum(x >= thr - 1e-12 for x in v) / len(v) if v else None


def q_eta(lst, q):
    v = sorted(x for x in lst if x is not None)
    return v[int(q * (len(v) - 1))]


def med_abs(lst):
    v = sorted(abs(x) for x in lst if x is not None)
    return statistics.median(v)


# ======================================================================
# 2 つ目のモデルの属性（p5.py と同じ組み直し）
# ======================================================================
def second_people(base):
    inputs = {}
    for line in open(os.path.join(P5.ATTR, "input.jsonl"), encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            inputs[r["rid"]] = {"names": r["names"], "source": r["source"]}
    out_path = os.path.join(P5.ATTR, "out.jsonl")
    second, _ = P5.read_second(out_path, inputs)
    mentions = [json.loads(l) for l in open(os.path.join(P5.R1, "mentions.jsonl"), encoding="utf-8") if l.strip()]
    treaties = P5.load_treaties()
    by_pid = defaultdict(list)
    for m in mentions:
        by_pid[m["pid"]].append(m)
    res = []
    for r in base:
        ins = [m for m in by_pid[r["pid"]] if m["scope"] == "in"]
        assert ins and all(m["rid"] in second and m["name"] in second[m["rid"]] for m in ins)
        nr = P5.rebuild(by_pid[r["pid"]], lambda m: second[m["rid"]][m["name"]], treaties)
        q = dict(r)
        q.update({"age": nr["age"], "nats": nr["nats"], "nationality": nr["nationality"], "residence": nr["residence"], "sphere": nr["sphere"],
                  "custody": nr["custody"], "solo": nr["solo"], "state_link": nr["state_link"], "own_malware": nr["own_malware"], "bought": nr["bought"],
                  "exploited_vuln": nr["exploited_vuln"], "researched_target": nr["researched_target"], "invest_any": nr["invest_any"],
                  "extradition": nr["extradition"]})
        res.append(q)
    # p5.json の 5 群の値と合うことを確かめる
    p5 = json.load(open(os.path.join(HERE, "p5.json"), encoding="utf-8"))["five_groups"]["second"]["groups"]
    G = five(res)
    n = 0
    for g in "XREMO":
        v = P.agg_vals(G[g])
        for k in K8:
            a, b = v[k], p5[g]["point"][k]
            assert (a is None and b is None) or abs(a - b) < 1e-9, (g, k, a, b)
            n += 1
    return res, n


# ======================================================================
# V1 型の線を無作為の線と比べる
# ======================================================================
def between_type(base):
    G = five(base)
    OV, C = G["X"] + G["R"], G["C"]
    assert len(OV) == 142 and len(C) == 507
    v1, v2 = P.agg_vals(OV), P.agg_vals(C)
    res = P.run_boot({"overt_any": OV, "C": C}, [("overt_minus_covert", "overt_any", "C", None)], people=base)
    return {k: v1[k] - v2[k] for k in K8}, res


def v1(base, typeline_eta, btw):
    ev = Ev(base)
    want = list(range(8))
    out = {"n_draws": 40000, "seed": RN}
    run = run_null(ev, 142, 507, 40000, "first", want)
    assert min(run["size1"]) >= 142
    items = {}
    for k in ORD:
        items[k] = {"between_type": btw[k], "p_ge_between_type": share_ge(run["d"][k], btw[k]), "null_abs_median": med_abs(run["d"][k]),
                    "eta_type_line": typeline_eta[k], "eta_null_median": statistics.median([x for x in run["eta"][k] if x is not None]),
                    "eta_null_p975": q_eta(run["eta"][k], 0.975), "p_eta_ge_type_line": share_ge_eta(run["eta"][k], typeline_eta[k]),
                    "n_valid": sum(x is not None for x in run["d"][k])}
    out["items"] = items
    out["size1_min_max"] = [min(run["size1"]), max(run["size1"])]
    return out


# ======================================================================
# V2 無作為の割り方をやり直す
# ======================================================================
def v2(base, t1res, btw, p7json):
    G = five(base)
    scen = {
        "overt_R_vs_X": (G["X"] + G["R"], 96, 46, "R", "X", "R_minus_X"),
        "covert_E_vs_O": (G["E"] + G["O"], 120, 313, "E", "O", "E_minus_O"),
        "covert_M_vs_O": (G["M"] + G["O"], 74, 313, "M", "O", "M_minus_O"),
    }
    out = {"n_draws": 100000, "seed": RN}
    want = list(range(8))
    for nm, (ppl, n1, n2, ga, gb, comp) in scen.items():
        ids = {id(r) for r in ppl}
        ppl = [r for r in base if id(r) in ids]  # p7 T2 と同じ並び
        ev = Ev(ppl)
        big = Counter(r["event"] for r in ppl).most_common(1)[0][0]
        run = run_null(ev, n1, n2, 100000, "first", want, big=big)
        d = {"n_people": len(ppl), "sizes": [n1, n2], "n_events": ev.ne, "items": {}}
        for k in ORD:
            act = t1res["res"]["diffs"][comp][k]["point"]
            ref = p7json["T2"][nm]["items"][k]
            # 最初の 4,000 回は p7 T2 と同じ並びのはず（同じ種・同じ順）
            first4k = share_ge(run["d"][k], act, 4000)
            assert abs(first4k - ref["p_ge_actual"]) < 1e-12, (nm, k, first4k, ref["p_ge_actual"])
            d["items"][k] = {"actual": act, "p_ge_actual": share_ge(run["d"][k], act), "p_ge_between_type": share_ge(run["d"][k], btw[k]),
                             "null_abs_median": med_abs(run["d"][k]), "p_ge_actual_first4000_equals_p7": True}
        s1 = run["size1"]
        d["size1_min"], d["size1_max"] = min(s1), max(s1)
        d["size1_exact_share"] = sum(x == n1 for x in s1) / len(s1)
        d["size2_min"], d["size2_max"] = ev.N - max(s1), ev.N - min(s1)
        d["big_event"] = {"people": Counter(r["event"] for r in ppl)[big], "in_first_share": sum(run["bigin"]) / len(run["bigin"]), "people_ratio": n1 / (n1 + n2)}
        d["size2_lt40_share"] = sum((ev.N - x) < 40 for x in s1) / len(s1) if nm == "overt_R_vs_X" else None
        out[nm] = d
    # 確かめ (i)(ii)
    chk = {}
    chk_items = {"overt_R_vs_X": ["fsu", "at_large", "own_malware", "extradition"], "covert_M_vs_O": ["fsu"]}
    for nm in chk_items:
        ppl, n1, n2, ga, gb, comp = scen[nm]
        ids = {id(r) for r in ppl}
        ppl = [r for r in base if id(r) in ids]
        ev = Ev(ppl)
        want = sorted({K8.index(k) for k in chk_items[nm]})
        c = {"rules": {}}
        for rule in ("first", "second", "indep"):
            run = run_null(ev, n1, n2, 100000, rule, want)
            r_ = {"draws": run["draws"], "used": run["used"], "items": {}}
            if rule == "indep":
                r_["accept_rate"] = run["used"] / run["draws"]
                r_["size1_min_max"] = [min(run["size1"]), max(run["size1"])]
            else:
                r_["size1_min_max"] = [min(run["size1"]), max(run["size1"])]
            for k in chk_items[nm]:
                act = t1res["res"]["diffs"][comp][k]["point"]
                r_["items"][k] = {"p_ge_actual": share_ge(run["d"][k], act), "p_ge_between_type": share_ge(run["d"][k], btw[k]), "k_ge_actual": sum(abs(x) >= abs(act) - 1e-12 for x in run["d"][k] if x is not None)}
            c["rules"][rule] = r_
        chk[nm] = c
    out["rule_check"] = chk
    return out


# ======================================================================
# V3・V4 線とばらつき
# ======================================================================
def lines_defs(base):
    G = five(base)
    Rs, Ms = {id(r) for r in G["R"]}, {id(r) for r in G["M"]}
    out = []
    for key, label, flagf, unif in P7.T3_LINES:
        out.append((key, label, flagf if flagf else (lambda r, Rs=Rs, Ms=Ms: id(r) in Rs or id(r) in Ms), unif))
    return out


def fill_fns(flag):
    obs = ITEMS["at_large"][1]
    al = lambda r: 1 if r["custody"] == "at_large" else (0 if r["custody"] in DET else 1)
    held = lambda r: 1 if r["custody"] == "at_large" else 0
    return {"obs": obs, "fill_al": al, "fill_held": held}, {"yes_al_no_held": lambda r: al(r) if flag(r) else held(r),
                                                            "yes_held_no_al": lambda r: held(r) if flag(r) else al(r)}


def solve_ols_r2(ys, xs):
    k = len(xs[0])
    n = len(ys)
    XtX = [[sum(x[i] * x[j] for x in xs) for j in range(k)] for i in range(k)]
    Xty = [sum(x[i] * y for x, y in zip(xs, ys)) for i in range(k)]
    M = [row[:] + [Xty[i]] for i, row in enumerate(XtX)]
    for c in range(k):
        p = max(range(c, k), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(k):
            if r != c:
                f = M[r][c] / M[c][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    beta = [M[i][k] / M[i][i] for i in range(k)]
    my = sum(ys) / n
    sst = sum((y - my) ** 2 for y in ys)
    sse = sum((y - sum(b * x for b, x in zip(beta, xs_)) ) ** 2 for y, xs_ in zip(ys, xs))
    return 1 - sse / sst


def v3(base, sec, p7json):
    LD = lines_defs(base)
    out = {}
    # 3a 線ごとの分母
    den = {}
    for key, label, flag, unif in LD:
        uni = [r for r in base if unif(r)]
        yes = [r for r in uni if flag(r)]
        no = [r for r in uni if not flag(r)]
        den[key] = {"label": label, "n_yes": len(yes), "n_no": len(no),
                    "at_large_known": [sum(ITEMS["at_large"][1](r) is not None for r in yes), sum(ITEMS["at_large"][1](r) is not None for r in no)],
                    "extradition_known": [sum(r["extradition"] is not None for r in yes), sum(r["extradition"] is not None for r in no)]}
    out["den"] = den
    # 3b 欠けの扱い（線 a・e・f）
    fills = {}
    for key, label, flag, unif in LD:
        if key not in "aef":
            continue
        uni = [r for r in base if unif(r)]
        obs_fns, opp = fill_fns(flag)
        r_ = eta_run(uni, two(flag), 2, obs_fns)
        o_ = eta_run(uni, two(flag), 2, opp, boot=False)
        # p7 T3 の同じ線の未逮捕と同じになるはず
        ref = p7json["T3"]["lines"][key]
        assert abs(r_["eta2"]["obs"] - ref["eta2"]["at_large"]) < 1e-9 and all(abs(a - b) < 1e-9 for a, b in zip(r_["ci"]["obs"], ref["ci"]["at_large"])), key
        fills[key] = {"label": label, "obs": [r_["eta2"]["obs"], r_["ci"]["obs"]], "all_at_large": [r_["eta2"]["fill_al"], r_["ci"]["fill_al"]],
                      "all_held": [r_["eta2"]["fill_held"], r_["ci"]["fill_held"]],
                      "opposite": sorted([o_["eta2"]["yes_al_no_held"], o_["eta2"]["yes_held_no_al"]]), "opposite_each": o_["eta2"]}
    out["fills"] = fills
    # 3c 2 つ目のモデルの属性（線 a・e・f × 未逮捕・条約）
    sm = {}
    fns2 = {"at_large": FN8["at_large"], "extradition": FN8["extradition"]}
    for key, label, flag, unif in LD:
        if key not in "aef":
            continue
        uni = [r for r in sec if unif(r)]
        flag2 = (lambda r: bool(r["state_link"])) if key == "e" else flag
        r_ = eta_run(uni, two(flag2), 2, fns2)
        sm[key] = {"label": label, "eta2": r_["eta2"], "ci": r_["ci"],
                   "at_large_known": sum(ITEMS["at_large"][1](r) is not None for r in uni), "state_link_count": sum(bool(r["state_link"]) for r in uni)}
    out["second_model"] = sm
    # 3d (e) と (f) を合わせた 4 つの組
    ef = {key: flag for key, label, flag, unif in LD if key in "ef"}
    g4 = lambda r: 2 * (1 if ef["e"](r) else 0) + (1 if ef["f"](r) else 0)
    r4 = eta_run(base, g4, 4, {"at_large": FN8["at_large"]})
    known = [r for r in base if FN8["at_large"](r) is not None]
    ys = [FN8["at_large"](r) for r in known]
    xs = [[1, 1 if ef["e"](r) else 0, 1 if ef["f"](r) else 0] for r in known]
    cells = Counter(g4(r) for r in known)
    out["four_cell"] = {"eta2": r4["eta2"]["at_large"], "ci": r4["ci"]["at_large"], "additive_r2": solve_ols_r2(ys, xs), "n_known": len(known),
                        "cell_known_counts": {f"state{c // 2}_doj_only{c % 2}": cells[c] for c in range(4)}}
    # 3e 表にない 2 本の線
    ex = {}
    sentenced = lambda r: r["stage"] == "sentenced"
    r_ = eta_run(base, two(sentenced), 2, {"at_large": FN8["at_large"]}, boot=False)
    ex["sentenced_x_at_large"] = r_["eta2"]["at_large"]
    fsu = lambda r: r["sphere"] == "fsu"
    r_ = eta_run([r for r in base if r["sphere"]], two(fsu), 2, {"extradition": FN8["extradition"]})  # 旧ソ連かどうかが決まる 635 人
    ex["fsu_x_extradition"] = [r_["eta2"]["extradition"], r_["ci"]["extradition"]]
    out["extra_lines"] = ex
    return out


def v4(base, doj, sec, typeline_by_cond=None):
    LD = lines_defs(base)
    flag = [f for k, lab, f, u in LD if k == "a"][0]
    big = Counter(r["event"] for r in base if r["t"] == "both").most_common(1)[0][0]
    conds = {"main": base, "excl_largest_both_event": [r for r in base if r["event"] != big], "doj_only": doj,
             "doj_only_535": [r for r in base if S(r) == {"doj"}], "second_model": sec}
    out = {"largest_both_event": big, "conds": {}}
    for cn, ppl in conds.items():
        r_ = eta_run(ppl, two(flag), 2, FN8)
        vals = [r_["eta2"][k] for k in ORD]
        out["conds"][cn] = {"n_people": len(ppl), "n_events": r_["n_events"], "eta2": r_["eta2"], "ci": r_["ci"], "min": min(vals), "max": max(vals),
                            "n_yes": sum(1 for r in ppl if flag(r))}
    return out


# ======================================================================
# V5 M の中身と O
# ======================================================================
def v5(base):
    G = five(base)
    M, O = G["M"], G["O"]
    SB = {"stealer", "bank_trojan"}
    bank = [r for r in M if P.sub(r, "covert_sub") & SB == {"bank_trojan"}]
    stl = [r for r in M if P.sub(r, "covert_sub") & SB == {"stealer"}]
    both = [r for r in M if P.sub(r, "covert_sub") & SB == SB]
    assert (len(bank), len(stl), len(both)) == (29, 43, 2)
    res = P.run_boot({"bank_only": bank, "stealer_only": stl, "O": O}, [("bank_minus_O", "bank_only", "O", None), ("stealer_minus_O", "stealer_only", "O", None)], people=base)
    ec = Counter(r["event"] for r in bank)
    fsu_both = [FN8["fsu"](r) for r in both if FN8["fsu"](r) is not None]
    return {"res": res, "bank_events": len(ec), "bank_top2": ec.most_common(2), "bank_top2_sum": sum(n for _, n in ec.most_common(2)),
            "both": {"n": len(both), "fsu_num": sum(fsu_both), "fsu_den": len(fsu_both)}}


# ======================================================================
# V6 隠密型の下位区分ごとの FSU
# ======================================================================
def parse_b16():
    path = os.path.join(os.path.dirname(os.path.dirname(HERE)), "r2", "release", "report", "report_en.md")
    pct_rows, den_rows = {}, {}
    for line in open(path, encoding="utf-8"):
        if not line.startswith("|") or "| covert-only individuals |" not in line:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if "%" in line:
            m = re.match(r"([\d.]+)%", cells[4])
            pct_rows[cells[0]] = (float(m.group(1)), cells[2])
        else:
            den_rows[cells[0]] = int(cells[3])
    return pct_rows, den_rows


def v6(base):
    C = five(base)["C"]
    pr, dr = parse_b16()
    rows = []
    for s in P.COVERT_SUBS:
        v = [r for r in C if s in P.sub(r, "covert_sub")]
        xs = [FN8["fsu"](r) for r in v if FN8["fsu"](r) is not None]
        row = {"subtype": s, "n_people": len(v), "n_events": len({r["event"] for r in v}), "num": sum(xs), "den": len(xs), "share": sum(xs) / len(xs)}
        assert s in pr and s in dr, s
        assert abs(round(100 * row["share"], 1) - pr[s][0]) < 1e-9 and row["den"] == dr[s], (s, row, pr[s], dr[s])
        assert pr[s][1].split()[0] == str(row["n_people"]), (s, pr[s])
        rows.append(row)
    big = [x for x in rows if x["subtype"] != "skimming"]
    lo = min(big, key=lambda x: x["share"])
    hi = max(big, key=lambda x: x["share"])
    return {"rows": rows, "assert_vs_B16": "各 9 行の FSU の割合・分母・人数が report_en.md の Table B15（covert-only の行）と一致", "min_excl_skimming": lo, "max_excl_skimming": hi}


# ======================================================================
# V7 国家との関係がある 153 人、記録が米司法省だけでない 114 人
# ======================================================================
def v7(base):
    G = five(base)
    out = {}
    sets = {"state_link": [r for r in base if r["state_link"]], "not_doj_only": [r for r in base if S(r) != {"doj"}], "no_state_link": [r for r in base if not r["state_link"]]}
    for nm, v in sets.items():
        ids = {id(r) for r in v}
        by = {}
        for g in "XREMO":
            m = [r for r in G[g] if id(r) in ids]
            by[g] = {"n": len(m), "custody_known": sum(r["custody"] in P.KNOWN_CUST for r in m), "at_large": sum(r["custody"] == "at_large" for r in m),
                     "wanted": sum(r["stage"] == "wanted" for r in m)}
        known = [r for r in v if r["custody"] in P.KNOWN_CUST]
        ev = Counter(r["event"] for r in known)
        out[nm] = {"n": len(v), "by_group": by, "custody_known": len(known), "at_large": sum(r["custody"] == "at_large" for r in v),
                   "known_share": len(known) / len(v), "wanted": sum(r["stage"] == "wanted" for r in v), "known_events": len(ev),
                   "known_top4_events": ev.most_common(4), "known_top4_sum": sum(n for _, n in ev.most_common(4)),
                   "known_by_stage": {STAGE_JA[s]: sum(r["stage"] == s for r in known) for s in STAGES}}
    return out


# ======================================================================
# V8 属性の再判定で変わる升（8 項目）
# ======================================================================
def v8(t1res):
    p5 = json.load(open(os.path.join(HERE, "p5.json"), encoding="utf-8"))["five_groups"]
    fg = p5
    flips, ncell = [], 0
    for comp in PAIRS6:
        for item in K8:
            a, b = fg["first_same_people"]["diffs"][comp][item], fg["second"]["diffs"][comp][item]
            ncell += 1
            # 1 次の値は p7 T1 と同じ
            c = t1res["res"]["diffs"][comp][item]
            assert abs(a["point"] - c["point"]) < 1e-9 and all(abs(x - y) < 1e-9 for x, y in zip(a["ci"], c["ci"])), (comp, item)
            if P7.excl0(a["ci"]) != P7.excl0(b["ci"]):
                flips.append({"comparison": comp, "item": item, "first": [a["point"]] + list(a["ci"]), "second": [b["point"]] + list(b["ci"]),
                              "first_excludes_zero": P7.excl0(a["ci"]), "second_excludes_zero": P7.excl0(b["ci"]), "in_six_item_table": item in P7.T10_G_ITEMS})
    return {"flips": flips, "n_flips": len(flips), "n_cells": ncell, "n_flips_six_items": sum(f["in_six_item_table"] for f in flips),
            "n_flips_new_items": sum(not f["in_six_item_table"] for f in flips),
            "n_flips_new_items_not_in_B15c": sum((not f["in_six_item_table"]) and f["comparison"] != "R_minus_X" for f in flips)}


# ======================================================================
# V9 Table 4a の R − O
# ======================================================================
def v9(t1res):
    d = t1res["res"]["diffs"]["R_minus_O"]
    ex = {k: P7.excl0(d[k]["ci"]) for k in K8}
    return {"per_item": {k: {"point": d[k]["point"], "ci": d[k]["ci"], "excludes_zero": ex[k]} for k in K8}, "n_excl_8": sum(ex.values()),
            "n_excl_7_without_solo": sum(v for k, v in ex.items() if k != "solo"), "items_excl_7": [k for k, v in ex.items() if v and k != "solo"]}


# ======================================================================
# 参照値との突き合わせ
# ======================================================================
def ptol(p_pct, n_rev, n_mine):
    p = max(min(p_pct / 100, 0.999), 0.00005)
    return 3 * 100 * (p * (1 - p) * (1 / n_rev + 1 / n_mine)) ** 0.5 + 0.001


def compare(T):
    rows = []

    def add(item, what, rv, mv, kind="num", tol=0.051, alt=None, note=""):
        rows.append({"item": item, "what": what, "ref": rv, "mine": mv, "kind": kind, "tol": tol, "alt": alt, "alt_note": note})

    def num(k, v):
        return P7.num(k, v)

    v1_, v2_, v3_, v4_, v5_, v6_, v7_, v8_, v9_ = (T[k] for k in ("V1", "V2", "V3", "V4", "V5", "V6", "V7", "V8", "V9"))
    # ---- 無作為の線（割合）
    for k, p in (("fsu", 9.8), ("at_large", 19.4), ("extradition", 13.4), ("invest_any", 0.58), ("own_malware", 0.30), ("state_link", 92.5)):
        add("無作為の線", f"649 人を 142／507 に割った場合の割合 {NM[k]}（%）", p, 100 * v1_["items"][k]["p_ge_between_type"], "num", ptol(p, 40000, 40000))
    for k, p in (("fsu", 49.0), ("at_large", 59.8), ("extradition", 49.8), ("invest_any", 13.9), ("own_malware", 39.7), ("state_link", 94.5)):
        add("無作為の線", f"Table B19(a) の 3 列目 {NM[k]}（%。参照値の計算は 4,000 回、ここは 100,000 回）", p, 100 * v2_["overt_R_vs_X"]["items"][k]["p_ge_between_type"], "num", ptol(p, 4000, 100000))
    for k, v in (("invest_any", [20.8, 5.7, 32.7]), ("own_malware", [18.1, 2.0, 31.6])):
        d = T["_btw_res"]["diffs"]["overt_minus_covert"][k]
        add("無作為の線", f"Table 3 の型の間の差 {NM[k]}", v, [100 * d["point"], 100 * d["ci"][0], 100 * d["ci"][1]], "list")
    # ---- 無作為の線（説明する割合）
    eta_med = [100 * v1_["items"][k]["eta_null_median"] for k in ORD]
    eta_p975 = [100 * v1_["items"][k]["eta_null_p975"] for k in ORD]
    add("無作為の線", "無作為の線が説明する割合の中央値の最小と最大（%。参照値の計算は 4,000 回、ここは 40,000 回）", [0.1, 0.7], [min(eta_med), max(eta_med)], "list", 0.15)
    add("無作為の線", "無作為の線が説明する割合の 97.5 百分位の最小と最大（%）", [1.2, 6.9], [min(eta_p975), max(eta_p975)], "list", 0.6)
    for k, p in (("fsu", 10), ("at_large", 18), ("extradition", 13), ("invest_any", 0.7), ("own_malware", 0.4)):
        add("無作為の線", f"型の線以上になる無作為の線の割合 {NM[k]}（%）", p, 100 * v1_["items"][k]["p_eta_ge_type_line"], "num", ptol(p, 4000, 40000))
    for k, p in (("fsu", 3.6), ("at_large", 2.7), ("extradition", 2.7), ("invest_any", 3.5), ("own_malware", 4.6)):
        add("無作為の線", f"型の線が説明する割合 {NM[k]}（%）", p, 100 * v4_["conds"]["main"]["eta2"][k], "num")
    # 残るもの
    rng_of = lambda cn: [100 * v4_["conds"][cn]["min"], 100 * v4_["conds"][cn]["max"]]
    add("型の線の幅", "最大の事件を除く 型の線の幅（%）", [0.1, 1.7], rng_of("excl_largest_both_event"), "list")
    add("型の線の幅", "米司法省の記録だけ（記録が米司法省だけの 535 人）型の線の幅（%）", [0.0, 1.3], rng_of("doj_only_535"), "list")
    add("型の線の幅", "2 つ目のモデルの属性 自作マルウェア・旧ソ連（%）", [1.7, 3.3], [100 * v4_["conds"]["second_model"]["eta2"]["own_malware"], 100 * v4_["conds"]["second_model"]["eta2"]["fsu"]], "list")
    # ---- 国家との関係・身柄の記載
    s, nd, nonsd = v7_["state_link"], v7_["no_state_link"], v7_["not_doj_only"]
    add("国家との関係・身柄の記載", "国家との関係がある人: 人数・身柄の記載あり・割合・事件・上位 4 事件の人数・未逮捕", [153, 60, 39.2, 15, 41, 55],
        [s["n"], s["custody_known"], 100 * s["known_share"], s["known_events"], s["known_top4_sum"], s["at_large"]], "list")
    add("国家との関係・身柄の記載", "国家との関係がない人: 人数・身柄の記載あり・割合", [496, 389, 78.4], [nd["n"], nd["custody_known"], 100 * nd["known_share"]], "list")
    add("国家との関係・身柄の記載", "記録が米司法省だけでない人: 人数・身柄の記載あり・事件・上位 4 事件の人数・手配の段階", [114, 59, 15, 41, 23],
        [nonsd["n"], nonsd["custody_known"], nonsd["known_events"], nonsd["known_top4_sum"], nonsd["wanted"]], "list")
    # ---- 欠けの扱い
    f = v3_["fills"]
    for key, nm_, vals in (("e", "国家との関係の線", [(34.9, 13.2, 54.6), (28.5, 17.4, 39.1), (6.9, 0.2, 20.2), (0.0, 58.8)]),
                           ("f", "記録の出どころの線", [(32.3, 11.3, 51.8), (18.1, 8.3, 27.8), (11.9, 1.6, 26.2), (0.3, 51.4)]),
                           ("a", "型の線", [(2.7, 0.0, 14.9), (0.3, 0.0, 4.3), (2.3, 0.0, 12.0), (2.3, 14.8)])):
        for lab, key2, rv in zip(("除く", "全員を未逮捕", "全員を確保済み"), ("obs", "all_at_large", "all_held"), vals[:3]):
            e, ci = f[key][key2]
            add("身柄の欠けの扱い", f"{nm_}・{lab}（%）", list(rv), [100 * e, 100 * ci[0], 100 * ci[1]], "list")
        add("身柄の欠けの扱い", f"{nm_}・両側で反対向きに埋める（%）", list(vals[3]), [100 * x for x in f[key]["opposite"]], "list")
    sm = v3_["second_model"]
    add("身柄の欠けの扱い", "2 つ目のモデル 国家との関係の線・未逮捕（%）", [34.0, 16.3, 54.4], [100 * sm["e"]["eta2"]["at_large"], 100 * sm["e"]["ci"]["at_large"][0], 100 * sm["e"]["ci"]["at_large"][1]], "list")
    add("身柄の欠けの扱い", "2 つ目のモデル 記録の出どころの線・未逮捕（%）", [27.5, 12.4, 42.2], [100 * sm["f"]["eta2"]["at_large"], 100 * sm["f"]["ci"]["at_large"][0], 100 * sm["f"]["ci"]["at_large"][1]], "list")
    add("身柄の欠けの扱い", "2 つ目のモデルで身柄の記載がある人", 541, sm["a"]["at_large_known"], "int")
    fc = v3_["four_cell"]
    add("4 つの組", "(e)(f) を合わせた 4 つの組・未逮捕（%）", [53.6, 30.0, 72.2], [100 * fc["eta2"], 100 * fc["ci"][0], 100 * fc["ci"][1]], "list")
    add("4 つの組", "足し算の回帰（R²、%）", 49.8, 100 * fc["additive_r2"])
    ex = v3_["extra_lines"]
    add("表にない 2 本の線", "量刑の段階かどうかの線・未逮捕（%）", 35.6, 100 * ex["sentenced_x_at_large"])
    add("表にない 2 本の線", "旧ソ連の線・条約のある国（%）", [44.0, 26.9, 59.1], [100 * ex["fsu_x_extradition"][0], 100 * ex["fsu_x_extradition"][1][0], 100 * ex["fsu_x_extradition"][1][1]], "list")
    add("表にない 2 本の線", "国家との関係の線・条約のある国（%）", 29.6, 100 * T["V3"]["_state_line_extradition"])
    # ---- M の内訳
    r = v5_["res"]
    gb, gs = r["groups"]["bank_only"], r["groups"]["stealer_only"]
    add("M の内訳", "bank_trojan だけ・stealer だけ・両方の FSU の分子と分母", [24, 29, 14, 42, 2, 2],
        [round(gb["point"]["fsu"] * gb["den"]["fsu"]), gb["den"]["fsu"], round(gs["point"]["fsu"] * gs["den"]["fsu"]), gs["den"]["fsu"], v5_["both"]["fsu_num"], v5_["both"]["fsu_den"]], "list")
    for c, nm_, vv in (("bank_minus_O", "bank_trojan だけ − O", {"fsu": [62.8, 31.1, 75.5], "extradition": [-60.0, -74.0, -24.2]}),
                       ("stealer_minus_O", "stealer だけ − O", {"fsu": [13.4, -4.9, 36.8], "extradition": [2.7, -20.8, 18.0]})):
        for k, rv in vv.items():
            d = r["diffs"][c][k]
            add("M の内訳", f"{nm_} の{NM[k]}", rv, [100 * d["point"], 100 * d["ci"][0], 100 * d["ci"][1]], "list")
    add("M の内訳", "bank_trojan だけ 29 人の事件数・上位 2 事件の人数", [10, 17], [v5_["bank_events"], v5_["bank_top2_sum"]], "list")
    # ---- 無作為の群の人数・決まり
    sc = v2_["overt_R_vs_X"]
    add("無作為の群の人数", "1 つ目の群がちょうど 96 人になる割合（%）", 50.4, 100 * sc["size1_exact_share"], "num", ptol(50.4, 4000, 100000) * 0.5 + 0.3)
    add("無作為の群の人数", "1 つ目の群の最大の人数", 120, sc["size1_max"], "int")
    add("無作為の群の人数", "2 つ目の群が 40 人未満になる割合（%）", 15.0, 100 * sc["size2_lt40_share"], "num", ptol(15.0, 4000, 100000) + 0.3)
    add("無作為の群の人数", "最大の事件の人数・1 つ目の群に入る割合（%）・人数の比（%）", [25, 80.9, 67.6], [sc["big_event"]["people"], 100 * sc["big_event"]["in_first_share"], 100 * sc["big_event"]["people_ratio"]], "list", 0.6)
    add("無作為の群の人数", "1 つ目の群の人数の幅（R と X、M と O、E と O）", [[96, 120], [74, 87], [120, 142]],
        [[v2_[k]["size1_min"], v2_[k]["size1_max"]] for k in ("overt_R_vs_X", "covert_M_vs_O", "covert_E_vs_O")], "intlist2")
    rc = v2_["rule_check"]
    ref_rules = {"first": {"fsu": 0.095, "at_large": 7.1, "own_malware": 0.66}, "second": {"fsu": 0.143, "at_large": 8.8, "own_malware": 0.85},
                 "indep": {"fsu": 0.002, "at_large": 1.5, "own_malware": 0.06}}
    ref_mo = {"first": 0.174, "second": 0.135, "indep": 0.089}
    for rule, jn in (("first", "Table B19 の決まり"), ("second", "2 つ目の群から詰める"), ("indep", "事件ごとに独立に振る")):
        for k, p in ref_rules[rule].items():
            used = rc["overt_R_vs_X"]["rules"][rule]["used"]
            add("無作為の割り方の決まり", f"R − X の{NM[k]}・{jn}（%）", p, 100 * rc["overt_R_vs_X"]["rules"][rule]["items"][k]["p_ge_actual"], "num", ptol(p, 100000, used) + 0.003)
        used = rc["covert_M_vs_O"]["rules"][rule]["used"]
        add("無作為の割り方の決まり", f"M − O の FSU・{jn}（%）", ref_mo[rule], 100 * rc["covert_M_vs_O"]["rules"][rule]["items"]["fsu"]["p_ge_actual"], "num", ptol(ref_mo[rule], 100000, used) + 0.003)
    add("無作為の割り方の決まり", "型の間の差以上になる割合 FSU（Table B19 の決まり／独立に振る、%）", [48.1, 31.8],
        [100 * rc["overt_R_vs_X"]["rules"]["first"]["items"]["fsu"]["p_ge_between_type"], 100 * rc["overt_R_vs_X"]["rules"]["indep"]["items"]["fsu"]["p_ge_between_type"]], "list", 1.5)
    # ---- 1 次と 2 つ目の比較
    fl = {(x["comparison"], x["item"]): x for x in v8_["flips"]}
    x1 = fl.get(("E_minus_O", "invest_any"))
    add("1 次と 2 つ目の比較", "E − O の元手の印: 1 次 → 2 つ目の点推定と区間", [20.4, 1.7, 43.6, 13.0, -5.7, 29.5],
        [num("invest_any", v) for v in (x1["first"] + x1["second"])] if x1 else None, "list")
    x2 = fl.get(("R_minus_M", "solo"))
    add("1 次と 2 つ目の比較", "R − M の単独の区間: 1 次 → 2 つ目", [-10.3, 0.0, -15.2, -1.5], [num("solo", v) for v in (x2["first"][1:] + x2["second"][1:])] if x2 else None, "list")
    add("1 次と 2 つ目の比較", "Table B14(g) の 6 組で変わる升: 6 項目の表にある升の数・足した項目（単独・元手の印）の升のうち B14(c) にない升の数（R − X の元手の印は B14(c) にある）", [2, 2], [v8_["n_flips_six_items"], v8_["n_flips_new_items_not_in_B15c"]], "list_int")
    # ---- 国家との関係がある人・R − O
    add("国家との関係がある人・R − O", "国家との関係がある 153 人の内訳 E・R・X・M・O", [111, 27, 5, 5, 5], [s["by_group"][g]["n"] for g in "ERXMO"], "list")
    add("国家との関係がある人・R − O", "身柄の記載がある 60 人の内訳 E・R・X・O", [43, 11, 5, 1], [s["by_group"][g]["custody_known"] for g in "ERXO"], "list")
    d = v9_["per_item"]["solo"]
    add("国家との関係がある人・R − O", "R − O の単独", [-17.9, -23.1, -13.2], [100 * d["point"], 100 * d["ci"][0], 100 * d["ci"][1]], "list")
    add("国家との関係がある人・R − O", "R − O で区間が 0 を外れる項目の数（8 項目、単独を除く 7 項目）", [8, 7], [v9_["n_excl_8"], v9_["n_excl_7_without_solo"]], "list_int")
    return rows


def judge(row):
    rv, mv, kind, tol = row["ref"], row["mine"], row["kind"], row["tol"]
    if mv is None:
        return False
    if kind == "int":
        return rv == mv
    if kind == "num":
        return abs(rv - mv) <= tol
    if kind in ("list_int", "intlist2"):
        return rv == mv
    return len(rv) == len(mv) and all(abs(a - b) <= tol for a, b in zip(rv, mv))


def fmt(v):
    if v is None:
        return "—"
    if isinstance(v, list):
        return "、".join(fmt(x) for x in v)
    if isinstance(v, float):
        return f"{v:.3f}" if abs(v) < 1 and v != 0 else f"{v:.1f}"
    return str(v)


# ======================================================================
# 出力
# ======================================================================
def render_v1(r):
    L = ["## V1. 型の線を、無作為の線と比べる", "",
         f"649 人の全事件を、p7 T2 と同じ決まり（事件の順をかき混ぜ、1 つ目の群が実際の人数に届くまで詰める）で 142 人と 507 人の大きさに割った（{r['n_draws']:,} 回、種 {r['seed']}）。"
         f"1 つ目の群の人数は {r['size1_min_max'][0]}〜{r['size1_min_max'][1]}。各回で、無作為の差（1 つ目 − 2 つ目）と、無作為の線が説明するばらつきの割合（群間平方和 ÷ 全体平方和。値が分かる人だけ）を出した。"
         "表の「型の間の差」は対峙型の行為がある 142 人と隠密型だけ 507 人の差（絶対値。年齢は歳、他は %ポイント）。", ""]
    rows = []
    for k in ORD:
        x = r["items"][k]
        f = (lambda v: f"{abs(v):.1f}") if k == "age_median" else (lambda v: f"{abs(100 * v):.1f}")
        rows.append([NM[k], f(x["between_type"]), f(x["null_abs_median"]), pcs(x["p_ge_between_type"], 2) if x["p_ge_between_type"] < 0.01 else pcs(x["p_ge_between_type"]),
                     pcs(x["eta_type_line"]), pcs(x["eta_null_median"]), pcs(x["eta_null_p975"]), pcs(x["p_eta_ge_type_line"], 2) if x["p_eta_ge_type_line"] < 0.01 else pcs(x["p_eta_ge_type_line"])])
    L += P.tbl(["項目", "型の間の差", "無作為の差の絶対値の中央値", "無作為の差が型の間の差以上になる割合", "型の線の説明する割合", "無作為の線の中央値", "無作為の線の 97.5 百分位", "型の線以上になる無作為の線の割合"], rows) + [""]
    return L


def render_v2(r):
    L = ["## V2. 無作為の割り方をやり直す（回数と群の大きさ）", "",
         f"p7 T2 の 3 つの割り方を {r['n_draws']:,} 回（種 {r['seed']}）で。最初の 4,000 回の割合は p7 T2 の値と完全に一致することを assert で確かめた（割り方・乱数の順が同じ）。"
         "「実際の差」は R − X、E − O、M − O。割合は無作為の差の絶対値がその値以上になる割合。", ""]
    names = {"overt_R_vs_X": "対峙型の 142 人を 96 人と 46 人に割る", "covert_E_vs_O": "隠密型だけの 433 人（M を除く）を 120 人と 313 人に割る（E 対 O）",
             "covert_M_vs_O": "隠密型だけの 387 人（E を除く）を 74 人と 313 人に割る（M 対 O）"}
    for nm in ("overt_R_vs_X", "covert_E_vs_O", "covert_M_vs_O"):
        d = r[nm]
        L += [f"### {names[nm]}", "", f"{d['n_people']} 人、{d['n_events']} 事件。1 つ目の群の人数: 最小 {d['size1_min']}、最大 {d['size1_max']}、ちょうど {d['sizes'][0]} 人になった回 {pcs(d['size1_exact_share'])}。"
              f"2 つ目の群の人数: {d['size2_min']}〜{d['size2_max']}。人数の最も多い事件（{d['big_event']['people']} 人）が 1 つ目の群に入った回 {pcs(d['big_event']['in_first_share'])}（人数の比 {pcs(d['big_event']['people_ratio'])}）。" +
              (f"2 つ目の群が 40 人未満の回 {pcs(d['size2_lt40_share'])}。" if d["size2_lt40_share"] is not None else ""), ""]
        rows = []
        for k in ORD:
            x = d["items"][k]
            rows.append([NM[k], P.fv(k, x["actual"], True).replace("%", ""), pcs(x["p_ge_actual"], 3), pcs(x["p_ge_between_type"], 2)])
        L += P.tbl(["項目", "実際の差", "無作為の差が実際の差以上になる割合", "無作為の差が型の間の差（142 人と 507 人）以上になる割合"], rows) + [""]
    L += ["### 割り方の決まりを替えた確かめ", "",
          "(i) 2 つ目の群から詰める決まり、(ii) 事件ごとに独立に振る決まり（1 つ目の群が実際の人数 ±3 人の回だけ使う。「使う回」が 100,000 回に届くまで振った）。"
          "実際の差以上になる割合（%）。括弧内は型の間の差以上になる割合。", ""]
    head = ["比べる差と項目", "Table B19 の決まり", "(i) 2 つ目の群から詰める", "(ii) 事件ごとに独立に振る"]
    rows = []
    for nm, ks in (("overt_R_vs_X", ["fsu", "at_large", "own_malware", "extradition"]), ("covert_M_vs_O", ["fsu"])):
        for k in ks:
            row = [("R − X " if nm == "overt_R_vs_X" else "M − O ") + NM[k]]
            for rule in ("first", "second", "indep"):
                x = r["rule_check"][nm]["rules"][rule]["items"][k]
                row.append(f"{100 * x['p_ge_actual']:.3f}%（{100 * x['p_ge_between_type']:.1f}%）")
            rows.append(row)
    L += P.tbl(head, rows) + [""]
    for nm in ("overt_R_vs_X", "covert_M_vs_O"):
        i = r["rule_check"][nm]["rules"]["indep"]
        L += [f"{'R と X' if nm == 'overt_R_vs_X' else 'M と O'} の (ii): 振った回数 {i['draws']:,}、使った回 {i['used']:,}（{pcs(i['accept_rate'])}）、1 つ目の群の人数 {i['size1_min_max'][0]}〜{i['size1_min_max'][1]}。"]
    L += [""]
    return L


def render_v3(r):
    L = ["## V3. Table 3b の分母と、身柄の欠けの扱い", "", "### 8 本の線の分母（値が分かる人。線の上／下）", "",
         "未逮捕の欠け = 身柄が arrested・extradited・held_abroad・at_large のどれでもない人。条約のある国の欠け = 居住地が不明か、条約の有無が決まらない人。", ""]
    rows = []
    for key, d in r["den"].items():
        rows.append([f"({key}) {d['label']}", f"{d['n_yes']} / {d['n_no']}", f"{d['at_large_known'][0]} / {d['at_large_known'][1]}", f"{d['extradition_known'][0]} / {d['extradition_known'][1]}"])
    L += P.tbl(["線", "人数（上 / 下）", "未逮捕の値が分かる人（上 / 下）", "条約のある国の値が分かる人（上 / 下）"], rows) + [""]
    L += ["### 身柄の記載がない人の扱いで、未逮捕の説明する割合がどう動くか", "",
          "区間は事件単位 2,000 回。「線の両側で反対向きに埋める」は点推定の範囲（線の上を未逮捕・下を確保済みに埋める場合と、その逆）。数字は %。", ""]
    names = {"a": "型の線", "e": "国家との関係の線", "f": "記録の出どころの線"}
    rows = []
    for key in ("e", "f", "a"):
        f = r["fills"][key]
        rows.append([names[key], ci_str(*f["obs"]), ci_str(*f["all_at_large"]), ci_str(*f["all_held"]), f"{100 * f['opposite'][0]:.1f}〜{100 * f['opposite'][1]:.1f}"])
    L += P.tbl(["線", "除く（Table 3b）", "全員を未逮捕に数える", "全員を確保済みに数える", "線の両側で反対向きに埋める"], rows) + [""]
    L += ["### 2 つ目のモデルの属性（p5.py の組み直し）で同じ 3 本の線", "", "未逮捕と条約のある国。区間つき。数字は %。", ""]
    rows = []
    for key in ("e", "f", "a"):
        s = r["second_model"][key]
        rows.append([names[key], ci_str(s["eta2"]["at_large"], s["ci"]["at_large"]), ci_str(s["eta2"]["extradition"], s["ci"]["extradition"])])
    L += P.tbl(["線", "未逮捕", "条約のある国"], rows) + [""]
    L += [f"2 つ目のモデルで身柄の記載がある人 {r['second_model']['a']['at_large_known']} 人、国家との関係がある人 {r['second_model']['a']['state_link_count']} 人。", ""]
    fc = r["four_cell"]
    L += ["### (e) と (f) を合わせた 4 つの組で分けた場合の未逮捕", "",
          f"身柄の記載がある {fc['n_known']} 人を、国家との関係（あり／なし）× 記録が米司法省だけ（はい／いいえ）の 4 つの組に分けた。説明する割合 {ci_str(fc['eta2'], fc['ci'])}%。"
          f"（参考）2 本の線を足し算で入れた回帰の R² は {100 * fc['additive_r2']:.1f}%。各組の人数: " + "、".join(f"{k.replace('state0', '関係なし').replace('state1', '関係あり').replace('_doj_only0', '・米司法省だけでない').replace('_doj_only1', '・米司法省だけ')} {v}" for k, v in fc["cell_known_counts"].items()) + "。", ""]
    ex = r["extra_lines"]
    L += ["### 表にない 2 本の線の確かめ", "",
          f"量刑の段階かどうかの線 × 未逮捕: {100 * ex['sentenced_x_at_large']:.1f}%。旧ソ連の線（FSU の国籍か居住地。どちらも分かる 635 人で）× 条約のある国: {ci_str(*ex['fsu_x_extradition'])}%。", ""]
    return L


def render_v4(r):
    L = ["## V4. 型の線の説明する割合を、条件ごとに", "", f"型の線 (a)（対峙型の行為がある）を、最大の事件を除く・米司法省の記録だけ（2 通りの作り方）・2 つ目のモデルの属性の各条件で。区間つき、数字は %。最大の事件を除く条件は、dual-type の最大の事件（{r['largest_both_event']}）を除く。", ""]
    names = {"main": "主な集計", "excl_largest_both_event": "最大の事件を除く", "doj_only": "米司法省の記録だけ（persons_doj.csv で組み直した人。p4 の条件）",
             "doj_only_535": "記録が米司法省だけの人（主な集計の中の 535 人。線 (f) の「はい」）", "second_model": "2 つ目のモデルの属性"}
    rows = []
    for cn, d in r["conds"].items():
        rows.append([f"{names[cn]}（{d['n_people']} 人、{d['n_events']} 事件、線の上 {d['n_yes']} 人）"] + [ci_str(d["eta2"][k], d["ci"][k]) for k in ORD] + [f"{100 * d['min']:.1f}〜{100 * d['max']:.1f}"])
    L += P.tbl(["条件"] + [NM[k] for k in ORD] + ["8 項目の幅"], rows) + [""]
    return L


def render_v5(r):
    res = r["res"]
    lab = {"bank_only": "M のうち bank_trojan だけ", "stealer_only": "M のうち stealer だけ", "O": "O"}
    L = ["## V5. M の中身と O の差", "", "区間は 649 人の全事件を引き直した 2,000 回から。年齢は歳、他は %。", ""]
    L += P.group_table(res, ["bank_only", "stealer_only", "O"], lab) + [""] + ["分母（値が分かる人）", ""] + P.den_table(res, ["bank_only", "stealer_only", "O"], lab) + [""]
    L += P.diff_table(res, ["bank_minus_O", "stealer_minus_O"], {"bank_minus_O": "bank_trojan だけ − O", "stealer_minus_O": "stealer だけ − O"}) + [""]
    L += [f"bank_trojan だけの 29 人は {r['bank_events']} 事件。人数の多い 2 事件は " + "、".join(f"{e}（{n} 人）" for e, n in r["bank_top2"]) + f"（計 {r['bank_top2_sum']} 人）。"
          f"stealer と bank_trojan の両方の {r['both']['n']} 人のうち FSU は {r['both']['fsu_num']} / {r['both']['fsu_den']}。", ""]
    return L


def render_v6(r):
    L = ["## V6. 隠密型だけの下位区分ごとの FSU", "", "covert-only 507 人について、codebook の 9 つの隠密型の下位区分ごと（人は複数の下位区分を持てる。Table B15 の covert-only の行と同じ集合）。"
         f"{r['assert_vs_B16']}（assert 済み）。", ""]
    L += P.tbl(["下位区分", "人数（事件）", "FSU の分子 / 分母", "FSU"], [[x["subtype"], f"{x['n_people']}（{x['n_events']}）", f"{x['num']} / {x['den']}", pcs(x["share"])] for x in r["rows"]]) + [""]
    lo, hi = r["min_excl_skimming"], r["max_excl_skimming"]
    L += [f"5 人しかいない skimming を除いた 8 区分の FSU の最小は {lo['subtype']} の {pcs(lo['share'])}（{lo['num']} / {lo['den']}）、最大は {hi['subtype']} の {pcs(hi['share'])}（{hi['num']} / {hi['den']}）。", ""]
    return L


def render_v7(r):
    L = ["## V7. 国家との関係がある 153 人と、記録が米司法省だけでない 114 人の内訳", ""]
    names = {"state_link": "国家との関係がある人", "not_doj_only": "記録が米司法省だけでない人", "no_state_link": "（参考）国家との関係がない人"}
    for nm in ("state_link", "not_doj_only", "no_state_link"):
        d = r[nm]
        L += [f"### {names[nm]}（{d['n']} 人）", ""]
        L += P.tbl(["群", "人数", "身柄の記載がある", "未逮捕", "手配の段階"], [[g, d["by_group"][g]["n"], d["by_group"][g]["custody_known"], d["by_group"][g]["at_large"], d["by_group"][g]["wanted"]] for g in "XREMO"] +
                   [["計", d["n"], d["custody_known"], d["at_large"], d["wanted"]]]) + [""]
        L += [f"身柄の記載がある {d['custody_known']} 人（{pcs(d['known_share'])}）は {d['known_events']} 事件に分かれ、人数の多い 4 事件で {d['known_top4_sum']} 人（" + "、".join(f"{e} {n}" for e, n in d["known_top4_events"]) + "）。"
              "身柄の記載がある人の段階: " + "、".join(f"{k} {v}" for k, v in d["known_by_stage"].items() if v) + "。", ""]
    return L


def render_v8(r):
    L = ["## V8. 属性の再判定で、区間が 0 を外れるかどうかが変わる升（6 項目 → 8 項目）", "",
         f"p5.json の 5 群の差（Table B14(g) の 6 組 × 8 項目 = {r['n_cells']} 升）。単独と元手の印を足した。1 次の値は p7 T1 と一致することを assert で確かめた（p5.json は読むだけ）。"
         f"変わる升は {r['n_flips']} 升（6 項目の表にある升 {r['n_flips_six_items']}、足した項目の升 {r['n_flips_new_items']}。足した項目のうち R − X の元手の印は B14(c) にもあるので、B14(c) にない新しい升は {r['n_flips_new_items_not_in_B15c']}）。年齢は歳、他は %ポイント。* は区間が 0 を外れる。", ""]
    rows = []
    for f in r["flips"]:
        k = f["item"]
        cell = lambda v: P.cell(k, v[0], v[1:], plus=True)
        rows.append([DL.get(f["comparison"], f["comparison"]), NM[k], "表にある" if f["in_six_item_table"] else "足した項目", cell(f["first"]) + ("*" if f["first_excludes_zero"] else ""),
                     cell(f["second"]) + ("*" if f["second_excludes_zero"] else "")])
    L += P.tbl(["差", "項目", "6 項目の表", "1 次", "2 つ目"], rows) + [""]
    return L


def render_v9(r):
    L = ["## V9. Table 4a の R − O", "", "p7 T1 から読んだ（区間は 649 人の全事件を引き直した 2,000 回から）。", ""]
    rows = [[NM[k], P.cell(k, x["point"], x["ci"], plus=True), "はい" if x["excludes_zero"] else "いいえ"] for k, x in r["per_item"].items()]
    L += P.tbl(["項目", "R − O", "区間が 0 を外れる"], rows) + [""]
    L += [f"区間が 0 を外れる項目は 8 項目のうち {r['n_excl_8']}、単独を除く 7 項目のうち {r['n_excl_7_without_solo']}。", ""]
    return L


def render_compare(rows):
    n_ok = sum(r["ok"] for r in rows)
    L = ["## 参照値との突き合わせ", "",
         "別の計算で得た数字（参照値）のうち、上で計算したものを並べた。合う = 小数の桁まで一致（区間は両端とも）、人数は一致。"
         "無作為の割り方（回数が違う）の割合は、二項分布のぶれ（3 標準誤差）以内を合うとした。35 通りのまとめ方、E を含む組を外した平均、種を替えた 25 通りは、ここでは計算していない。", "",
         f"突き合わせた数字の組 {len(rows)} 件のうち、合う {n_ok} 件、合わない {len(rows) - n_ok} 件。", ""]
    bad = [r for r in rows if not r["ok"]]
    if bad:
        L += ["### 合わないもの", ""]
        L += P.tbl(["区分", "内容", "参照値", "この集計の値", "考えられる理由"], [[r["item"], r["what"], fmt(r["ref"]), fmt(r["mine"]), REASONS.get(r["what"], "（未記入）")] for r in bad]) + [""]
    L += ["### 合うもの", ""]
    L += P.tbl(["区分", "内容", "参照値", "この集計の値"], [[r["item"], r["what"], fmt(r["ref"]), fmt(r["mine"])] for r in rows if r["ok"]]) + [""]
    return L


REASONS = {}


def main():
    rows, base, doj = P.load_all()
    P.check_p4(base, doj)
    p7json = json.load(open(os.path.join(HERE, "p7.json"), encoding="utf-8"))
    T = {}
    t1res = P7.t1(base)
    sec, nchk = second_people(base)
    btw, btw_res = between_type(base)
    # 型の線の説明する割合（V4 の main）
    T["V4"] = v4(base, doj, sec)
    typeline = T["V4"]["conds"]["main"]["eta2"]
    for k in ORD:  # p7 T3 の (a) の行と一致
        assert abs(typeline[k] - p7json["T3"]["lines"]["a"]["eta2"][k]) < 1e-9, k
        assert all(abs(x - y) < 1e-9 for x, y in zip(T["V4"]["conds"]["main"]["ci"][k], p7json["T3"]["lines"]["a"]["ci"][k])), k
    T["V1"] = v1(base, typeline, btw)
    T["V2"] = v2(base, t1res, btw, p7json)
    T["V3"] = v3(base, sec, p7json)
    fsu_line = None
    # 国家との関係の線 × 条約のある国（p7 T3 の (e) の行）
    T["V3"]["_state_line_extradition"] = p7json["T3"]["lines"]["e"]["eta2"]["extradition"]
    T["V5"] = v5(base)
    T["V6"] = v6(base)
    T["V7"] = v7(base)
    T["V8"] = v8(t1res)
    T["V9"] = v9(t1res)
    T["_btw_res"] = btw_res
    rowsc = compare(T)
    for r in rowsc:
        r["ok"] = judge(r)
    out = {"note": "【事後の分析】事前に決めた比較ではない。区間は事件単位のブートストラップ（B=2000、百分位 95%、種 20261204）。割合は 0〜1 の小数、年齢は歳、差は同じ単位。個人名は含まない（事件は番号）。",
           "second_model_rebuild_cells_checked_vs_p5json": nchk}
    for k in ("V1", "V2", "V3", "V4", "V5", "V6", "V7", "V8", "V9"):
        out[k] = {kk: vv for kk, vv in T[k].items() if not kk.startswith("_")}
    out["ref_comparison"] = rowsc
    out["ref_comparison_summary"] = {"n": len(rowsc), "match": sum(r["ok"] for r in rowsc), "mismatch": sum(not r["ok"] for r in rowsc)}
    json.dump(out, open(os.path.join(HERE, "p8.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    L = ["# p8 型の線・無作為の線・欠けの扱いの再計算（自動生成。r2/posthoc2/p8.py）", "",
         "【事後の分析】事前に決めた比較ではない。参照値の数字は写さず、persons.csv・mentions.jsonl・2 つ目のモデルの出力・p5.json から計算し直し、最後に突き合わせた。"
         "群は p6 の S2 と同じ（X 46・R 96・E 120・M 74・O 313。主な集計 649 人、事件 312）。区間は事件単位のブートストラップ（2,000 回、百分位 95%、種 20261204）で、条件の全事件をまとめて引き直す。"
         "割合は %、差は %ポイント、年齢は歳。多重性は補正していない。個人名は出していない（事件は番号）。", ""]
    L += render_v1(T["V1"]) + render_v2(T["V2"]) + render_v3(T["V3"]) + render_v4(T["V4"]) + render_v5(T["V5"]) + render_v6(T["V6"]) + render_v7(T["V7"]) + render_v8(T["V8"]) + render_v9(T["V9"]) + render_compare(rowsc)
    open(os.path.join(HERE, "p8.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("p8.json, p8.md を書いた。突き合わせ:", len(rowsc), "件、合わない", sum(not r["ok"] for r in rowsc), "件")


if __name__ == "__main__":
    main()
