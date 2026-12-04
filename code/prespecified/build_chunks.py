#!/usr/bin/env python3
"""R1: 読む対象の束を作る（codebook §4）。取得はしない。判定もしない。

読む対象 = r0/doj_classify.py の型が overt・covert・both・state の発表（r0/doj_releases.csv）
          ＋ R0 の候補（r0/overt_check/index.json と index2.json）。URL で重なりを除く。
本文は r0/raw/doj/releases.jsonl と releases2.jsonl の body（タグを外し、2 万字で切る）。
順番は、対峙型の側（R0 の候補・overt・both）→ state → covert。束は 45 件か 20 万字まで。
出力: r1/chunks/chunk_NNN.txt、r1/chunks/index.json（id・url・date・title・group・rule_type・chunk）。
"""
import csv
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
R0 = os.path.join(HERE, "..", "r0")
OUT = os.path.join(HERE, "chunks")
START, END = "2014-01-01", "2026-12-03"
MAX_ITEMS, MAX_CHARS, CUT = 45, 200_000, 20_000

csv.field_size_limit(10**9)


def clean(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s).replace("\xa0", " ")).strip()


def main():
    bodies = {}
    for f in ("raw/doj/releases.jsonl", "raw/doj/releases2.jsonl"):
        for line in open(os.path.join(R0, f), encoding="utf-8"):
            r = json.loads(line)
            bodies.setdefault(r["url"], r)

    want = {}  # url -> dict(group, rule_type)
    for x in json.load(open(os.path.join(R0, "overt_check/index.json"))) + \
            json.load(open(os.path.join(R0, "overt_check/index2.json"))):
        want[x["url"]] = {"group": "A", "rule_type": "r0_candidate", "r0_id": x["id"]}
    for row in csv.DictReader(open(os.path.join(R0, "doj_releases.csv"), encoding="utf-8")):
        t = row["type"]
        if t not in ("overt", "covert", "both", "state"):
            continue
        g = {"overt": "A", "both": "A", "state": "B", "covert": "C"}[t]
        if row["url"] in want:
            want[row["url"]]["rule_type"] = t  # R0 の候補でもある。束の順は A のまま
        else:
            want[row["url"]] = {"group": g, "rule_type": t, "r0_id": None}

    items, missing, out_of_period = [], 0, 0
    for url, w in want.items():
        r = bodies.get(url)
        if r is None:
            missing += 1
            continue
        if not (START <= r["date"] <= END):
            out_of_period += 1
            continue
        body = clean(r["body"])
        if len(body) > CUT:
            body = body[:CUT] + " [TRUNCATED]"
        items.append(dict(url=url, date=r["date"], title=clean(r["title"]), body=body, **w))
    items.sort(key=lambda x: (x["group"], x["date"], x["url"]))

    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.startswith("chunk_") and f.endswith(".txt"):
            os.remove(os.path.join(OUT, f))
    index, chunk, size, cno = [], [], 0, 1

    def flush():
        nonlocal chunk, size, cno
        if not chunk:
            return
        with open(os.path.join(OUT, f"chunk_{cno:03d}.txt"), "w", encoding="utf-8") as fh:
            for it in chunk:
                fh.write(f"### ID {it['id']} | {it['date']} | {it['url']}\nTITLE: {it['title']}\nBODY: {it['body']}\n\n")
        cno += 1
        chunk, size = [], 0

    prev_group = None
    for i, it in enumerate(items):
        it["id"] = 10001 + i
        n = len(it["body"]) + len(it["title"]) + 200
        if chunk and (len(chunk) >= MAX_ITEMS or size + n > MAX_CHARS or it["group"] != prev_group):
            flush()
        it["chunk"] = cno
        chunk.append(it)
        size += n
        prev_group = it["group"]
        index.append({k: it[k] for k in ("id", "url", "date", "title", "group", "rule_type", "r0_id", "chunk")})
    flush()
    json.dump(index, open(os.path.join(OUT, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)

    by_group = {}
    for it in index:
        by_group.setdefault(it["group"], []).append(it)
    print("読む対象:", len(index), "件　束:", cno - 1)
    for g in sorted(by_group):
        ch = sorted({it["chunk"] for it in by_group[g]})
        print(f"  群 {g}: {len(by_group[g])} 件、束 {ch[0]}〜{ch[-1]}")
    print("本文が見つからない:", missing, "　期間の外:", out_of_period)
    print("2 万字で切った:", sum(1 for it in items if it["body"].endswith("[TRUNCATED]")))


if __name__ == "__main__":
    main()
