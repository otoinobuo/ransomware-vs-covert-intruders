#!/usr/bin/env python3
"""R1: コード化の出力の形だけを検査する（型別の人数や属性は出さない）。

束ごとに、件数、ID の過不足、決められた語の外れ、quote が本文にない件数、
対象の人なのに行為が空の人数を出す。使い方: qc.py [束の番号 ...]（省くと全部）
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import merge  # noqa: E402

P = lambda *a: os.path.join(HERE, *a)
ws = lambda s: re.sub(r"\s+", " ", s or "").strip()


def bodies(path):
    out, cur = {}, None
    for line in open(path, encoding="utf-8"):
        m = re.match(r"### ID (\d+) \|", line)
        if m:
            cur = int(m.group(1))
            out[cur] = ""
        elif cur is not None and line.startswith("BODY:"):
            out[cur] = ws(line[5:])
    return out


def main():
    want = set(sys.argv[1:])
    tot = dict(chunks=0, records=0, missing=0, extra=0, vocab=0, quote=0, noact=0, bad_json=0)
    todo = []
    for cf in sorted(glob.glob(P("chunks*", "chunk_*.txt"))):
        tag = os.path.basename(cf)[6:-4]
        if want and tag not in want:
            continue
        of = P("coded", f"out_{tag}.jsonl")
        if not os.path.exists(of):
            todo.append(tag)
            continue
        b = bodies(cf)
        recs, bad_json = [], 0
        for line in open(of, encoding="utf-8"):
            if line.strip():
                try:
                    recs.append(json.loads(line))
                except Exception:
                    bad_json += 1
        ids = [r.get("id") for r in recs]
        missing = sorted(set(b) - set(ids))
        extra = sorted(set(ids) - set(b))
        problems = []
        quote = noact = 0
        for r in recs:
            merge.validate(r, problems)
            for p in r.get("persons") or []:
                if p.get("scope") == "in" and not p.get("acts"):
                    noact += 1
                for a in p.get("acts") or []:
                    q = ws(a.get("quote"))
                    if not q or q not in b.get(r.get("id"), ""):
                        quote += 1
        flag = "" if not (missing or extra or problems or quote or noact or bad_json) else "  ←"
        print(f"束 {tag}: {len(recs)}/{len(b)} 件　欠け {len(missing)}　余り {len(extra)}　語の外れ {len(problems)}　"
              f"quote 不一致 {quote}　行為なし {noact}　JSON 不良 {bad_json}{flag}")
        if missing:
            print("   欠けた ID:", missing[:12])
        for x in problems[:6]:
            print("   外れ:", x)
        tot["chunks"] += 1
        tot["records"] += len(recs)
        for k, v in (("missing", len(missing)), ("extra", len(extra)), ("vocab", len(problems)),
                     ("quote", quote), ("noact", noact), ("bad_json", bad_json)):
            tot[k] += v
    print("計:", tot)
    if todo:
        print("まだ出力がない束:", " ".join(todo))


if __name__ == "__main__":
    main()
