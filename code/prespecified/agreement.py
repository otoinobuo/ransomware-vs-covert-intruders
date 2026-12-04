#!/usr/bin/env python3
"""R1: 2 つのモデル（1 次 = Claude Sonnet、2 つ目 = second_model.py の出力）の一致率。

コード化の結果を読む前に書いて commit する。
- 発表が対象か（in_scope: yes / no / unclear）の κ。単位は記録。
- 型（対峙型だけ / 隠密型だけ / 両方 / 行為なし）の κ。単位は、両方のモデルが拾った人（記録ごと）。
- 型と下位区分（"overt/ransomware+covert/card" のように並べた札）の κ。予測 C9 の採点に使う。
- 役割は、人ごとの集合の Jaccard の平均と、役割ごとの κ。
- 片方のモデルだけが拾った人の数。2 つ目のモデルの出力が決められた形でなかった記録の割合。
出力: agreement.json、agreement.md
"""
import glob
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from merge import ROLES, name_forms, same_person  # noqa: E402

BASE = os.environ.get("R1_DIR", HERE)
P = lambda *a: os.path.join(BASE, *a)


def kappa(pairs):
    n = len(pairs)
    if not n:
        return None
    po = sum(1 for a, b in pairs if a == b) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb.get(k, 0) for k in ca) / (n * n)
    return None if pe == 1 else (po - pe) / (1 - pe)


def type_label(p):
    if p.get("scope", "in") != "in":
        return "none"
    ts = {a.get("type") for a in p.get("acts") or [] if isinstance(a, dict)}
    return {frozenset(["overt"]): "overt_only", frozenset(["covert"]): "covert_only",
            frozenset(["overt", "covert"]): "both"}.get(frozenset(ts & {"overt", "covert"}), "none")


def sub_label(p):
    if p.get("scope", "in") != "in":
        return "none"
    s = sorted({f"{a.get('type')}/{a.get('subtype')}" for a in p.get("acts") or [] if isinstance(a, dict)})
    return "+".join(s) or "none"


def main():
    first = {}
    for f in sorted(glob.glob(P("coded", "out_*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            if line.strip():
                try:
                    r = json.loads(line)
                    first[r["id"]] = r
                except Exception:
                    pass
    # 決められた形でなかった記録の割合は、記録（ID）を単位に数える。同じ ID が 2 行あれば後の行を使う。
    second, last = {}, {}
    for f in sorted(glob.glob(P("coded2", "*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            try:
                r = json.loads(line)
            except Exception:
                continue
            last[r.get("id")] = r
    n2 = len(last)
    bad_form = sum(1 for r in last.values() if not isinstance(r.get("parsed"), dict) or r.get("bad"))
    for i, r in last.items():
        if isinstance(r.get("parsed"), dict):
            second[i] = r["parsed"]
    ids = sorted(set(first) & set(second))
    scope_pairs = [(first[i].get("in_scope"), second[i].get("in_scope")) for i in ids]

    t_pairs, s_pairs, jac, role_pairs = [], [], [], {r: [] for r in sorted(ROLES)}
    only1 = only2 = 0
    for i in ids:
        A = [p for p in first[i].get("persons") or [] if isinstance(p, dict) and isinstance(p.get("name"), str)]
        Bq = [p for p in second[i].get("persons") or [] if isinstance(p, dict) and isinstance(p.get("name"), str)]
        used = set()
        for p in A:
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
                only1 += 1
                continue
            used.add(hit)
            q = Bq[hit]
            t_pairs.append((type_label(p), type_label(q)))
            s_pairs.append((sub_label(p), sub_label(q)))
            ra, rb = set(p.get("roles") or []) & ROLES, set(q.get("roles") or []) & ROLES
            jac.append(1.0 if not (ra | rb) else len(ra & rb) / len(ra | rb))
            for r in role_pairs:
                role_pairs[r].append((r in ra, r in rb))
        only2 += len(Bq) - len(used)

    res = {
        "n_records_both": len(ids), "n_second_records": n2,
        "second_bad_form_share": (bad_form / n2) if n2 else None,
        "kappa_in_scope": kappa(scope_pairs),
        "agree_in_scope": (sum(a == b for a, b in scope_pairs) / len(scope_pairs)) if scope_pairs else None,
        "n_persons_matched": len(t_pairs), "persons_only_first": only1, "persons_only_second": only2,
        "kappa_type": kappa(t_pairs),
        "agree_type": (sum(a == b for a, b in t_pairs) / len(t_pairs)) if t_pairs else None,
        "kappa_type_subtype": kappa(s_pairs),
        "agree_type_subtype": (sum(a == b for a, b in s_pairs) / len(s_pairs)) if s_pairs else None,
        "roles_jaccard_mean": (sum(jac) / len(jac)) if jac else None,
        "kappa_roles": {r: kappa(v) for r, v in role_pairs.items()},
        "in_scope_table": {f"{a}|{b}": n for (a, b), n in Counter(scope_pairs).items()},
        "type_table": {f"{a}|{b}": n for (a, b), n in Counter(t_pairs).items()},
    }
    json.dump(res, open(P("agreement.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    g = lambda x: "—" if x is None else (f"{x:.3f}" if isinstance(x, float) else str(x))
    L = ["# R1 2 つのモデルの一致（自動生成。agreement.py）", "",
         f"- 両方のモデルが判定した記録: {len(ids)} 件",
         f"- 2 つ目のモデルの出力が決められた形でなかった記録の割合: {g(res['second_bad_form_share'])}",
         f"- 発表が対象か: 一致 {g(res['agree_in_scope'])}、κ {g(res['kappa_in_scope'])}",
         f"- 両方が拾った人: {len(t_pairs)}（1 次だけ {only1}、2 つ目だけ {only2}）",
         f"- 型: 一致 {g(res['agree_type'])}、κ {g(res['kappa_type'])}",
         f"- 型と下位区分: 一致 {g(res['agree_type_subtype'])}、κ {g(res['kappa_type_subtype'])}",
         f"- 役割: Jaccard の平均 {g(res['roles_jaccard_mean'])}。役割ごとの κ: " +
         "、".join(f"{r} {g(k)}" for r, k in res["kappa_roles"].items()),
         "", "対象か（1 次|2 つ目）: " + json.dumps(res["in_scope_table"], ensure_ascii=False),
         "", "型（1 次|2 つ目）: " + json.dumps(res["type_table"], ensure_ascii=False), ""]
    open(P("agreement.md"), "w", encoding="utf-8").write("\n".join(L))
    print("書き出した:", P("agreement.md"))


if __name__ == "__main__":
    main()
