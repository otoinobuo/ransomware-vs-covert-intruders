#!/usr/bin/env python3
"""R1: コード化の出力（指示文 v1 の形）を検査し、名寄せして人物表を作る。

入力:
  r1/chunks*/index.json     記録の一覧（id・url・date・title・source）。source がなければ doj
  r1/coded/out_*.jsonl      1 次のコード化（Claude Sonnet）
  r1/coded2/*.jsonl         2 つ目のモデル（second_model.py の出力。あれば）
  r1/extradition/extradition_treaties.csv   米国と引渡条約のある国（あれば）
出力（どれも作業表。人名を含むので公開しない）:
  r1/persons.csv            人物表（1 人 1 行）
  r1/mentions.jsonl         記録ごとの人（名寄せ後の pid つき）
  r1/merge_groups.txt       綴り違いをまとめた組の一覧
  r1/merge_report.md        検査の結果と人数（型別の属性の集計は出さない）

名寄せの規則は r0/overt_merge.py と同じ（氏名の語の包含、または姓と名がほぼ同じ）。
別人をまとめないための歯止めを 1 つ足した: 両方に生年が分かるとき（生年月日、または年齢と
記録の日付）、生年が 2 年を超えて違えばまとめない。
"""
import csv
import glob
import json
import os
import re
import sys
import unicodedata
from collections import defaultdict
from difflib import SequenceMatcher

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("R1_DIR", HERE)
P = lambda *a: os.path.join(BASE, *a)

OUT_REASONS = {"not_cyber", "insider_only", "fraud_only", "funds_theft_only", "ddos_only",
               "sim_swap_only", "sextortion_individual", "child_exploitation", "enabler_only",
               "destruction_only", "victim_side_only", "announcement", "other"}
COVERT = ["espionage", "bank_trojan", "stealer", "access_broker", "market_admin", "skimming",
          "card", "db_sale", "other_covert"]
OVERT = ["ransomware", "extortion_only"]
ROLES = {"develop", "operate", "intrude", "access_supply", "negotiate", "launder",
         "market_admin", "vendor", "other"}
SCOPES = {"in", "enabler_only", "insider_only", "out_other"}
CUSTODY = {"extradited", "arrested", "held_abroad", "at_large", "deceased", "not_stated"}
STAGES = ["sanction", "wanted", "charged", "convicted", "sentenced"]
MOTIVES = {"sale_or_misuse", "ransom", "reputation", "curiosity", "state_task", "other"}

FSU = {"Russia", "Ukraine", "Belarus", "Moldova", "Estonia", "Latvia", "Lithuania", "Georgia",
       "Armenia", "Azerbaijan", "Kazakhstan", "Kyrgyzstan", "Tajikistan", "Turkmenistan", "Uzbekistan"}
ANGLO = {"United States", "United Kingdom", "Canada", "Australia", "New Zealand", "Ireland"}

# 英語圏の若年層の集団（The Com 系）。集団名にこの語が入っていれば印を付ける。結果を見る前に決めた一覧。
THECOM = ["the com", "scattered spider", "lapsus", "0ktapus", "octo tempest", "unc3944",
          "muddled libra", "star fraud", "starfraud", "scattered lapsus"]

COUNTRY_ALIASES = {
    "russian federation": "Russia", "russia": "Russia", "ussr": "Russia", "soviet union": "Russia",
    "united states": "United States", "united states of america": "United States", "usa": "United States",
    "u.s.": "United States", "us": "United States", "u.s.a.": "United States", "america": "United States",
    "united kingdom": "United Kingdom", "uk": "United Kingdom", "u.k.": "United Kingdom",
    "great britain": "United Kingdom", "britain": "United Kingdom", "england": "United Kingdom",
    "scotland": "United Kingdom", "wales": "United Kingdom", "northern ireland": "United Kingdom",
    "people's republic of china": "China", "prc": "China", "china": "China",
    "democratic people's republic of korea": "North Korea", "dprk": "North Korea", "north korea": "North Korea",
    "republic of korea": "South Korea", "south korea": "South Korea", "korea": "South Korea",
    "islamic republic of iran": "Iran", "iran": "Iran",
    "republic of moldova": "Moldova", "moldova": "Moldova",
    "the netherlands": "Netherlands", "netherlands": "Netherlands", "holland": "Netherlands",
    "czech republic": "Czechia", "czechia": "Czechia",
    "republic of ireland": "Ireland", "ireland": "Ireland",
    "kyrgyz republic": "Kyrgyzstan", "kyrgyzstan": "Kyrgyzstan",
    "viet nam": "Vietnam", "vietnam": "Vietnam",
    "türkiye": "Turkey", "turkiye": "Turkey", "turkey": "Turkey",
    "uae": "United Arab Emirates", "united arab emirates": "United Arab Emirates",
    "republic of north macedonia": "North Macedonia", "macedonia": "North Macedonia",
    "north macedonia": "North Macedonia",
    "ivory coast": "Cote d'Ivoire", "côte d'ivoire": "Cote d'Ivoire", "cote d'ivoire": "Cote d'Ivoire",
    "hong kong": "Hong Kong", "puerto rico": "United States",
}
# 国籍の形容詞で返ってきた場合の直し
DEMONYMS = {
    "russian": "Russia", "ukrainian": "Ukraine", "belarusian": "Belarus", "belarussian": "Belarus",
    "moldovan": "Moldova", "estonian": "Estonia", "latvian": "Latvia", "lithuanian": "Lithuania",
    "georgian": "Georgia", "armenian": "Armenia", "azerbaijani": "Azerbaijan", "kazakh": "Kazakhstan",
    "kazakhstani": "Kazakhstan", "kyrgyz": "Kyrgyzstan", "tajik": "Tajikistan", "turkmen": "Turkmenistan",
    "uzbek": "Uzbekistan", "american": "United States", "british": "United Kingdom",
    "canadian": "Canada", "australian": "Australia", "irish": "Ireland", "chinese": "China",
    "north korean": "North Korea", "iranian": "Iran", "romanian": "Romania", "bulgarian": "Bulgaria",
    "nigerian": "Nigeria", "israeli": "Israel", "german": "Germany", "french": "France",
    "dutch": "Netherlands", "polish": "Poland", "turkish": "Turkey", "indian": "India",
    "pakistani": "Pakistan", "vietnamese": "Vietnam", "brazilian": "Brazil", "spanish": "Spain",
    "italian": "Italy", "swedish": "Sweden", "finnish": "Finland", "swiss": "Switzerland",
    "syrian": "Syria", "venezuelan": "Venezuela", "mexican": "Mexico", "colombian": "Colombia",
}


def country(x):
    if not x or not isinstance(x, str):
        return None
    k = x.strip().strip(".").lower()
    if k in ("", "not_stated", "unknown", "none", "null", "n/a"):
        return None
    for kk in (x.strip().lower(), k, k.replace(".", "")):  # 「U.S.」「U.S」「US」のどれでも当たるように
        if kk in COUNTRY_ALIASES:
            return COUNTRY_ALIASES[kk]
        if kk in DEMONYMS:
            return DEMONYMS[kk]
    return x.strip().strip(".")


def sphere(nats, residence):
    """言語圏。国籍から機械的に付ける（国籍が欠測なら居住国）。複数の国籍は、旧ソ連 → 英語圏 → その他の順。"""
    base = nats or ([residence] if residence else [])
    if not base:
        return ""
    if any(c in FSU for c in base):
        return "fsu"
    if any(c in ANGLO for c in base):
        return "anglo"
    return "other"


def norm_tokens(name):
    s = unicodedata.normalize("NFKD", name or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^A-Za-z \-]", " ", s).lower().replace("-", " ")
    return [t for t in s.split() if len(t) > 1 and t not in ("jr", "sr", "ii", "iii", "aka")]


def sim(a, b):
    return SequenceMatcher(None, a, b).ratio()


# 姓の前に付く語。語の包含の「2 語以上」には数えない（別名「Dos Santos」のような姓だけの形で別人をまとめないため）。
PARTICLES = {"de", "da", "do", "dos", "das", "del", "della", "di", "la", "le", "los", "las", "van", "von", "der",
             "den", "al", "el", "bin", "ibn", "abu", "ben"}


def same_person(ta, tb):
    if len(ta) < 2 or len(tb) < 2:
        return False
    sa, sb = set(ta), set(tb)
    if len((sa & sb) - PARTICLES) >= 2 and (sa <= sb or sb <= sa):
        return True
    if abs(len(ta[-1]) - len(tb[-1])) > 3:
        return False
    if sim(ta[-1], tb[-1]) >= 0.85 and sim(ta[0], tb[0]) >= 0.80:
        return True
    return False


def name_forms(name, aliases):
    forms = [norm_tokens(name)]
    for a in aliases or []:
        if isinstance(a, str):
            t = norm_tokens(a)
            if len(t) >= 2:
                forms.append(t)
    return [f for f in forms if f]


class UF:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        self.p[self.find(a)] = self.find(b)


def birth_year(m):
    if m.get("dob") and re.match(r"\d{4}", str(m["dob"])):
        return int(str(m["dob"])[:4]), 0
    if isinstance(m.get("age"), (int, float)) and m.get("date") and m.get("date_ok", True):
        return int(m["date"][:4]) - int(m["age"]), 1  # ±1 年の幅
    return None, None


def by_conflict(a, b):
    ya, sa = birth_year(a)
    yb, sb = birth_year(b)
    if ya is None or yb is None:
        return False
    return abs(ya - yb) > 2  # 年齢からの生年は ±1 年ずれるので、2 年までは同じ人としてよい


def load_index():
    idx = {}
    for f in sorted(glob.glob(P("chunks*", "index.json"))):
        for x in json.load(open(f, encoding="utf-8")):
            x.setdefault("source", "doj")
            idx[x["id"]] = x
    return idx


def validate(rec, problems):
    """決められた形・語から外れた箇所を problems に足し、直せるものは直す。"""
    rid = rec.get("id")
    if rec.get("in_scope") not in ("yes", "no", "unclear"):
        problems.append((rid, "in_scope", rec.get("in_scope")))
    if rec.get("in_scope") == "no" and rec.get("out_reason") not in OUT_REASONS:
        problems.append((rid, "out_reason", rec.get("out_reason")))
    for p in rec.get("persons") or []:
        if p.get("scope") not in SCOPES:
            problems.append((rid, "scope", p.get("scope")))
            p["scope"] = "in" if p.get("acts") else "out_other"
        if p.get("scope") == "in" and p.get("basis") not in ("person", "group"):
            problems.append((rid, "basis", p.get("basis")))
        acts = []
        for a in p.get("acts") or []:
            ok = (a.get("type") == "overt" and a.get("subtype") in OVERT) or \
                 (a.get("type") == "covert" and a.get("subtype") in COVERT)
            if not ok:
                problems.append((rid, "act", f"{a.get('type')}/{a.get('subtype')}"))
                if a.get("type") in ("overt", "covert"):
                    a["subtype"] = "extortion_only" if a["type"] == "overt" and a.get("subtype") not in OVERT else \
                        ("other_covert" if a["type"] == "covert" else a.get("subtype"))
                    acts.append(a)
            else:
                acts.append(a)
        p["acts"] = acts
        for r in p.get("roles") or []:
            if r not in ROLES:
                problems.append((rid, "role", r))
        p["roles"] = [r for r in p.get("roles") or [] if r in ROLES]
        if p.get("custody") not in CUSTODY:
            if p.get("scope") == "in":
                problems.append((rid, "custody", p.get("custody")))
            p["custody"] = "not_stated"
        if p.get("stage") not in STAGES:
            if p.get("scope") == "in":
                problems.append((rid, "stage", p.get("stage")))
            p["stage"] = None
        mot = p.get("motives")
        if isinstance(mot, str):
            mot = [mot]
        p["motives"] = [m for m in (mot or []) if m in MOTIVES]


def load_second():
    """2 つ目のモデルの判定を、記録 id → 解析済みの dict で返す。"""
    out = {}
    for f in sorted(glob.glob(P("coded2", "*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if "parsed" in r and isinstance(r["parsed"], dict):
                out[r["id"]] = r["parsed"]
    return out


def acts_type(acts):
    ts = {a["type"] for a in acts}
    if ts == {"overt"}:
        return "overt_only"
    if ts == {"covert"}:
        return "covert_only"
    if ts == {"overt", "covert"}:
        return "both"
    return ""


def main():
    idx = load_index()
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    suffix = f"_{only}" if only else ""
    if only:  # 出どころを 1 つに絞った人物表（「米司法省だけ」の確認用）
        idx = {k: v for k, v in idx.items() if v.get("source", "doj") == only}
    recs, problems, seen = [], [], set()
    for f in sorted(glob.glob(P("coded", "out_*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except Exception as e:
                problems.append((f, "json", repr(e)[:60]))
                continue
            if r.get("id") in seen:
                problems.append((r.get("id"), "duplicate_id", os.path.basename(f)))
                continue
            seen.add(r.get("id"))
            if r.get("id") not in idx:
                if not only:
                    problems.append((r.get("id"), "id_not_in_index", os.path.basename(f)))
                continue
            validate(r, problems)
            recs.append(r)
    missing = sorted(set(idx) - seen)

    # 記録ごとの人
    mentions = []
    for r in recs:
        if r.get("in_scope") != "yes":
            continue
        meta = idx[r["id"]]
        persons = r.get("persons") or []
        per_case = defaultdict(int)
        for p in persons:
            per_case[p.get("case") or 1] += 1
        listlike = meta.get("kind") in ("U", "R")
        for pn, p in enumerate(persons):
            forms = name_forms(p.get("name"), p.get("aliases"))
            if not forms or len(forms[0]) < 2:
                problems.append((r["id"], "name_too_short", p.get("name")))
                continue
            case = p.get("case") or 1
            nats = []
            for c in p.get("nationality") or []:
                c = country(c)
                if c and c not in nats:
                    nats.append(c)
            mentions.append(dict(
                rid=r["id"], date=meta["date"], url=meta["url"], source=meta.get("source", "doj"),
                case=case, case_key=f"{r['id']}#{case}" + (f"#{pn}" if listlike else ""),
                n_named=1 if listlike else per_case[case], date_ok=meta.get("date_src") != "sitemap",
                unnamed=r.get("unnamed_codefendants"),
                name=p["name"].strip(), forms=forms, scope=p.get("scope"), basis=p.get("basis"),
                acts=p.get("acts") or [], roles=p.get("roles") or [], flags=p.get("flags") or {},
                groups=[g for g in p.get("groups") or [] if isinstance(g, str)],
                malware=[g for g in p.get("malware") or [] if isinstance(g, str)],
                state_link=bool(p.get("state_link")), accomplices=bool(p.get("accomplices_stated")),
                age=p.get("age") if isinstance(p.get("age"), (int, float)) else None, dob=p.get("dob"),
                nationality=nats, residence=country(p.get("residence")),
                custody=p.get("custody"), stage=p.get("stage"), motives=p.get("motives") or [],
                amount_usd=p.get("amount_usd"), victims_n=p.get("victims_n"),
                investment=p.get("investment") or {},
            ))

    # 名寄せ
    # 歯止めは組の単位で掛ける（2026-12-04 訂正。対の単位だと、生年の分からない記載を間にはさんで
    # 生年の違う人や同じ記録の別の人がつながってしまう）。先に氏名が完全に同じ記載をまとめ、次に綴り違いと別名を見る。
    uf = UF(len(mentions))
    vetoed = 0
    vetoed_same_record = 0
    refused = []
    c_rids = {i: {m["rid"]} for i, m in enumerate(mentions)}
    c_years = {i: ([birth_year(m)[0]] if birth_year(m)[0] is not None else []) for i, m in enumerate(mentions)}

    def try_union(i, j, why):
        nonlocal vetoed, vetoed_same_record
        ri, rj = uf.find(i), uf.find(j)
        if ri == rj:
            return
        if c_rids[ri] & c_rids[rj]:
            vetoed_same_record += 1  # 同じ記録の中の別の人はまとめない
            refused.append(("same_record", why, mentions[i]["name"], mentions[j]["name"], mentions[i]["rid"], mentions[j]["rid"]))
            return
        if any(abs(a - b) > 2 for a in c_years[ri] for b in c_years[rj]):
            vetoed += 1  # 生年が 2 年を超えて違う
            refused.append(("birth_year", why, mentions[i]["name"], mentions[j]["name"], mentions[i]["rid"], mentions[j]["rid"]))
            return
        uf.union(ri, rj)
        r = uf.find(ri)
        c_rids[r] = c_rids[ri] | c_rids[rj]
        c_years[r] = c_years[ri] + c_years[rj]

    for i in range(len(mentions)):
        for j in range(i):
            if mentions[i]["forms"][0] == mentions[j]["forms"][0]:
                try_union(i, j, "exact")
    for i in range(len(mentions)):
        for j in range(i):
            if uf.find(i) == uf.find(j):
                continue
            a, b = mentions[i], mentions[j]
            if any(same_person(x, y) for x in a["forms"] for y in b["forms"]):
                try_union(i, j, "fuzzy")
    # 点検で確かめた組を手でまとめる（merge_overrides.tsv。根拠は記録の本文。2026-12-04、集計を動かす前）
    forced = 0
    ov = os.path.join(HERE, "merge_overrides.tsv")
    if os.path.exists(ov):
        at = {(m["rid"], m["name"]): i for i, m in enumerate(mentions)}
        for line in open(ov, encoding="utf-8").read().splitlines()[1:]:
            ra, na, rb, nb = line.split("\t")[:4]
            i, j = at.get((int(ra), na)), at.get((int(rb), nb))
            if i is None or j is None:
                if not only:
                    problems.append((ra, "override_not_found", f"{na} / {rb} {nb}"))
                continue  # --only などで片方の記録がないとき
            ri, rj = uf.find(i), uf.find(j)
            if ri != rj:
                uf.union(ri, rj)
                forced += 1
    with open(P(f"merge_refused{suffix}.txt"), "w", encoding="utf-8") as fh:
        for x in refused:
            fh.write("\t".join(str(v) for v in x) + "\n")
    groups = defaultdict(list)
    for i, m in enumerate(mentions):
        groups[uf.find(i)].append(m)

    # 事件 = 同じ記録・同じ事件に一緒に氏名が出た人どうしをつないだ連結成分
    pid_of = {}
    for n, (root, ms) in enumerate(sorted(groups.items(), key=lambda kv: min(m["rid"] for m in kv[1]))):
        for m in ms:
            m["pid"] = f"R{n + 1:04d}"
    pids = sorted({m["pid"] for m in mentions})
    pidx = {p: i for i, p in enumerate(pids)}
    euf = UF(len(pids))
    by_case = defaultdict(list)
    for m in mentions:
        by_case[m["case_key"]].append(m["pid"])
    for ps in by_case.values():
        for q in ps[1:]:
            euf.union(pidx[ps[0]], pidx[q])
    event_of = {p: f"E{euf.find(pidx[p]) + 1:04d}" for p in pids}
    event_size = defaultdict(int)
    for p in pids:
        event_size[event_of[p]] += 1

    # 引渡条約の表。yes = 1、no = 0、unclear = 欠測。表にない国は「条約なし」= 0（出どころは条約のある国を
    # 全部挙げた一覧なので）。米国に住む人は 1（米国の手が届く）。表にない国の名前は報告に出して、綴りの違いを確かめる。
    treaties = None
    tf = P("extradition", "extradition_treaties.csv")
    if os.path.exists(tf):
        treaties = {"United States": 1}
        for r in csv.DictReader(open(tf, encoding="utf-8")):
            v = r["in_force"].strip().lower()
            treaties[country(r["country"])] = 1 if v == "yes" else 0 if v == "no" else None

    second = load_second()

    def second_type(ms):
        """2 つ目のモデルが、同じ記録の同じ人に付けた型（記録をまたいで合わせる）。"""
        acts, found = [], False
        for m in ms:
            o = second.get(m["rid"])
            if not o:
                continue
            for q in o.get("persons") or []:
                if not isinstance(q, dict) or not isinstance(q.get("name"), str):
                    continue
                f2 = name_forms(q["name"], [])
                if f2 and any(same_person(x, y) for x in m["forms"] for y in f2):
                    found = True
                    if q.get("scope", "in") == "in":
                        acts += [a for a in q.get("acts") or [] if isinstance(a, dict) and a.get("type") in ("overt", "covert")]
        return (acts_type(acts) or "none") if found else "not_found"

    rows = []
    for pid in pids:
        ms = sorted([m for m in mentions if m["pid"] == pid], key=lambda m: (m["date"], m["rid"]))
        ins = [m for m in ms if m["scope"] == "in"]
        per = [m for m in ins if m["basis"] == "person"]
        acts_p = [a for m in per for a in m["acts"]]
        acts_all = [a for m in ins for a in m["acts"]]
        t_person, t_any = acts_type(acts_p), acts_type(acts_all)

        def subs(acts, t):
            return sorted({a["subtype"] for a in acts if a["type"] == t})

        def first_year(acts, t):
            ys = [a.get("start_year") for a in acts if a["type"] == t and isinstance(a.get("start_year"), int)]
            return min(ys) if ys else None

        base = ins  # 属性は、対象の行為がある記録の全部から取る（追記 24。根拠の水準では絞らない）
        own = per if per else ins  # その人についての印は、person の記録があればそこから、なければ集団の記載から
        age, age_src = None, ""
        for m in base:
            if m["age"] is not None:
                age, age_src = int(m["age"]), "stated"
                break
            if m["dob"] and re.match(r"\d{4}-\d{2}-\d{2}", str(m["dob"])) and m.get("date_ok", True):
                y, mo, d = (int(x) for x in str(m["dob"])[:10].split("-"))
                ry, rmo, rd = (int(x) for x in m["date"].split("-"))
                age, age_src = ry - y - ((rmo, rd) < (mo, d)), "dob"
                break
        nats = []
        for m in base:
            for c in m["nationality"]:
                if c not in nats:
                    nats.append(c)
        residence = next((m["residence"] for m in base if m["residence"]), None)
        custody = next((m["custody"] for m in reversed(base) if m["custody"] != "not_stated"), "not_stated")
        stages = [STAGES.index(m["stage"]) for m in base if m["stage"] in STAGES]
        solo = all(m["n_named"] == 1 and not m["accomplices"] and not m["groups"] and not m["unnamed"]
                   for m in ms)
        # 共犯がいると読める記載（conspiracy の罪名など）を使わない場合の単独（確認用）
        solo_noacc = all(m["n_named"] == 1 and not m["groups"] and not m["unnamed"] for m in ms)
        # 活動期間の長さ（U1 の補助）: 行為の開始年の最小から終了年の最大まで。終了年がなければ開始年で代える。
        acts_own = acts_p if per else acts_all
        ys = [a.get("start_year") for a in acts_own if isinstance(a.get("start_year"), int)]
        ye = [a.get("end_year") for a in acts_own if isinstance(a.get("end_year"), int)]
        span = (max(ye + ys) - min(ys)) if ys else None
        grp = sorted({g for m in ms for g in m["groups"]})
        inv = {k: any(bool(m["investment"].get(k)) for m in own)
               for k in ("own_malware", "bought", "exploited_vuln", "researched_target")}
        motives = sorted({x for m in base for x in m["motives"]})
        fo, fc = first_year(acts_p, "overt"), first_year(acts_p, "covert")
        direction = ""
        if t_person == "both":
            direction = "unknown" if fo is None or fc is None or fo == fc else \
                ("covert_to_overt" if fc < fo else "overt_to_covert")
        cov_sub = subs(acts_p, "covert")
        rows.append(dict(
            pid=pid, name=max((m["name"] for m in ms), key=len),
            variants=" / ".join(sorted({m["name"] for m in ms})),
            event=event_of[pid], event_size=event_size[event_of[pid]],
            n_records=len({m["rid"] for m in ms}), record_ids=" ".join(str(x) for x in sorted({m["rid"] for m in ms})),
            sources=" ".join(sorted({m["source"] for m in ms})),
            first_date=ms[0]["date"], last_date=ms[-1]["date"],
            in_scope=int(bool(ins)), scopes=" ".join(sorted({m["scope"] or "" for m in ms})),
            has_person_basis=int(bool(per)),
            type_person=t_person, type_any=t_any,
            overt_sub=" ".join(subs(acts_p, "overt")), covert_sub=" ".join(cov_sub),
            overt_sub_any=" ".join(subs(acts_all, "overt")), covert_sub_any=" ".join(subs(acts_all, "covert")),
            skimming_only=int(t_person == "covert_only" and cov_sub == ["skimming"]),
            victim_individual=int(any(m["flags"].get("victim_individual") for m in own)),
            supplies_ransomware=int(any(m["flags"].get("supplies_ransomware") for m in ins)),
            supply_crossover=int(t_person == "both" and any(m["flags"].get("ransom_share_or_joined") for m in per)),
            first_overt_year=fo if fo is not None else "", first_covert_year=fc if fc is not None else "",
            direction=direction,
            roles=" ".join(sorted({r for m in ins for r in m["roles"]})),
            launder_only=int(bool(ins) and {r for m in ins for r in m["roles"]} == {"launder"}),
            age=age if age is not None else "", age_src=age_src,
            nationality=";".join(nats), residence=residence or "", sphere=sphere(nats, residence),
            custody=custody, stage=STAGES[max(stages)] if stages else "",
            n_named_max=max(m["n_named"] for m in ms), solo=int(solo), solo_noacc=int(solo_noacc),
            span=span if span is not None else "",
            groups=";".join(grp), malware=";".join(sorted({g for m in ms for g in m["malware"]})),
            thecom=int(any(w in g.lower() for g in grp for w in THECOM)),
            state_link=int(any(m["state_link"] for m in ins)),
            motives=" ".join(motives),
            financial=int(bool({"sale_or_misuse", "ransom"} & set(motives))),
            own_malware=int(inv["own_malware"]), bought=int(inv["bought"]),
            exploited_vuln=int(inv["exploited_vuln"]), researched_target=int(inv["researched_target"]),
            invest_any=int(any(inv.values())),
            extradition=("" if not residence or treaties is None or treaties.get(residence, 0) is None
                         else int(treaties.get(residence, 0))),
            residence_not_in_treaty_table=int(bool(residence) and treaties is not None and residence not in treaties),
            type_second=second_type(ins) if second else "",
        ))

    with open(P(f"persons{suffix}.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    if only:
        print(f"persons{suffix}.csv: {len(rows)} 人")
        return
    with open(P("mentions.jsonl"), "w", encoding="utf-8") as fh:
        for m in mentions:
            fh.write(json.dumps({k: v for k, v in m.items() if k != "forms"}, ensure_ascii=False) + "\n")
    with open(P("merge_groups.txt"), "w", encoding="utf-8") as fh:
        for r in rows:
            if " / " in r["variants"]:
                fh.write(f"{r['pid']}\t{r['variants']}\t{r['record_ids']}\n")

    # 報告（人数と検査だけ。型別の属性の集計は analysis.py が出す）
    n_scope = {k: sum(1 for r in recs if r.get("in_scope") == k) for k in ("yes", "no", "unclear")}
    unk = sorted({r["residence"] for r in rows if r["residence_not_in_treaty_table"]})
    L = ["# R1 名寄せの記録（自動生成）", "",
         f"- コード化された記録: {len(recs)} 件（一覧にあるのは {len(idx)} 件、まだない ID は {len(missing)} 件）",
         f"- 判定: yes {n_scope['yes']}、no {n_scope['no']}、unclear {n_scope['unclear']}",
         f"- 記録ごとの人（のべ）: {len(mentions)}　名寄せ後: {len(rows)} 人",
         f"- うち対象の行為がある人: {sum(r['in_scope'] for r in rows)}　その人の行為として書かれた人: {sum(r['has_person_basis'] for r in rows)}",
         f"- 綴り違いをまとめた組: {sum(1 for r in rows if ' / ' in r['variants'])}　生年の食い違いでまとめなかった対: {vetoed}　同じ記録の別の人なのでまとめなかった対: {vetoed_same_record}　点検で手でまとめた組: {forced}",
         f"- 事件（連結成分）: {len(set(event_of.values()))}",
         f"- 形・語の外れ: {len(problems)} か所",
         f"- 引渡条約の表にない居住国: {', '.join(unk) if unk else 'なし'}", ""]
    if problems:
        L.append("## 形・語の外れ（先頭 60 件）")
        L += [f"- {a} | {b} | {c}" for a, b, c in problems[:60]]
    open(P("merge_report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L[:12]))


if __name__ == "__main__":
    main()
