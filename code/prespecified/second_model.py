#!/usr/bin/env python3
"""2 つ目のモデル（Ollama の qwen3.6）で、束の発表を 1 件ずつ判定する。

使い方: second_model.py <束のファイル> <出力 jsonl> [--prompt second_model_prompt_v1.txt]
指示文は固定版のファイルをそのまま system に入れる（スクリプトの中に写しを持たない）。
出力は 1 件 1 行。生の応答、秒数、読めたか、決められた語以外が返った箇所を残す。
途中で止まっても、出力にある ID は飛ばして続きから再開する。
"""
import json
import os
import re
import sys
import time
import urllib.request

MODEL = os.environ.get("SECOND_MODEL", "qwen3.6:35b-a3b-q4_K_M")
URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")
HERE = os.path.dirname(os.path.abspath(__file__))

OUT_REASONS = ["not_cyber", "insider_only", "fraud_only", "funds_theft_only", "ddos_only",
               "sim_swap_only", "sextortion_individual", "child_exploitation", "enabler_only",
               "destruction_only", "victim_side_only", "announcement", "other"]
COVERT = ["espionage", "bank_trojan", "stealer", "access_broker", "market_admin", "skimming",
          "card", "db_sale", "other_covert"]
OVERT = ["ransomware", "extortion_only"]
ROLES = ["develop", "operate", "intrude", "access_supply", "negotiate", "launder",
         "market_admin", "vendor", "other"]
SCOPES = ["in", "enabler_only", "insider_only", "out_other"]


def parse_chunk(path):
    items, cur = [], None
    for line in open(path, encoding="utf-8"):
        m = re.match(r"### ID (\d+) \| (\S+) \| (\S+)", line)
        if m:
            cur = {"id": int(m.group(1)), "date": m.group(2), "url": m.group(3), "title": "", "body": ""}
            items.append(cur)
        elif cur is not None and line.startswith("TITLE:"):
            cur["title"] = line[6:].strip()
        elif cur is not None and line.startswith("BODY:"):
            cur["body"] = line[5:].strip()
    return items


def check_vocab(o):
    """決められた形・語から外れた箇所の一覧と、検査した値の数を返す。"""
    bad, n = [], 0

    def chk(v, allowed, label):
        nonlocal n
        n += 1
        if v not in allowed:
            bad.append([label, str(v)[:40]])

    if not isinstance(o, dict):
        return [["not_dict", ""]], 1
    chk(o.get("in_scope"), ["yes", "no", "unclear"], "in_scope")
    chk(o.get("out_reason", ""), OUT_REASONS + [""], "out_reason")
    if o.get("in_scope") == "no" and not o.get("out_reason"):
        bad.append(["out_reason_missing", ""])
    persons = o.get("persons") or []
    if not isinstance(persons, list):
        return bad + [["persons_not_list", ""]], n + 1
    for p in persons:
        if not isinstance(p, dict) or not isinstance(p.get("name"), str):
            bad.append(["person_bad", str(p)[:40]])
            n += 1
            continue
        chk(p.get("scope"), SCOPES, "scope")
        chk(p.get("basis"), ["person", "group"], "basis")
        for a in p.get("acts") or []:
            if not isinstance(a, dict):
                bad.append(["act_bad", str(a)[:40]])
                n += 1
                continue
            chk(a.get("type"), ["overt", "covert"], "type")
            chk(a.get("subtype"), OVERT if a.get("type") == "overt" else COVERT, "subtype")
        for r in p.get("roles") or []:
            chk(r, ROLES, "role")
    return bad, n


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    inp, outp = args[0], args[1]
    prompt_file = os.path.join(HERE, "second_model_prompt_v1.txt")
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
    with open(outp, "a", encoding="utf-8") as fo:
        for it in parse_chunk(inp):
            if it["id"] in done:
                continue
            user = f"ID {it['id']} | {it['date']}\nTITLE: {it['title']}\nBODY: {it['body'][:20000]}"
            req = {"model": MODEL, "stream": False, "format": "json", "think": False,
                   "options": {"temperature": 0, "num_ctx": 16384},
                   "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
            t = time.time()
            rec = {"id": it["id"]}
            try:
                r = urllib.request.Request(URL, data=json.dumps(req).encode(),
                                           headers={"Content-Type": "application/json"})
                d = json.load(urllib.request.urlopen(r, timeout=300))
                rec["sec"] = round(time.time() - t, 1)
                rec["raw"] = d["message"]["content"]
                try:
                    o = json.loads(rec["raw"])
                    rec["parsed"] = o
                    rec["bad"], rec["n_vocab"] = check_vocab(o)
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
