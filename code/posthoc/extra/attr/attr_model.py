#!/usr/bin/env python3
"""2 つ目のモデル（Ollama の qwen3.6）で、記録ごとに人の属性を付ける。標準ライブラリだけ（Python 3.9 可）。

使い方: attr_model.py <input.jsonl> <出力 jsonl> [--prompt attr_prompt_v1.txt]
指示文は固定版のファイルをそのまま system に入れる。設定は r1/second_model.py と同じ。
出力は 1 記録 1 行: id, sec, raw, parsed, bad。出力に raw がある id は飛ばして再開する。
接続エラーは 20 秒待って 5 回までやり直し、だめなら error を書いて次へ。
"""
import json
import os
import sys
import time
import urllib.request

MODEL = os.environ.get("SECOND_MODEL", "qwen3.6:35b-a3b-q4_K_M")
URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")
HERE = os.path.dirname(os.path.abspath(__file__))
CUSTODY = ["extradited", "arrested", "held_abroad", "at_large", "deceased", "not_stated"]
BOOLS = ["accomplices_stated", "state_link", "own_malware", "bought", "exploited_vuln", "researched_target"]
KEYS = ["name", "age", "nationality", "residence", "custody"] + BOOLS


def check(o, names):
    """決められた形・語から外れた箇所の一覧と、検査した値の数を返す。"""
    bad, n = [], 0
    if not isinstance(o, dict) or not isinstance(o.get("persons"), list):
        return [["persons_not_list", ""]], 1
    ps = o["persons"]
    n += 1
    if len(ps) != len(names):
        bad.append(["count_mismatch", "%d!=%d" % (len(ps), len(names))])
    got = [p.get("name") if isinstance(p, dict) else None for p in ps]
    n += 1
    if got != names:
        if sorted(map(str, got)) == sorted(names):
            bad.append(["name_order", ""])
        else:
            for g in got:
                if g not in names:
                    bad.append(["name_not_in_names", str(g)[:40]])
            for x in names:
                if x not in got:
                    bad.append(["name_missing", x[:40]])
    for p in ps:
        if not isinstance(p, dict):
            bad.append(["person_bad", str(p)[:40]])
            n += 1
            continue
        for k in KEYS:
            n += 1
            if k not in p:
                bad.append(["key_missing", k])
        n += 1
        if p.get("custody") not in CUSTODY:
            bad.append(["custody", str(p.get("custody"))[:40]])
        for b in BOOLS:
            n += 1
            if not isinstance(p.get(b), bool):
                bad.append([b, str(p.get(b))[:40]])
        n += 1
        a = p.get("age")
        if not (a is None or (isinstance(a, int) and not isinstance(a, bool))):
            bad.append(["age", str(a)[:40]])
        n += 1
        nat = p.get("nationality")
        if not (isinstance(nat, list) and all(isinstance(x, str) for x in nat)):
            bad.append(["nationality", str(nat)[:40]])
        n += 1
        if not isinstance(p.get("residence"), str):
            bad.append(["residence", str(p.get("residence"))[:40]])
    return bad, n


def call(req, retries=5, wait=20):
    last = None
    for i in range(retries):
        try:
            r = urllib.request.Request(URL, data=json.dumps(req).encode(),
                                       headers={"Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(r, timeout=300))
        except Exception as e:  # 接続エラー・タイムアウト
            last = e
            print("retry", i + 1, repr(e), flush=True)
            if i < retries - 1:
                time.sleep(wait)
    raise last


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    inp, outp = args[0], args[1]
    prompt_file = os.path.join(HERE, "attr_prompt_v1.txt")
    if "--prompt" in sys.argv:
        prompt_file = sys.argv[sys.argv.index("--prompt") + 1]
    system = open(prompt_file, encoding="utf-8").read()
    done = set()
    if os.path.exists(outp):
        for line in open(outp, encoding="utf-8"):
            try:
                rec = json.loads(line)
                if "raw" in rec:
                    done.add(rec["id"])
            except Exception:
                pass
    items = [json.loads(l) for l in open(inp, encoding="utf-8") if l.strip()]
    with open(outp, "a", encoding="utf-8") as fo:
        for it in items:
            if it["rid"] in done:
                continue
            user = "ID %d | %s\nNAMES: %s\nTITLE: %s\nBODY: %s" % (
                it["rid"], it["date"], json.dumps(it["names"], ensure_ascii=False), it["title"], it["body"][:20000])
            req = {"model": MODEL, "stream": False, "format": "json", "think": False,
                   "options": {"temperature": 0, "num_ctx": 16384},
                   "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
            t = time.time()
            rec = {"id": it["rid"]}
            try:
                d = call(req)
                rec["sec"] = round(time.time() - t, 1)
                rec["raw"] = d["message"]["content"]
                try:
                    o = json.loads(rec["raw"])
                    rec["parsed"] = o
                    rec["bad"], rec["n_vocab"] = check(o, it["names"])
                except Exception as e:
                    rec["parse_error"] = repr(e)
            except Exception as e:
                rec["sec"] = round(time.time() - t, 1)
                rec["error"] = repr(e)
            fo.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fo.flush()
            print(rec["id"], rec["sec"], "ok" if "parsed" in rec else "FAIL", len(rec.get("bad", [])), flush=True)


if __name__ == "__main__":
    main()
