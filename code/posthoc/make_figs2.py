#!/usr/bin/env python3
"""Figures (version 2) for the overt/covert individuals paper. Run on mbp (matplotlib):
   cd r2 && /opt/homebrew/bin/python3.10 make_figs2.py [outdir]
Reads ../r1/results.json and posthoc2/p1.json, p2.json, p3.json, p4.json; writes fig2/*.pdf and fig2/*.png (300 dpi).
All numbers come from the JSON files. Titles are not drawn (captions go in captions2.md).
Words: individuals, dual-type, overlap share.
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
import matplotlib.transforms as mtransforms  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "fig2")
os.makedirs(OUT, exist_ok=True)


def load(*p):
    return json.load(open(os.path.join(HERE, *p), encoding="utf-8"))


RES = load("..", "r1", "results.json")
P1, P2, P3, P4 = (load("posthoc2", f"p{i}.json") for i in (1, 2, 3, 4))
P, CI = RES["main"]["point"], RES["main"]["ci"]

# Okabe-Ito
C_OVERT, C_COVERT, C_THR = "#D55E00", "#0072B2", "#B0003A"
C_X, C_R, C_C = "#E69F00", "#D55E00", "#0072B2"
INK, GREY, LIGHT = "#222222", "#888888", "#D9D9D9"

plt.rcParams.update({
    "font.size": 9, "axes.labelsize": 8.5, "xtick.labelsize": 8, "ytick.labelsize": 8.5,
    "axes.edgecolor": GREY, "axes.linewidth": 0.6, "xtick.color": GREY, "ytick.color": INK,
    "xtick.major.width": 0.6, "ytick.major.width": 0, "xtick.major.size": 3, "ytick.major.size": 0,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "figure.facecolor": "white", "axes.facecolor": "white", "axes.unicode_minus": True,
    "pdf.fonttype": 42, "legend.frameon": False, "legend.fontsize": 8,
})


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", name)


def fmt_pp(v):
    return f"{v:+.1f}".replace("-", "−")


def fmt_pct(v):
    return f"{v:.0f}"


# ------------------------------------------------------------------ Figure 1
# scoring thresholds recorded in prereg/predictions_20261204.md: U1 age +3 years (overt-only - covert-only),
# U2 solo: covert-only at least 10 points higher, i.e. overt-only - covert-only = -10 points.
THR_AGE = 3.0
THR_SOLO = -10.0

F1_ROWS = [
    ("solo_diff", "Solo (no co-offender or group on record)", THR_SOLO),
    ("fsu_diff", "Former Soviet Union (FSU) nationality or residence", None),
    ("at_large_diff", "At large", None),
    ("invest_diff", "Investment markers (at least one)", None),
    ("top3_diff", "Top-3 nationality share", None),
]


def thr_marker(ax, x, y):
    ax.plot(x, y, marker="|", color=C_THR, ms=15, mew=2.2, ls="none", zorder=4)


def fig1():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 3.2), gridspec_kw={"width_ratios": [3.4, 1.7], "wspace": 0.5})
    ys = list(range(len(F1_ROWS)))[::-1]
    for y, (k, lab, thr) in zip(ys, F1_ROWS):
        d, (lo, hi) = P[k] * 100, [v * 100 for v in CI[k][:2]]
        a1.plot([lo, hi], [y, y], color=INK, lw=1.5, solid_capstyle="butt", zorder=2)
        a1.plot(d, y, "o", color=INK, ms=5.5, zorder=3)
        a1.text(27, y, f"{fmt_pp(d)} [{fmt_pp(lo)}, {fmt_pp(hi)}]", fontsize=7, color=INK, ha="left", va="center")
        if thr is not None:
            thr_marker(a1, thr, y)
    a1.set_yticks(ys)
    a1.set_yticklabels([lab for _, lab, _ in F1_ROWS])
    a1.set_ylim(-0.9, len(ys) - 0.4)
    a1.set_xlim(-25, 46)
    a1.set_xticks([-20, -10, 0, 10, 20])
    a1.axvline(0, color=GREY, lw=0.8, zorder=1)
    a1.set_xlabel("Difference, overt-only − covert-only (percentage points)")
    a1.text(-0.8, -0.82, "◀ higher in covert-only", ha="right", va="bottom", fontsize=7.5, color=C_COVERT)
    a1.text(0.8, -0.82, "higher in overt-only ▶", ha="left", va="bottom", fontsize=7.5, color=C_OVERT)
    # age
    d, (lo, hi) = P["age_diff"], CI["age_diff"][:2]
    a2.plot([lo, hi], [0, 0], color=INK, lw=1.5, solid_capstyle="butt", zorder=2)
    a2.plot(d, 0, "o", color=INK, ms=5.5, zorder=3)
    thr_marker(a2, THR_AGE, 0)
    a2.text(0, -0.17, f"{fmt_pp(d)} [{fmt_pp(lo)}, {fmt_pp(hi)}]", fontsize=7, color=INK, ha="center", va="center", bbox=dict(fc="white", ec="none", pad=1.5), zorder=5)
    a2.set_yticks([0])
    a2.set_yticklabels(["Age,\nmedian"])
    a2.set_ylim(-0.9, 0.9)
    a2.set_xlim(-6, 6)
    a2.axvline(0, color=GREY, lw=0.8, zorder=1)
    a2.set_xlabel("Difference (years)")
    a2.text(-0.15, -0.82, "◀ younger overt", ha="right", va="bottom", fontsize=7.5, color=C_COVERT)
    a2.text(0.15, -0.82, "older overt ▶", ha="left", va="bottom", fontsize=7.5, color=C_OVERT)
    h = [Line2D([], [], marker="o", color=INK, lw=1.5, ms=5.5, label="Difference with 95% interval"),
         Line2D([], [], marker="|", color=C_THR, ls="none", ms=11, mew=2.2, label="Scoring threshold")]
    fig.legend(handles=h, loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=2, handlelength=2.2, columnspacing=2.5)
    save(fig, "fig1_prespecified")


# ------------------------------------------------------------------ Figure 2
S2 = load("posthoc2", "p6.json")["S2"]["main"]["groups"]
# group key, label, colour, marker, y position (overt side on top, covert-only side below, with a gap)
F2_GROUPS = [
    ("X", "Extortion without encryption only", C_OVERT, "s", 6.0),
    ("R", "Ransomware", C_OVERT, "^", 5.0),
    ("E", "Covert-only: espionage", C_COVERT, "D", 3.0),
    ("M", "Covert-only: stealer or\nbanking trojan", C_COVERT, "o", 2.0),
    ("O", "Covert-only: other", C_COVERT, "v", 1.0),
]
# key in p6.json, panel title, scale, pooled keys in r1/results.json main point
F2_ITEMS = [
    ("age_median", "Age (median)", 1, "age_median"),
    ("fsu", "FSU nationality or residence", 100, "fsu_share"),
    ("at_large", "At large", 100, "at_large_share"),
    ("extradition", "Resides in a treaty country", 100, "extradition_share"),
    ("own_malware", "Own malware", 100, None),  # pooled value from p2.json item6 (main condition)
    ("state_link", "State link on record", 100, "state_share"),
]
DEN_KEYS = ("at_large", "extradition", "fsu")
# denominators from Table 4 (individuals with a known value), checked against p6.json
DEN_EXPECT = {"at_large": dict(X=40, R=66, E=49, M=60, O=234), "extradition": dict(X=40, R=78, E=68, M=60, O=266),
              "fsu": dict(X=46, R=94, E=116, M=73, O=306)}
P2_OWN = P2["item6"]["invest_items"]["own_malware"]


P1M = P1["item1"]["main"]


def pooled(spec):
    """(all with overt conduct, all covert-only). Values of Table 3 (p1.json item1 main).
    Own malware is not in p1.json: overt side = (X + R numerators) / 142 from p6.json S2, covert-only from p2.json item6."""
    if spec is None:
        num = sum(S2[g]["point"]["own_malware"] * S2[g]["n_people"] for g in ("X", "R"))
        return num / (S2["X"]["n_people"] + S2["R"]["n_people"]), P2_OWN["C"]["point"]
    return P1M["point"][f"{spec}.O"], P1M["point"][f"{spec}.C"]


def fig2():
    fig, axes = plt.subplots(2, 3, figsize=(8.4, 6.4), sharey=True, gridspec_kw={"wspace": 0.08, "hspace": 0.5})
    n_over, n_cov = P1M["n"]["overt_any"], P1M["n"]["covert_only"]
    any_hollow = False
    for ax, (key, title, scale, spec) in zip(axes.flat, F2_ITEMS):
        po, pc = pooled(spec)
        ax.axvline(po * scale, color=C_OVERT, lw=1.0, ls=(0, (4, 2)), zorder=1)
        ax.axvline(pc * scale, color=C_COVERT, lw=1.0, ls=(0, (1.5, 1.5)), zorder=1)
        for g, _, col, mk, y in F2_GROUPS:
            gd = S2[g]
            v, (lo, hi) = gd["point"][key] * scale, [x * scale for x in gd["ci"][key]]
            degenerate = lo == hi
            any_hollow |= degenerate
            ax.plot([lo, hi], [y, y], color=col, lw=1.6, solid_capstyle="butt", zorder=2)
            if degenerate:
                ax.plot(v, y, mk, mfc="white", mec=col, mew=1.4, ms=6.5, zorder=3)
            else:
                ax.plot(v, y, mk, color=col, ms=6, mec=INK, mew=0.4, zorder=3)
            txt = (f"{v:.1f}" if scale == 1 else f"{v:.0f}") + ("\u2020" if degenerate else "")
            fs, xt = 7, v
            if key in DEN_KEYS:  # share over individuals with a known value: show (numerator/denominator)
                den = gd["den"][key]
                num = round(gd["point"][key] * den)
                assert abs(gd["point"][key] * den - num) < 1e-6 and den == DEN_EXPECT[key][g], (key, g, den)
                txt, fs, xt = f"{v:.0f} ({num}/{den})", 6.3, min(max(v, 16), 88)
            ax.text(xt, y + 0.22, txt, ha="center", va="bottom", fontsize=fs, color=INK, zorder=4,
                    bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.85))
        ax.set_ylim(0.2, 6.9)
        if key == "state_link":
            ax.set_title(title, fontsize=8.5, color=INK, pad=10)
            ax.text(0.5, 1.012, "(espionage: taking information for a state or a third party)", transform=ax.transAxes, fontsize=6.5, color=GREY, ha="center", va="bottom")
        else:
            ax.set_title(title, fontsize=8.5, color=INK, pad=3)
        if scale == 100:
            ax.set_xlim(-4, 104)
            ax.set_xticks([0, 25, 50, 75, 100])
            ax.set_xlabel("Share of individuals (%)")
        else:
            ax.set_xlim(20, 40)
            ax.set_xticks([20, 25, 30, 35, 40])
            ax.set_xlabel("Median age (years)")
        ax.axhline(4.0, color=LIGHT, lw=0.6, zorder=0)
    ys = [y for *_, y in F2_GROUPS]
    labs = [f"{lab.replace(chr(10), ' ')} (n = {S2[g]['n_people']})" for g, lab, *_ in F2_GROUPS]
    labs = [_wrap(l) for l in labs]
    for ax in axes[:, 0]:
        ax.set_yticks(ys)
        ax.set_yticklabels(labs, fontsize=7.2, linespacing=0.95)
    h = [Line2D([], [], color=C_OVERT, lw=1.0, ls=(0, (4, 2)), label=f"All with overt conduct (n = {n_over})"),
         Line2D([], [], color=C_COVERT, lw=1.0, ls=(0, (1.5, 1.5)), label=f"All covert-only (n = {n_cov})")]
    if any_hollow:
        h.append(Line2D([], [], marker="^", mfc="white", mec=C_OVERT, mew=1.4, color=C_OVERT, ls="none", ms=6.5, label="\u2020 0% by definition (interval has no width)"))
    fig.legend(handles=h, loc="upper center", bbox_to_anchor=(0.55, 0.03), ncol=len(h), handlelength=2.6, columnspacing=2.0)
    save(fig, "fig2_subgroups")


def _wrap(label):
    """two-line group names: break before '(n = ...)'."""
    if "(n =" in label:
        a, b = label.split(" (n =")
        return f"{a}\n(n ={b}"
    return label


# ------------------------------------------------------------------ Figure 3
V = P3["item1_variants"]
V_MAIN, V_SECOND, V_EITHER, V_BOTH = (V[k] for k in list(V))  # order fixed in p3.json
ROB = {c["label"]: c for c in RES["robust"]}
R5 = P1["item7"]["retyped"]
LOO = P2["item3"]
# row = (label, overt-side (point, lo, hi), covert-side (point, lo, hi), kind)
# kind: "main", "ci", "point"


def trip(c, k):
    return (c["point"][k], c["ci"][k][0], c["ci"][k][1])


F3_ROWS = [
    ("Main", trip(RES["main"], "cross_from_overt"), trip(RES["main"], "cross_from_covert"), "main"),
    ("Excluding the largest case", trip(ROB["人数が最大の事件を除く"], "cross_from_overt"), trip(ROB["人数が最大の事件を除く"], "cross_from_covert"), "ci"),
    ("US DOJ records only", trip(ROB["米司法省の記録だけ"], "cross_from_overt"), trip(ROB["米司法省の記録だけ"], "cross_from_covert"), "ci"),
    ("In custody only", trip(ROB["身柄が確保された人だけ"], "cross_from_overt"), trip(ROB["身柄が確保された人だけ"], "cross_from_covert"), "ci"),
    ("Covert limited to 5 subtypes †", trip(R5, "cross_from_overt"), trip(R5, "cross_from_covert"), "ci"),
    ("Type from the second model", (V_SECOND["cross_from_overt"], None, None), (V_SECOND["cross_from_covert"], None, None), "point"),
    ("Dual-type if either model says so", (V_EITHER["cross_from_overt"], None, None), (V_EITHER["cross_from_covert"], None, None), "point"),
    ("Dual-type only if both models say so", (V_BOTH["cross_from_overt"], None, None), (V_BOTH["cross_from_covert"], None, None), "point"),
]


def fig3():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 4.1), sharey=True, gridspec_kw={"wspace": 0.08})
    ys = list(range(len(F3_ROWS)))[::-1]
    sides = [(a1, 1, C_OVERT, "o", "Overt side: individuals with overt conduct\nwho also have covert conduct", (0, 100), LOO["cross_from_overt_min"], LOO["cross_from_overt_max"]),
             (a2, 2, C_COVERT, "s", "Covert side: individuals with covert conduct\nwho also have overt conduct", (0, 100), LOO["cross_from_covert_min"], LOO["cross_from_covert_max"])]
    for ax, idx, col, mk, _lab, xl, lo_b, hi_b in sides:
        for y, row in zip(ys, F3_ROWS):
            v, lo, hi = (row[idx][0] * 100, None if row[idx][1] is None else row[idx][1] * 100, None if row[idx][2] is None else row[idx][2] * 100)
            kind = row[3]
            if kind == "main":
                ax.add_patch(Rectangle((lo_b * 100, y - 0.34), (hi_b - lo_b) * 100, 0.68, fc="#E3E3E3", ec="none", zorder=1))
            if lo is not None:
                ax.plot([lo, hi], [y, y], color=col, lw=1.6, solid_capstyle="butt", zorder=2)
                ax.plot(v, y, mk, color=col, ms=6, mec=INK, mew=0.4, zorder=3)
                ax.text(hi + 1.5, y, f"{v:.0f}", fontsize=7, va="center", ha="left", color=INK)
            else:
                ax.plot(v, y, mk, mfc="white", mec=col, mew=1.4, ms=6, zorder=3)
                ax.text(v + 2.2, y, f"{v:.0f}", fontsize=7, va="center", ha="left", color=INK)
        ax.set_xlim(*xl)
        ax.set_ylim(-0.7, len(ys) - 0.4)
        ax.set_xticks([0, 20, 40, 60, 80, 100])
        ax.set_xlabel("Overlap share (%)")
        ax.grid(axis="x", color=LIGHT, lw=0.5, zorder=0)
        ax.set_axisbelow(True)
        ax.set_title(_lab, fontsize=8, color=INK, pad=4)
    a1.set_yticks(ys)
    a1.set_yticklabels([r[0] for r in F3_ROWS])
    h = [Line2D([], [], marker="o", color=INK, lw=1.6, ms=6, label="Estimate with 95% interval"),
         Line2D([], [], marker="o", mfc="white", mec=INK, color=INK, ls="none", ms=6, mew=1.4, label="Estimate only (no interval computed)"),
         Rectangle((0, 0), 1, 1, fc="#E3E3E3", ec="none", label="Range when each case is left out in turn (Main)")]
    fig.legend(handles=h, loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, handlelength=2.2, columnspacing=2.0)
    save(fig, "fig3_overlap")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
