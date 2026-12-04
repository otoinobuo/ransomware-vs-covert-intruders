#!/usr/bin/env python3
"""r2/posthoc2/p3: 事後の集計。事前に決めた比較ではない。
r1/analysis.py・r1/agreement.py の関数だけを import する（main は呼ばない）。個人名は出力しない。
出力: p3.json, p3.md"""
import glob
import json
import os
import random
import re
import statistics
import sys
import unicodedata
from collections import Counter, defaultdict

# 集合の並び順（Python のハッシュの種）によって、同順位の並びと、一部のブートストラップ区間の端がわずかに変わる。
# 公開した出力はこの種で作ったものなので、ここで固定して流し直す。
if os.environ.get("PYTHONHASHSEED") != "17":
    os.environ["PYTHONHASHSEED"] = "17"
    os.execv(sys.executable, [sys.executable] + sys.argv)

HERE = os.path.dirname(os.path.abspath(__file__))
R1 = os.path.join(os.path.dirname(os.path.dirname(HERE)), "r1")
sys.path.insert(0, R1)
sys.dont_write_bytecode = True
import analysis as A  # noqa: E402
import agreement as G  # noqa: E402
from merge import name_forms, same_person, country as ncountry, norm_tokens, DEMONYMS, COUNTRY_ALIASES  # noqa: E402

B, SEED = A.B, A.SEED
J = lambda *a: os.path.join(R1, *a)
OUT = {}
MD = []
LAB = {"overt_only": "対峙型だけ", "covert_only": "隠密型だけ", "both": "両方", "none": "行為なし"}


def pc(x):
    return "—" if x is None else f"{100 * x:.1f}%"


def fx(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out + [""]


def pctile(v):
    v = sorted(v)
    return [v[int(0.025 * (len(v) - 1))], v[int(0.975 * (len(v) - 1))]] if len(v) >= B * 0.5 else [None, None]


# ---------- 入力 ----------
def read_jsonl(pattern, key=None):
    out = {}
    for f in sorted(glob.glob(pattern)):
        for line in open(f, encoding="utf-8"):
            try:
                r = json.loads(line)
            except Exception:
                continue
            out[r.get("id")] = r
    return out


first = read_jsonl(J("coded", "out_*.jsonl"))
second_raw = read_jsonl(J("coded2", "qwen_*.jsonl"))
second = {i: r["parsed"] for i, r in second_raw.items() if isinstance(r.get("parsed"), dict)}
index = json.load(open(J("chunks", "index.json"), encoding="utf-8"))
doj_chunk = {x["id"]: x["chunk"] for x in index}
GROUP = lambda c: "対峙型の側(001-014)" if c <= 14 else "国家関係(015-023)" if c <= 23 else "隠密型の側(024-045)"
GROUPS3 = ["対峙型の側(001-014)", "国家関係(015-023)", "隠密型の側(024-045)"]
OTHER = "米国以外・制裁(束の群の外)"
rec_group = lambda i: GROUP(doj_chunk[i]) if i in doj_chunk else OTHER
# 束の中の位置（束の本文の ### ID 行の順）
pos5 = {}
for f in sorted(glob.glob(J("chunks", "chunk_*.txt"))):
    ids = [int(m) for m in re.findall(r"^### ID (\d+) \|", open(f, encoding="utf-8").read(), re.M)]
    for k, i in enumerate(ids):
        pos5[i] = min(4, int(5 * k / len(ids)))
assert set(pos5) == set(doj_chunk), (len(pos5), len(doj_chunk))

rows = A.load(J("persons.csv"))
base = A.build(rows)
OUT["n_main"] = len(base)
MD += ["# 事後の集計 p3", "",
       "事後の集計。事前に決めた比較ではない。すべて r1/ の出力を読むだけで作った（個人名は出さない）。", ""]

# ---------- 1 ----------
MD += ["## 1. 主な集計の 649 人の一致", ""]
TS = ["overt_only", "covert_only", "both"]
cols = TS + ["none", "not_found", ""]
tab = Counter((r["t"], r["type_second"]) for r in base)
OUT["item1_table"] = {f"{a}|{b}": n for (a, b), n in tab.items()}
MD += [f"n = {len(base)} 人。行 = 1 次（Claude）の型、列 = 2 つ目（qwen）の型。not_found = 2 つ目が同じ人を見つけなかった。空 = type_second が空（該当 {tab.get(('overt_only', ''), 0) + tab.get(('covert_only', ''), 0) + tab.get(('both', ''), 0)} 人）。", ""]
MD += table(["1 次＼2 つ目"] + [LAB.get(c, c or "空") if c != "not_found" else "not_found" for c in cols] + ["計"],
            [[LAB[t]] + [tab.get((t, c), 0) for c in cols] + [sum(tab.get((t, c), 0) for c in cols)] for t in TS])
pairs = [(r["t"], r["type_second"]) for r in base]
fnd = [p for p in pairs if p[1] not in ("not_found", "")]
agree = lambda ps: sum(a == b for a, b in ps) / len(ps) if ps else None
OUT["item1"] = {"n": len(pairs), "agree_all": agree(pairs), "kappa_all": G.kappa(pairs),
                "n_found": len(fnd), "agree_found": agree(fnd), "kappa_found": G.kappa(fnd),
                "by_group": {t: {"n": sum(1 for a, _ in pairs if a == t), "agree": agree([p for p in pairs if p[0] == t]),
                                 "n_found": sum(1 for a, _ in fnd if a == t), "agree_found": agree([p for p in fnd if p[0] == t])}
                             for t in TS}}
o = OUT["item1"]
MD += table(["範囲", "n", "一致率", "κ"],
            [["649 人全員（not_found も不一致に数える）", o["n"], pc(o["agree_all"]), fx(o["kappa_all"])],
             ["2 つ目が見つけた人だけ", o["n_found"], pc(o["agree_found"]), fx(o["kappa_found"])]])
MD += ["群別（1 次の型ごとの一致率）", ""]
MD += table(["1 次の型", "n（全員）", "一致率（全員）", "n（見つけた人）", "一致率（見つけた人）"],
            [[LAB[t], v["n"], pc(v["agree"]), v["n_found"], pc(v["agree_found"])] for t, v in o["by_group"].items()])
SING = {"overt_only", "covert_only", "both"}
v_first = [(r["t"], r) for r in base]


def variant(fn):
    c = Counter(fn(r) for r in base)
    O_, C_, B_ = c["overt_only"], c["covert_only"], c["both"]
    return {"overt_only": O_, "covert_only": C_, "both": B_, "excluded": sum(v for k, v in c.items() if k not in SING),
            "cross_from_overt": B_ / (O_ + B_) if O_ + B_ else None, "cross_from_covert": B_ / (C_ + B_) if C_ + B_ else None}


def v_second(r):  # 2 つ目の型を主に。2 つ目が型を付けなかった人（none・not_found）は 1 次の型のまま
    return r["type_second"] if r["type_second"] in SING else r["t"]


def v_either(r):  # どちらかが両方 → 両方。それ以外は 1 次の型
    return "both" if "both" in (r["t"], r["type_second"]) else r["t"]


def v_strict(r):  # 両方のモデルが両方のときだけ両方。1 次が両方で 2 つ目が単一型なら 2 つ目の型。2 つ目が不明なら除く
    if r["t"] == "both":
        if r["type_second"] == "both":
            return "both"
        return r["type_second"] if r["type_second"] in ("overt_only", "covert_only") else "excluded"
    return r["t"]


V = {"1 次の型（主な集計）": variant(lambda r: r["t"]), "2 つ目の型を主にした場合": variant(v_second),
     "どちらかが両方なら両方": variant(v_either), "両方のモデルが両方のときだけ両方": variant(v_strict)}
OUT["item1_variants"] = V
MD += ["3 通りの型の付け方（n = 人数。除外 = 型を決められず除いた人）", ""]
MD += table(["付け方", "対峙型だけ", "隠密型だけ", "両方", "除外", "対峙型の行為がある人のうち隠密型もある割合", "隠密型の行為がある人のうち対峙型もある割合"],
            [[k, v["overt_only"], v["covert_only"], v["both"], v["excluded"], pc(v["cross_from_overt"]), pc(v["cross_from_covert"])] for k, v in V.items()])
MD += ["注: 2 つ目の型を主にした場合は、2 つ目が none・not_found の人（" + str(sum(1 for r in base if r["type_second"] not in SING)) + " 人）を 1 次の型のままにした。"
       "どちらかが両方の場合で、1 次が対峙型だけ・2 つ目が隠密型だけの 1 人は 1 次の型のまま。", ""]

# ---------- 2, 3: 記録・人の突き合わせ ----------
ids = sorted(set(first) & set(second))
PL = lambda p: G.type_label(p)
only2, matched = [], []  # matched: (rid, label1, label2)
for i in ids:
    Aps = [p for p in first[i].get("persons") or [] if isinstance(p, dict) and isinstance(p.get("name"), str)]
    Bq = [p for p in second[i].get("persons") or [] if isinstance(p, dict) and isinstance(p.get("name"), str)]
    used = set()
    for p in Aps:
        fa = name_forms(p["name"], p.get("aliases"))
        hit = None
        for j, q in enumerate(Bq):
            if j in used:
                continue
            fb = name_forms(q["name"], [])
            if fa and fb and (fa[0] == fb[0] or any(same_person(x, y) for x in fa for y in fb)):
                hit = j
                break
        if hit is None:
            continue
        used.add(hit)
        matched.append((i, PL(p), PL(Bq[hit])))
    for j, q in enumerate(Bq):
        if j not in used:
            only2.append((i, q))
OUT["n_ids"] = len(ids)
OUT["n_matched"] = len(matched)
OUT["n_only2"] = len(only2)
MD += ["## 2. 2 つ目だけが拾った記載", "",
       f"2 つ目だけが拾った記載は {len(only2)} 件（agreement.py と同じ数え方。agreement.json の 585 と{'一致' if len(only2) == 585 else '不一致'}）。両方が見た記録は {len(ids)} 件。", ""]
sc1 = Counter(first[i].get("in_scope") for i, _ in only2)
OUT["item2"] = {"first_in_scope": dict(sc1), "type2": dict(Counter(PL(q) for _, q in only2)),
                "scope2": dict(Counter(q.get("scope", "in") for _, q in only2)),
                "type2_by_first_no": dict(Counter(PL(q) for i, q in only2 if first[i].get("in_scope") == "no")),
                "scope2_by_first_no": dict(Counter(q.get("scope", "in") for i, q in only2 if first[i].get("in_scope") == "no"))}
n_no = sc1.get("no", 0)
MD += [f"- 1 次が「対象外」とした記録に出るもの: {n_no} 件 / {len(only2)} 件（{pc(n_no / len(only2))}）。1 次の判定の内訳: " + "、".join(f"{k} {v}" for k, v in sc1.most_common()) + "。", ""]
O2 = OUT["item2"]
MD += table(["2 つ目が付けた型（scope が in 以外は「行為なし」に入る）", "全体 n", "うち 1 次が対象外の記録 n"],
            [[LAB[k], O2["type2"].get(k, 0), O2["type2_by_first_no"].get(k, 0)] for k in ["overt_only", "covert_only", "both", "none"]])
sk = sorted(set(O2["scope2"]) | set(O2["scope2_by_first_no"]))
MD += table(["2 つ目の scope", "全体 n", "うち 1 次が対象外の記録 n"], [[k, O2["scope2"].get(k, 0), O2["scope2_by_first_no"].get(k, 0)] for k in sk])
nb = Counter(rec_group(i) for i in ids if first[i].get("in_scope") == "no" and second[i].get("in_scope") == "yes")
OUT["item2"]["no_yes_by_group"] = dict(nb)
MD += [f"1 次が no・2 つ目が yes の記録（計 {sum(nb.values())}）の束の群別（n）", ""]
MD += table(["束の群", "n"], [[g, nb.get(g, 0)] for g in GROUPS3 + [OTHER]] + [["計", sum(nb.values())]])
tot = Counter(rec_group(i) for i in ids)
MD += ["（参考）束の群ごとの両方が見た記録数: " + "、".join(f"{g} {tot.get(g, 0)}" for g in GROUPS3 + [OTHER]), ""]

# ---------- 3 ----------
MD += ["## 3. 束の文脈（米司法省の記録だけ）", ""]
doj_m = [(i, a, b) for i, a, b in matched if i in doj_chunk]
OUT["item3_n_matched_doj"] = len(doj_m)
MD += [f"名前で対応が取れた記載は米司法省の記録で {len(doj_m)} 件（全体 {len(matched)} 件）。位置の 5 分位は束の本文の記録の並び順の前から 1〜5。", ""]


def cut(key):
    res = {}
    for k in sorted({key(i) for i, _, _ in doj_m}):
        ps = [(a, b) for i, a, b in doj_m if key(i) == k]
        res[k] = {"n": len(ps), "agree": agree(ps), "kappa": G.kappa(ps)}
    return res


def cut_scope(key):
    res = {}
    for k in sorted({key(i) for i in ids if i in doj_chunk}):
        ps = [(first[i].get("in_scope"), second[i].get("in_scope")) for i in ids if i in doj_chunk and key(i) == k]
        res[k] = {"n": len(ps), "agree": agree(ps), "kappa": G.kappa(ps)}
    return res


kg, kq = (lambda i: GROUP(doj_chunk[i])), (lambda i: pos5[i] + 1)
OUT["item3"] = {"type_by_group": cut(kg), "type_by_pos": cut(kq), "scope_by_group": cut_scope(kg), "scope_by_pos": cut_scope(kq)}
for nm, key in (("型の一致（名前で対応が取れた記載）: 束の群別", "type_by_group"), ("型の一致: 束の中の位置（5 分位）別", "type_by_pos"),
                ("対象かどうかの一致（記録単位）: 束の群別", "scope_by_group"), ("対象かどうかの一致（記録単位）: 束の中の位置別", "scope_by_pos")):
    MD += [nm, ""]
    MD += table(["区分", "n", "一致率", "κ（参考。n が小さいと不安定）"], [[k, v["n"], pc(v["agree"]), fx(v["kappa"])] for k, v in OUT["item3"][key].items()])
dirs = defaultdict(Counter)
for i, a, b in doj_m:
    if a != b:
        dirs[GROUP(doj_chunk[i])][f"{LAB[a]} → {LAB[b]}"] += 1
OUT["item3"]["disagree_direction_by_group"] = {g: dict(c) for g, c in dirs.items()}
allk = sorted({k for c in dirs.values() for k in c}, key=lambda k: -sum(c[k] for c in dirs.values()))
MD += ["食い違いの向き（1 次 → 2 つ目。n。名前で対応が取れた記載のうち不一致のもの）", ""]
MD += table(["向き"] + GROUPS3 + ["計"], [[k] + [dirs[g][k] for g in GROUPS3] + [sum(dirs[g][k] for g in GROUPS3)] for k in allk]
            + [["不一致の計"] + [sum(dirs[g].values()) for g in GROUPS3] + [sum(sum(c.values()) for c in dirs.values())]])

# ---------- 4 ----------
MD += ["## 4. 欠測の扱い", ""]
G3 = {t: [r for r in base if r["t"] == t] for t in TS}
al = {}
for t, v in G3.items():
    n = len(v)
    k = lambda c: sum(1 for r in v if r["custody"] == c)
    ns, at = k("not_stated"), k("at_large")
    other = n - ns - at - sum(k(c) for c in A.DETAINED)
    al[t] = {"n": n, "not_stated": ns, "at_large": at, "other": other,
             "main": at / (n - ns) if n - ns else None, "all_at_large": (at + ns) / n, "all_detained": at / n}
OUT["item4_custody"] = al
d = lambda key: al["overt_only"][key] - al["covert_only"][key]
OUT["item4_custody_diff"] = {k: d(k) for k in ("main", "all_at_large", "all_detained")}
MD += ["未逮捕の割合（分母は各群の全員。「主な集計」だけ分母が記載ありの人。身柄が deceased などの人は " + str(sum(v["other"] for v in al.values())) + " 人）", ""]
MD += table(["群", "n", "記載なし n", "主な集計（記載ありだけ）", "記載なし = 全員未逮捕", "記載なし = 全員確保済み"],
            [[LAB[t], v["n"], v["not_stated"], pc(v["main"]), pc(v["all_at_large"]), pc(v["all_detained"])] for t, v in al.items()]
            + [["差（対峙型だけ − 隠密型だけ、ポイント）", "", "", pc(d("main")), pc(d("all_at_large")), pc(d("all_detained"))]])


def conc3(people):
    return A.conc(people)


fill = []
for r in base:
    q = dict(r)
    if not q["nats"] and q["residence"]:
        q["nats"] = [ncountry(q["residence"]) or q["residence"]]
    fill.append(q)
nat = {}
for lab, src in (("国籍だけ（主な集計）", base), ("国籍がなければ居住国で補う", fill)):
    nat[lab] = {}
    for t in TS:
        v = [r for r in src if r["t"] == t]
        t3, h, top = A.conc(v)
        nat[lab][t] = {"n_with_country": sum(1 for r in v if r["nats"]), "top3": t3, "hhi": h, "top": {k: round(x, 2) for k, x in top.items()}}
OUT["item4_nat"] = nat
MD += ["国籍の集中（上位 3 か国の割合と HHI。分母は国が分かる人）", ""]
rowsn = []
for lab in nat:
    for t in TS:
        v = nat[lab][t]
        rowsn.append([lab, LAB[t], v["n_with_country"], pc(v["top3"]), fx(v["hhi"])])
    rowsn.append([lab, "差（対峙型だけ − 隠密型だけ）", "", pc(nat[lab]["overt_only"]["top3"] - nat[lab]["covert_only"]["top3"]),
                  fx(nat[lab]["overt_only"]["hhi"] - nat[lab]["covert_only"]["hhi"])])
MD += table(["国の入力", "群", "n", "上位 3 か国", "HHI"], rowsn)
Cn = [r for r in base if r["t"] == "covert_only" and r["nats"]]
k = nat["国籍だけ（主な集計）"]["overt_only"]["n_with_country"]
rng = random.Random(SEED)
dr3, drh = [], []
for _ in range(B):
    s = rng.sample(Cn, k)
    t3, h, _ = A.conc(s)
    dr3.append(t3)
    drh.append(h)
OUT["item4_subsample"] = {"k": k, "pool": len(Cn), "B": B,
                          "top3": {"median": statistics.median(dr3), "ci95": pctile(dr3)},
                          "hhi": {"median": statistics.median(drh), "ci95": pctile(drh)}}
S = OUT["item4_subsample"]
MD += [f"隠密型だけ（国籍あり {len(Cn)} 人）から対峙型だけの国籍あり人数と同じ {k} 人を非復元で {B} 回抜いた分布（種 {SEED}）", ""]
MD += table(["指標", "中央値", "95% の幅（百分位）", "対峙型だけの実測"],
            [["上位 3 か国の割合", pc(S["top3"]["median"]), f"[{pc(S['top3']['ci95'][0])}, {pc(S['top3']['ci95'][1])}]", pc(nat['国籍だけ（主な集計）']['overt_only']['top3'])],
             ["HHI", fx(S["hhi"]["median"]), f"[{fx(S['hhi']['ci95'][0])}, {fx(S['hhi']['ci95'][1])}]", fx(nat['国籍だけ（主な集計）']['overt_only']['hhi'])]])

# ---------- 5 ----------
MD += ["## 5. World Cybercrime Index", ""]
pt = A.wci_check(base)
events = defaultdict(list)
for r in base:
    events[r["event"]].append(r)
keys = sorted(events)
rng = random.Random(SEED)
d1, d2 = [], []
for _ in range(B):
    smp = [r for e in rng.choices(keys, k=len(keys)) for r in events[e]]
    w = A.wci_check(smp)
    if w["overt_vs_attack"] is not None:
        d1.append(w["overt_vs_attack"])
    if w["covert_vs_data"] is not None:
        d2.append(w["covert_vs_data"])
nc = {}
for t in ("overt_only", "covert_only"):
    w = Counter()
    for r in base:
        if r["t"] == t:
            for c in r["nats"]:
                w[c] += 1
    nc[t] = len(w)
OUT["item5"] = {"point": pt, "ci_overt_vs_attack": pctile(d1) + [len(d1)], "ci_covert_vs_data": pctile(d2) + [len(d2)],
                "events": len(keys), "n_countries_with_person": nc}
MD += [f"事件単位のブートストラップ {B} 回（種 {SEED}、事件 {len(keys)} 件）、百分位の 95% 区間。", ""]
MD += table(["順位相関", "点推定", "95% 区間", "使えた回数", "n（国の数、WCI に載る国との和）"],
            [["対峙型だけ × Attacks and extortion", fx(pt["overt_vs_attack"]), f"[{fx(pctile(d1)[0])}, {fx(pctile(d1)[1])}]", len(d1), pt["n_overt"]],
             ["隠密型だけ × Data/identity theft", fx(pt["covert_vs_data"]), f"[{fx(pctile(d2)[0])}, {fx(pctile(d2)[1])}]", len(d2), pt["n_covert"]]])
MD += ["国籍が 1 人以上いる国の数: " + f"対峙型だけ {nc['overt_only']} か国、隠密型だけ {nc['covert_only']} か国。", ""]

# ---------- 6 ----------
MD += ["## 6. 正規表現との突き合わせ（米司法省の束の本文）", "",
       "正規表現は単純なもの。氏名と属性は、本文中で属性の直前にある姓（年齢は「氏名, 数字,」の氏名の最後の語）で記載に対応させた。"
       "1 次が値を持つ = mentions.jsonl の同じ記録で同じ姓の記載のどれかに値がある。", ""]
mentions = defaultdict(list)
for line in open(J("mentions.jsonl"), encoding="utf-8"):
    m = json.loads(line)
    if m["rid"] in doj_chunk:
        mentions[m["rid"]].append(m)


def fold(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c))


def surname(name):
    t = norm_tokens(name)
    return t[-1] if t else None


texts = {}
for f in sorted(glob.glob(J("chunks", "chunk_*.txt"))):
    for blk in re.split(r"^### ID ", open(f, encoding="utf-8").read(), flags=re.M)[1:]:
        texts[int(blk.split(" ", 1)[0])] = blk.split("\n", 1)[1]
NAME = r"((?:[A-Z][A-Za-z'’\-\.]+|[A-Z]\.)(?:\s+(?:[A-Z][A-Za-z'’\-\.]+|[A-Z]\.|[a-z]{1,3})){0,3})"
RE_AGE1 = re.compile(NAME + r",\s*(\d{2}),")
RE_AGE2 = re.compile(NAME + r",?\s+(?:is |was )?aged\s+(\d{2})\b")
RE_AGE3 = re.compile(r"\baged\s+(\d{2})\b")
KNOWN = set(DEMONYMS.values()) | set(COUNTRY_ALIASES.values())
CAP = r"[A-Z][A-Za-z\.]+"
RE_NAT = [re.compile(r"\b(?:a|an|A|An)\s+((?:" + CAP + r")(?:\s+" + CAP + r")?)\s+(?:national|citizen)\b"),
          re.compile(r"\b(?:citizen|national)s? of\s+(?:the\s+)?(" + CAP + r"(?:\s+" + CAP + r"){0,2})"),
          re.compile(r"\b(" + CAP + r")\s+(?:citizen|national)s?\b")]


def to_country(s):
    w = s.split()
    for n in range(len(w), 0, -1):
        c = ncountry(" ".join(w[:n]))
        if c in KNOWN:
            return c
    return None


age_hits, nat_hits = set(), set()  # (rid, surname, value)
for rid, tx in texts.items():
    tx = fold(tx)
    for rx in (RE_AGE1, RE_AGE2):
        for m in rx.finditer(tx):
            a = int(m.group(2))
            s = surname(m.group(1))
            if s and 10 <= a <= 90:
                age_hits.add((rid, s, a))
    low = tx.lower()
    sn = {surname(x["name"]) for x in mentions.get(rid, []) if surname(x["name"])}
    for rx in RE_AGE3.finditer(tx):  # 「aged 34」: 直前 80 字で最も近い姓を持つ人
        a = int(rx.group(1))
        best = max(((low.rfind(s, max(0, rx.start() - 80), rx.start()), s) for s in sn), default=(-1, None))
        if best[0] >= 0 and 10 <= a <= 90:
            age_hits.add((rid, best[1], a))
    for rx in RE_NAT:
        for m in rx.finditer(tx):
            c = to_country(m.group(1))
            if not c:
                continue
            best = max(((low.rfind(s, max(0, m.start() - 250), m.start()), s) for s in sn), default=(-1, None))
            if best[0] >= 0:
                nat_hits.add((rid, best[1], c))
            else:
                nat_hits.add((rid, None, c))


def cmp(hits, getv, closeness=None):
    res = Counter()
    kinds = Counter()
    for rid, s, v in hits:
        ms = [x for x in mentions.get(rid, []) if s and surname(x["name"]) == s]
        if not ms:
            res["no_person"] += 1
            kinds["1 次に同じ姓の人がいない"] += 1
            continue
        res["person_found"] += 1
        vals = set().union(*[getv(x) for x in ms])
        if not vals:
            kinds["1 次は値なし"] += 1
        elif v in vals:
            res["match"] += 1
        else:
            kinds[closeness(v, vals) if closeness else "別の値"] += 1
        if vals:
            res["first_has_value"] += 1
    res["n_regex"] = len(hits)
    return dict(res), dict(kinds)


def age_close(v, vals):
    dmin = min(abs(v - a) for a in vals)
    return "年齢が 1〜2 歳ずれ" if dmin <= 2 else "年齢が 3 歳以上ずれ"


ages_of = lambda x: {int(x["age"])} if x.get("age") is not None else set()
nats_of = lambda x: {c for c in (ncountry(n) for n in (x.get("nationality") or []) if isinstance(n, str)) if c}
ra, ka = cmp(age_hits, ages_of, age_close)
rn, kn = cmp(nat_hits, nats_of)
OUT["item6"] = {"age": {"counts": ra, "kinds": ka}, "nationality": {"counts": rn, "kinds": kn}, "n_records_text": len(texts)}
ins = lambda hits: {h for h in hits if first.get(h[0], {}).get("in_scope") != "no"}
ra2, ka2 = cmp(ins(age_hits), ages_of, age_close)
rn2, kn2 = cmp(ins(nat_hits), nats_of)
OUT["item6"]["age_first_in_scope_only"] = {"counts": ra2, "kinds": ka2}
OUT["item6"]["nationality_first_in_scope_only"] = {"counts": rn2, "kinds": kn2}
rowsx = []
for nm, r_, k_ in (("年齢（全記録）", ra, ka), ("国籍（全記録）", rn, kn), ("年齢（1 次が対象外としなかった記録だけ）", ra2, ka2),
                   ("国籍（1 次が対象外としなかった記録だけ）", rn2, kn2)):
    pf, fh, mt = r_.get("person_found", 0), r_.get("first_has_value", 0), r_.get("match", 0)
    rowsx.append([nm, r_["n_regex"], r_.get("no_person", 0), pf, fh, mt, pc(mt / fh if fh else None), pc(mt / pf if pf else None)])
MD += table(["属性", "正規表現が拾えた記載 n（記録・姓・値の重複なし）", "1 次の記載に対応できず n", "対応できた n", "うち 1 次も値を持つ n", "うち一致 n",
             "一致 / 1 次も値を持つ", "一致 / 対応できた"], rowsx)
for nm, k_ in (("年齢（全記録）", ka), ("国籍（全記録）", kn), ("年齢（1 次が対象外としなかった記録だけ）", ka2), ("国籍（1 次が対象外としなかった記録だけ）", kn2)):
    MD += [f"{nm}の食い違い・欠落の種類（n）: " + "、".join(f"{a} {b}" for a, b in sorted(k_.items(), key=lambda x: -x[1])), ""]
MD += ["注: 国籍の正規表現は merge.py の国名・国民名の表にある語だけを国として数えた。人との対応は姓の近さだけなので、"
       "対応の誤りで食い違いが過大になる側の誤差を含む。", ""]

json.dump(OUT, open(os.path.join(HERE, "p3.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(HERE, "p3.md"), "w", encoding="utf-8").write("\n".join(MD))
print("done", len(MD))
