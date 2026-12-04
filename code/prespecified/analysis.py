#!/usr/bin/env python3
"""R1: 主な集計（codebook §5）、崩れないことの確認、予測の採点。

コード化の結果を読む前に書いて commit する。入力は merge.py が作る persons.csv。
比べるのは「対峙型だけの人」と「隠密型だけの人」。「両方」の人は型またぎで別に扱い、表では第 3 の群として並べる。
区間は事件単位のブートストラップ（2,000 回、百分位の 95% 区間、種は固定）。

使い方: analysis.py            全件のコード化がそろっているときだけ動く
        R1_DIR=<試しのフォルダ> analysis.py --test   期間の外の試しデータで動作を確かめる
出力: results.json（数字の全部）、results.md（表）
"""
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
BASE = os.environ.get("R1_DIR", HERE)
P = lambda *a: os.path.join(BASE, *a)
B, SEED = 2000, 20261204
DETAINED = ("arrested", "extradited", "held_abroad")


# ---------- 入力 ----------
def load(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    for r in rows:
        for k in ("in_scope", "has_person_basis", "skimming_only", "victim_individual", "supplies_ransomware",
                  "supply_crossover", "launder_only", "solo", "thecom", "state_link", "financial",
                  "invest_any", "event_size", "n_named_max", "solo_noacc"):
            r[k] = int(r[k] or 0)
        r["span"] = int(r["span"]) if r.get("span", "") != "" else None
        r["age"] = int(r["age"]) if r["age"] != "" else None
        r["extradition"] = int(r["extradition"]) if r["extradition"] != "" else None
        r["nats"] = [c for c in r["nationality"].split(";") if c]
    return rows


def complete():
    """一覧にある ID が全部コード化されているか。"""
    ids = set()
    for f in glob.glob(P("chunks*", "index.json")):
        ids |= {x["id"] for x in json.load(open(f, encoding="utf-8"))}
    done = set()
    for f in glob.glob(P("coded", "out_*.jsonl")):
        for line in open(f, encoding="utf-8"):
            if line.strip():
                try:
                    done.add(json.loads(line)["id"])
                except Exception:
                    pass
    return len(ids), len(ids - done)


def second_missing():
    """一覧にある ID のうち、2 つ目のモデルの判定（決められた形で読めたもの）がまだない件数。"""
    ids = set()
    for f in glob.glob(P("chunks*", "index.json")):
        ids |= {x["id"] for x in json.load(open(f, encoding="utf-8"))}
    done = set()
    for f in glob.glob(P("coded2", "*.jsonl")):
        for line in open(f, encoding="utf-8"):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if isinstance(r.get("parsed"), dict):
                done.add(r.get("id"))
    return len(ids - done)


# ---------- 型の付け直し（確認ごとの条件） ----------
def retype(r, use_any=False, drop_covert=(), drop_overt=(), supply_as_covert=False):
    if use_any and not r["has_person_basis"]:
        o, c = r["overt_sub_any"].split(), r["covert_sub_any"].split()
    else:
        o, c = r["overt_sub"].split(), r["covert_sub"].split()
    o = [s for s in o if s not in drop_overt]
    c = [s for s in c if s not in drop_covert]
    if supply_as_covert and r["supply_crossover"]:
        o = []
    if o and c:
        return "both"
    if o:
        return "overt_only"
    if c:
        return "covert_only"
    return ""


def build(rows, name="main", keep=lambda r: True, include_skimming=False, include_adhoc=False, **kw):
    """条件に合う人に型を付けた一覧を返す。"""
    out = []
    for r in rows:
        if not r["in_scope"]:
            continue
        # R0 で対峙型だけを個別に探して見つけた記録（nonus_adhoc）にしか出ない人は、主な集計に入れない
        if not include_adhoc and set(r["sources"].split()) == {"nonus_adhoc"}:
            continue
        if not kw.get("use_any") and not r["has_person_basis"]:
            continue
        if r["skimming_only"] and not include_skimming:
            continue
        t = retype(r, **kw)
        if not t or not keep(r):
            continue
        if not include_skimming and t == "covert_only" and \
                set((r["covert_sub"] if r["has_person_basis"] else r["covert_sub_any"]).split()) == {"skimming"}:
            continue
        q = dict(r)
        q["t"] = t
        out.append(q)
    return out


# ---------- 集計 ----------
def share(xs):
    xs = list(xs)
    return (sum(xs) / len(xs)) if xs else None


def diff(a, b):
    return None if a is None or b is None else a - b


def conc(people):
    """国籍の上位 3 か国の割合と HHI。複数の国籍は等分する。"""
    w = Counter()
    n = 0
    for r in people:
        if r["nats"]:
            n += 1
            for c in r["nats"]:
                w[c] += 1 / len(r["nats"])
    if not n:
        return None, None, {}
    sh = sorted((v / n for v in w.values()), reverse=True)
    return sum(sh[:3]), sum(s * s for s in sh), dict(w.most_common(5))


def bimodal(ages):
    """5 歳刻みの山が 2 つあるか。離れた 2 つの区間がどちらも全体の 1 割以上で、間にどちらよりも低い区間がある。"""
    if len(ages) < 20:
        return None
    bins = Counter((a // 5) * 5 for a in ages)
    lo, hi = min(bins), max(bins)
    seq = [bins.get(b, 0) for b in range(lo, hi + 5, 5)]
    n = len(ages)
    for i in range(len(seq)):
        for j in range(i + 2, len(seq)):
            if seq[i] >= 0.1 * n and seq[j] >= 0.1 * n and min(seq[i + 1:j]) < min(seq[i], seq[j]):
                return True
    return False


def compute(people, full=False):
    g = {"overt_only": [], "covert_only": [], "both": []}
    for r in people:
        g[r["t"]].append(r)
    O, C, Bo = g["overt_only"], g["covert_only"], g["both"]
    res = {"n_overt": len(O), "n_covert": len(C), "n_both": len(Bo)}

    def by(fn):
        return {k: fn(v) for k, v in g.items()}

    # 1 年齢
    med = by(lambda v: statistics.median([r["age"] for r in v if r["age"] is not None])
             if any(r["age"] is not None for r in v) else None)
    res["age_median"] = med
    res["age_diff"] = diff(med["overt_only"], med["covert_only"])
    sp = by(lambda v: statistics.median([r["span"] for r in v if r["span"] is not None])
            if any(r["span"] is not None for r in v) else None)
    res["span_median"] = sp
    res["span_diff"] = diff(sp["overt_only"], sp["covert_only"])
    # 2 ロシア語圏・旧ソ連
    fsu = by(lambda v: share(r["sphere"] == "fsu" for r in v if r["sphere"]))
    res["fsu_share"] = fsu
    res["fsu_diff"] = diff(fsu["overt_only"], fsu["covert_only"])
    a = sum(1 for r in O if r["sphere"] == "fsu") + 0.5
    b = sum(1 for r in O if r["sphere"] and r["sphere"] != "fsu") + 0.5
    c = sum(1 for r in C if r["sphere"] == "fsu") + 0.5
    d = sum(1 for r in C if r["sphere"] and r["sphere"] != "fsu") + 0.5
    res["fsu_log_or"] = math.log((a * d) / (b * c))
    # 3 未逮捕
    known = lambda v: [r for r in v if r["custody"] in DETAINED + ("at_large",)]
    al = by(lambda v: share(r["custody"] == "at_large" for r in known(v)))
    res["at_large_share"] = al
    res["at_large_diff"] = diff(al["overt_only"], al["covert_only"])
    # 4 1 事件あたりの人数（事件の型は、その事件の人が全員対峙型だけなら overt、全員隠密型だけなら covert、ほかは mixed）
    ev = defaultdict(list)
    for r in people:
        ev[r["_ev"]].append(r)
    sizes = {"overt": [], "covert": [], "mixed": []}
    for rs in ev.values():
        ts = {r["t"] for r in rs}
        k = "overt" if ts == {"overt_only"} else "covert" if ts == {"covert_only"} else "mixed"
        sizes[k].append(rs[0]["event_size"])
    res["event_n"] = {k: len(v) for k, v in sizes.items()}
    res["event_size_mean"] = {k: (statistics.mean(v) if v else None) for k, v in sizes.items()}
    res["event_size_median"] = {k: (statistics.median(v) if v else None) for k, v in sizes.items()}
    res["event_size_mean_diff"] = diff(res["event_size_mean"]["overt"], res["event_size_mean"]["covert"])
    res["event_size_median_diff"] = diff(res["event_size_median"]["overt"], res["event_size_median"]["covert"])
    nm = by(lambda v: statistics.mean([r["n_named_max"] for r in v]) if v else None)
    res["named_mean"] = nm
    res["named_mean_diff"] = diff(nm["overt_only"], nm["covert_only"])
    # 5 型またぎ
    res["cross_from_overt"] = (len(Bo) / (len(O) + len(Bo))) if (O or Bo) else None
    res["cross_from_covert"] = (len(Bo) / (len(C) + len(Bo))) if (C or Bo) else None
    dirs = Counter(r["direction"] for r in Bo)
    res["direction"] = dict(dirs)
    kn = dirs["covert_to_overt"] + dirs["overt_to_covert"]
    res["c2o_share"] = (dirs["covert_to_overt"] / kn) if kn else None
    # 6 単独
    solo = by(lambda v: share(r["solo"] for r in v))
    res["solo_share"] = solo
    res["solo_diff"] = diff(solo["overt_only"], solo["covert_only"])
    solo2 = by(lambda v: share(r["solo_noacc"] for r in v))
    res["solo_noacc_share"] = solo2
    res["solo_noacc_diff"] = diff(solo2["overt_only"], solo2["covert_only"])
    # 7 国籍の集中
    co, cc = conc(O), conc(C)
    res["top3"] = {"overt_only": co[0], "covert_only": cc[0], "both": conc(Bo)[0]}
    res["hhi"] = {"overt_only": co[1], "covert_only": cc[1], "both": conc(Bo)[1]}
    res["top3_diff"] = diff(co[0], cc[0])
    res["hhi_diff"] = diff(co[1], cc[1])
    # 8 元手の印
    inv = by(lambda v: share(r["invest_any"] for r in v))
    res["invest_share"] = inv
    res["invest_diff"] = diff(inv["overt_only"], inv["covert_only"])
    # 9 引き渡しのある国に住む
    ex = by(lambda v: share(r["extradition"] for r in v if r["extradition"] is not None))
    res["extradition_share"] = ex
    res["extradition_diff"] = diff(ex["overt_only"], ex["covert_only"])
    # 国家との関係（対峙型の行為がある人のうち）
    res["state_share_overt_any"] = share(r["state_link"] for r in O + Bo)
    res["state_share"] = by(lambda v: share(r["state_link"] for r in v))
    if full:
        res["top_nationalities"] = {"overt_only": co[2], "covert_only": cc[2]}
        res["missing"] = {
            "age": by(lambda v: share(r["age"] is None for r in v)),
            "sphere": by(lambda v: share(not r["sphere"] for r in v)),
            "nationality": by(lambda v: share(not r["nats"] for r in v)),
            "custody": by(lambda v: share(r["custody"] not in DETAINED + ("at_large",) for r in v)),
            "extradition": by(lambda v: share(r["extradition"] is None for r in v)),
            "span": by(lambda v: share(r["span"] is None for r in v)),
        }
        res["invest_each"] = {k: by(lambda v, k=k: share(int(r[k] or 0) for r in v))
                              for k in ("own_malware", "bought", "exploited_vuln", "researched_target")}
        res["subtypes"] = {
            "overt": dict(Counter(s for r in O + Bo for s in r["overt_sub"].split())),
            "covert": dict(Counter(s for r in C + Bo for s in r["covert_sub"].split())),
        }
        res["age_quartiles"] = by(lambda v: (statistics.quantiles([r["age"] for r in v if r["age"] is not None], n=4)
                                             if sum(r["age"] is not None for r in v) >= 4 else None))
        res["n_events"] = len(ev)
    return res


SCALARS = ["span_diff", "solo_noacc_diff", "age_diff", "fsu_diff", "fsu_log_or", "at_large_diff", "event_size_mean_diff",
           "event_size_median_diff", "named_mean_diff", "cross_from_overt", "cross_from_covert",
           "c2o_share", "solo_diff", "top3_diff", "hhi_diff", "invest_diff", "extradition_diff",
           "state_share_overt_any"]


def run(people, label, full=True):
    """点推定と、事件単位のブートストラップの区間。"""
    for r in people:
        r["_ev"] = r["event"]
    point = compute(people, full=full)
    events = defaultdict(list)
    for r in people:
        events[r["event"]].append(r)
    keys = sorted(events)
    rng = random.Random(SEED)
    draws = {k: [] for k in SCALARS}
    for _ in range(B):
        sample = []
        for n, e in enumerate(rng.choices(keys, k=len(keys))):
            for r in events[e]:
                q = dict(r)
                q["_ev"] = f"{e}#{n}"  # 同じ事件が 2 度引かれたら別の事件として数える
                sample.append(q)
        res = compute(sample)
        for k in SCALARS:
            if res.get(k) is not None:
                draws[k].append(res[k])
    ci = {}
    for k, v in draws.items():
        if len(v) >= B * 0.5:
            v.sort()
            ci[k] = [v[int(0.025 * (len(v) - 1))], v[int(0.975 * (len(v) - 1))], len(v)]
        else:
            ci[k] = [None, None, len(v)]
    return {"label": label, "n_people": len(people), "point": point, "ci": ci}


# ---------- 崩れないことの確認 ----------
def checks(rows, base):
    """codebook §5 の確認。確認ごとに、条件を変えた一覧を返す。"""
    big = Counter(r["event"] for r in base).most_common(1)[0][0] if base else None
    det = lambda r: r["custody"] in DETAINED
    C = [
        ("国家とつながる人を除く", build(rows, keep=lambda r: not r["state_link"])),
        ("金銭目的の人だけ", build(rows, keep=lambda r: r["financial"])),
        ("人数が最大の事件を除く", build(rows, keep=lambda r: r["event"] != big)),
        ("身柄が確保された人だけ", build(rows, keep=det)),
        ("身柄が確保されていない人だけ（手配中・記載なし）", build(rows, keep=lambda r: not det(r) and r["custody"] != "deceased")),
        ("最初の記録が 2020 年まで", build(rows, keep=lambda r: r["first_date"] < "2021-01-01")),
        ("最初の記録が 2021 年から", build(rows, keep=lambda r: r["first_date"] >= "2021-01-01")),
        ("英語圏の若年層の集団（The Com 系）を除く", build(rows, keep=lambda r: not r["thecom"])),
        ("隠密型から bank_trojan を除く", build(rows, drop_covert=("bank_trojan",))),
        ("隠密型から espionage を除く", build(rows, drop_covert=("espionage",))),
        ("対峙型を ransomware だけにする", build(rows, drop_overt=("extortion_only",))),
        ("被害者が個人の人を除く", build(rows, keep=lambda r: not r["victim_individual"])),
        ("集団としての記載だけの人も含める", build(rows, use_any=True)),
        ("供給による型またぎを型またぎから外す", build(rows, supply_as_covert=True)),
        ("2 つのモデルの型が一致した人だけ", build(rows, keep=lambda r: r["type_second"] == r["type_person"])),
        # 以下の 3 つは、規則の固定（2026-12-04 00:35）のあと、指示文の固定のときに足した確認
        ("［追加］スキミングだけの人も含める", build(rows, include_skimming=True)),
        ("［追加］資金洗浄・現金化だけの人を除く", build(rows, keep=lambda r: not r["launder_only"])),
        ("［追加］個別に探した記録（英 CPS、フィンランドの裁判所）だけの人も含める", build(rows, include_adhoc=True)),
    ]
    return C


# ---------- 予測の採点 ----------
def score(main, thecom_excl):
    p, ci = main["point"], main["ci"]
    lo = lambda k: ci[k][0]
    hi = lambda k: ci[k][1]
    U = {}

    def verdict(hit, miss):
        return "合った" if hit else ("合わなかった" if miss else "決められない")

    def ok(*ks):
        return all(p.get(k) is not None and lo(k) is not None for k in ks)

    if ok("age_diff"):
        U["U1"] = verdict(p["age_diff"] >= 3 and lo("age_diff") > 0, hi("age_diff") < 3)
    if ok("solo_diff"):  # solo_diff は対峙型 − 隠密型。予測は隠密型のほうが 10 ポイント以上高い
        d, dlo, dhi = -p["solo_diff"], -hi("solo_diff"), -lo("solo_diff")
        U["U2"] = verdict(d >= 0.10 and dlo > 0, dhi < 0.10)
    for uid, k in (("U3", "top3_diff"), ("U4", "invest_diff")):
        if ok(k):
            U[uid] = verdict(p[k] > 0 and lo(k) > 0, (lo(k) <= 0 <= hi(k) and p[k] < 0.05) or p[k] < 0)
    if p["at_large_diff"] is not None and p["extradition_diff"] is not None:
        # 隠密型のほうが未逮捕が多い = at_large_diff < 0。引き渡しのない国に住む割合が隠密型で高い = extradition_diff > 0
        a, e = p["at_large_diff"] < 0, p["extradition_diff"] > 0
        U["U5"] = verdict(a and e, (p["at_large_diff"] > 0) and (p["extradition_diff"] < 0))
    if p["cross_from_covert"] is not None:
        U["U6"] = verdict(p["cross_from_covert"] < 0.10, p["cross_from_covert"] >= 0.20)

    prob = {"C1": 0.60, "C2": 0.55, "C3": 0.65, "C4": 0.70, "C5": 0.20, "C6": 0.80, "C7": 0.70,
            "C8": 0.50, "C9": 0.60, "C10": 0.65, "C11": 0.45, "C12": 0.75, "C13": 0.60}
    out = {}

    def setc(cid, cond):
        out[cid] = None if cond is None else int(bool(cond))

    setc("C1", None if p["age_diff"] is None else abs(p["age_diff"]) < 3)
    setc("C2", None if p["fsu_diff"] is None else p["fsu_diff"] >= 0.15)
    setc("C3", None if p["at_large_diff"] is None else p["at_large_diff"] >= 0.15)
    setc("C4", None if p["cross_from_overt"] is None else p["cross_from_overt"] >= 0.10)
    setc("C5", None if p["cross_from_overt"] is None else p["cross_from_overt"] >= 0.30)
    setc("C6", None if p["cross_from_covert"] is None else p["cross_from_covert"] < 0.10)
    setc("C7", None if p["c2o_share"] is None else p["c2o_share"] >= 0.80)
    # C8: 対峙型だけの人の年齢。The Com 系を含めると山が 2 つ、除くと中央値が 2 歳以上上がる
    m_in, m_ex = p["age_median"]["overt_only"], thecom_excl["point"]["age_median"]["overt_only"]
    bi = main.get("overt_age_bimodal")
    setc("C8", None if m_in is None or m_ex is None or bi is None else (bi and (m_ex - m_in) >= 2))
    kappa = None
    if os.path.exists(P("agreement.json")):
        kappa = json.load(open(P("agreement.json"))).get("kappa_type_subtype")
    setc("C9", None if kappa is None else kappa >= 0.80)
    setc("C10", None if p["top3_diff"] is None else p["top3_diff"] > 0)
    setc("C11", None if p["solo_diff"] is None else -p["solo_diff"] >= 0.10)
    setc("C12", None if p["state_share_overt_any"] is None else p["state_share_overt_any"] < 0.10)
    setc("C13", None if p["invest_diff"] is None else p["invest_diff"] > 0)
    scored = {k: v for k, v in out.items() if v is not None}
    brier = statistics.mean((prob[k] - v) ** 2 for k, v in scored.items()) if scored else None
    return {"user": U, "claude": out, "claude_prob": prob, "brier": brier, "n_scored": len(scored)}


# ---------- 表 ----------
def f(x, pct=False, nd=2):
    if x is None:
        return "—"
    return f"{100 * x:.1f}%" if pct else (f"{x:.{nd}f}" if isinstance(x, float) else str(x))


def ci_s(r, k, pct=False):
    lo, hi, _ = r["ci"][k]
    if lo is None:
        return "—"
    return f"[{f(lo, pct)}, {f(hi, pct)}]"


def report(main, robust, sc, wci, n_all):
    p = main["point"]
    L = ["# R1 集計の結果（自動生成。analysis.py）", "",
         "比べるのは、対峙型だけの人と隠密型だけの人。区間は事件単位のブートストラップ 2,000 回の 95% 区間。差はすべて「対峙型 − 隠密型」。", "",
         "## 1. 人数", "",
         f"- 対峙型だけ {p['n_overt']} 人、隠密型だけ {p['n_covert']} 人、両方 {p['n_both']} 人（事件 {p['n_events']}）。",
         f"- 人物表の全員は {n_all} 人（対象外の人、集団としての記載だけの人、スキミングだけの人を含む）。",
         "- 主な集計に入れなかった人: " + "、".join(f"{k} {v}" for k, v in main["excluded"].items()) + "。", "",
         "## 2. 主な集計", "",
         "| # | 項目 | 対峙型だけ | 隠密型だけ | 両方 | 差 | 95% 区間 |", "|---|---|---|---|---|---|---|"]

    def row(no, name, key, dkey, pct=True):
        v = p[key]
        L.append(f"| {no} | {name} | {f(v['overt_only'], pct)} | {f(v['covert_only'], pct)} | {f(v['both'], pct)} | "
                 f"{f(p[dkey], pct)} | {ci_s(main, dkey, pct)} |")

    row(1, "年齢の中央値", "age_median", "age_diff", pct=False)
    row(1, "（U1 の補助）活動期間の長さの中央値（年）", "span_median", "span_diff", pct=False)
    row(2, "ロシア語圏・旧ソ連の割合", "fsu_share", "fsu_diff")
    L.append(f"| 2 | 同・対数オッズ比 | | | | {f(p['fsu_log_or'])} | {ci_s(main, 'fsu_log_or')} |")
    row(3, "未逮捕の割合", "at_large_share", "at_large_diff")
    es, em = p["event_size_mean"], p["event_size_median"]
    L.append(f"| 4 | 1 事件あたりの氏名のある人数（平均） | {f(es['overt'])} | {f(es['covert'])} | {f(es['mixed'])} | "
             f"{f(p['event_size_mean_diff'])} | {ci_s(main, 'event_size_mean_diff')} |")
    L.append(f"| 4 | 同（中央値） | {f(em['overt'])} | {f(em['covert'])} | {f(em['mixed'])} | "
             f"{f(p['event_size_median_diff'])} | {ci_s(main, 'event_size_median_diff')} |")
    nm = p["named_mean"]
    L.append(f"| 4 | 同じ記録で氏名が挙がった人数（人を単位にした平均。本人を含む） | {f(nm['overt_only'])} | {f(nm['covert_only'])} | "
             f"{f(nm['both'])} | {f(p['named_mean_diff'])} | {ci_s(main, 'named_mean_diff')} |")
    row(6, "単独の割合", "solo_share", "solo_diff")
    row(6, "（参考）単独の割合。共犯がいると読める記載を使わない場合", "solo_noacc_share", "solo_noacc_diff")
    row(7, "国籍の上位 3 か国の割合", "top3", "top3_diff")
    row(7, "国籍の HHI", "hhi", "hhi_diff", pct=False)
    row(8, "元手の印が 1 つ以上", "invest_share", "invest_diff")
    row(9, "引き渡しのある国に住む割合", "extradition_share", "extradition_diff")
    L += ["", "事件の数（4 の分母）: " + "、".join(f"{k} {v}" for k, v in p["event_n"].items()), "",
          "### 5. 型またぎ", "",
          f"- 対峙型の行為がある人のうち、隠密型の行為も記録にある割合: {f(p['cross_from_overt'], True)} {ci_s(main, 'cross_from_overt', True)}",
          f"- 隠密型の行為がある人のうち、対峙型の行為も記録にある割合: {f(p['cross_from_covert'], True)} {ci_s(main, 'cross_from_covert', True)}",
          f"- 向き: {json.dumps(p['direction'], ensure_ascii=False)}　向きが分かる人のうち隠密型から対峙型へ: {f(p['c2o_share'], True)} {ci_s(main, 'c2o_share', True)}",
          f"- 国家との関係の記載がある人（対峙型の行為がある人のうち。C12 の採点に使う）: {f(p['state_share_overt_any'], True)} {ci_s(main, 'state_share_overt_any', True)}"
          f"　（参考: 対峙型だけの人のうち {f(p['state_share']['overt_only'], True)}）",
          f"- C8（対峙型だけの人の年齢。採点に使う）: 二峰 {main.get('overt_age_bimodal')}、The Com 系を除いたときの中央値の変化 {f(main.get('c8_shift'), nd=1)} 歳"
          f"　（参考: 対峙型の行為がある人では 二峰 {main.get('overt_any_age_bimodal')}、変化 {f(main.get('c8_shift_any'), nd=1)} 歳）", "",
          "### 欠測の割合", "", "| 項目 | 対峙型だけ | 隠密型だけ | 両方 |", "|---|---|---|---|"]
    for k, v in p["missing"].items():
        L.append(f"| {k} | {f(v['overt_only'], True)} | {f(v['covert_only'], True)} | {f(v['both'], True)} |")
    L += ["", "### 内訳", "",
          f"- 下位区分（行為のある人数、重複あり）: 対峙型 {json.dumps(p['subtypes']['overt'])}、隠密型 {json.dumps(p['subtypes']['covert'])}",
          f"- 国籍の上位: 対峙型だけ {json.dumps(p['top_nationalities']['overt_only'], ensure_ascii=False)}、隠密型だけ {json.dumps(p['top_nationalities']['covert_only'], ensure_ascii=False)}",
          f"- 年齢の四分位: {json.dumps(p['age_quartiles'])}",
          "- 元手の印（項目ごと）: " + "、".join(
              f"{k} 対峙型 {f(v['overt_only'], True)}・隠密型 {f(v['covert_only'], True)}" for k, v in p["invest_each"].items()), "",
          "## 3. 崩れないことの確認", "",
          "| 条件 | 対峙型 | 隠密型 | 両方 | 年齢差 | 旧ソ連差 | 未逮捕差 | 単独差 | 上位3差 | 元手差 | 引渡差 | 対峙→またぎ | 隠密→またぎ |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in [main] + robust:
        q = r["point"]
        L.append(f"| {r['label']} | {q['n_overt']} | {q['n_covert']} | {q['n_both']} | {f(q['age_diff'], nd=1)} | "
                 f"{f(q['fsu_diff'], True)} | {f(q['at_large_diff'], True)} | {f(q['solo_diff'], True)} | "
                 f"{f(q['top3_diff'], True)} | {f(q['invest_diff'], True)} | {f(q['extradition_diff'], True)} | "
                 f"{f(q['cross_from_overt'], True)} | {f(q['cross_from_covert'], True)} |")
    L += ["", "区間つきの値は results.json にある。", "", "## 4. 予測の採点", "",
          "本人の予測: " + "、".join(f"{k} {v}" for k, v in sorted(sc["user"].items())), "",
          "Claude の予測（1 = 予測した結果になった）: " + "、".join(
              f"{k} {'—' if v is None else v}（{sc['claude_prob'][k]}）" for k, v in sc["claude"].items()),
          f"Brier スコア: {f(sc['brier'], nd=3)}（採点できた {sc['n_scored']} 件）", ""]
    if wci:
        L += ["## 5. World Cybercrime Index との照合", "",
              f"- 対峙型だけの人の国籍の割合と「Attacks and extortion」のスコアの順位相関: {f(wci.get('overt_vs_attack'))}（{wci.get('n_overt')} か国）",
              f"- 隠密型だけの人の国籍の割合と「Data/identity theft」のスコアの順位相関: {f(wci.get('covert_vs_data'))}（{wci.get('n_covert')} か国）", ""]
    return "\n".join(L) + "\n"


def spearman(xs, ys):
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for k in range(i, j + 1):
                r[o[k]] = (i + j) / 2 + 1
            i = j + 1
        return r

    if len(xs) < 5:
        return None
    rx, ry = rank(xs), rank(ys)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den else None


def wci_check(people):
    """国籍の割合と WCI の国別スコアの順位相関。WCI に載っている国か、本データに 1 人以上いる国を対象にする。"""
    path = P("wci", "wci_scores.csv")
    if not os.path.exists(path):
        return None
    sys.path.insert(0, HERE)
    from merge import country as norm_country
    sc = {norm_country(r["country"]): r for r in csv.DictReader(open(path, encoding="utf-8"))}
    out = {}
    for t, col, key in (("overt_only", "attacks_extortion", "overt_vs_attack"),
                        ("covert_only", "data_identity_theft", "covert_vs_data")):
        w = Counter()
        for r in people:
            if r["t"] == t and r["nats"]:
                for c in r["nats"]:
                    w[c] += 1 / len(r["nats"])
        countries = sorted(set(w) | {c for c, v in sc.items() if float(v[col] or 0) > 0})
        xs = [w.get(c, 0.0) for c in countries]
        ys = [float(sc[c][col] or 0) if c in sc else 0.0 for c in countries]
        out[key] = spearman(xs, ys)
        out["n_" + t.split("_")[0]] = len(countries)
    return out


def main():
    test = "--test" in sys.argv
    n_ids, n_missing = complete()
    if n_missing and not test:
        sys.exit(f"コード化がそろっていない（{n_ids} 件中 {n_missing} 件がまだ）。途中の集計は出さない。")
    if not test:
        n2 = second_missing()
        if n2:
            sys.exit(f"2 つ目のモデルの判定がそろっていない（{n2} 件がまだ）。途中の集計は出さない。")
        for need in ("persons.csv", "persons_doj.csv", "agreement.json"):
            if not os.path.exists(P(need)):
                sys.exit(f"{need} がない。merge.py → merge.py --only doj → agreement.py の順に先に動かす。")
        newest = max(os.path.getmtime(x) for x in glob.glob(P("coded", "*.jsonl")) + glob.glob(P("coded2", "*.jsonl"))
                     + [os.path.join(HERE, "merge.py")])
        for need in ("persons.csv", "persons_doj.csv", "agreement.json"):
            if os.path.getmtime(P(need)) < newest:
                sys.exit(f"{need} がコード化の出力より古い。merge.py → merge.py --only doj → agreement.py を動かし直す。")
    rows = load(P("persons.csv"))
    base = build(rows)
    main_r = run(base, "主な集計")
    ages = [r["age"] for r in base if r["t"] == "overt_only" and r["age"] is not None]
    main_r["overt_age_bimodal"] = bimodal(ages)
    ages_any = [r["age"] for r in base if r["t"] in ("overt_only", "both") and r["age"] is not None]
    main_r["overt_any_age_bimodal"] = bimodal(ages_any)
    in_base = {r["pid"] for r in base}
    adhoc = lambda r: set(r["sources"].split()) == {"nonus_adhoc"}
    main_r["excluded"] = {
        "対象の行為がない人": sum(1 for r in rows if not r["in_scope"]),
        "個別に探した記録だけの人": sum(1 for r in rows if r["in_scope"] and adhoc(r)),
        "集団としての記載だけの人": sum(1 for r in rows if r["in_scope"] and not adhoc(r) and not r["has_person_basis"]),
        "スキミングだけの人": sum(1 for r in rows if r["in_scope"] and not adhoc(r) and r["has_person_basis"]
                         and r["pid"] not in in_base),
    }
    robust = [run(people, label) for label, people in checks(rows, base)]
    doj = P("persons_doj.csv")
    if os.path.exists(doj):
        robust.append(run(build(load(doj)), "米司法省の記録だけ"))
    thecom = next(r for r in robust if "The Com" in r["label"])
    m_in, m_ex = main_r["point"]["age_median"]["overt_only"], thecom["point"]["age_median"]["overt_only"]
    main_r["c8_shift"] = None if m_in is None or m_ex is None else m_ex - m_in
    med_any = lambda people: (statistics.median([r["age"] for r in people if r["t"] in ("overt_only", "both") and r["age"] is not None])
                              if any(r["t"] in ("overt_only", "both") and r["age"] is not None for r in people) else None)
    a_in, a_ex = med_any(base), med_any(build(rows, keep=lambda r: not r["thecom"]))
    main_r["c8_shift_any"] = None if a_in is None or a_ex is None else a_ex - a_in
    sc = score(main_r, thecom)
    wci = wci_check(base)
    json.dump({"main": main_r, "robust": robust, "score": sc, "wci": wci, "B": B, "seed": SEED},
              open(P("results.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(P("results.md"), "w", encoding="utf-8").write(report(main_r, robust, sc, wci, len(rows)))
    print("書き出した:", P("results.md"))


if __name__ == "__main__":
    main()
