#!/usr/bin/env python3
"""主な集計の 649 人のだれかが出る記録を対象に、属性付けの入力 input.jsonl を作る（1 記録 1 行）。
r1/ は読むだけ。名前は scope が "in" の mentions から、重複を除いて出た順。"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R1 = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "r1")
sys.path.insert(0, R1)
sys.dont_write_bytecode = True
import analysis as A  # noqa: E402


def parse_chunk(path):
    items, cur = {}, None
    for line in open(path, encoding="utf-8"):
        m = re.match(r"### ID (\d+) \| (\S+) \| (\S+)", line)
        if m:
            cur = {"id": int(m.group(1)), "date": m.group(2), "title": "", "body": ""}
            items[cur["id"]] = cur
        elif cur is not None and line.startswith("TITLE:"):
            cur["title"] = line[6:].strip()
        elif cur is not None and line.startswith("BODY:"):
            cur["body"] = line[5:].strip()
    return items


def main():
    rows = A.load(os.path.join(R1, "persons.csv"))
    pids = {r["pid"] for r in A.build(rows)}
    assert len(pids) == 649
    mentions = [json.loads(l) for l in open(os.path.join(R1, "mentions.jsonl"), encoding="utf-8")]
    targets = []
    seen = set()
    for m in mentions:
        if m["pid"] in pids and m["rid"] not in seen:
            seen.add(m["rid"])
            targets.append(m["rid"])
    targets.sort()
    texts = {}
    for pat in ("chunks/chunk_*.txt", "chunks_s/chunk_s*.txt", "chunks_n/chunk_n*.txt"):
        for f in sorted(glob.glob(os.path.join(R1, pat))):
            for k, v in parse_chunk(f).items():
                texts.setdefault(k, v)
    src = {}
    for m in mentions:
        src.setdefault(m["rid"], m["source"])
    n_names, missing = 0, []
    with open(os.path.join(HERE, "input.jsonl"), "w", encoding="utf-8") as fo:
        for rid in targets:
            t = texts.get(rid)
            if t is None:
                missing.append(rid)
                continue
            names = []
            for m in mentions:
                if m["rid"] == rid and m["scope"] == "in" and m["name"] not in names:
                    names.append(m["name"])
            n_names += len(names)
            fo.write(json.dumps({"rid": rid, "source": src[rid], "date": t["date"], "title": t["title"],
                                 "body": t["body"][:20000], "names": names}, ensure_ascii=False) + "\n")
    print("records", len(targets) - len(missing), "names", n_names, "missing_text", missing)


if __name__ == "__main__":
    main()
