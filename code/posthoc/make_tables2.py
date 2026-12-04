#!/usr/bin/env python3
"""Build r2/tables2.md from r1/results.json, r1/agreement.json, r2/posthoc.json, r2/posthoc2/p1-p6.json (stdlib only).

Every number comes from the JSON files (plus sums/differences/percent conversions).  The first-version
make_tables.py is executed up to (not including) its write step, so tables.md is never touched; its tables are
re-used and compared with tables.md by assertion.  p4.json / p5.json are optional: when absent, the tables that need
them are printed as "pending" and the script can simply be re-run.
Run:  python3 make_tables2.py
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
R1 = os.path.join(HERE, "..", "r1")
PH2 = os.path.join(HERE, "posthoc2")
OUT = os.path.join(HERE, "tables2.md")


def jl(p):
    return json.load(open(p, encoding="utf-8"))


def optional(p):
    return jl(p) if os.path.exists(p) else None


# ---- first-version script (everything before its write step)
_src = open(os.path.join(HERE, "make_tables.py"), encoding="utf-8").read()
_src = _src.split("# ---------------------------------------------------------------- write")[0]
NS = {"__file__": os.path.join(HERE, "make_tables.py"), "__name__": "mt1"}
exec(compile(_src, "make_tables.py(first version, read-only)", "exec"), NS)
V1MD = open(os.path.join(HERE, "tables.md"), encoding="utf-8").read()

RES = NS["RES"]
AGR = NS["AGR"]
MAIN, P, CI, ROB = RES["main"], RES["main"]["point"], RES["main"]["ci"], RES["robust"]
CONDS, COND_EN = NS["conds"], NS["COND_EN"]
PH = jl(os.path.join(HERE, "posthoc.json"))
P1 = jl(os.path.join(PH2, "p1.json"))
P2 = jl(os.path.join(PH2, "p2.json"))
P3 = jl(os.path.join(PH2, "p3.json"))
P4 = optional(os.path.join(PH2, "p4.json"))
P5 = optional(os.path.join(PH2, "p5.json"))
P6 = jl(os.path.join(PH2, "p6.json"))
P7 = jl(os.path.join(PH2, "p7.json"))
P8 = jl(os.path.join(PH2, "p8.json"))

n_assert = 0


def check(cond, msg):
    global n_assert
    assert cond, "ASSERT FAILED: " + msg
    n_assert += 1


def near(a, b, tol=1e-9):
    return abs(a - b) <= tol


# ------------------------------------------------------------------ formatting
def en(s):
    """first-version wording -> the terms of outline.md"""
    for a, b in [("Dual persons", "Dual-type individuals"), ("dual persons", "dual-type individuals"),
                 ("Crossover from the overt side", "Overlap share on the overt side"),
                 ("Crossover from the covert side", "Overlap share on the covert side"),
                 ("crossover from the overt side", "overlap share on the overt side"),
                 ("crossover from the covert side", "overlap share on the covert side"),
                 ("Crossovers", "Overlaps"), ("crossovers", "overlaps"), ("Crossover", "Overlap"),
                 ("crossover", "overlap"), ("Persons", "Individuals"), ("persons", "individuals"),
                 ("pre-registered", "pre-specified"), ("preregistered", "pre-specified"), (" pp", " pt")]:
        s = s.replace(a, b)
    if "(added after freezing)" in s:
        s = s.replace("(added after freezing)", "(added during coding)" if "targeted or off-list" in s else "(added with the instructions)")
    return s


def md_table(headers, rows, align=None):
    align = align or ["l"] + ["r"] * (len(headers) - 1)
    sep = {"l": ":---", "r": "---:", "c": ":---:"}
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join(sep[a] for a in align) + " |"]
    for r in rows:
        r = list(r) + [""] * (len(headers) - len(r))
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


def pc(x, d=1):
    return f"{x * 100:.{d}f}%"


def n_(x):
    return f"{x:,}"


def excl0(ci):
    return ci[0] > 0 or ci[1] < 0


USED = set()


def vci(v, ci, kind):
    """value [95% interval]; † if the interval collapsed to one point, § if the point lies outside its interval"""
    if v is None:
        return ""
    if kind == "pct":
        s = f"{v * 100:.1f}% [{ci[0] * 100:.1f}%, {ci[1] * 100:.1f}%]"
    else:
        d = {"num1": 1, "num2": 2, "num3": 3}[kind]
        s = f"{v:.{d}f} [{ci[0]:.{d}f}, {ci[1]:.{d}f}]"
    if ci[0] == ci[1]:
        s += "†"
        USED.add("†")
    elif v < ci[0] - 1e-12 or v > ci[1] + 1e-12:
        s += "§"
        USED.add("§")
    return s


def dci(d, ci, kind, star=True):
    """difference [95% interval]; * if the interval excludes 0; † if collapsed"""
    if kind == "pct":
        s = f"{d * 100:+.1f} pt [{ci[0] * 100:+.1f}, {ci[1] * 100:+.1f}]"
    else:
        k = {"num1": 1, "num2": 2, "num3": 3}[kind]
        s = f"{d:+.{k}f} [{ci[0]:+.{k}f}, {ci[1]:+.{k}f}]"
    if ci[0] == ci[1]:
        s += "†"
        USED.add("†")
    elif star and excl0(ci):
        s += "*"
    return s


def v1_rows(prefix):
    """cells of the first markdown table after the line starting with prefix in tables.md"""
    i = V1MD.index(prefix)
    rows, started = [], False
    for line in V1MD[i:].splitlines()[1:]:
        if line.startswith("|"):
            started = True
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
        elif started:
            break
    return rows[2:]


SECTIONS = []
POSTHOC_IV = []
IV_RE = re.compile(r"\[[+-]?\d[\d,]*(?:\.\d+)?%?, [+-]?\d[\d,]*(?:\.\d+)?%?\]")


def section(title, body, note):
    if "†" not in body:
        note = note.replace(DAG_NOTE, "")
    if "post hoc" in title or note.lstrip().startswith("*Post hoc"):
        POSTHOC_IV.append((title.split(".")[0], len(IV_RE.findall(body))))
    SECTIONS.append(f"### {title}\n\n{body}\n\n{note}\n")


_S14 = P6["S14"]
N_THECOM = _S14["overt_only"]["thecom"] + _S14["both"]["thecom"] + _S14["C"]["thecom"]
N_VICT = _S14["overt_only"]["victim_individual"] + _S14["both"]["victim_individual"]
check(N_THECOM == 3 and N_VICT == 14 and _S14["C"]["victim_individual"] == 0, "3 youth-collective flags; 14 victims-are-individuals flags, none in covert-only")


def condname(s):
    """condition name with the number of individuals carrying the flag of the check"""
    s = en(s)
    s = s.replace("Excluding English-speaking youth collectives (The Com-type)", f"Excluding English-speaking youth collectives (The Com-type) ({N_THECOM} individuals carry this flag)")
    s = s.replace("Excluding individuals whose victims are individuals", f"Excluding individuals whose victims are individuals ({N_VICT} individuals with overt conduct, no covert-only individual)")
    return s


T4_AGE = ("Age is the median over individuals with an age on record: the stated age, or the age computed from the date of birth, at the first in-scope record. ")
INT_NOTE = ("95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; "
            "a case is a connected component of individuals named in the same record). ")
STAR_NOTE = "\\* = the 95% interval of the difference excludes 0. "
DAG_NOTE = ("† = the interval collapsed to a single value because one group has 0% (or 100%) in every resample; "
            "it carries no information about uncertainty. ")
STATE_NOTE = ("The codebook defines espionage as taking information for a state or a third party, and 111 of the 120 E individuals have a state link on record, "
              "so the state-link difference largely follows from the definition. ")
SEC_NOTE = ("§ = the point estimate lies outside its percentile interval (resampling cases inflates concentration). ")

# ---- activity span: facts behind the dual-type median of 0 (computed from the individuals table with the analysis script's own loader; read-only)
import statistics
import sys
sys.path.insert(0, R1)
import analysis as A_
_ppl = A_.build(A_.load(os.path.join(R1, "persons.csv")))
check(len(_ppl) == 649, "649 individuals rebuilt for the activity-span facts")
SPAN = {g: [r["span"] for r in _ppl if r["t"] == g and r["span"] is not None] for g in ("overt_only", "covert_only", "both")}
for g in SPAN:
    check(statistics.median(SPAN[g]) == P["span_median"][g], f"activity-span median recomputed: {g}")
SPAN0 = {g: sum(1 for x in v if x == 0) for g, v in SPAN.items()}
SPAN_NOTE = ("Activity span: the latest end year (the start year when no end year is given) minus the earliest start year of an individual's described acts; individuals without a start year are left out "
             f"({len(SPAN['overt_only'])} overt-only, {len(SPAN['covert_only'])} covert-only, {len(SPAN['both'])} dual-type individuals have a span). "
             f"The dual-type median is 0.00 because {SPAN0['both']} of the {len(SPAN['both'])} dual-type individuals with a span have a span of 0 (a span of 0 means that the latest end year, or the start year when none is given, equals the earliest start year; "
             f"overt-only {SPAN0['overt_only']} of {len(SPAN['overt_only'])}, covert-only {SPAN0['covert_only']} of {len(SPAN['covert_only'])}). "
             "Whether a zero comes from a missing end year or from an end year equal to the start year is not separated in the data used here.")

# ====================================================================== Table 1
rename1 = {"US sanctions announcements": "Sanctions records", "Person mentions across records": "Name mentions across records",
           "Unique persons after name merging": "Unique individuals after name merging",
           "dual (both types)": "dual-type (both types)"}
t1 = []
v1 = v1_rows("**Table 1.")
check(len(v1) == len(NS["t1"]), "Table 1 has the same rows as the first version")
for r, o in zip(NS["t1"], v1):
    check(str(r[1]) == o[1] or (r[1] == "" and o[1] == ""), f"Table 1 value unchanged vs tables.md: {r[0]}")
    t1.append([en(rename1.get(r[0], r[0])), r[1]])
check(P["n_overt"] + P["n_both"] == 142 and P["n_covert"] + P["n_both"] == 572, "142 and 572")
section("Table 1. Sample",
        md_table(["Item", "N"], t1, ["l", "r"]),
        "*Counts only; no inference.* Records are 2014 to 2026. A case is a connected component of individuals named in the "
        "same record. Individuals are merged across records by name variants and birth year. The largest case is the case with the most individuals in the main comparison "
        "(which is also the case with the most dual-type individuals, 24 of 65).")

# ====================================================================== Table 2 / 2b
LAB2 = {"Former Soviet Union (FSU) nationality, share": "FSU nationality or residence, share",
        "Persons named in the same record(s), mean per person (incl. self)": "Individuals named in the same record(s), mean per individual (incl. self)"}
t2 = []
v1 = v1_rows("**Table 2.")
check(len(v1) == len(NS["t2"]) == len(NS["T2SPEC"]), "Table 2 same number of rows")
for r, o, sp in zip(NS["t2"], v1, NS["T2SPEC"]):
    check(r[2:] == o[2:], f"Table 2 values unchanged vs tables.md: {r[1]}")
    dk = sp[4]
    diff = r[5].replace(" pp", " pt")
    if excl0(CI[dk]):
        diff += "*"
    t2.append([en(LAB2.get(r[1], r[1])), r[2], r[3], r[4], diff, r[6]])
section("Table 2. Pre-specified comparison: overt-only versus covert-only individuals",
        md_table(["Item", "Overt-only", "Covert-only", "Dual-type", "Diff (overt-only − covert-only)", "95% interval"], t2,
                 ["l", "r", "r", "r", "r", "r"]),
        f"Overt-only versus covert-only comparison (n = {P['n_overt']} overt-only, {P['n_covert']} covert-only, {P['n_both']} dual-type individuals; "
        f"{P['n_events']} cases). The comparison and the items are *pre-specified*; who enters (collection, name-merge fixes), how cases are built, and the solo definition used for scoring are *specified before tabulation* (Section 3.8). "
        "The dual-type column is descriptive and is not part of the comparison. Differences are overt-only minus covert-only; "
        "shares in percentage points (pt). " + INT_NOTE + STAR_NOTE +
        "Rows marked (reference) or supplementary are not part of the scored set. "
        "[a] For per-case rows the three columns are case types (overt / covert / mixed), not groups of individuals, and the difference is overt-type minus covert-type cases "
        f"(cases: overt {P['event_n']['overt']}, covert {P['event_n']['covert']}, mixed {P['event_n']['mixed']}). "
        "Scoring thresholds (3 years of median age for U1, 10 points of solo share for U2) were set when the predictions were recorded; they are not set by the hypothesis. "
        "The case-size and co-named-individuals rows are the only rows whose intervals exclude 0; they are not among the scored predictions. " + SPAN_NOTE)

BP = P1["item4"]["by_period"]
CNT = P1["item4"]["counts"]
t2b = []
for per, lab in (("to2020", "First record in 2020 or earlier"), ("from2021", "First record in 2021 or later")):
    bp = BP[per]
    t2b.append([lab, "Individuals (n)"] + [n_(x) for x in bp["n"]])
    for key, l, kind in (("age_median", "Age, median (years)", "n1"), ("fsu_share", "FSU nationality or residence", "p"),
                         ("at_large_share", "At large", "p"), ("invest_share", "Investment markers (at least one)", "p")):
        row = [lab, l]
        for g in ("overt_only", "covert_only", "both"):
            row.append(f"{bp[key][g]:.1f}" if kind == "n1" else pc(bp[key][g]))
        t2b.append(row)
    check(bp["n"] == [CNT["overt_only"][per]["total"], CNT["covert_only"][per]["total"], CNT["both"][per]["total"]],
          f"Table 2b n for {per} matches counts")
for g, n in (("overt_only", 77), ("covert_only", 507), ("both", 65)):
    check(CNT[g]["to2020"]["total"] + CNT[g]["from2021"]["total"] == CNT[g]["all"]["total"] == n, f"period split sums to {n} ({g})")
check(P1["item4"]["by_period"]["to2020"]["n"] == [25, 294, 15], "2020-or-earlier n 25/294/15")
section("Table 2b. Overt-only, covert-only and dual-type individuals by period of first record",
        md_table(["Period", "Item", "Overt-only", "Covert-only", "Dual-type"], t2b, ["l", "l", "r", "r", "r"]),
        "*Post hoc* (specified after the pre-specified results were seen); point estimates only, no intervals. n = 649 individuals (77 / 507 / 65). "
        "Period is the year of the individual's first record (2020 or earlier / 2021 or later). Shares are among individuals for whom the attribute is known "
        "(at large: among those with a custody statement; FSU: among those with a language-sphere label); age is the median over individuals with an age on record (the stated age, or the age computed from the date of birth, at the first in-scope record). "
        "Cells with few individuals (dual-type, 2020 or earlier: 15) are unstable.")

# ====================================================================== Table 3
ITEMS = [("age_median", "Age, median (years)", "num1"), ("fsu_share", "FSU nationality or residence", "pct"),
         ("at_large_share", "At large", "pct"), ("solo_share", "Solo", "pct"),
         ("top3", "Top-3 nationality share", "pct"), ("hhi", "Nationality HHI", "num3"),
         ("invest_share", "Investment markers (at least one)", "pct"),
         ("extradition_share", "Resides in a treaty country (US extradition treaty)", "pct"),
         ("state_share", "State link on record", "pct"),
         ("named_mean", "Individuals named in the same record(s), mean (incl. self)", "num2")]
C3 = [("main", "Main analysis"), ("excl_largest_both_event", "Excluding the largest case"), ("doj_only", "US DOJ records only")]
PHC = PH["conditions"]
PHKEY = {"main": "main", "excl_largest_both_event": "excl_largest_event", "doj_only": "doj_only"}
check(P1["item1"]["main"]["n"]["overt_any"] == 77 + 65 == 142 and P1["item1"]["main"]["n"]["covert_only"] == 507, "142 = 77 + 65; 507")
for ck, _ in C3:
    pk = PHKEY[ck]
    for key, _, _ in ITEMS:
        check(near(P1["item1"][ck]["point"][f"{key}.C"], PHC[pk]["group"][key]["covert_only"]["point"]),
              f"covert-only value in p1 equals posthoc.json: {ck} {key}")
    o = P1["item1"][ck]["n"]["orig"]
    check(o["overt_only"] == PHC[pk]["n"]["overt_only"] and o["both"] == PHC[pk]["n"]["both"], f"p1 n equals posthoc n: {ck}")
    check(P1["item1"][ck]["n"]["overt_any"] == o["overt_only"] + o["both"], f"overt_any = overt-only + dual-type: {ck}")
t3 = []
T3ROWS = {}
m = P1["item1"]["main"]
t3.append(["n individuals (overt conduct / covert-only)", n_(m["n"]["overt_any"]), n_(m["n"]["covert_only"])] +
          [f"{P1['item1'][ck]['n']['overt_any']} / {P1['item1'][ck]['n']['covert_only']} ({P1['item1'][ck]['n_events']} cases)" for ck, _ in C3])
for key, lab, kind in ITEMS:
    row = [lab, vci(m["point"][f"{key}.O"], m["ci"][f"{key}.O"], kind), vci(m["point"][f"{key}.C"], m["ci"][f"{key}.C"], kind)]
    for ck, _ in C3:
        row.append(dci(P1["item1"][ck]["point"][f"{key}.d"], P1["item1"][ck]["ci"][f"{key}.d"], kind))
        check(near(P1["item1"][ck]["point"][f"{key}.O"] - P1["item1"][ck]["point"][f"{key}.C"], P1["item1"][ck]["point"][f"{key}.d"], 1e-9),
              f"difference = O - C: {ck} {key}")
    t3.append(row)
    T3ROWS[key] = row
    if key == "invest_share":
        # own malware (one of the four investment markers), from the p7 aggregation of the same comparison
        T8_ = P7["T8"]
        check(T8_["main"]["n"] == {"overt_any": 142, "C": 507} and T8_["main"]["res"]["n_units"] == 312, "own-malware row: 142 versus 507 individuals, 312 cases")
        g8 = T8_["main"]["res"]["groups"]
        check(near(g8["overt_any"]["point"]["own_malware"], T8_["main"]["own_malware_count"] / 142, 1e-12), "own malware: 40 of the 142 individuals with overt conduct")
        check(near(g8["C"]["point"]["own_malware"], P2["item6"]["invest_items"]["own_malware"]["C"]["point"], 1e-12), "own malware, covert-only: p7 equals the earlier aggregation")
        check(near(g8["C"]["point"]["own_malware"], sum(P7["T7"]["own_malware_develop"][g]["own_malware"] for g in "EMO") / 507, 1e-12), "own malware, covert-only = (E 12 + M 29 + O 10) / 507")
        row8 = ["Own malware (one of the four investment markers)", vci(g8["overt_any"]["point"]["own_malware"], g8["overt_any"]["ci"]["own_malware"], "pct"),
                vci(g8["C"]["point"]["own_malware"], g8["C"]["ci"]["own_malware"], "pct")]
        for ck, _ in C3:
            r8 = T8_[ck]["res"]
            d8 = r8["diffs"]["overt_minus_covert"]["own_malware"]
            check(near(r8["groups"]["overt_any"]["point"]["own_malware"] - r8["groups"]["C"]["point"]["own_malware"], d8["point"], 1e-9), f"own malware difference = overt conduct - covert-only: {ck}")
            row8.append(dci(d8["point"], d8["ci"], "pct"))
        check(T8_["main"]["own_malware_count"] == 40 and T8_["excl_largest_both_event"]["own_malware_count"] == 23 and T8_["doj_only"]["own_malware_count"] == 15, "own-malware counts 40 / 23 / 15")
        check(T8_["excl_largest_both_event"]["n"] == {"overt_any": 117, "C": 504} and T8_["doj_only"]["n"] == {"overt_any": 101, "C": 495}, "own-malware row: sizes in the two other conditions")
        for ck, _ in C3:
            check(T8_[ck]["n"]["overt_any"] == P1["item1"][ck]["n"]["overt_any"] and T8_[ck]["n"]["C"] == P1["item1"][ck]["n"]["covert_only"] and T8_[ck]["res"]["n_units"] == P1["item1"][ck]["n_events"], f"own-malware row uses the individuals and cases of the other Table 3 rows: {ck}")
        t3.append(row8)
        T3ROWS["own_malware"] = row8
section("Table 3. Individuals with overt conduct versus covert-only individuals (post hoc)",
        md_table(["Item", "Individuals with overt conduct (main)", "Covert-only (main)", "Diff, main", "Diff, excluding the largest case", "Diff, US DOJ records only"], t3,
                 ["l", "r", "r", "r", "r", "r"]),
        "*Post hoc.* Individuals with overt conduct = overt-only (77) + dual-type (65) = 142; covert-only = 507. The first two columns are the main analysis; "
        "the last three columns are differences (overt conduct − covert-only) in the main analysis, after removing the largest case (defined in the note to Table 1), and using US DOJ records only. "
        "Differences are in years, percentage points (pt) or index units. " + T4_AGE + INT_NOTE + "Own malware is one of the four investment markers, so its row is part of the investment-markers row above it. Intervals are not corrected for multiple comparisons (11 items × 3 conditions). " +
        STAR_NOTE + DAG_NOTE + SEC_NOTE)

# ====================================================================== Table 4 / 4b (p4 D)
D4 = P4.get("D") if P4 else None
R4D = [("age_median", "Age, median (years)", "num1"), ("fsu", "FSU nationality or residence", "pct"), ("at_large", "At large", "pct"),
       ("solo", "Solo", "pct"), ("invest_any", "Investment markers (at least one)", "pct"), ("own_malware", "Own malware", "pct"),
       ("extradition", "Resides in a treaty country (US extradition treaty)", "pct"), ("state_link", "State link on record", "pct")]
if D4:
    check(D4["assert_n"]["X"] + D4["assert_n"]["R"] == 142, "assert_n 46 + 96 = 142 (p4 D)")
    for ck in ("main", "excl_largest_both_event", "doj_only"):
        for key, _, _ in R4D:
            for a, b, c in (("R", "X", "R_minus_X"), ("X", "C", "X_minus_C"), ("R", "C", "R_minus_C")):
                check(near(D4[ck]["point"][f"{key}.{a}"] - D4[ck]["point"][f"{key}.{b}"], D4[ck]["point"][f"{key}.{c}"], 1e-9), f"p4 D difference = {a} - {b}: {ck} {key}")
    mn = D4["main"]["n"]
    check(mn["X"]["people"] == 46 and mn["R"]["people"] == 96 and mn["C"]["people"] == 507, "X 46, R 96, covert-only 507")
    check(mn["X"]["people"] + mn["R"]["people"] == P["n_overt"] + P["n_both"] == 142, "46 + 96 = 142 = 77 + 65")
    if P4 and "C" in P4:
        Cg = P4["C"]["groups"]
        check(Cg["overt_only_extortion_only"]["n_people"] + Cg["both_overt_extortion_only"]["n_people"] == mn["X"]["people"] == 46, "30 + 16 = 46")
        check(Cg["overt_only_includes_ransomware"]["n_people"] + Cg["both_overt_includes_ransomware"]["n_people"] == mn["R"]["people"] == 96, "47 + 49 = 96")
        check(near(D4["main"]["point"]["own_malware.C"], Cg["covert_only"]["point"]["own_malware"]), "p4 D covert-only own malware equals p4 C")
    check(near(D4["main"]["point"]["age_median.C"], PHC["main"]["group"]["age_median"]["covert_only"]["point"]) and
          near(D4["main"]["point"]["invest_any.C"], PHC["main"]["group"]["invest_share"]["covert_only"]["point"]), "p4 D covert-only equals posthoc.json")
    check(D4["main"]["point"]["solo.R"] == 0 and D4["main"]["ci"]["solo.R"][0] == D4["main"]["ci"]["solo.R"][1] == 0, "ransomware solo = 0% by definition (collapsed interval)")
    check(D4["main"]["n_events_all"] == 312, "312 cases in D main")

# ====================================================================== Table 4 / 4a / 4b (second-review restructuring; p6 S2-S8)
S2 = P6["S2"]
S2M = S2["main"]
GM = S2M["groups"]
G5 = ("X", "R", "E", "M", "O")
G5H = {"X": "X: extortion without encryption only", "R": "R: ransomware", "E": "E: espionage", "M": "M: stealer or banking trojan, no espionage", "O": "O: the rest of covert-only"}
KIND4 = {k: kind for k, _, kind in R4D}
LAB4 = {k: lab for k, lab, _ in R4D}
S7R, S8R = P6["S7"]["res"]["groups"], P6["S8"]["res"]["groups"]
check(P6["S2"]["main"]["n_units"] == P["n_events"] == 312, "312 cases in the p6 main run")
check((GM["X"]["n_people"], GM["R"]["n_people"], GM["E"]["n_people"], GM["M"]["n_people"], GM["O"]["n_people"]) == (46, 96, 120, 74, 313), "group sizes X 46, R 96, E 120, M 74, O 313")
check(GM["E"]["n_people"] + GM["M"]["n_people"] + GM["O"]["n_people"] == P["n_covert"] == 507, "120 + 74 + 313 = 507 covert-only")
check(GM["X"]["n_people"] + GM["R"]["n_people"] == P["n_overt"] + P["n_both"] == 142, "46 + 96 = 142 = 77 + 65")
check(GM["X"]["n_people"] + GM["R"]["n_people"] + GM["E"]["n_people"] + GM["M"]["n_people"] + GM["O"]["n_people"] == 649 == P["n_overt"] + P["n_covert"] + P["n_both"], "X + R + E + M + O = 649 (X and R hold the 142 individuals with overt conduct; E, M, O the 507 covert-only)")
for g in "XR":
    check(P6["S7"]["res"]["groups"][g]["n_people"] == P6["S8"]["res"]["groups"][g]["n_people"] == GM[g]["n_people"], f"p6 S7 and S8 group size equals S2: {g}")
check(P6["S7"]["res"]["groups"]["C"]["n_people"] == 507 == P6["S8"]["res"]["groups"]["C"]["n_people"], "S7 and S8 covert-only 507")
for g in G5:
    for key in KIND4:
        check((GM[g]["point"][key] is None) == (GM[g]["ci"][key][0] is None), f"point and interval exist together: {g} {key}")
if D4:
    for g in "XR":
        for key in KIND4:
            check(near(GM[g]["point"][key], D4["main"]["point"][f"{key}.{g}"], 1e-9), f"p6 S2 point equals p4 D point: {g} {key}")
    for g in "XR":
        check(near(S7R[g]["point"]["solo"], GM[g]["point"]["solo"]) and near(S8R[g]["point"]["own_malware"], GM[g]["point"]["own_malware"]) and near(S8R[g]["point"]["invest_any"], GM[g]["point"]["invest_any"]),
              f"S7 and S8 points equal S2 points: {g}")
# covert-only = E + M + O: shares recomputed from numerators (value x denominator)
if P4 and "C" in P4:
    CK4 = P4["C"]["groups"]["covert_only"]
    KN = {"fsu": "known_sphere", "at_large": "known_custody", "extradition": "known_extradition"}
    for key in ("fsu", "at_large", "solo", "invest_any", "own_malware", "extradition", "state_link"):
        num = sum(GM[g]["point"][key] * GM[g]["den"][key] for g in "EMO")
        den = sum(GM[g]["den"][key] for g in "EMO")
        den_c = CK4["n_known"][KN[key]] if key in KN else 507
        check(den == den_c and abs(num - CK4["point"][key] * den_c) < 1e-6, f"E + M + O numerators and denominators add up to covert-only: {key}")


def cellv(g, key, kind):
    return "—" if g["point"][key] is None else vci(g["point"][key], g["ci"][key], kind)


def celld(dd, key, kind):
    x = dd[key]
    return "—" if x["point"] is None else dci(x["point"], x["ci"], kind)


EXTRA4 = {"solo": ("Solo, reference definition (accomplice wording such as 'co-conspirators' is not used)", "solo_noacc", S7R, "S7"),
          "invest_any": ("Investment markers, excluding own malware", "invest_ex_own", S8R, "S8")}
P1K = {"age_median": "age_median", "fsu": "fsu_share", "at_large": "at_large_share", "solo": "solo_share", "invest_any": "invest_share",
       "extradition": "extradition_share", "state_link": "state_share"}
top = [["Individuals (n)"] + [n_(GM[g]["n_people"]) for g in G5], ["Cases (n)"] + [n_(GM[g]["n_events"]) for g in G5]]
den4 = []
ref4 = [["Individuals (n)", n_(P["n_overt"] + P["n_both"]), n_(P["n_overt"]), n_(P["n_covert"])]]
T3ROW = T3ROWS
T2ROW = {k: [r for r in t2 if r[0].startswith(pre)][0] for k, pre in (("age_median", "Age, median"), ("fsu", "FSU nationality"), ("at_large", "At large"), ("solo", "Solo (no co-offender"),
                                                                           ("solo_noacc", "(reference) Solo"), ("invest_any", "Investment markers"), ("extradition", "Resides in a"))}
P1ITEM = {"age_median": "age_median", "fsu": "fsu_share", "at_large": "at_large_share", "solo": "solo_share", "invest_any": "invest_share", "extradition": "extradition_share", "state_link": "state_share"}
fm = lambda v, kind: "—" if v is None else (pc(v) if kind == "pct" else f"{v:.1f}")
f2 = lambda v, kind: pc(v) if kind == "pct" else f"{v:.2f}"
for key, lab, kind in R4D:
    top.append([lab] + [cellv(GM[g], key, kind) for g in G5])
    den4.append([lab] + [n_(GM[g]["den"][key]) for g in G5])
    if key == "own_malware":
        pa, po, pcv = P7["T8"]["main"]["res"]["groups"]["overt_any"]["point"]["own_malware"], P2["item6"]["invest_items"]["own_malware"]["O"]["point"], P2["item6"]["invest_items"]["own_malware"]["C"]["point"]
        check(near(pa, (GM["X"]["point"]["own_malware"] * 46 + GM["R"]["point"]["own_malware"] * 96) / 142, 1e-12), "own malware, 142 = (X x 46 + R x 96) / 142")
        check(fm(pa, kind) == T3ROW["own_malware"][1].split(" [")[0] and fm(pcv, kind) == T3ROW["own_malware"][2].split(" [")[0] and fm(pa, kind) == "28.2%" and fm(pcv, kind) == "10.1%",
              "reference table: own malware (142 and 507) equals the new Table 3 row (28.2% and 10.1%)")
    else:
        pa, pcv = P1["item1"]["main"]["point"][f"{P1K[key]}.O"], P1["item1"]["main"]["point"][f"{P1K[key]}.C"]
        po = P[P1ITEM[key]]["overt_only"]
        check(fm(pa, kind) == T3ROW[P1ITEM[key]][1].split(" [")[0] and fm(pcv, kind) == T3ROW[P1ITEM[key]][2].split(" [")[0], f"reference column (overt conduct, 142) and covert-only equal Table 3: {key}")
        if key in T2ROW:
            check(f2(po, kind) == T2ROW[key][1] and f2(pcv, kind) == T2ROW[key][2], f"reference column (overt-only, 77) and covert-only equal Table 2: {key}")
    ref4.append([lab, fm(pa, kind), fm(po, kind), fm(pcv, kind)])
    if D4:
        check(near(pcv, D4["main"]["point"][f"{key}.C"], 1e-9), f"reference covert-only value equals p4 D: {key}")
    if key in EXTRA4:
        elab, ekey, eres, _ = EXTRA4[key]
        e7 = {g: (eres[g] if g in ("X", "R") else P7["T7"]["res"]["groups"][g]) for g in G5}
        for g in "EMO":
            check(P7["T7"]["res"]["groups"][g]["n_people"] == GM[g]["n_people"] and P7["T7"]["res"]["groups"][g]["n_events"] == GM[g]["n_events"], f"p7 group size equals Table 4: {g}")
        for g in "XR":
            check(e7[g]["n_people"] == GM[g]["n_people"], f"{ekey}: group size equals Table 4: {g}")
        check(abs(sum(e7[g]["point"][ekey] * e7[g]["den"][ekey] for g in "EMO") - eres["C"]["point"][ekey] * 507) < 1e-6 and sum(e7[g]["den"][ekey] for g in "EMO") == 507,
              f"E + M + O add up to the covert-only value: {ekey}")
        d7 = P7["T7"]["res"]["diffs"]
        for t_, (a_, b_) in (("M_minus_O", "MO"), ("E_minus_O", "EO")):
            check(near(e7[a_]["point"][ekey] - e7[b_]["point"][ekey], d7[t_][ekey]["point"], 1e-9), f"{ekey}: {t_} recomputed from the group values")
        top.append([elab] + [cellv(e7[g], ekey, "pct") for g in G5])
        den4.append([elab] + [n_(e7[g]["den"][ekey]) for g in G5])
        if ekey == "solo_noacc":
            check(f2(P["solo_noacc_share"]["overt_only"], "pct") == T2ROW["solo_noacc"][1] and f2(P["solo_noacc_share"]["covert_only"], "pct") == T2ROW["solo_noacc"][2] and near(P["solo_noacc_share"]["covert_only"], eres["C"]["point"][ekey]),
                  "reference solo (overt-only, covert-only) equals Table 2")
            ref4.append([elab, "—", pc(P["solo_noacc_share"]["overt_only"]), pc(eres["C"]["point"][ekey])])
        else:
            ref4.append([elab, "—", "—", pc(eres["C"]["point"][ekey])])
check(P6["S8"]["counts"]["R"]["own_malware_with_develop"] == P6["S8"]["counts"]["R"]["own_malware"], "every R individual with the own-malware marker has the develop role")
check(near(S7R["C"]["point"]["solo"], P1["item1"]["main"]["point"]["solo_share.C"]) and near(S8R["C"]["point"]["own_malware"], P2["item6"]["invest_items"]["own_malware"]["C"]["point"]), "covert-only solo and own malware in p6 equal the main analysis")
OWN7 = P7["T7"]["own_malware_develop"]
E_GN = P7["T5"]["E_group_name"]
check(OWN7["M"]["own_malware"] == OWN7["M"]["own_malware_with_develop"] == 29 and (OWN7["E"]["own_malware"], OWN7["E"]["own_malware_with_develop"]) == (12, 10) and (OWN7["O"]["own_malware"], OWN7["O"]["own_malware_with_develop"]) == (10, 8), "own-malware marker and develop role: M 29 of 29, E 10 of 12, O 8 of 10")
for g in "EMO":
    check(OWN7[g]["n"] == GM[g]["n_people"] and near(OWN7[g]["own_malware"] / OWN7[g]["n"], GM[g]["point"]["own_malware"], 1e-12), f"own-malware counts equal the Table 4 shares: {g}")
check(E_GN == 112 and P7["T5"]["E_n"] == 120 and P7["T5"]["E_state_link"] == 111 and P7["T5"]["state_yes_in_E"] == 111 and near(GM["E"]["point"]["state_link"], 111 / 120 + 0.0, 0.01), "E: 112 of 120 have a group name, 111 have a state link")
body4 = (md_table(["Item"] + [G5H[g] for g in G5], top, ["l"] + ["r"] * 5) +
         "\n\nNumber of individuals for whom the value is known (denominators):\n\n" + md_table(["Denominator"] + [G5H[g] for g in G5], den4, ["l"] + ["r"] * 5) +
         "\n\nReference: the pooled groups (values of Tables 2 and 3; no intervals):\n\n" +
         md_table(["Item", "All with overt conduct (X + R; n = 142)", "Overt-only (n = 77)", "Covert-only (E + M + O; n = 507)"], ref4, ["l", "r", "r", "r"]))
note4 = (f"*Post hoc* (n = 649 individuals; 312 cases). Individuals with overt conduct (142) are split by overt subtype: X = extortion without encryption only (46), R = ransomware (96, with or without extortion without encryption); the two do not overlap, "
         "and both include dual-type individuals (16 and 49). The covert-only individuals (507) are split into three groups that do not overlap: E = espionage conduct on record (120), "
         "M = no espionage but stealer or banking trojan conduct on record (74), O = all other covert-only individuals (313). "
         + T4_AGE + "FSU is among individuals with a language-sphere label; at large among those with a custody statement; treaty country among those with a known country of residence; other rows use all individuals in the group. "
         f"Of the 96 R individuals, {P6['S7']['group_name_counts']['R']['with_group_name']} have a group name on record, which the codebook does not count as solo; the other {P6['S7']['R_no_group_name']['n']} have a co-defendant or accomplice wording on record (Table B18(e)). "
         "The reference definition drops the accomplice-wording rule; it is shown for each of the five groups, and in the reference table for a pooled group only where a value is available. "
         "Own malware is one of the four investment markers and is also shown as its own row; building or supplying the malicious tool is itself conduct of the type in the codebook. "
         f"All {P6['S8']['counts']['R']['own_malware']} R individuals with the own-malware marker also have the develop role (Table B18(d)); "
         f"so do all {OWN7['M']['own_malware']} M individuals with the marker (E: {OWN7['E']['own_malware_with_develop']} of {OWN7['E']['own_malware']}; O: {OWN7['O']['own_malware_with_develop']} of {OWN7['O']['own_malware']}). "
         "So, as with R, this item is part of how M is defined. "
         + STATE_NOTE +
         f"Of the 120 E individuals, {E_GN} have a group name on record, so solo is not read for E either (Table B18(e)). "
         "The investment markers excluding own malware are shown for the five groups. "
"Intervals: percentile intervals of a case-level bootstrap (2,000 resamples, seed 20261204), redrawing all 312 cases together. Not corrected for multiple comparisons. " + DAG_NOTE +
         "Table 4a gives the differences between the five groups, Table 3b the share of variation that a single dividing line explains, Table 4c the six-group split by whether covert conduct is also on record.")
section("Table 4. Subgroups within each type (post hoc)", body4, note4)

DIFF6 = [("R_minus_X", "R − X"), ("E_minus_O", "E − O"), ("M_minus_O", "M − O"), ("R_minus_M", "R − M"), ("X_minus_O", "X − O"), ("R_minus_E", "R − E")]
for a_, b_, c_ in (("R", "X", "R_minus_X"), ("E", "O", "E_minus_O"), ("M", "O", "M_minus_O"), ("R", "M", "R_minus_M"), ("X", "O", "X_minus_O"), ("R", "E", "R_minus_E")):
    for key in KIND4:
        for CONDK in ("main", "excl_largest", "doj_only"):
            gg, dd_ = S2[CONDK]["groups"], S2[CONDK]["diffs"][c_][key]
            if dd_["point"] is not None:
                check(near(gg[a_]["point"][key] - gg[b_]["point"][key], dd_["point"], 1e-9), f"p6 difference = {a_} - {b_}: {CONDK} {key}")
                check(dd_["ci"][0] <= dd_["ci"][1], f"interval ordered: {CONDK} {c_} {key}")
T1R = P7["T1"]["res"]
PAIRS_W = [("R_minus_X", "R − X"), ("E_minus_O", "E − O"), ("M_minus_O", "M − O"), ("E_minus_M", "E − M")]
PAIRS_B = [("R_minus_E", "R − E"), ("R_minus_M", "R − M"), ("R_minus_O", "R − O"), ("X_minus_E", "X − E"), ("X_minus_M", "X − M"), ("X_minus_O", "X − O")]
check(T1R["n_units"] == 312 and P7["T1"]["assert_cells_equal_p6_S2"] == 88, "ten-pair run: 312 cases; 88 cells equal to the five-group run")
for g in G5:
    check(T1R["groups"][g]["n_people"] == GM[g]["n_people"] and T1R["groups"][g]["n_events"] == GM[g]["n_events"], f"ten-pair run: group size equals Table 4: {g}")
    for key in KIND4:
        check(near(T1R["groups"][g]["point"][key], GM[g]["point"][key], 1e-12) and all(near(x, y, 1e-12) for x, y in zip(T1R["groups"][g]["ci"][key], GM[g]["ci"][key])) and T1R["groups"][g]["den"][key] == GM[g]["den"][key],
              f"ten-pair run: group value, interval and denominator equal Table 4: {g} {key}")
check(len(PAIRS_W) + len(PAIRS_B) == 10 == len(T1R["diffs"]) and {t for t, _ in PAIRS_W + PAIRS_B} == set(T1R["diffs"]), "all ten pairs are shown")
for t_, _ in PAIRS_W + PAIRS_B:
    a_, b_ = t_.split("_minus_")
    for key in KIND4:
        dd_ = T1R["diffs"][t_][key]
        check(near(GM[a_]["point"][key] - GM[b_]["point"][key], dd_["point"], 1e-9) and dd_["ci"][0] <= dd_["ci"][1], f"Table 4a: {t_} {key} = difference of the Table 4 group values")
        if t_ in S2M["diffs"]:
            check(near(dd_["point"], S2M["diffs"][t_][key]["point"], 1e-12) and all(near(x, y, 1e-12) for x, y in zip(dd_["ci"], S2M["diffs"][t_][key]["ci"])), f"Table 4a equals the earlier six-pair table: {t_} {key}")
low4a = [[lab] + [celld(T1R["diffs"][t], key, kind) for t, _ in PAIRS_W] for key, lab, kind in R4D]
cross4a = [[lab] + [celld(T1R["diffs"][t], key, kind) for t, _ in PAIRS_B] for key, lab, kind in R4D]
# the pooled difference (142 versus 507) is the size-weighted mean of the six cross-type pairs (shares; weights = individuals with a known value)
D8 = P7["T8"]["main"]["res"]["diffs"]["overt_minus_covert"]
for key, lab, kind in R4D:
    if kind == "pct":
        wo = {g: GM[g]["den"][key] / sum(GM[h]["den"][key] for h in "XR") for g in "XR"}
        wc = {g: GM[g]["den"][key] / sum(GM[h]["den"][key] for h in "EMO") for g in "EMO"}
        wm = sum(wo[a_] * wc[b_] * T1R["diffs"][f"{a_}_minus_{b_}"][key]["point"] for a_ in "XR" for b_ in "EMO")
        check(near(wm, D8[key]["point"], 1e-9), f"142-versus-507 difference = size-weighted mean of the six cross-type differences: {key}")
body4a = ("**(a) Within a type: the four pairs of groups of the same type**\n\n" + md_table(["Item"] + [f"Within type: {l}" for _, l in PAIRS_W], low4a, ["l"] + ["r"] * 4) +
          "\n\n**(b) Across types: the six pairs of an overt group and a covert-only group**\n\n" + md_table(["Item"] + [f"Across types: {l}" for _, l in PAIRS_B], cross4a, ["l"] + ["r"] * 6))
n4a = " / ".join(f"{g} {GM[g]['n_people']}" for g in G5)
section("Table 4a. Differences between the five groups: all ten pairs (post hoc)", body4a,
        f"*Post hoc* (n = {n4a} individuals; 312 cases). Differences are in years, percentage points (pt) or index units. Within a type: the two overt subtypes (R − X) and the covert-only groups (E − O, M − O, E − M); "
        "across types: an overt subtype against a covert-only group. " + T4_AGE + INT_NOTE.replace("a case-level bootstrap", "a case-level bootstrap redrawing all cases of the condition together") + "Not corrected for multiple comparisons. " + STAR_NOTE + DAG_NOTE +
                "The difference between the two types as pooled in Table 3 (142 individuals with overt conduct against 507 covert-only) corresponds, for each share, to a mean of the six differences of (b) weighted by the group sizes (individuals with a known value), "
        "so it should not be compared in size with the difference of a single pair in (a). "
        + STATE_NOTE + "This applies to the state-link row of the pairs that include E. " +
        "Solo is not read for the pairs that include R or E: all R individuals are coded not solo (83 of the 96 have a group name on record, which the codebook does not count as solo; the other 13 have a co-defendant or accomplice wording on record), "
        "and 112 of the 120 E individuals have a group name on record (Table B18(e)); the intervals of the solo differences for these pairs reflect only the other group's spread.")

# ---- nine conditions for R - X (Table 4b) and for the differences from covert-only (Table B17)
S3_, S4_, S5_, S6_ = P6["S3"], P6["S4"], P6["S5"], P6["S6"]
COND9 = [("Main analysis", S2["main"]), ("Excluding the largest case", S2["excl_largest"]), ("Excluding the five cases with the most R individuals", S5_["excl_top5"]["res"]),
         ("US DOJ records only", S2["doj_only"]), ("In custody only", S6_["detained_only"]["res"]), ("First record in 2020 or earlier", S4_["until_2020"]["res"]),
         ("First record in 2021 or later", S4_["from_2021"]["res"]), ("Individuals on whom both models agree about the extortion type", S3_["cond_a"]["res"]),
         ("R = individuals either model labels ransomware", S3_["cond_b"]["res"])]
ITEM5 = [(k, l, kd) for k, l, kd in R4D if k in ("age_median", "fsu", "at_large", "own_malware", "extradition")]
t4b = []
for cl, res in COND9:
    gg = res["groups"]
    t4b.append([cl, n_(gg["X"]["n_people"]), n_(gg["R"]["n_people"])] + [celld(res["diffs"]["R_minus_X"], key, kind) for key, _, kind in ITEM5])
    for key, _, kind in ITEM5:
        dd_ = res["diffs"]["R_minus_X"][key]
        if dd_["point"] is not None:
            check(near(gg["R"]["point"][key] - gg["X"]["point"][key], dd_["point"], 1e-9), f"R - X recomputed: {cl} {key}")
check([r[1:3] for r in t4b][0] == ["46", "96"] and [r[1:3] for r in t4b][2] == ["46", "46"], "Table 4b: n of X and R in the main and top-5-removed rows")
check(S5_["top5_R_people"] == 50 and GM["R"]["n_people"] - S5_["top5_R_people"] == S5_["excl_top5"]["res"]["groups"]["R"]["n_people"] == 46, "96 - 50 = 46 R individuals after removing the five cases")
check(S3_["cond_a"]["n"] == {"X": 29, "R": 76, "C": 507} and S3_["cond_b"]["n"] == {"X": 34, "R": 108, "C": 507}, "conditions (a) and (b): sizes")
check(S4_["until_2020"]["n"] == {"X": 22, "R": 18, "C": 294} and S4_["from_2021"]["n"] == {"X": 24, "R": 78, "C": 213}, "period conditions: sizes")
check(S4_["until_2020"]["n"]["R"] + S4_["from_2021"]["n"]["R"] == 96 and S4_["until_2020"]["n"]["X"] + S4_["from_2021"]["n"]["X"] == 46 and S4_["until_2020"]["n"]["C"] + S4_["from_2021"]["n"]["C"] == 507, "periods split X, R and covert-only exactly")
check(S6_["detained_only"]["n"] == {"X": 35, "R": 30, "C": 268}, "in-custody-only sizes")
if D4:
    for ck, cl in (("excl_largest_both_event", "Excluding the largest case"), ("doj_only", "US DOJ records only")):
        rr = [r for c_, r in COND9 if c_ == cl][0]
        for key in KIND4:
            check(near(rr["diffs"]["R_minus_X"][key]["point"], D4[ck]["point"][f"{key}.R_minus_X"], 1e-9), f"p6 R - X equals p4 D: {cl} {key}")
section("Table 4b. The R − X differences under nine conditions (post hoc)",
        md_table(["Condition", "X (n)", "R (n)"] + [f"R − X: {l}" for _, l, _ in ITEM5], t4b, ["l", "r", "r"] + ["r"] * 5),
        "*Post hoc.* R − X (ransomware minus extortion without encryption only) for five items, in each condition. Years or percentage points (pt). "
        "In the conditions 'excluding the largest case' and 'excluding the five cases with the most R individuals', the cases are removed as described in Table B17; 'in custody only' keeps individuals who are arrested, extradited or held abroad; "
        "the period is the year of the individual's first record; 'both models agree' keeps individuals whose extortion type (X or R) the first and second model give alike (Table B18); 'either model' puts into R every individual that either model labels ransomware. "
        "The intervals redraw all cases of the condition together. Table B16 gives the differences within and across types in the second and fourth conditions, Table B17 the differences from covert-only. "
        + INT_NOTE + "Not corrected for multiple comparisons. " + STAR_NOTE + DAG_NOTE)

# ====================================================================== Table 4 (p4 C)
G4 = [("covert_only", "Covert-only"), ("overt_only_extortion_only", "Extortion without encryption only, no covert conduct"),
      ("overt_only_includes_ransomware", "Ransomware, no covert conduct"), ("both_all", "Dual-type (all)"),
      ("both_overt_extortion_only", "Dual-type: extortion without encryption only on the overt side"),
      ("both_overt_includes_ransomware", "Dual-type: ransomware on the overt side")]
if P4 and "C" in P4:
    C4 = P4["C"]["groups"]
    check(C4["both_all"]["n_people"] == 65 and C4["covert_only"]["n_people"] == 507, "p4 C sizes 65 / 507")
    check(C4["overt_only_extortion_only"]["n_people"] + C4["overt_only_includes_ransomware"]["n_people"] == 77, "30 + 47 = 77 overt-only")
    check(C4["both_overt_extortion_only"]["n_people"] + C4["both_overt_includes_ransomware"]["n_people"] == 65, "16 + 49 = 65 dual-type")
    check(P4["C"]["n_overt_sub_unclassified"] == 0, "no overt individual outside the two overt subtypes")
    check(C4["both_all"]["n_events"] == PH["composition"]["n_events"] == 26, "26 cases for dual-type (p4 and posthoc.json)")
    check(C4["overt_only_extortion_only"]["n_events"] == P1["item3"]["extortion_only"]["n"]["n_events_overt_sub"] == 24, "24 cases (p4, p1)")
    check(C4["overt_only_includes_ransomware"]["n_events"] == P1["item3"]["includes_ransomware"]["n"]["n_events_overt_sub"] == 28, "28 cases (p4, p1)")
    for key in ("age_median", "fsu", "at_large", "solo", "invest_any", "extradition", "state_link"):
        pass
    check(near(C4["both_all"]["point"]["at_large"], PHC["main"]["group"]["at_large_share"]["both"]["point"]), "dual-type at-large equals posthoc.json")
    check(near(C4["both_all"]["point"]["fsu"], PHC["main"]["group"]["fsu_share"]["both"]["point"]), "dual-type FSU equals posthoc.json")
    check(near(C4["covert_only"]["point"]["own_malware"], P2["item6"]["invest_items"]["own_malware"]["C"]["point"]), "covert-only own malware equals p2")
    check(near(C4["both_all"]["point"]["own_malware"], P2["item6"]["invest_items"]["own_malware"]["B"]["point"]), "dual-type own malware equals p2")
    check(near(C4["overt_only_extortion_only"]["point"]["fsu"], P1["item3"]["extortion_only"]["point"]["fsu_share.O"]), "extortion-only FSU equals p1")
    check(near(C4["covert_only"]["point"]["invest_any"], PHC["main"]["group"]["invest_share"]["covert_only"]["point"]), "covert-only investment markers equals posthoc.json")
    R4 = [("age_median", "Age, median (years)", "num1"), ("fsu", "FSU nationality or residence", "pct"), ("at_large", "At large", "pct"),
          ("solo", "Solo", "pct"), ("invest_any", "Investment markers (at least one)", "pct"), ("own_malware", "Own malware", "pct"),
          ("extradition", "Resides in a treaty country (US extradition treaty)", "pct"), ("state_link", "State link on record", "pct")]
    t4 = [["Individuals (n)"] + [n_(C4[g]["n_people"]) for g, _ in G4], ["Cases (n)"] + [n_(C4[g]["n_events"]) for g, _ in G4]]
    for key, lab, kind in R4:
        t4.append([lab] + [vci(C4[g]["point"][key], C4[g]["ci"][key], kind) for g, _ in G4])
    t4d = [[l] + [n_(C4[g]["n_known"][k]) for g, _ in G4] for k, l in
           (("known_age", "Age"), ("known_sphere", "FSU (language sphere known)"), ("known_custody", "At large (custody known)"),
            ("known_extradition", "Treaty country (residence known)"))]
    body4 = (md_table(["Item"] + [g for _, g in G4], t4, ["l"] + ["r"] * 6) + "\n\nNumber of individuals for whom the value is known (denominators):\n\n" +
             md_table(["Denominator"] + [g for _, g in G4], t4d, ["l"] + ["r"] * 6))
    note4 = ("*Post hoc.* Values within each group; no differences between groups are shown. n = 649 individuals. The extortion-only and ransomware subtypes do not overlap and every overt-conduct individual falls in one of them. "
             + T4_AGE + "FSU is among individuals with a language-sphere label; at large among those with a custody statement; treaty country among those with a known country of residence; "
             "other rows use all individuals in the group. Intervals: percentile intervals of a case-level bootstrap (2,000 resamples, seed 20261204) redrawn within each group, so the covert-only interval can differ slightly from the one in Table 3. "
             + DAG_NOTE + "Groups of 16 to 47 individuals yield wide intervals; do not read them as precise.")
else:
    body4, note4 = "*not yet available*", ""
section("Table 4c. Six groups by overt subtype and presence of covert conduct (post hoc)", body4, note4)

# ====================================================================== Table 3b (p7 T3): share of variation explained by one dividing line
T3L = P7["T3"]["lines"]
L4D = [("a", "(a) Type: overt conduct on record"), ("b", "(b) Ransomware on record"), ("c", "(c) In group R or M (ransomware on record, or covert-only with stealer or banking-trojan conduct and no espionage)"),
       ("d", "(d) Espionage on record (all individuals of the main analysis)"), ("e", "(e) State link on record"), ("f", "(f) Records from the US DOJ only"),
       ("g", "(g) First record in 2021 or later"), ("h", "(h) The two groups of the pre-specified comparison (overt-only against covert-only; dual-type individuals left out)")]
check(list(T3L) == [k for k, _ in L4D] and set(P7["T3"]["items"]) == set(KIND4), "eight dividing lines and eight items")
EXP = {"a": (142, 649), "b": (96, 649), "c": (170, 649), "d": (128, 649), "e": (153, 649), "f": (535, 649), "g": (315, 649), "h": (77, 584)}
for k, _ in L4D:
    check((T3L[k]["n_yes"], T3L[k]["n_universe"]) == EXP[k], f"dividing line {k}: individuals on the line and in its universe")
check(T3L["a"]["n_yes"] == GM["X"]["n_people"] + GM["R"]["n_people"] and T3L["b"]["n_yes"] == GM["R"]["n_people"] and T3L["c"]["n_yes"] == GM["R"]["n_people"] + GM["M"]["n_people"], "lines (a), (b), (c) equal the group sizes of Table 4")
check(T3L["f"]["n_yes"] == P7["T4"]["n"]["doj_only"] == 535 and T3L["h"]["n_yes"] + P["n_covert"] == T3L["h"]["n_universe"], "line (f) equals the US-DOJ-only group; line (h) = 77 + 507")
t4d = []
for k, lab in L4D:
    row = [lab, f"{n_(T3L[k]['n_yes'])} / {n_(T3L[k]['n_universe'])}"]
    for key, _, _ in R4D:
        v_, ci_ = T3L[k]["eta2"][key], T3L[k]["ci"][key]
        if v_ is None:
            check(k == "e" and key == "state_link" and ci_ == [None, None], "the only empty cell of Table 3b is the state-link line against the state-link item")
            row.append("—")
        else:
            check(0 <= v_ <= 1 and ci_[0] <= ci_[1] and ci_[0] >= 0, f"share of variation between 0 and 1, interval ordered: {k} {key}")
            row.append(vci(v_, ci_, "pct"))
    t4d.append(row)
# line (a) recomputed from the group values of Tables 3 and 4: between-group sum of squares / total sum of squares for a 0/1 item known for everyone
for key in ("solo", "invest_any", "own_malware", "state_link"):
    assert all(GM[g]["den"][key] == GM[g]["n_people"] for g in G5)
    n1, n0 = 142, 507
    p1 = (GM["X"]["point"][key] * 46 + GM["R"]["point"][key] * 96) / n1
    p0 = (GM["E"]["point"][key] * 120 + GM["M"]["point"][key] * 74 + GM["O"]["point"][key] * 313) / n0
    pb = (p1 * n1 + p0 * n0) / (n1 + n0)
    check(near(n1 * n0 * (p1 - p0) ** 2 / ((n1 + n0) ** 2 * pb * (1 - pb)), T3L["a"]["eta2"][key], 1e-9), f"line (a) share of variation recomputed from the group values: {key}")
H4D = ["Dividing line", "Individuals on the line / in the line's universe"] + [("Age (mean)" if key == "age_median" else lab) for key, lab, _ in R4D]
V3P, V4P = P8["V3"], P8["V4"]
# (b) denominators of the eight lines
rows = []
for k, lab in L4D:
    dd_ = V3P["den"][k]
    check(dd_["n_yes"] == T3L[k]["n_yes"] and (dd_["n_yes"] + dd_["n_no"] == T3L[k]["n_universe"] or k == "h"), f"denominators: individuals on and off the line {k}")
    check(k != "h" or (dd_["n_yes"], dd_["n_no"]) == (77, 507), "denominators: line (h) has 77 and 507 individuals")
    check(dd_["at_large_known"][0] + dd_["at_large_known"][1] >= 0 and dd_["extradition_known"][0] <= dd_["n_yes"] and dd_["extradition_known"][1] <= dd_["n_no"] and dd_["at_large_known"][0] <= dd_["n_yes"] and dd_["at_large_known"][1] <= dd_["n_no"], f"denominators within the group sizes: {k}")
    rows.append([lab, f"{n_(dd_['n_yes'])} / {n_(dd_['n_no'])}", f"{n_(dd_['at_large_known'][0])} / {n_(dd_['at_large_known'][1])}", f"{n_(dd_['extradition_known'][0])} / {n_(dd_['extradition_known'][1])}"])
dA = V3P["den"]["a"]
check(dA["at_large_known"] == [GM["X"]["den"]["at_large"] + GM["R"]["den"]["at_large"], sum(GM[g]["den"]["at_large"] for g in "EMO")] == [106, 343] and dA["extradition_known"] == [GM["X"]["den"]["extradition"] + GM["R"]["den"]["extradition"], sum(GM[g]["den"]["extradition"] for g in "EMO")], "line (a) denominators equal the sums of the Table 4 denominators")
t3b_b = md_table(["Dividing line", "Individuals (on the line / not)", "With a custody statement, for the at-large item (on the line / not)", "With a known residence status, for the treaty-country item (on the line / not)"], rows, ["l", "r", "r", "r"])
# (c) custody not stated: ways of treating it, and the second model's attributes
FL3 = V3P["fills"]
SM3 = V3P["second_model"]
LC = [("e", "(e) State link on record"), ("f", "(f) Records from the US DOJ only"), ("a", "(a) Type: overt conduct on record")]
rows, rows2 = [], []
for k, lab in LC:
    f_ = FL3[k]
    check(near(f_["obs"][0], T3L[k]["eta2"]["at_large"], 1e-12) and all(near(a_, b_, 1e-12) for a_, b_ in zip(f_["obs"][1], T3L[k]["ci"]["at_large"])), f"custody gaps: the left-out row equals Table 3b: {k}")
    check(near(f_["opposite"][0], min(f_["opposite_each"].values()), 1e-12) and near(f_["opposite"][1], max(f_["opposite_each"].values()), 1e-12), f"custody gaps: the range of the two opposite fillings: {k}")
    check(all(0 <= f_[x][0] <= 1 for x in ("obs", "all_at_large", "all_held")), f"custody gaps: shares between 0 and 1: {k}")
    rows.append([lab, vci(*f_["obs"], "pct"), vci(*f_["all_at_large"], "pct"), vci(*f_["all_held"], "pct"), f"{f_['opposite'][0] * 100:.1f}% to {f_['opposite'][1] * 100:.1f}%"])
    m_ = SM3[k]
    check(m_["at_large_known"] == 541 and (k != "e" or m_["state_link_count"] == 116), f"second model: individuals with a custody statement: {k}")
    rows2.append([lab, vci(m_["eta2"]["at_large"], m_["ci"]["at_large"], "pct"), vci(m_["eta2"]["extradition"], m_["ci"]["extradition"], "pct")])
check(near(SM3["a"]["eta2"]["at_large"], V4P["conds"]["second_model"]["eta2"]["at_large"], 1e-12) and near(SM3["a"]["eta2"]["extradition"], V4P["conds"]["second_model"]["eta2"]["extradition"], 1e-12), "second model: line (a) equals the conditions table")
FC = V3P["four_cell"]
check(sum(FC["cell_known_counts"].values()) == FC["n_known"] == 449 == dA["at_large_known"][0] + dA["at_large_known"][1] and 0 <= FC["additive_r2"] <= FC["eta2"] <= 1, "four sets: 449 individuals with a custody statement")
t3b_c = (md_table(["Dividing line", "Gaps left out (as in the first table)", "All gaps counted as at large", "All gaps counted as in custody", "Opposite on the two sides of the line (range of the point estimates)"], rows, ["l", "r", "r", "r", "r"]) +
         "\n\nThe same three lines with the second model's attributes (individuals with a custody statement: 541; with a state link: 116):\n\n" +
         md_table(["Dividing line", "At large", "Resides in a treaty country"], rows2, ["l", "r", "r"]))
# (d) the type line under conditions
CD = [("main", "Main analysis"), ("excl_largest_both_event", "Excluding the largest case"), ("doj_only", "US DOJ records only (individuals rebuilt from the US DOJ records)"), ("second_model", "Attributes judged by the second model")]
rows = []
for ck, cl in CD:
    c_ = V4P["conds"][ck]
    vals = [c_["eta2"][key] for key, _, _ in R4D]
    check(near(c_["min"], min(vals), 1e-12) and near(c_["max"], max(vals), 1e-12), f"type line by condition: range of the eight items: {ck}")
    check(all(c_["ci"][key][0] <= c_["ci"][key][1] for key, _, _ in R4D), f"type line by condition: intervals ordered: {ck}")
    rows.append([f"{cl} ({n_(c_['n_people'])} individuals, {n_(c_['n_events'])} cases, {n_(c_['n_yes'])} on the line)"] + [vci(c_["eta2"][key], c_["ci"][key], "pct") for key, _, _ in R4D] + [f"{c_['min'] * 100:.1f}% to {c_['max'] * 100:.1f}%"])
cM = V4P["conds"]["main"]
check((cM["n_people"], cM["n_events"], cM["n_yes"]) == (649, 312, 142) and all(near(cM["eta2"][key], T3L["a"]["eta2"][key], 1e-12) and all(near(x, y, 1e-12) for x, y in zip(cM["ci"][key], T3L["a"]["ci"][key])) for key, _, _ in R4D), "type line by condition: the main row equals Table 3b line (a)")
c1 = V4P["conds"]["excl_largest_both_event"]
c2 = V4P["conds"]["doj_only"]
c535 = V4P["conds"]["doj_only_535"]
check((c1["n_people"], c1["n_events"], c1["n_yes"]) == (621, 311, 117) and (c2["n_people"], c2["n_events"], c2["n_yes"]) == (596, 304, 101) and (c535["n_people"], c535["n_events"], c535["n_yes"]) == (535, 296, 83), "type line by condition: sizes")
check(c535["n_people"] == P7["T4"]["n"]["doj_only"] and c2["n_people"] == 101 + 495 and c2["n_yes"] == P1["item1"]["doj_only"]["n"]["overt_any"], "the 535 US-DOJ-only individuals; 596 individuals rebuilt from the US DOJ records")
t3b_d = md_table(["Condition"] + [("Age (mean)" if key == "age_median" else lab) for key, lab, _ in R4D] + ["Range over the eight items"], rows, ["l"] + ["r"] * 9)
section("Table 3b. Share of variation explained by a single dividing line (post hoc)",
        "**(a) Share of variation explained by each dividing line**\n\n" + md_table(H4D, t4d, ["l", "r"] + ["r"] * 8) +
        "\n\n**(b) Individuals with a known value for the at-large and treaty-country items**\n\n" + t3b_b +
        "\n\n**(c) Custody not stated, and the share of the variation in being at large that three lines explain**\n\n" + t3b_c +
        "\n\n**(d) The type line (a) under four conditions**\n\n" + t3b_d,
        "*Post hoc.* Each row divides the individuals of its universe into two sets (on the line / not) and gives, for each item, the share of the variation of the item that the division explains: the between-group sum of squares divided by the total sum of squares, "
        "over the individuals with a known value; the age column is computed on the mean age (the other tables give the median). Percentages. "
        "Intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204) redrawing all cases of the individuals in the line's universe together (in (d), of the individuals of the condition); not corrected for multiple comparisons. "
        "A lower end of 0.0 comes from the fact that a share cannot be negative. "
        "The eight lines were chosen after the results were seen, and other lines can be drawn; they overlap (an individual can be on several lines), so the shares must not be added up and their order is not read. "
        "— = the item is the line itself (state link against the state-link line). Row (d) of (a), state-link column: " + STATE_NOTE +
        "(b) A custody statement is missing for individuals whose custody is none of arrested, extradited, held abroad or at large; a residence status is missing when the residence is not known or its treaty status is not set. "
        "(c) The at-large item is a share of the individuals with a custody statement. 'All gaps counted as at large' and 'as in custody' fill the gaps for everyone; 'opposite' fills the gaps on the line as at large and those off the line as in custody, and the reverse, and gives the two results as a range of point estimates (no interval). "
        f"Dividing the {FC['n_known']} individuals with a custody statement into the four sets formed by the state link (yes / no) and records from the US DOJ only (yes / no) explains {pc(FC['eta2'])} [{FC['ci'][0] * 100:.1f}%, {FC['ci'][1] * 100:.1f}%] of the variation in being at large "
        f"(sets of {FC['cell_known_counts']['state0_doj_only0']}, {FC['cell_known_counts']['state0_doj_only1']}, {FC['cell_known_counts']['state1_doj_only0']} and {FC['cell_known_counts']['state1_doj_only1']} individuals); two lines added together in a regression explain {pc(FC['additive_r2'])}. "
        "With the second model's attributes (the rebuild of Table B14) the three lines are drawn on the same 649 individuals. "
        "(d) The largest case is defined in the note to Table 1. 'US DOJ records only' uses the individuals rebuilt from the US DOJ records, as in Table 3. "
        f"Restricted to the {c535['n_people']} individuals of the main analysis whose records are all US DOJ records ({c535['n_events']} cases, {c535['n_yes']} on the type line), the type line explains {c535['min'] * 100:.1f}% to {c535['max'] * 100:.1f}% across the eight items. " + DAG_NOTE + SEC_NOTE)

# ====================================================================== Table 5a
ROBL = {r["label"]: r for r in ROB}


def row5(label, o, c, b, so, sc, cio=None, cic=None, n_txt=None):
    n_o = n_txt if n_txt else f"{o} / {c} / {b}"
    so_s = pc(so) + (f" [{cio[0] * 100:.1f}%, {cio[1] * 100:.1f}%]" if cio else "")
    sc_s = pc(sc) + (f" [{cic[0] * 100:.1f}%, {cic[1] * 100:.1f}%]" if cic else "")
    if o is not None:
        check(near(b / (o + b), so, 1e-9) and near(b / (c + b), sc, 1e-9), f"overlap shares recomputed from counts: {label}")
    return [label, n_o, so_s, sc_s]


t5a = []
t5a.append(row5("Main analysis", P["n_overt"], P["n_covert"], P["n_both"], P["cross_from_overt"], P["cross_from_covert"],
                CI["cross_from_overt"], CI["cross_from_covert"]))
check(P2["item7"]["ci_event"]["cross_from_overt"]["ci"] == CI["cross_from_overt"][:2], "p2 event interval equals results.json (overt side)")
check(P2["item7"]["ci_event"]["cross_from_covert"]["ci"] == CI["cross_from_covert"][:2], "p2 event interval equals results.json (covert side)")
check(near(P1["item7"]["main_cross"]["cross_from_overt"], P["cross_from_overt"]) and near(P1["item7"]["main_cross"]["cross_from_covert"], P["cross_from_covert"]),
      "p1 and results.json agree on 45.8% and 11.4%")
check(near(P3["item1_variants"]["1 次の型（主な集計）"]["cross_from_overt"], P["cross_from_overt"]) and
      near(P2["item3"]["full"]["cross_from_covert"], P["cross_from_covert"]), "p2 and p3 agree on 45.8% and 11.4%")
check(pc(P["cross_from_overt"]) == "45.8%" and pc(P["cross_from_covert"]) == "11.4%", "45.8% and 11.4%")


def rob5(lab, ja):
    r = ROBL[ja]
    p, c = r["point"], r["ci"]
    t5a.append(row5(lab, p["n_overt"], p["n_covert"], p["n_both"], p["cross_from_overt"], p["cross_from_covert"], c["cross_from_overt"], c["cross_from_covert"]))


rob5("Excluding the largest case", "人数が最大の事件を除く")
i3 = P2["item3"]
t5a.append(["Leaving out one case at a time (312 analyses; range)", "649 (312 cases)",
            f"{pc(i3['cross_from_overt_min'])} to {pc(i3['cross_from_overt_max'])}", f"{pc(i3['cross_from_covert_min'])} to {pc(i3['cross_from_covert_max'])}"])
check(i3["n_events"] == 312 == P["n_events"], "312 leave-one-case-out analyses")
rob5("US DOJ records only", "米司法省の記録だけ")
rob5("In custody only", "身柄が確保された人だけ")
rob5("First record in 2020 or earlier", "最初の記録が 2020 年まで")
rob5("First record in 2021 or later", "最初の記録が 2021 年から")
rob5("Including individuals described only as a group", "集団としての記載だけの人も含める")
for ja, lab in (("2 つ目の型を主にした場合", "Type from the second model (post hoc)"), ("どちらかが両方なら両方", "Dual-type if either model says both (post hoc)"),
                ("両方のモデルが両方のときだけ両方", "Dual-type only if both models say both (post hoc)")):
    v = P3["item1_variants"][ja]
    check(v["excluded"] == 0 and v["overt_only"] + v["covert_only"] + v["both"] == 649, f"variant sums to 649: {ja}")
    t5a.append(row5(lab, v["overt_only"], v["covert_only"], v["both"], v["cross_from_overt"], v["cross_from_covert"]))
rt = P1["item7"]["retyped"]
t5a.append(row5("Covert type limited to five subtypes (card, database sale, stealer, access broker, market admin) (post hoc)", rt["n"]["overt_only"], rt["n"]["covert_only"], rt["n"]["both"],
                rt["point"]["cross_from_overt"], rt["point"]["cross_from_covert"], rt["ci"]["cross_from_overt"], rt["ci"]["cross_from_covert"]))
section("Table 5a. Both types on record: the two overlap shares under alternative conditions",
        md_table(["Condition", "n (overt-only / covert-only / dual-type)", "Overlap share on the overt side [95% interval]", "Overlap share on the covert side [95% interval]"], t5a,
                 ["l", "r", "r", "r"]),
        "Overlap share on the overt side = dual-type individuals / individuals with overt conduct (overt-only + dual-type); on the covert side = dual-type / individuals with covert conduct (covert-only + dual-type). "
        "The numerator is the same, so the two shares are two values, not a comparison. The main-analysis row is the *pre-specified* measure; the conditions are those of Table B1a (rows 2 and 4 to 8), and the rows marked post hoc were defined after the results were seen. " + INT_NOTE +
        "No interval is given for the leave-one-case-out range or for the second-model variants (which re-label individuals, not resample them).")

# ====================================================================== Table 5b
I1 = P2["item1"]
S9 = {k: P6["S9"][k] for k in ("stealer", "bank_trojan")}
check(P6["S9"]["events_B7_top2"] == [e["event"] for e in P2["item3"]["top5_by_max_abs_change"][:2]] and P6["S9"]["largest_event"] == P2["item3"]["top5_by_max_abs_change"][0]["event"],
      "the two cases removed in Table 5b are the first and second case of Table B6")
t5b = []
for sub, d in I1["covert_sub"].items():
    t5b.append([f"Covert: {sub}", n_(d["n"]), n_(d["with_overt"]), vci(d["point"], d["ci"], "pct")] + (
        [f"{S9[sub]['excl_largest']['num']} / {S9[sub]['excl_largest']['den']} ({pc(S9[sub]['excl_largest']['share'])})", f"{S9[sub]['excl_B7_top2']['num']} / {S9[sub]['excl_B7_top2']['den']} ({pc(S9[sub]['excl_B7_top2']['share'])})"]
        if sub in S9 else ["", ""]))
    if sub in S9:
        check(S9[sub]["all"]["num"] == d["with_overt"] and S9[sub]["all"]["den"] == d["n"] and near(S9[sub]["all"]["share"], d["point"]), f"p6 and p2 agree on the overlap of {sub}")
        for k_ in ("excl_largest", "excl_B7_top2"):
            check(near(S9[sub][k_]["num"] / S9[sub][k_]["den"], S9[sub][k_]["share"], 1e-12), f"share recomputed: {sub} {k_}")
    check(near(d["with_overt"] / d["n"], d["point"]), f"share recomputed for {sub}")
    if d["n_boot"] != 2000:
        t5b[-1][3] += "‡"
for sub, d in I1["overt_sub"].items():
    t5b.append([f"Overt: {'extortion without encryption' if sub == 'extortion_only' else sub}", n_(d["n"]), n_(d["with_covert"]), vci(d["point"], d["ci"], "pct"), "", ""])
    check(near(d["with_covert"] / d["n"], d["point"]), f"share recomputed for {sub}")
combos = I1["both_overt_x_covert"]
check(sum(combos.values()) == 65 == P2["item2"]["n_both"], "overt × covert combinations sum to 65")
check(sum(d["with_covert"] for d in I1["overt_sub"].values()) == 65, "overt-side counts of dual-type individuals sum to 65")
check(P2["item2"]["same_record"] + P2["item2"]["separate_records"] == 65, "59 + 6 = 65")
srt = sorted(combos.items(), key=lambda kv: -kv[1])
thr = srt[3][1]
top = [kv for kv in srt if kv[1] >= thr]
top_s = "; ".join(f"{k.replace('extortion_only', 'extortion without encryption')} ({v})" for k, v in top)
section("Table 5b. Overlap by subtype",
        md_table(["Subtype", "n (individuals with that conduct)", "of whom with the other type on record", "Share [95% interval]", "Without the largest case: of whom / n (share)", "Without the first two cases of Table B6: of whom / n (share)"], t5b, ["l", "r", "r", "r", "r", "r"]),
        "*Post hoc* (n = 649 individuals; 312 cases). For each subtype: among individuals with that conduct, the share who also have conduct of the other type on record. "
        "Individuals can have several covert subtypes, so covert rows overlap; the two overt rows sum to 143 because one individual has both overt subtypes. " + INT_NOTE +
        DAG_NOTE + "‡ = the interval is from fewer than 2,000 usable resamples (skimming: 1,964). "
        f"Of the 65 dual-type individuals, {P2['item2']['same_record']} have both types described in the same single record and {P2['item2']['separate_records']} only in separate records. "
        f"Most common overt × covert combinations among the 65 (ties at the fourth place are all listed): {top_s}. "
        "The last two columns are given for stealer and bank_trojan only: the share of dual-type individuals after removing the largest case, and after removing the first two cases of Table B6, which belong to the same organisation. "
        f"The point estimates are {pc(S9['stealer']['all']['share'])} (stealer) and {pc(S9['bank_trojan']['all']['share'])} (bank_trojan) with all individuals.")

# ====================================================================== Table 6 / 6b
GRP = ("both", "overt_only", "covert_only")
t6 = []
M = PHC["main"]
check(M["n"] == {"overt_only": 77, "covert_only": 507, "both": 65}, "posthoc.json main n")
for key, lab, kind in ITEMS:
    row = [lab] + [vci(M["group"][key][g]["point"], M["group"][key][g]["ci"], kind) for g in GRP]
    row += [dci(M["diff"][key][k]["point"], M["diff"][key][k]["ci"], kind) for k in ("both_minus_overt", "both_minus_covert")]
    t6.append(row)
    check(near(M["group"][key]["both"]["point"] - M["group"][key]["overt_only"]["point"], M["diff"][key]["both_minus_overt"]["point"], 1e-9), f"dual − overt-only difference: {key}")
    check(near(M["group"][key]["both"]["point"] - M["group"][key]["covert_only"]["point"], M["diff"][key]["both_minus_covert"]["point"], 1e-9), f"dual − covert-only difference: {key}")
IV = P2["item6"]["invest_items"]
for key, lab in (("own_malware", "Investment marker: own malware"), ("bought", "Investment marker: bought access, tools or vulnerabilities"),
                 ("exploited_vuln", "Investment marker: exploited a vulnerability"), ("researched_target", "Investment marker: researched the target")):
    d = IV[key]
    t6.append([lab] + [vci(d[x]["point"], d[x]["ci"], "pct") for x in ("B", "O", "C")] + [dci(d[x]["point"], d[x]["ci"], "pct") for x in ("B-O", "B-C")])
    check(near(d["B"]["point"] - d["O"]["point"], d["B-O"]["point"], 1e-9) and near(d["B"]["point"] - d["C"]["point"], d["B-C"]["point"], 1e-9), f"p2 marker differences: {key}")
check(near(IV["own_malware"]["O"]["point"], 0.14285714285714285) and pc(IV["own_malware"]["B"]["point"]) == "44.6%", "own malware 14.3% (overt-only), 44.6% (dual-type)")
section("Table 6. Dual-type individuals versus the other two groups (post hoc)",
        md_table(["Item", "Dual-type", "Overt-only", "Covert-only", "Dual-type − overt-only", "Dual-type − covert-only"], t6, ["l", "r", "r", "r", "r", "r"]),
        "*Post hoc* (n = 65 dual-type, 77 overt-only, 507 covert-only individuals; 312 cases). Differences are in years, percentage points (pt) or index units. " + INT_NOTE +
        "Intervals are not corrected for multiple comparisons. The four investment markers are the components of the 'investment markers (at least one)' row; only own malware separates dual-type individuals from covert-only individuals. " +
        STAR_NOTE + DAG_NOTE + SEC_NOTE)

GE2 = P2["item5"]["ge2"]
ALL2 = P2["item5"]["all_for_comparison"]
t6b = []
CK = [("main", "Main analysis"), ("excl_largest_event", "Excluding the largest case"), ("doj_only", "US DOJ records only")]
for key, lab, k2 in (("at_large_share", "At large", "al"), ("invest_share", "Investment markers (at least one)", "inv"),
                     ("extradition_share", "Resides in a treaty country (US extradition treaty)", "ex")):
    for ck, cl in CK:
        n = PHC[ck]["n"]
        t6b.append([lab, cl, f"{n['both']} / {n['overt_only']} / {n['covert_only']}"] +
                   [dci(PHC[ck]["diff"][key][k]["point"], PHC[ck]["diff"][key][k]["ci"], "pct") for k in ("both_minus_overt", "both_minus_covert")])
    nn = P2["item5"]["n_records_ge2"]
    t6b.append([lab, "Individuals with 2 or more records", f"{nn['both']} / {nn['overt_only']} / {nn['covert_only']}"] +
                [dci(GE2[k2][k]["point"], GE2[k2][k]["ci"], "pct") for k in ("B-O", "B-C")])
    for k in ("B-O", "B-C"):
        d = "both_minus_overt" if k == "B-O" else "both_minus_covert"
        check(near(ALL2[k2][k]["point"], PHC["main"]["diff"][key][d]["point"]), f"p2 all-individuals value equals posthoc.json: {key} {k}")
check(nn == {"overt_only": 46, "covert_only": 262, "both": 35}, "n with two or more records 46 / 262 / 35")
check(P2["item5"]["n_records_ge2"]["both"] == P2["item5"]["n_records"]["both"]["2"] + P2["item5"]["n_records"]["both"]["3+"], "dual-type with 2+ records = 8 + 27")
section("Table 6b. Dual-type differences under three conditions (post hoc)",
        md_table(["Item", "Condition", "n (dual-type / overt-only / covert-only)", "Dual-type − overt-only", "Dual-type − covert-only"], t6b, ["l", "l", "r", "r", "r"]),
        "*Post hoc.* Differences in percentage points (pt). " + INT_NOTE + STAR_NOTE + "At large is among individuals with a custody statement; treaty country among individuals with a known country of residence. "
        "The records-per-individual condition keeps only individuals named in two or more records (dual-type 35 of 65), to ask whether a single record drives the difference.")

# ====================================================================== Table 7
JA2EN = NS["JA2EN"]
USC = RES["score"]["user"]
rows_b2 = P1["item2"]["rows"]
check(len(rows_b2) == 20 and [r["label"] for r in rows_b2] == [c["label"] for c in CONDS], "p1 item 2 rows follow the 20 conditions in order")
check({k: JA2EN[v] for k, v in rows_b2[0]["U"].items()} == {k: JA2EN[v] for k, v in USC.items()}, "main-row verdicts in p1 equal results.json score.user")
for r, c in zip(rows_b2, CONDS):
    check(r["n"] == [c["point"]["n_overt"], c["point"]["n_covert"], c["point"]["n_both"]], f"p1 n equals results.json n: {c['label']}")
    check(near(r["age_diff_ci_hi"], c["ci"]["age_diff"][1]) and near(r["solo_cov_minus_ov_ci_hi"], -c["ci"]["solo_diff"][0]), f"p1 interval upper ends equal results.json: {c['label']}")
I2 = P1["item2"]
check(I2["n_age_hi_ge3"] == sum(r["age_hi_ge3"] for r in rows_b2) == 6 and I2["n_solo_hi_ge10"] == sum(r["solo_hi_ge10"] for r in rows_b2) == 6, "6 of 20 conditions reach the age and solo thresholds")
nchg = {k: sum(1 for r in rows_b2[1:] if r["U"][k] != rows_b2[0]["U"][k]) for k in ("U1", "U2", "U3", "U4", "U5", "U6")}
check(all(nchg[k] == len(I2["changed_vs_main"][k]) for k in nchg), "changed-verdict counts recomputed from the rows")
check(sum(1 for r in rows_b2[1:] if r["U"] != rows_b2[0]["U"]) == I2["n_cond_any_change"] == 14, "14 of 19 conditions change at least one verdict")
UTXT = {"U1": "Overt-type individuals are older than covert-type individuals", "U2": "Covert-type individuals work solo; overt-type individuals in organisations",
        "U3": "Overt-type individuals are concentrated in particular countries", "U4": "Overt-type individuals invest more (investment markers)",
        "U5": "Covert-type individuals avoid risk (read as: at large, outside treaty countries)",
        "U6": "Covert-type individuals stay covert even when able to extort (overlap share on the covert side < 10%)"}
t7 = []
for u in ("U1", "U2", "U3", "U4", "U5", "U6"):
    row = [u, UTXT[u], JA2EN[USC[u]], f"{nchg[u]} / 19"]
    for ck in ("main", "excl_largest_both_event", "doj_only"):
        if u == "U6":
            row.append("n/a (same quantity as the covert-side overlap share)" if ck == "main" else "n/a")
        else:
            row.append(JA2EN[P1["item1"][ck]["score_U1_U5"][u]])
    t7.append(row)
check({u: JA2EN[P1["item1_prereg_U"][u]] for u in ("U1", "U2", "U3", "U4", "U5")} == {u: JA2EN[USC[u]] for u in ("U1", "U2", "U3", "U4", "U5")}, "p1 pre-specified verdicts equal results.json")
section("Table 7. Scoring of the six author predictions",
        md_table(["ID", "Prediction (short form)", "Verdict, overt-only vs covert-only, main analysis", "Conditions (of 19) with a different verdict",
                  "Post hoc: overt conduct (142) vs covert-only, main", "…excluding the largest case", "…US DOJ records only"], t7, ["l", "l", "l", "r", "l", "l", "l"]),
        f"Column 3 is the scoring of the *pre-specified* comparison (n = 77 / 507 / 65); the solo definition used for U2 is *specified before tabulation*. The 19 conditions are those of Table B1a; at least one verdict differs from the main analysis in {I2['n_cond_any_change']} of them (per-prediction counts in column 4; full grid in Table B2). "
        "Columns 5 to 7 apply the same scoring thresholds to the *post hoc* comparison of all individuals with overt conduct against covert-only individuals (Table 3). "
        "Scoring thresholds (3 years of median age, 10 points of solo share, 5 points for U3 and U4) were set when the predictions were recorded. "
        "'Undetermined' means neither the supported nor the not-supported condition was met. U1 to U6 come from the author's one-sentence statement into six predictions; U6 was not stated by the author as a prediction.")

# ---- attribute re-judgment by the second model (input: p5; used by Table 8 and Table B14)
P5_FULL = bool(P5) and bool(P5["head"]["coverage"]["is_full"])
P5_OK = bool(P5) and (P5_FULL or os.environ.get("P5_PREVIEW") == "1")
P5_TAG = "" if P5_FULL else " (preview, partial)"
A5_ROWS = []
if P5_OK:
    A5 = P5["A"]["all_scope_in_mentions"]
    NM5 = A5["n_mentions"]

    def a5(attr, comp, n, agree, kappa=None, f=None, s=None):
        A5_ROWS.append({"attr": attr, "comp": comp, "n": n, "agree": agree, "kappa": kappa, "f": f, "s": s})

    for key, lab, vkey in (("age", "Age", "both_present"), ("nationality", "Nationality", "set_equal_both_present"), ("residence", "Residence", "equal_both_present")):
        d = A5[key]
        a5(lab, "value agrees (both models give a value)", d[vkey]["n"], d[vkey]["agree"])
        a5(lab, "presence agrees (value given / not given)", d["presence"]["n"], d["presence"]["agree"], d["presence"]["kappa"], d["present_share_first"], d["present_share_second"])
    a5("Custody", "6 categories", A5["custody6"]["n"], A5["custody6"]["agree"], A5["custody6"]["kappa"])
    a5("Custody", "3 categories (in custody / at large / other)", A5["custody3"]["n"], A5["custody3"]["agree"], A5["custody3"]["kappa"])
    for key, lab in (("accomplices_stated", "Accomplices stated"), ("state_link", "State link"), ("own_malware", "Own malware"), ("bought", "Bought access, tools or vulnerabilities"),
                     ("exploited_vuln", "Exploited a vulnerability"), ("researched_target", "Researched the target")):
        d = A5[key]
        a5(lab, "true / false agrees", d["n"], d["agree"], d["kappa"], d["true_share_first"], d["true_share_second"])
        check(d["n"] == NM5, f"every flag is compared on all {NM5} mentions: {key}")
    # recompute the agreement of custody (3 categories) from the cross table
    ct = A5["custody3"]["crosstab_first_second"]
    check(sum(ct.values()) == A5["custody3"]["n"] == NM5, "custody cross table sums to the mentions compared")
    check(near(sum(ct[f"{k}|{k}"] for k in ("held", "at_large", "other")) / NM5, A5["custody3"]["agree"], 1e-9), "custody (3 categories) agreement recomputed from the cross table")
    check(P5["head"]["coverage"]["persons_covered"] == sum(P5["head"]["coverage"]["X_R_C_covered"].values()) == sum(P5["B"]["second"]["ii"]["n"][g]["people"] for g in "XRC"),
          "covered individuals = X + R + covert-only")
    check(P5["head"]["coverage"]["persons_covered"] + P5["head"]["coverage"]["persons_not_covered"] == P5["head"]["coverage"]["persons_main_set"] == 649, "covered + not covered = 649")
    check(P5["selftest_rebuild_vs_persons_csv"]["mismatch_by_field"] == {}, "rebuilding individuals from the first model's attributes reproduces the first analysis (no mismatch)")

# ====================================================================== Table 8
IT = P3["item1_table"]
cols8 = ["overt_only", "covert_only", "both", "none", "not_found"]
lab8 = {"overt_only": "overt-only", "covert_only": "covert-only", "both": "dual-type", "none": "no conduct", "not_found": "not found"}
ta = []
tot = [0] * 5
for g in ("overt_only", "covert_only", "both"):
    vals = [IT.get(f"{g}|{c}", 0) for c in cols8]
    check(sum(vals) == P3["item1"]["by_group"][g]["n"], f"p3 table row sums to group size: {g}")
    ag, agf = P3["item1"]["by_group"][g]["agree"], P3["item1"]["by_group"][g]["agree_found"]
    check(near(IT[f"{g}|{g}"] / sum(vals), ag, 1e-9) and near(IT[f"{g}|{g}"] / (sum(vals) - IT.get(f"{g}|not_found", 0)), agf, 1e-9), f"group agreement recomputed: {g}")
    ta.append([f"First model: {lab8[g]}"] + [n_(v) for v in vals] + [n_(sum(vals)), pc(ag), pc(agf)])
    tot = [a + b for a, b in zip(tot, vals)]
ta.append(["**Total**"] + [n_(v) for v in tot] + [n_(sum(tot)), pc(P3["item1"]["agree_all"]), pc(P3["item1"]["agree_found"])])
check(sum(tot) == 649 == P3["item1"]["n"] == P3["n_main"], "649 individuals in the first × second-model table")
check(sum(IT.values()) == 649, "p3 table sums to 649")
diag = IT["overt_only|overt_only"] + IT["covert_only|covert_only"] + IT["both|both"]
check(near(diag / 649, P3["item1"]["agree_all"], 1e-9) and near(diag / P3["item1"]["n_found"], P3["item1"]["agree_found"], 1e-9) and P3["item1"]["n_found"] == 649 - tot[4], "overall agreement recomputed")
t8a = md_table(["", "Second: overt-only", "Second: covert-only", "Second: dual-type", "Second: no conduct", "Second: not found", "Total", "Agreement, all", "Agreement, found by second model"], ta,
               ["l"] + ["r"] * 8)

kts = lambda k: AGR[k]
rows_b = []
rows_b.append(["Scope judgment (is the record in scope?)", f"{n_(AGR['n_records_both'])} records", pc(AGR["agree_in_scope"]), f"{AGR['kappa_in_scope']:.3f}", "First vs second model, all records."])
rows_b.append(["Type of each name mention (overt / covert / dual-type / none)", f"{n_(AGR['n_persons_matched'])} name mentions matched", pc(AGR["agree_type"]), f"{AGR['kappa_type']:.3f}",
               f"Type and subtype: agreement {pc(AGR['agree_type_subtype'])}, κ {AGR['kappa_type_subtype']:.3f}."])
bg = P3["item1"]["by_group"]
rows_b.append(["Type of the 649 individuals, first vs second model", "649 individuals", f"{pc(P3['item1']['agree_all'])} (all); {pc(P3['item1']['agree_found'])} (found by the second model, n = {P3['item1']['n_found']})",
               f"{P3['item1']['kappa_all']:.3f} / {P3['item1']['kappa_found']:.3f}",
               f"By first-model type, all: overt-only {pc(bg['overt_only']['agree'])}, covert-only {pc(bg['covert_only']['agree'])}, dual-type {pc(bg['both']['agree'])}. (κ over the 599 individuals found by the second model is {P3['item1']['kappa_found']:.4f}; over the matched name mentions of the row above it is {AGR['kappa_type']:.4f}: nearly equal, but computed on different units.)"])
for g, l in (("対峙型の側(001-014)", "overt-side batches"), ("国家関係(015-023)", "state-link batches"), ("隠密型の側(024-045)", "covert-side batches")):
    d = P3["item3"]["type_by_group"][g]
    rows_b.append([f"Type agreement within {l} (US DOJ records)", f"{n_(d['n'])} name mentions", pc(d["agree"]), f"{d['kappa']:.3f}",
                   "κ is unstable when one type dominates." if g != "対峙型の側(001-014)" else ""])
S3t = P6["S3"]
rows_b.append(["Extortion type (X or R) of the 142 individuals with overt conduct, first vs second model", f"{S3t['all']['n']} individuals", pc(S3t["all"]["agree"]), f"{S3t['all']['kappa']:.3f}",
               f"Among the {S3t['both_read_overt']['n']} individuals whom both models read as X or R: {pc(S3t['both_read_overt']['agree'])}, κ {S3t['both_read_overt']['kappa']:.3f}. Cross table in Table B18(f)."])
_tq, _sq = P6["S15"]["type_by_pos"], P6["S15"]["scope_by_pos"]
check(S3t["all"]["n"] == 142, "142 individuals with overt conduct in the extortion-type agreement")
_rg = lambda d, k, f: f"{f(min(v[k] for v in d.values()))} to {f(max(v[k] for v in d.values()))}"
rows_b.append(["Agreement by position within a batch (five groups by position; US DOJ records only)",
               f"type: {min(v['n'] for v in _tq.values())} to {max(v['n'] for v in _tq.values())} name mentions per group; scope: {min(v['n'] for v in _sq.values())} to {max(v['n'] for v in _sq.values())} records per group",
               f"type {_rg(_tq, 'agree', pc)}; scope {_rg(_sq, 'agree', pc)}", f"type {_rg(_tq, 'kappa', lambda x: f'{x:.3f}')}; scope {_rg(_sq, 'kappa', lambda x: f'{x:.3f}')}",
               "Range over the five groups. Details in Table B18(h)."])
if P4 and "A" in P4:
    A = P4["A"]
    check(A["a1_total"]["n"] == 176 == sum(A["n_by_group"].values()), "176 records re-read (60 + 56 + 60)")
    check(A["a2_n_S1_orig_in"] == 469 == A["a2_type_primary_orig_in"]["all"]["n"], "469 matched entries in the re-reading")
    check(sum(A["a2_type_primary_orig_in"]["matrix"].values()) == 469, "re-reading type matrix sums to 469")
    check(A["a1_total"]["changed"] == sum(A["a1_total"]["changed_by_group"].values()) == 6, "6 changed scope judgments")
    a = A["a1_total"]
    rows_b.append(["Re-reading of mixed batches: in-scope judgment", "176 records", pc(a["agree"]), "n/a", f"All 176 were 'in scope' by selection, so κ is undefined; {a['changed']} records changed."])
    a = A["a2_type_primary_orig_in"]["all"]
    rows_b.append(["Re-reading of mixed batches: type", "469 name mentions", pc(a["agree"]), f"{a['kappa']:.3f}", "Same model, second reading."])
    a = A["a3_basis"]["all"]
    rows_b.append(["Re-reading of mixed batches: evidence level (individual vs group)", "469 name mentions", pc(a["agree"]), f"{a['kappa']:.3f}", ""])
    at = [x for x in A["a4_attrs"] if "kappa" in x]
    ats = sorted(at, key=lambda x: x["kappa"])
    lab4 = {"researched_target": "researched target", "bought": "bought", "accomplices_stated": "accomplices stated", "exploited_vuln": "exploited vulnerability",
            "state_link": "state link", "custody（未逮捕／確保／記載なし）": "custody (at large / in custody / not stated)", "own_malware": "own malware",
            "custody（6 区分）": "custody (6 categories)"}
    for x in ats[:4] + ats[-2:]:
        rows_b.append([f"Re-reading: attribute '{lab4[x['name']]}'", f"{x['n']} name mentions", pc(x["agree"]), f"{x['kappa']:.3f}",
                       "lowest four and highest two κ among the 8 attributes with a κ" if x is ats[0] else ""])
else:
    rows_b.append(["Re-reading of mixed batches", "", "not yet available", "", ""])
for k, l in (("age", "age"), ("nationality", "nationality")):
    c = P3["item6"][k]["counts"]
    rows_b.append([f"Regular-expression extraction vs first model: {l}", f"{n_(c['first_has_value'])} matched name mentions where the first model has a value", pc(c["match"] / c["first_has_value"]), "n/a",
                   f"{c['match']} agree; the extraction found {n_(c['n_regex'])} mentions, of which {n_(c['no_person'])} had no matching individual in the first model's output."])
check(pc(P3["item6"]["age"]["counts"]["match"] / P3["item6"]["age"]["counts"]["first_has_value"]) == "99.8%" and
      pc(P3["item6"]["nationality"]["counts"]["match"] / P3["item6"]["nationality"]["counts"]["first_has_value"]) == "84.6%", "regex agreement 99.8% and 84.6%")
if P5_OK:
    pre = [r for r in A5_ROWS if r["attr"] in ("Age", "Nationality", "Residence")]
    oth = [r for r in A5_ROWS if r["attr"] not in ("Age", "Nationality", "Residence")]

    def rng(rows, k, f):
        v = [r[k] for r in rows if r[k] is not None]
        return f"{f(min(v))} to {f(max(v))}"

    def low(rows):
        r = min((r for r in rows if r["kappa"] is not None), key=lambda r: r["kappa"])
        return f"{r['attr'].lower()}{' (presence)' if 'presence' in r['comp'] else ''}, κ {r['kappa']:.3f}"

    rows_b.append([f"Attributes re-judged by the second model{P5_TAG}: age, nationality, residence (value and presence)", f"{NM5} mentions (re-judged records only; {min(r['n'] for r in pre)} to {max(r['n'] for r in pre)} compared)",
                   rng(pre, "agree", pc), rng(pre, "kappa", lambda x: f"{x:.3f}") + " (presence)", f"Lowest κ: {low(pre)}. Details in Table B14."])
    rows_b.append([f"Attributes re-judged by the second model{P5_TAG}: custody and six yes/no attributes", f"{NM5} mentions", rng(oth, "agree", pc), rng(oth, "kappa", lambda x: f"{x:.3f}"),
                   f"Lowest κ: {low(oth)}. Details in Table B14."])
else:
    rows_b.append(["Attributes re-judged by the second model", "—", "not yet available", "not yet available", "see Table B14"])
if P4 and "B" in P4:
    B = P4["B"]
    b3 = B["b3_estimates"]
    f1 = b3["first_yes"]
    check(B["n_first"] == 300 == sum(B["b1_in_scope"].values()), "300 sampled unread announcements")
    check(B["b1_in_scope"]["yes"] == f1["k"] == 14, "14 in-scope announcements among 300")
    rec = B["b3_recall"]["first_yes"]
    check(near(f1["p"], f1["k"] / f1["n"], 1e-12), "first-yes share recomputed")
    check(near(rec["point"], 1728 * 0 + (B["b3_read"]["read_yes"]) / (B["b3_read"]["read_yes"] + f1["est"]), 1e-3), "recall recomputed from read/estimated counts")
    rows_b.append(["Unread announcements: sample of 300, first model", "300 records", "n/a", "n/a",
                   f"{f1['k']} of 300 in scope ({pc(f1['p'])} [{pc(f1['ci'][0])}, {pc(f1['ci'][1])}]); estimated {f1['est']:.0f} [{f1['est_ci'][0]:.0f}, {f1['est_ci'][1]:.0f}] in scope among the {n_(8784)} unread. "
                   f"Recall of the read set {pc(rec['point'])} (range {pc(rec['low'])} to {pc(rec['high'])})."])
    b2 = B["b2"]
    rows_b.append([f"Unread announcements: first vs second model", f"{b2['n']} records", pc(b2["agree"]), f"{b2['kappa']:.3f}", "In-scope judgment (yes / no / unclear) on the sample of unread announcements."])
    assert B["n_second"] == 300 and b2["n"] == 300, "second-model reading of the unread sample is incomplete"
else:
    rows_b.append(["Unread announcements: sample of 300", "", "not yet available", "", ""])
section("Table 8. Coding reliability",
        "**(a) The 649 individuals of the main analysis: first model (rows) by second model (columns)**\n\n" + t8a +
        "\n\n**(b) One row per indicator**\n\n" + md_table(["Indicator", "Unit and n", "Agreement", "κ", "Note"], rows_b, ["l", "l", "r", "r", "l"]),
        "*Post hoc* (agreement statistics describe the coding, not a hypothesis). (a) 'Not found' = the second model did not report the same individual; 'no conduct' = it reported the individual with no in-scope conduct. "
        "Agreement is the share of the first model's individuals on the diagonal; 'found' excludes individuals the second model did not report. "
        "(b) The first two rows are over all records or all matched name mentions, the others restrict as stated; the first two rows (scope agreement and name-mention agreement) are the same measures as in Table B3 (specified before tabulation); the extortion-type and position-in-batch rows are post hoc. Intervals are not shown for agreement statistics, except Wilson 95% intervals for the sample proportions of the unread announcements.")

# ====================================================================== Appendix B1, B2
t_b1 = []
v1 = v1_rows("**Table 4.")
check(len(v1) == 20 == len(NS["t4"]), "20 rows in first-version Table 4")
for r, o, c in zip(NS["t4"], v1, CONDS):
    check(r == [x for x in o] or [str(x) for x in r] == o, f"B1 values unchanged vs tables.md: {c['label']}")
    pt, ci = c["point"], c["ci"]
    k = "event_size_mean_diff"
    s = f"{pt[k]:+.2f}"
    if ci[k][0] == ci[k][1]:
        s += "†"
    elif excl0(ci[k]):
        s += "*"
    row = [condname(r[0])] + [str(x) for x in r[1:11]] + [s] + [pc(pt["cross_from_overt"]), pc(pt["cross_from_covert"])]
    t_b1.append(row)
section("Table B1a. The main comparison and 19 alternative conditions: point estimates",
        md_table(["Condition", "n overt-only", "n covert-only", "n dual-type", "Age diff (yrs)", "FSU diff (pt)", "At-large diff (pt)", "Solo diff (pt)", "Top-3 nationality diff (pt)",
                  "Investment diff (pt)", "Treaty-country diff (pt)", "Case-size diff (named per case, mean)", "Overlap share, overt side", "Overlap share, covert side"],
                 [[str(c) for c in r] for r in t_b1], ["l"] + ["r"] * 13),
        "The main-analysis row is *pre-specified*. The conditions marked 'added with the instructions' were added to the list of checks together with the coding instructions, before any coding (codebook appendix note 30), and are *pre-specified*; "
        "the condition marked 'added during coding' was added while the coding was under way and before any tabulation (appendix note 33), and is *specified before tabulation*. "
        f"Two checks act on few individuals: the youth-collective flag is carried by {N_THECOM} individuals, and the victims-are-individuals flag by {N_VICT} individuals with overt conduct and by no covert-only individual, so that condition can change the overt side only. "
        "Differences are overt-only minus covert-only (age in years, shares in percentage points, case size in named individuals per case, comparing overt-type with covert-type cases). " + INT_NOTE + STAR_NOTE +
        "Overlap-share columns are shares, not differences. The 95% intervals of every cell are in Table B1b. † = degenerate by construction (the subset is defined by custody status, so the at-large difference is fixed at 0).")
B1B = [("age_diff", "Age diff (yrs)", "num1"), ("fsu_diff", "FSU diff (pt)", "pct"), ("at_large_diff", "At-large diff (pt)", "pct"), ("solo_diff", "Solo diff (pt)", "pct"),
       ("top3_diff", "Top-3 nationality diff (pt)", "pct"), ("invest_diff", "Investment diff (pt)", "pct"), ("extradition_diff", "Treaty-country diff (pt)", "pct"),
       ("event_size_mean_diff", "Case-size diff (named per case, mean)", "num2"), ("cross_from_overt", "Overlap share, overt side", "share"), ("cross_from_covert", "Overlap share, covert side", "share")]
t_b1b = []
for c in CONDS:
    ci = c["ci"]
    row = [condname(COND_EN[c["label"]])]
    for k, _, kind in B1B:
        lo, hi = ci[k][0], ci[k][1]
        if kind == "share":
            cell = f"[{lo * 100:.1f}%, {hi * 100:.1f}%]"
        elif kind == "pct":
            cell = f"[{lo * 100:+.1f}, {hi * 100:+.1f}]"
        else:
            d_ = 1 if kind == "num1" else 2
            cell = f"[{lo:+.{d_}f}, {hi:+.{d_}f}]"
        if lo == hi:
            cell += "†"
        elif kind != "share" and excl0(ci[k]):
            cell += "*"
        row.append(cell)
        check(near(c["point"][k], c["point"][k]) and (lo <= hi), f"interval ordered: {c['label']} {k}")
    t_b1b.append(row)
check(len(t_b1b) == 20 and t_b1b[0][1] == f"[{CI['age_diff'][0]:+.1f}, {CI['age_diff'][1]:+.1f}]", "B1b main row equals the interval of the pre-specified comparison")
section("Table B1b. The main comparison and 19 alternative conditions: 95% intervals",
        md_table(["Condition"] + [h for _, h, _ in B1B], t_b1b, ["l"] + ["r"] * 10),
        "95% intervals of the quantities in Table B1a, in the same units and order. " + INT_NOTE + STAR_NOTE + "Intervals for the two overlap-share columns are of the shares themselves and carry no star. " + DAG_NOTE)
tb2 = []
for r, c in zip(rows_b2, CONDS):
    tb2.append([condname(COND_EN[c["label"]]), "/".join(str(x) for x in r["n"])] + [JA2EN[r["U"][u]] for u in ("U1", "U2", "U3", "U4", "U5", "U6")] +
               [f"{r['age_diff_ci_hi']:.1f}" + (" ‡" if r["age_hi_ge3"] else ""), pc(r["solo_cov_minus_ov_ci_hi"]) + (" ‡" if r["solo_hi_ge10"] else "")])
section("Table B2. Verdicts on U1 to U6 under 20 conditions",
        md_table(["Condition", "n (overt-only / covert-only / dual-type)", "U1", "U2", "U3", "U4", "U5", "U6", "Upper end of the age-difference interval (yrs)", "Upper end of the solo difference, covert-only − overt-only (pt)"], tb2,
                 ["l", "r"] + ["l"] * 6 + ["r", "r"]),
        f"Verdicts apply the scoring thresholds and rules of the main analysis to each condition. ‡ = the upper end reaches the scoring threshold "
        f"(3 years for U1; 10 points for U2), so the condition cannot exclude the hypothesised size. Upper end reaches the threshold in {I2['n_age_hi_ge3']} of 20 conditions (age) and {I2['n_solo_hi_ge10']} of 20 (solo), counting the main analysis. "
        f"At least one verdict differs from the main analysis in {I2['n_cond_any_change']} of the 19 other conditions. Conditions marked 'added with the instructions' or 'added during coding' are labelled as in Table B1a. "
        f"The youth-collective flag is carried by {N_THECOM} individuals; the victims-are-individuals flag by {N_VICT} individuals with overt conduct and no covert-only individual. " + INT_NOTE)

# ====================================================================== predictions of the AI system (scored, not tabulated)
# The predictions table is not part of the report; the Brier score named in Section 3.3 is checked against
# results.json here and by check_report.py, and the values are still compared with the first-version table.
CP = NS["CP"]
check(len(NS["t5c"]) == 15, "predictions table has 13 predictions + total + mean")
vv = v1_rows("**Table 5b.")
for r, o in zip(NS["t5c"], vv):
    check([str(x) for x in r[2:]] == o[2:], f"predictions values unchanged vs tables.md: {r[0]}")
I8 = P1["item8"]
check(near(I8["base"], RES["score"]["brier"]), "p1 Brier equals results.json")
check(all(I8["outcomes_C6_C7_C12"][k] == RES["score"]["claude"][k] == 0 for k in ("C6", "C7", "C12")), "C6, C7, C12 outcomes are 0 in results.json")
for k, v in (("C6", I8["flip_C6"]), ("C7", I8["flip_C7"]), ("C12", I8["flip_C12"])):
    check(near(I8["base"] + ((CP[k] - 1) ** 2 - (CP[k] - 0) ** 2) / 13, v, 1e-9), f"Brier flip recomputed for {k}")

# ====================================================================== B3 (agreement detail)
rn = {"Persons matched between the two models": "Name mentions matched between the two models", "**Persons**": "**Name mentions**"}
t_b4 = [[en(rn.get(r[0], r[0])), r[1]] for r in NS["t6"]]
vv = v1_rows("**Table 6.")
check([str(r[1]) for r in NS["t6"]] == [o[1] for o in vv], "B3 values unchanged vs tables.md")
cont = NS["cont"]
b4_body = (md_table(["Item", "Value"], t_b4, ["l", "r"]) + "\n\n" +
           cont(AGR["in_scope_table"], "Scope judgment: first model (rows) by second model (columns), records", "first", "second") + "\n\n" +
           cont(AGR["type_table"], "Type: first model (rows) by second model (columns), name mentions matched", "first", "second"))
check(sum(AGR["type_table"].values()) == AGR["n_persons_matched"], "type table sums to matched name mentions")
section("Table B3. Agreement between the two models: details", b4_body,
        "Agreement measures *specified before tabulation*, computed over all 1,891 records and 2,299 matched name mentions (not over the 649 individuals; see Table 8). κ = Cohen's κ. "
        "A name mention is one appearance of a name in one record; the same individual can appear in several records.")

# ====================================================================== B4 (missingness etc.)
MISS = P["missing"]
tm = [[l] + [pc(MISS[k][g]) for g in NS["G"]] for k, l in NS["MLAB"]]
vv = v1_rows("**Table 7.")
check([r[1:] for r in tm] == [o[1:] for o in vv], "B4 missingness values unchanged vs tables.md")
tmm = [[en(r[0])] + r[1:] for r in tm]
tmm = [[x.replace("Language/cultural sphere", "Language sphere") if i == 0 else x for i, x in enumerate(r)] for r in tmm]
cu = P3["item4_custody"]
tc = []
for g, l in (("overt_only", "Overt-only"), ("covert_only", "Covert-only"), ("both", "Dual-type")):
    d = cu[g]
    check(near(d["all_at_large"], (d["at_large"] + d["not_stated"]) / d["n"], 1e-9) and near(d["all_detained"], d["at_large"] / d["n"], 1e-9), f"custody extremes recomputed: {g}")
    tc.append([l, n_(d["n"]), n_(d["not_stated"]), pc(d["main"]), pc(d["all_at_large"]), pc(d["all_detained"])])
dd = P3["item4_custody_diff"]
tc.append(["Difference (overt-only − covert-only), pt", "", "", f"{dd['main'] * 100:+.1f}", f"{dd['all_at_large'] * 100:+.1f}", f"{dd['all_detained'] * 100:+.1f}"])
check(near(dd["main"], P["at_large_diff"]), "custody difference equals results.json at-large difference")
check(near(cu["overt_only"]["main"] - cu["covert_only"]["main"], dd["main"], 1e-9), "custody difference recomputed")
NAT = P3["item4_nat"]
tn = []
for inp, l in (("国籍だけ（主な集計）", "Nationality only (main analysis)"), ("国籍がなければ居住国で補う", "Nationality, else country of residence")):
    for g, gl in (("overt_only", "Overt-only"), ("covert_only", "Covert-only"), ("both", "Dual-type")):
        d = NAT[inp][g]
        tn.append([l, gl, n_(d["n_with_country"]), pc(d["top3"]), f"{d['hhi']:.3f}"])
    tn.append([l, "Difference (overt-only − covert-only)", "", f"{(NAT[inp]['overt_only']['top3'] - NAT[inp]['covert_only']['top3']) * 100:+.1f} pt",
               f"{NAT[inp]['overt_only']['hhi'] - NAT[inp]['covert_only']['hhi']:+.3f}"])
check(near(NAT["国籍だけ（主な集計）"]["overt_only"]["top3"] - NAT["国籍だけ（主な集計）"]["covert_only"]["top3"], P["top3_diff"], 1e-9), "nationality-only top-3 difference equals results.json")
ss = P3["item4_subsample"]
check(ss["k"] == NAT["国籍だけ（主な集計）"]["overt_only"]["n_with_country"] == 50, "subsample size equals number of overt-only individuals with a nationality")
S13 = P6["S13"]
check(S13["n"] == {"overt_only": 77, "covert_only": 507} and S13["unknown"] == {"overt_only": 18, "covert_only": 164} and S13["unknown_deceased"] == 0, "custody gaps: 18 of 77 and 164 of 507; none deceased")
for g in ("overt_only", "covert_only"):
    check(near(S13["shares"][g]["fill_al"], cu[g]["all_at_large"], 1e-9) and near(S13["shares"][g]["fill_held"], cu[g]["all_detained"], 1e-9) and near(S13["shares"][g]["obs"], cu[g]["main"], 1e-9), f"p6 custody shares equal p3: {g}")
check(near(S13["diffs"]["obs"]["point"], P["at_large_diff"], 1e-9) and S13["diffs"]["obs"]["ci"] == CI["at_large_diff"][:2], "observed at-large difference equals results.json (point and interval)")
check(S13["results_json_at_large_diff"][0] == S13["diffs"]["obs"]["point"] and S13["results_json_at_large_diff"][1] == S13["diffs"]["obs"]["ci"], "p6 check value equals results.json")
FILL = [("obs", "Missing custody left out (observed difference)", "obs", "obs"), ("fill_al", "Missing custody set to at large in both groups", "fill_al", "fill_al"),
        ("fill_held", "Missing custody set to in custody in both groups", "fill_held", "fill_held"),
        ("fill_al|fill_held", "Overt-only: missing set to at large; covert-only: missing set to in custody", "fill_al", "fill_held"),
        ("fill_held|fill_al", "Overt-only: missing set to in custody; covert-only: missing set to at large", "fill_held", "fill_al")]
tfill = []
for k, l, so_, sc_ in FILL:
    dd_ = S13["diffs"][k]
    check(near(S13["shares"]["overt_only"][so_] - S13["shares"]["covert_only"][sc_], dd_["point"], 1e-9), f"custody fill difference recomputed: {k}")
    tfill.append([l, pc(S13["shares"]["overt_only"][so_]), pc(S13["shares"]["covert_only"][sc_]), dci(dd_["point"], dd_["ci"], "pct")])
section("Table B4. Missing data and the sensitivity of the custody and nationality-concentration results",
        "**(a) Share of individuals with the attribute missing**\n\n" + md_table(["Attribute missing", "Overt-only", "Covert-only", "Dual-type"], tmm, ["l", "r", "r", "r"]) +
        "\n\n**(b) At large, with custody not stated set to the two extremes**\n\n" +
        md_table(["Group", "n", "Custody not stated (n)", "Main analysis (stated only)", "Not stated = all at large", "Not stated = all in custody"], tc, ["l", "r", "r", "r", "r", "r"]) +
        f"\n\nFilling the missing custody in four ways, in both groups alike and in opposite directions ({S13['unknown']['overt_only']} of the {S13['n']['overt_only']} overt-only and {S13['unknown']['covert_only']} of the {S13['n']['covert_only']} covert-only individuals have no custody statement; none is recorded as deceased):\n\n" +
        md_table(["Filling of the missing custody", "At large, overt-only", "At large, covert-only", "Difference, overt-only − covert-only [95% interval]"], tfill, ["l", "r", "r", "r"]) +
        "\n\n**(c) Nationality concentration under two country inputs**\n\n" + md_table(["Country input", "Group", "n with a country", "Top-3 share", "HHI"], tn, ["l", "l", "r", "r", "r"]) +
        f"\n\n**(d) Equal-n re-draw**: {ss['k']} covert-only individuals drawn without replacement from the {ss['pool']} with a nationality, {n_(ss['B'])} times (seed 20261204): top-3 share median {pc(ss['top3']['median'])} "
        f"[{pc(ss['top3']['ci95'][0])}, {pc(ss['top3']['ci95'][1])}] versus {pc(NAT['国籍だけ（主な集計）']['overt_only']['top3'])} observed in overt-only; HHI median {ss['hhi']['median']:.3f} "
        f"[{ss['hhi']['ci95'][0]:.3f}, {ss['hhi']['ci95'][1]:.3f}] versus {NAT['国籍だけ（主な集計）']['overt_only']['hhi']:.3f}.",
        "(a) *Pre-specified* measure. (b) *Post hoc*: the main analysis computes the at-large share among individuals with a custody statement; here every individual is counted and those without a statement are set all at large or all in custody, in both groups alike or in opposite directions (the opposite directions give the widest spread of the difference; intervals redraw all 312 cases). "
        "(c) *Post hoc*: top-3 share and the Herfindahl-Hirschman index (HHI) among individuals with a country; point estimates only. (d) *Post hoc*: a percentile range of the re-draw, not a bootstrap of cases.")

# ====================================================================== B5, B6
tb6 = []
for g, l in (("overt_only", "Overt-only"), ("covert_only", "Covert-only"), ("both", "Dual-type")):
    for per, pl in (("to2020", "2020 or earlier"), ("from2021", "2021 or later"), ("all", "All")):
        d = CNT[g][per]
        tb6.append([l, pl, n_(d["total"]), n_(d["doj_only"]), n_(d["has_sanction"]), n_(d["has_nonus"])])
section("Table B5. Individuals by group, period of first record and source of records",
        md_table(["Group", "First record", "n individuals", "US DOJ records only", "Includes a sanctions record", "Includes a non-US record"], tb6, ["l", "l", "r", "r", "r", "r"]),
        "*Post hoc.* n = 649 individuals. 'Includes a sanctions record' and 'includes a non-US record' overlap (an individual can have both), so the columns do not sum to n. Of the 50 dual-type individuals whose first record is from 2021 or later, 35 have at least one record that is not a US DOJ record.")
check(CNT["both"]["from2021"]["total"] - CNT["both"]["from2021"]["doj_only"] == 35, "35 of 50 dual-type (2021 or later) are not DOJ-only")

t5 = P2["item3"]["top5_by_max_abs_change"]
tb7 = []
for i, e in enumerate(t5, 1):
    tb7.append([i, e["n_people"], e["n_both"], ", ".join(f"{g} ({n})" for g, n in e["top_groups"]), pc(e["cross_from_overt_without"]), pc(e["cross_from_covert_without"])])
check(t5[0]["n_both"] == PH["composition"]["largest_event_n"] == 24, "largest case holds 24 of the 65 dual-type individuals (p2, posthoc.json)")
check(near(t5[0]["cross_from_overt_without"], i3["cross_from_overt_min"]) and near(t5[0]["cross_from_covert_without"], i3["cross_from_covert_min"]), "removing the largest case gives the minimum of the leave-one-out range")
check(near(max(e["cross_from_overt_without"] for e in t5), i3["cross_from_overt_max"]), "maximum overt-side share in the leave-one-out range is among the five")
check(near(PHC["excl_largest_event"]["n"]["both"] + PH["composition"]["largest_event_n"], 65), "41 + 24 = 65")
section("Table B6. The five cases whose removal moves the overlap shares most",
        md_table(["Rank", "Individuals named", "of whom dual-type", "Group names on record (individuals)", "Overlap share on the overt side without it", "Overlap share on the covert side without it"], tb7, ["r", "r", "r", "l", "r", "r"]),
        "*Post hoc* (n = 649 individuals; 312 cases, each removed in turn). Ranked by the larger absolute change in the two shares (main analysis: 45.8% and 11.4%). Case identifiers are omitted; group names are those in public records.")

# ====================================================================== B7
I4 = P2["item4"]
parts = []
nonus = []
for s in I4["non_us_records_detail"]:
    m_ = re.match(r"^\d+ \((.+?); (\w+)\)$", s[0])
    nonus.append((m_.group(1), m_.group(2), s[1]))
check(len(nonus) == I4["non_us_records"] == 12, "12 non-US records")
agg = {}
for h, so, n in nonus:
    agg.setdefault((h, so), []).append(n)
AGENCY = {"www.bka.de": "Federal Criminal Police Office (BKA), Germany", "www.gov.uk": "UK sanctions notices",
          "www.nationalcrimeagency.gov.uk": "UK National Crime Agency (NCA)"}
tbn = []
for (h, so), v in sorted(agg.items(), key=lambda kv: -sum(kv[1])):
    big = sorted((x for x in v if x >= 4), reverse=True)
    tbn.append([AGENCY.get(h, h) + f" ({h})", so, len(v), len(big), (f"{min(big)} to {max(big)}" if big else "—"), ", ".join(str(x) for x in sorted(v, reverse=True))])
n_big = sum(r[3] for r in tbn)
tbn.append(["**All non-US pages**", "", sum(r[2] for r in tbn), n_big, f"{min(x for _, _, x in nonus if x >= 4)} to {max(x for _, _, x in nonus if x >= 4)}", ""])
check(sum(1 for _, _, x in nonus if x >= 4) == n_big == 7 and tbn[-1][2] == 12, "7 of the 12 non-US pages name 4 or more dual-type individuals")
check(sorted(r[3] for r in tbn[:-1]) == [1, 3, 3] and sorted(r[2] for r in tbn[:-1]) == [4, 4, 4], "pages with 4 or more by agency: 3, 3 and 1 of 4 pages each")
dist = {}
for _, _, n in nonus:
    dist[str(n)] = dist.get(str(n), 0) + 1
check({k: v for k, v in dist.items()} == {str(k): v for k, v in I4["non_us_people_per_record_distribution"].items()}, "per-record counts match the stored distribution")
check(I4["both_in_non_us_records"] == 36 and I4["both_in_nonus_source"] == 30, "36 dual-type individuals appear in non-US records (30 in non-US-source records)")
tb8b = []
for k, l in (("agree_all", "All 649 individuals' entries"), ("agree_largest_event", "Largest case")):
    d = I4[k]
    check(d["agree"] == sum(v for kk, v in d["confusion"].items() if kk.split()[0].split("=")[1] == kk.split()[1].split("=")[1]), f"evidence-level agreement recomputed: {k}")
    check(near(d["agree"] / d["matched"], d["agree_rate"], 1e-9), f"agreement rate recomputed: {k}")
    tb8b.append([l, n_(d["matched"]), n_(d["agree"]), pc(d["agree_rate"]), n_(d["unmatched"])])
ts = I4["largest_event_type_second"]
check(sum(ts.values()) == I4["largest_event_n_both"] == 24, "second-model types of the 24 sum to 24")
ts_s = ", ".join(f"{k.replace('covert_only', 'covert-only').replace('overt_only', 'overt-only').replace('both', 'dual-type')} {v}" for k, v in ts.items())
tl = [[l, n["doj"], n["sanction"], n["nonus"], I4["largest_event_n_records_by_source_total"][k]] for k, l, n in
      (("overt", "Records with overt conduct", I4["largest_event_n_records_by_source"]["overt"]), ("covert", "Records with covert conduct", I4["largest_event_n_records_by_source"]["covert"]))]
NR, NSR = P2["item5"]["n_records"], P2["item5"]["n_sources"]
tr = []
for g, l in (("overt_only", "Overt-only"), ("covert_only", "Covert-only"), ("both", "Dual-type")):
    check(sum(NR[g].values()) == sum(NSR[g].values()) == {"overt_only": 77, "covert_only": 507, "both": 65}[g], f"record-count distribution sums to group size: {g}")
    tr.append([l, n_(sum(NR[g].values())), NR[g]["1"], NR[g]["2"], NR[g]["3+"], NSR[g]["1"], NSR[g]["2"], NSR[g]["3+"]])
bs = P2["item5"]["both_share_by_n_records"]
tbs = [[k, n_(d["n"]), d["n_both"], vci(d["point"], d["ci"], "pct")] for k, d in bs.items()]
check(sum(d["n"] for d in bs.values()) == 649 and sum(d["n_both"] for d in bs.values()) == 65, "dual-type share by records sums to 649 / 65")
ov = P2["item6"]["both_overlap_at_large_notreaty_fsu_state"]
fc = P2["item6"]["both_flag_counts"]
check(sum(ov.values()) == 65, "overlap of the four markers sums to 65")
check(ov["4"] + ov["3"] == 40, "40 of 65 have three or four of the four markers")
tov = [[k + (" markers" if k != "1" else " marker"), v] for k, v in ov.items()]
body8 = ("**(a) Non-US records in which dual-type individuals appear (36 of 65 individuals; 12 pages)**\n\n" +
         md_table(["Agency (host)", "Source", "Pages with dual-type individuals", "Pages naming 4 or more", "Range on those pages", "Dual-type individuals per page"], tbn, ["l", "l", "r", "r", "r", "l"]) +
         "\n\n**(b) Agreement on evidence level (individual vs group) between the two models, per name mention**\n\n" +
         md_table(["Scope", "Matched entries", "Agree", "Agreement", "Unmatched"], tb8b, ["l", "r", "r", "r", "r"]) +
         f"\n\n**(c) The largest case: 24 dual-type individuals.** Type assigned by the second model: {ts_s}. Records in which their conduct is described (distinct records):\n\n" +
         md_table(["", "US DOJ", "Sanctions", "Non-US", "Total (distinct)"], tl, ["l", "r", "r", "r", "r"]) +
         "\n\n**(d) Number of records and of sources per individual**\n\n" + md_table(["Group", "n", "1 record", "2 records", "3+ records", "1 source", "2 sources", "3+ sources"], tr, ["l"] + ["r"] * 7) +
         "\n\nDual-type share by number of records:\n\n" + md_table(["Records", "n", "Dual-type", "Share [95% interval]"], tbs, ["l", "r", "r", "r"]) +
         f"\n\n**(e) Overlap of four markers among the 65 dual-type individuals** (at large {fc['at_large']}, outside a treaty country {fc['no_treaty']}, FSU {fc['fsu']}, state link {fc['state_link']}):\n\n" +
         md_table(["Markers present", "Individuals"], tov, ["l", "r"]))
section("Table B7. How much the dual-type result depends on a few cases and pages (post hoc)", body8,
        "*Post hoc.* n = 65 dual-type individuals unless stated. Pages are identified by host and source only. In (a), seven of the 12 non-US pages name four or more dual-type individuals (BKA 3 of 4, UK sanctions 3 of 4, NCA 1 of 4); an individual can appear on several pages, so per-page counts are not summed. (b) the two models' individual-versus-group judgment for the same name mention in the same record; "
        "agreement falls to 70.1% in the largest case. (e) Individuals whose country of nationality or residence is unknown are not counted for the corresponding marker. The four markers are facets of one fact (out of reach of US enforcement) and are not independent evidence. "
        + INT_NOTE)

# ====================================================================== B8
oc = P1["item7"]["other_covert"]
check(oc["n_other_covert"] == sum(oc["state_link"].values()) == 215, "215 individuals with other-covert conduct; state-link split sums to 215")
check(oc["n_other_covert_in_both"] == 15 and oc["n_other_covert_only_token"] == 184, "other-covert: 15 dual-type, 184 other-covert only")
rows9 = []
for blk, l in (("roles", "Role"), ("motives", "Motive")):
    for k, v in oc[blk].items():
        rows9.append([f"{l}: {k}", n_(v), pc(v / oc["n_other_covert"])])
for k, l in (("1", "State link: yes"), ("0", "State link: no")):
    rows9.append([l, n_(oc["state_link"][k]), pc(oc["state_link"][k] / oc["n_other_covert"])])
rt = P1["item7"]["retyped"]
check(rt["n"]["overt_only"] + rt["n"]["covert_only"] + rt["n"]["both"] == 349, "retyped sizes 103 + 207 + 39")
t9b = [["n individuals (overt-only / covert-only / dual-type)", "", "", f"{rt['n']['overt_only']} / {rt['n']['covert_only']} / {rt['n']['both']} ({rt['n']['n_events']} cases)"]]
for key, lab, kind in ITEMS:
    t9b.append([lab, vci(rt["point"][f"{key}.O"], rt["ci"][f"{key}.O"], kind), vci(rt["point"][f"{key}.C"], rt["ci"][f"{key}.C"], kind), dci(rt["point"][f"{key}.d"], rt["ci"][f"{key}.d"], kind)])
section("Table B8. What 'covert' contains: other covert conduct, and the comparison with the covert type limited to five subtypes (post hoc)",
        "**(a) Individuals with other covert conduct (main analysis)**\n\n" + md_table(["Item", "Individuals", "Share of 215"], rows9, ["l", "r", "r"]) +
        "\n\n**(b) Overt-only versus covert-only when the covert type is limited to card, database sale, stealer, access broker and market admin**\n\n" +
        md_table(["Item", "Overt-only", "Covert-only", "Diff (overt-only − covert-only)"], t9b, ["l", "r", "r", "r"]),
        f"*Post hoc.* (a) {oc['n_other_covert']} of the {oc['n_other_covert_of_covert_any']} individuals with covert conduct have other covert conduct ({oc['n_other_covert_in_both']} of them also overt, {oc['n_other_covert_only_token']} with no other covert subtype). Roles and motives can be several per individual, so counts are totals of mentions. "
        f"(b) Subtypes dropped: {', '.join(rt['drop_covert'])}. Individuals whose only covert conduct was in a dropped subtype leave the covert type, and become overt-only if they have overt conduct. " + INT_NOTE + STAR_NOTE + DAG_NOTE + SEC_NOTE)

# ====================================================================== B9
I7 = P2["item7"]
for k in ("age_diff", "fsu_diff", "at_large_diff", "invest_diff"):
    check(I7["ci_event"][k]["ci"] == CI[k][:2] or all(near(a, b) for a, b in zip(I7["ci_event"][k]["ci"], CI[k][:2])), f"p2 event-level interval equals results.json: {k}")
    check(near(I7["point"][k], P[k]), f"p2 point equals results.json: {k}")
tc10 = []
for k, l, kind in (("cross_from_overt", "Overlap share on the overt side", "pct"), ("cross_from_covert", "Overlap share on the covert side", "pct"), ("age_diff", "Age difference, overt-only − covert-only (yrs)", "num1"),
                   ("fsu_diff", "FSU difference (pt)", "pctd"), ("at_large_diff", "At-large difference (pt)", "pctd"), ("invest_diff", "Investment-marker difference (pt)", "pctd")):
    pt = I7["point"][k]
    ce, cc_ = I7["ci_event"][k]["ci"], I7["ci_cluster"][k]["ci"]
    if kind == "pct":
        tc10.append([l, pc(pt), f"[{ce[0] * 100:.1f}%, {ce[1] * 100:.1f}%]", f"[{cc_[0] * 100:.1f}%, {cc_[1] * 100:.1f}%]", f"{(ce[1] - ce[0]) * 100:.1f} → {(cc_[1] - cc_[0]) * 100:.1f}"])
    elif kind == "num1":
        tc10.append([l, f"{pt:+.1f}", f"[{ce[0]:+.1f}, {ce[1]:+.1f}]", f"[{cc_[0]:+.1f}, {cc_[1]:+.1f}]", f"{ce[1] - ce[0]:.1f} → {cc_[1] - cc_[0]:.1f}"])
    else:
        tc10.append([l, f"{pt * 100:+.1f}", f"[{ce[0] * 100:+.1f}, {ce[1] * 100:+.1f}]", f"[{cc_[0] * 100:+.1f}, {cc_[1] * 100:+.1f}]", f"{(ce[1] - ce[0]) * 100:.1f} → {(cc_[1] - cc_[0]) * 100:.1f}"])
check(I7["n_events"] == 312 and sum(k * v for k, v in ((int(a), b) for a, b in I7["cluster_size_distribution"].items())) == 312 and sum(I7["cluster_size_distribution"].values()) == I7["n_clusters"] == 281, "312 cases form 281 clusters")
_ratios = [(I7["ci_cluster"][k]["ci"][1] - I7["ci_cluster"][k]["ci"][0]) / (I7["ci_event"][k]["ci"][1] - I7["ci_event"][k]["ci"][0]) for k in ("cross_from_overt", "cross_from_covert", "age_diff", "fsu_diff", "at_large_diff", "invest_diff")]
check(f"{min(_ratios):.2f} to {max(_ratios):.2f}" == "0.99 to 1.24", f"interval-width ratio (clusters / cases) is 0.99 to 1.24 (computed {min(_ratios):.3f} to {max(_ratios):.3f})")
csd = ", ".join(f"{v} cluster{'s' if v != 1 else ''} of {k} case{'s' if k != '1' else ''}" for k, v in I7["cluster_size_distribution"].items())
tz = []
for z in P1["item6"]:
    tz.append([COND_EN[z["condition"]] if z["condition"] in COND_EN else z["condition"], {"at_large_diff": "At large", "solo_diff": "Solo"}[z["diff_key"]], z["zero_group"].replace("_", "-"),
               f"{z['n_zero_group']} / {z['ev_zero_group']}", f"{z['n_other_group']} / {z['ev_other_group']}", pc(z["other_value"]),
               dci(z["diff_point"], z["diff_ci"], "pct", star=False), f"{z['loo_min'] * 100:+.1f} to {z['loo_max'] * 100:+.1f} pt ({z['n_loo']} cases)", "yes" if z["loo_same_sign"] else "no"])
    check(near(z["diff_point"], CONDS[[c["label"] for c in CONDS].index(z["condition"])]["point"][z["diff_key"]]), f"zero-cell difference equals results.json: {z['condition']}")
I5 = P1["item5"]
tcs = []
for k, l in (("A_mean", "Cases with overt conduct (A): mean"), ("B_mean", "Covert-only cases (B): mean"), ("d_mean", "Difference A − B: mean"), ("A_median", "A: median"), ("B_median", "B: median"), ("d_median", "Difference A − B: median")):
    tcs.append([l, f"{I5['point'][k]:.2f}", f"[{I5['ci'][k][0]:.2f}, {I5['ci'][k][1]:.2f}]"])
check(I5["point"]["nA"] + I5["point"]["nB"] == 312, "75 + 237 = 312 cases")
I8_ = P2["item8"]
tn8 = [["Individuals described only as a group", n_(I8_["group_only_people"])], ["…of whom added by the 'include group-only individuals' condition", n_(I8_["added_by_including"])],
       ["…of whom not added (skimming only)", n_(I8_["not_added"])], ["Dual-type individuals with a US DOJ record (main analysis)", n_(I8_["doj"]["both_in_persons_csv_with_doj_record"])],
       ["Dual-type individuals within the US-DOJ-only analysis", n_(I8_["doj"]["both_in_persons_doj_csv"])], ["…of the 40: types complete within DOJ records alone", n_(I8_["doj"]["both_types_within_doj_records_alone"])],
       ["…of the 40: need a sanctions or non-US record to have both types", n_(I8_["doj"]["needs_non_doj_record"])],
       ["Records truncated at 20,000 characters", n_(I8_["truncated"]["n_records"])], ["Individuals appearing in those records (main analysis)", n_(I8_["truncated"]["persons_in_main_649"])],
       ["…of whom dual-type", n_(I8_["truncated"]["both_in_main"])]]
check(I8_["added_by_including"] + I8_["not_added"] == I8_["group_only_people"] == MAIN["excluded"]["集団としての記載だけの人"] == 157, "157 = 123 + 34 = results.json excluded group-only individuals")
check(I8_["doj"]["both_types_within_doj_records_alone"] + I8_["doj"]["needs_non_doj_record"] == I8_["doj"]["both_in_persons_csv_with_doj_record"] == 40, "32 + 8 = 40")
check(I8_["doj"]["both_in_persons_csv_with_doj_record"] - I8_["doj"]["both_in_persons_doj_csv"] == I8_["doj"]["difference"] == 8, "40 − 32 = 8")
check(I8_["added_by_including"] == ROBL["集団としての記載だけの人も含める"]["point"]["n_overt"] + ROBL["集団としての記載だけの人も含める"]["point"]["n_covert"] + ROBL["集団としての記載だけの人も含める"]["point"]["n_both"] - 649, "123 added = size of the group-included condition (772) − 649")
section("Table B9. Other checks: clusters, zero cells, case size, numbers for the text (post hoc)",
        "**(a) Cases merged into clusters by group name (312 cases → 281 clusters)**\n\n" + md_table(["Quantity", "Point estimate", "Interval, resampling cases", "Interval, resampling clusters", "Width (cases → clusters)"], tc10, ["l", "r", "r", "r", "r"]) +
        f"\n\nCluster sizes: {csd}.\n\n**(b) Cells where one group has 0% and the interval excludes 0 **\n\n" +
        md_table(["Condition", "Item", "Group at 0%", "Denominator, group at 0% (individuals / cases)", "Denominator, other group", "Other group's value", "Difference [95% interval]", "Leave-one-case-out range", "Sign constant"], tz, ["l", "l", "l", "r", "r", "r", "r", "r", "r"]) +
        f"\n\n**(c) Case size (named individuals per case): cases with overt conduct (A, n = {I5['point']['nA']}) and covert-only cases (B, n = {I5['point']['nB']})**\n\n" + md_table(["Quantity", "Estimate", "95% interval"], tcs, ["l", "r", "r"]) +
        "\n\n**(d) Numbers quoted in the text**\n\n" + md_table(["Quantity", "n"], tn8, ["l", "r"]),
        "*Post hoc.* (a) Cases are linked into clusters when they share a group name (case-insensitive, whole-word containment, e.g. Trickbot within Trickbot Group); resampling clusters instead of cases widens the intervals slightly (ratios 0.99 to 1.24). "
        "Interval: percentile, 2,000 resamples. (b) In both cells one group is at 0%, so its resampled interval collapses; the leave-one-case-out difference keeps its sign in both. (c) Case size takes one value per case. " + INT_NOTE)

# ====================================================================== B10
W3 = P3["item5"]
check(near(W3["point"]["overt_vs_attack"], RES["wci"]["overt_vs_attack"]) and near(W3["point"]["covert_vs_data"], RES["wci"]["covert_vs_data"]), "p3 and results.json agree on the World Cybercrime Index correlations")
check(W3["point"]["n_overt"] == RES["wci"]["n_overt"] == 50 and W3["point"]["n_covert"] == RES["wci"]["n_covert"] == 69, "countries 50 and 69")
tw = [["Overt-only individuals × 'attacks and extortion' score", n_(W3["point"]["n_overt"]), f"{W3['point']['overt_vs_attack']:.3f}", f"[{W3['ci_overt_vs_attack'][0]:.3f}, {W3['ci_overt_vs_attack'][1]:.3f}]", n_(W3["ci_overt_vs_attack"][2]), str(W3["n_countries_with_person"]["overt_only"])],
      ["Covert-only individuals × 'data / identity theft' score", n_(W3["point"]["n_covert"]), f"{W3['point']['covert_vs_data']:.3f}", f"[{W3['ci_covert_vs_data'][0]:.3f}, {W3['ci_covert_vs_data'][1]:.3f}]", n_(W3["ci_covert_vs_data"][2]), str(W3["n_countries_with_person"]["covert_only"])]]
section("Table B10. Rank correlation between countries of individuals and the World Cybercrime Index (post hoc)",
        md_table(["Pair", "Countries (n)", "Spearman rank correlation", "95% interval", "Usable resamples", "Countries with at least one individual"], tw, ["l", "r", "r", "r", "r", "r"]),
        f"*Post hoc.* Countries are the union of countries with at least one individual of the group and countries in the Index. Interval: percentile interval of a case-level bootstrap ({W3['events']} cases, 2,000 resamples, seed 20261204).")

# ====================================================================== B11 (p4 A, B)
if P4 and "A" in P4 and "B" in P4:
    A, B = P4["A"], P4["B"]
    t12a = []
    for g in "ABC":
        d1 = A["a1_in_scope"][g]
        m_ = A["a2_match"]["by_group"][g]
        ty = A["a2_type_primary_orig_in"]["by_group"][g]
        ba = A["a3_basis"]["by_group"][g]
        t12a.append([g, A["n_by_group"][g], d1.get("yes|yes", 0), d1.get("yes|no", 0), f"{m_['both']} / {m_['only_orig']} / {m_['only_reread']}", f"{ty['n']}", f"{pc(ty['agree'])}" + (f" ({ty['kappa']:.3f})" if ty["kappa"] is not None else " (κ undefined)"),
                     f"{pc(ba['agree'])} ({ba['kappa']:.3f})"])
        check(d1.get("yes|yes", 0) + d1.get("yes|no", 0) == A["n_by_group"][g], f"re-reading scope counts sum to group size: {g}")
    ta4 = []
    for x in A["a4_attrs"]:
        nm = lab4.get(x["name"], x["name"])
        ta4.append([nm if x["name"] in lab4 else x["name"].replace("（", " (").replace("）", ")").replace("両方 null も一致に数える", "both null counted as agreement").replace("どちらかに値がある記載だけ", "only mentions where either has a value").replace("集合が同じ", "same set"),
                    x["n"], pc(x["agree"]), f"{x['kappa']:.3f}" if "kappa" in x else "n/a"])
    a5 = A["a5_second"]
    t12a5 = [["All", a5["primary_orig_in"]["all"]["n"], pc(a5["primary_orig_in"]["all"]["agree"]), f"{a5['primary_orig_in']['all']['kappa']:.3f}"]] + \
            [[g, d["n"], pc(d["agree"]), f"{d['kappa']:.3f}"] for g, d in a5["primary_orig_in"]["by_group"].items()]
    mx = A["a2_type_primary_orig_in"]["matrix"]
    tmx = [[l] + [mx.get(f"{l_}|{c}", 0) for c in ("overt_only", "covert_only", "both")] for l, l_ in (("overt-only", "overt_only"), ("covert-only", "covert_only"), ("dual-type", "both"))]
    check(sum(sum(r[1:]) for r in tmx) == 469, "type matrix of the re-reading sums to 469")
    nor = sorted(B["b1_no_reasons"].items(), key=lambda kv: -kv[1])
    check(sum(v for _, v in nor) == B["b1_in_scope"]["no"] == 283, "reasons for 'no' sum to 283")
    yp = B["b1_yes_persons"]
    check(yp["basis"]["person"] + yp["basis"]["group"] == yp["persons_scope_in"] == 30, "30 in-scope individuals in the in-scope sample records: 28 + 2")
    check(sum(yp["type_person_basis"].values()) + yp["no_type_person_basis"] == yp["basis"]["person"] == 28, "types of the 28 individually attributed individuals sum to 28")
    t12e = []
    names = {"first_yes": "First model: record in scope", "first_main_record": "First model: record with an individual of the main analysis", "both_yes": "Both models: in scope",
             "either_yes": "Either model: in scope", "first_yes_same_n_as_second": "First model, on the records the second model has coded"}
    for k, d in B["b3_estimates"].items():
        if k == "first_yes_same_n_as_second":
            continue  # identical to the first row once the second model has read all 300
        t12e.append([names[k], f"{d['k']} / {d['n']}", pc(d["p"]), f"[{pc(d['ci'][0])}, {pc(d['ci'][1])}]", f"{d['est']:.0f}", f"[{d['est_ci'][0]:.0f}, {d['est_ci'][1]:.0f}]"])
        check(near(d["est"], d["p"] * 8784, 1e-6), f"estimated count = share × 8,784: {k}")
    t12r = [[names[k], pc(d["point"]), f"{pc(d['low'])} to {pc(d['high'])}"] for k, d in B["b3_recall"].items()]
    b2 = B["b2"]
    tb2t = [[a, b] for a, b in b2["table_first_second"].items()]
    mat2 = [[l] + [b2["table_first_second"][f"{l}|{c}"] for c in ("yes", "no", "unclear")] for l in ("yes", "no", "unclear")]
    check(sum(sum(r[1:]) for r in mat2) == b2["n"] == B["n_second"], "first × second-model sample table sums to the number of second-model judgments")
    ty_ = sorted(B["b4_year_yes"].items())
    body12 = ("**(a) Re-reading of mixed batches (176 records), by batch group A / B / C**\n\n" +
              md_table(["Group", "Records", "In scope after re-reading", "Not in scope after re-reading", "Name mentions: both / original only / re-reading only", "Type: n", "Type agreement (κ)", "Evidence-level agreement (κ)"], t12a, ["l"] + ["r"] * 7) +
              "\n\nType, original (rows) by re-reading (columns), 469 name mentions:\n\n" + md_table(["", "Overt-only", "Covert-only", "Dual-type"], tmx, ["l", "r", "r", "r"]) +
              "\n\nAttributes, original versus re-reading (469 name mentions):\n\n" + md_table(["Attribute", "n", "Agreement", "κ"], ta4, ["l", "r", "r", "r"]) +
              "\n\nFor reference, original versus the second model on the same 176 records:\n\n" + md_table(["Group", "n", "Type agreement", "κ"], t12a5, ["l", "r", "r", "r"]) +
              f"\n\n**(b) Sample of {B['n_index']} unread announcements** (first model: {B['b1_in_scope']['yes']} in scope, {B['b1_in_scope']['no']} not, {B['b1_in_scope']['unclear']} unclear). Reasons for 'not in scope':\n\n" +
              md_table(["Reason", "Records"], [[k, v] for k, v in nor], ["l", "r"]) +
              f"\n\nIn-scope records: {yp['n_records_with_scope_in_person']} records with {yp['persons_scope_in']} individuals ({yp['basis']['person']} individually attributed, {yp['basis']['group']} group-level); of the individually attributed, "
              f"{yp['type_person_basis'].get('covert_only', 0)} covert-only, {yp['type_person_basis'].get('both', 0)} dual-type, {yp['type_person_basis'].get('overt_only', 0)} overt-only; {yp['skimming_only']} skimming only; "
              f"{yp['main_set_persons']} would enter the main analysis, in {yp['records_with_main_set_person']} records. Of the {B['b4_known']['scope_in_persons']} individuals, {B['b4_known']['exact_or_same_person_rule']} are already in the analysis set.\n\n" +
              md_table(["Estimate", "k / n", "Share", "Wilson 95% interval", f"Records among the {n_(8784)} unread", "Interval"], t12e, ["l", "r", "r", "r", "r", "r"]) +
              "\n\nRecall = records read ÷ (records read + estimated unread in scope):\n\n" + md_table(["Basis", "Point", "Range"], t12r, ["l", "r", "r"]) +
              f"\n\nFirst (rows) by second model (columns), {b2['n']} records:\n\n" + md_table(["", "yes", "no", "unclear"], mat2, ["l", "r", "r", "r"]) +
              f"\n\nAgreement {pc(b2['agree'])}, κ {b2['kappa']:.3f}. Records in scope by year of announcement: " + ", ".join(f"{y} ({n})" for y, n in ty_) + ".")
    S10 = P6["S10"]
    check(S10["n_entries"] == S10["new"]["n"] + S10["known"]["n"] == 30 == yp["persons_scope_in"], "10 new + 20 known = 30 individuals in the in-scope sampled records")
    check(S10["known"]["n"] == B["b4_known"]["exact_or_same_person_rule"] == 20, "20 already in the table (p6 and p4)")
    check(S10["known"]["in_main"] + S10["known"]["not_in_main"] == 20 and sum(S10["known_type_counts_in_main"].values()) == S10["known"]["in_main"] == 17, "17 + 3 = 20; types of the 17")
    check(S10["n_records_scope_yes"] == B["b1_in_scope"]["yes"] == 14 and S10["new"]["by_type"] == {"covert_only": 10}, "14 in-scope sampled records; the 10 new individuals are all covert-only")
    check(len(S10["type_changes"]) == S10["type_changes_in_main"] == 2 and all(x["in_main"] for x in S10["type_changes"]), "2 type changes, both individuals in the main analysis")
    chg = {}
    for x in S10["type_changes"]:
        chg[(x["from"], x["to"])] = chg.get((x["from"], x["to"]), 0) + 1
    tl_ = lambda t: t.replace("covert_only", "covert-only").replace("overt_only", "overt-only").replace("both", "dual-type")
    t12s = [["Individuals in the in-scope sampled records", f"{S10['n_entries']}", f"{S10['n_records_scope_yes']} records"],
            ["New individuals (not in the table of individuals)", f"{S10['new']['n']}", f"all covert-only; in {len(S10['new']['records'])} records"],
            ["Individuals already in the table", f"{S10['known']['n']}", f"in {S10['known']['n_records']} records; {max(S10['known_per_record'].values())} of them in one record; no individual matched two rows"],
            ["…of whom in the 649 individuals of the main analysis", f"{S10['known']['in_main']}", ", ".join(f"{v} {tl_(k)}" for k, v in S10["known_type_counts_in_main"].items()) + " in the table"],
            ["…of whom not in the main analysis", f"{S10['known']['not_in_main']}", ""],
            ["Records that name only individuals already in the table", f"{S10['known']['records_only_known']}", f"of the {S10['n_records_scope_yes']} in-scope records"],
            ["Individuals whose type would change if the sampled records were added", f"{S10['type_changes_in_main']}", "; ".join(f"{v} {tl_(a)} → {tl_(b)}" for (a, b), v in chg.items()) + "; both in the main analysis"]]
    check(S10["known"]["n_multi_hit"] == 0, "no individual matched two rows of the table")
    body12 += ("\n\n**(c) The 30 individuals in the in-scope sampled records, against the table of individuals**\n\n" + md_table(["Quantity", "n", "Detail"], t12s, ["l", "r", "l"]))
    note12 = (f"*Post hoc.* (a) The same model re-read records that were selected because the first reading found in-scope conduct; the in-scope judgment was therefore 'yes' for all 176 by selection and its κ is undefined. Group B has almost no variation in type, so its κ is undefined or unstable. "
              f"(b) The sample is {B['n_index']} of the 8,784 announcements that were not read by the first model's pipeline (title and keyword rules). Intervals for sample shares are Wilson 95% intervals; counts and recall ranges follow from the interval ends. "
              "Both models read all 300 sampled records. (c) A sampled-record individual is matched to the table by name or alias (the merging rule of the main analysis); the type change counts individuals to whom the sampled records add a type that the table does not have.")
else:
    body12, note12 = "*not yet available*", ""
section("Table B11. Re-reading of mixed batches and sample of unread announcements: details (post hoc)", body12, note12)

# ====================================================================== B12, B13, B14
LAB13 = ["Overlap share on the overt side: individuals with overt conduct who also have covert conduct on record",
         "Overlap share on the covert side: individuals with covert conduct who also have overt conduct on record",
         "**Order of the two types in the records (dual-type individuals)**", "covert conduct first, then overt", "overt conduct first, then covert",
         "order cannot be determined from the records", "Covert conduct first, among individuals with a determinable order",
         "**State link on record**", "Individuals with overt conduct (overt-only + dual-type) with a state link; used to score one of the 13 predictions mentioned in Section 3.3 (C12 in the release)",
         "(reference) overt-only individuals with a state link", "(reference) covert-only individuals with a state link", "(reference) dual-type individuals with a state link"]
nt3 = NS["t3"]
check(len(nt3) == len(LAB13) - 0 or len(nt3) == 12, "first-version Table 3 has 12 rows")
vv = v1_rows("**Table 3.")
check([[str(x) for x in r[1:]] for r in nt3] == [o[1:] for o in vv], "B12 values unchanged vs tables.md")
section("Table B12. Overlap, order of records and state link",
        md_table(["Quantity", "n / N", "Share", "95% interval"], [[l] + [str(x) for x in r[1:]] for l, r in zip(LAB13, nt3)], ["l", "r", "r", "r"]),
        "Measures are *pre-specified* (n = 649 individuals), except that the denominator of the state-link share used to score that prediction is *specified before tabulation*. " + INT_NOTE + "The interval for the order of records is based on the resamples in which an order was determinable. n/a: no interval computed. "
        "The two overlap shares have the same numerator (65), so they are two values and not a comparison. The state-link share depends on the denominator: "
        f"{pc(P['state_share_overt_any'])} among all individuals with overt conduct (used for that prediction) versus {pc(P['state_share']['overt_only'])} among overt-only individuals.")
t14 = [[en(str(x)) for x in r] for r in NS["t5u"]]
t14 = [[c.replace("Prediction (user)", "Prediction (author)") for c in r] for r in t14]
for r in t14:
    r[4] = r[4]
check(len(t14) == 6, "six U rows")
vv = v1_rows("**Table 5a.")
check([[str(x) for x in r[2:]] for r in NS["t5u"]] == [o[2:] for o in vv], "B13 scoring thresholds and results unchanged vs tables.md")
section("Table B13. Scoring thresholds and results for the six author predictions",
        md_table(["ID", "Prediction (author)", "Scoring threshold", "Result", "Verdict"], t14, ["l", "l", "l", "l", "l"]),
        "*Pre-specified* scoring, overt-only versus covert-only, main analysis (n = 77 / 507); " + INT_NOTE + "U5 cannot be measured directly; it is scored as one possible reading. "
        "Scoring thresholds were set when the predictions were recorded.")
AT5 = ["age", "nationality", "residence", "custody", "accomplices stated", "state link", "own malware", "bought", "exploited vulnerability", "researched target"]
if P5_OK:
    cov = P5["head"]["coverage"]
    ta5 = [[r["attr"], r["comp"], n_(r["n"]), pc(r["agree"]), f"{r['kappa']:.3f}" if r["kappa"] is not None else "n/a",
            pc(r["f"]) if r["f"] is not None else "", pc(r["s"]) if r["s"] is not None else ""] for r in A5_ROWS]
    CT = P5["A"]["all_scope_in_mentions"]["custody3"]["crosstab_first_second"]
    LB = [("held", "In custody (extradited, arrested, held abroad)"), ("at_large", "At large"), ("other", "Other (not stated, deceased)")]
    tct = [[l] + [n_(CT[f"{k}|{c}"]) for c, _ in LB] + [n_(sum(CT[f"{k}|{c}"] for c, _ in LB))] for k, l in LB]
    tct.append(["**Total**"] + [n_(sum(CT[f"{k}|{c}"] for k, _ in LB)) for c, _ in LB] + [n_(sum(CT.values()))])
    F, S = P5["B"]["first_same_people"], P5["B"]["second"]
    check(F["ii"]["n"] == S["ii"]["n"] and F["ii"]["n_events_all"] == S["ii"]["n_events_all"], "first and second attribute sets are compared on the same individuals and cases")
    nn = S["ii"]["n"]
    # the pre-specified comparison compares overt-only (77) with covert-only (507) individuals; p5.json holds no group sizes for it, so the sizes come from the main analysis
    # and are checked through the values: with the first model's attributes the differences must be those of Table 2 (and of the pre-specified analysis)
    if P5_FULL:
        check(cov["persons_covered"] == cov["persons_main_set"] == P["n_overt"] + P["n_covert"] + P["n_both"], "all 649 individuals are covered, so the pre-specified comparison has its full groups")
        for key_, pk_ in (("age_median", "age_diff"), ("fsu", "fsu_diff"), ("at_large", "at_large_diff"), ("solo", "solo_diff"), ("invest_any", "invest_diff"), ("extradition", "extradition_diff")):
            check(near(F["i"]["point"][f"{key_}.diff"], P[pk_], 1e-9) and all(near(a_, b_, 1e-9) for a_, b_ in zip(F["i"]["ci"][f"{key_}.diff"], CI[pk_][:2])),
                  f"first-attribute overt-only − covert-only difference and interval equal the pre-specified analysis (Table 2): {key_}")
        N_PRESPEC = f"{P['n_overt']} / {P['n_covert']}"
    else:
        N_PRESPEC = f"{P['n_overt']} / {P['n_covert']} (partial coverage in a preview)"
    COMPS = [("i", "Overt-only − covert-only (pre-specified comparison)", "diff", "overt_only - covert_only", N_PRESPEC),
             ("ii", "R − X", "R_minus_X", "R_minus_X", f"{nn['R']['people']} / {nn['X']['people']}"),
             ("ii", "X − covert-only", "X_minus_C", "X_minus_C", f"{nn['X']['people']} / {nn['C']['people']}"),
             ("ii", "R − covert-only", "R_minus_C", "R_minus_C", f"{nn['R']['people']} / {nn['C']['people']}")]
    tcmp = []
    flips = set()
    for tab, cl, tag, cellname, ntxt in COMPS:
        for key, lab, kind in R4D:
            k = f"{key}.{tag}"
            cf, cs = F[tab]["ci"][k], S[tab]["ci"][k]
            pf, ps = F[tab]["point"][k], S[tab]["point"][k]
            sf, ss_ = dci(pf, cf, kind, star=True), dci(ps, cs, kind, star=True)
            if excl0(cf) != excl0(cs):
                ss_ += " ‡"
                flips.add((tab, key, cellname))
            tcmp.append([cl, lab, ntxt, sf, ss_])
    check(flips == {(f["table"], f["metric"], f["cell"]) for f in P5["flips"]}, "cells whose 95% interval changes its relation to 0 recomputed from the intervals equal the stored list")
    for key, lab, kind in R4D:
        check(near(S["i"]["point"][f"{key}.O"] - S["i"]["point"][f"{key}.C"], S["i"]["point"][f"{key}.diff"], 1e-9), f"second attributes: overt-only − covert-only difference recomputed: {key}")
        check(near(F["i"]["point"][f"{key}.O"] - F["i"]["point"][f"{key}.C"], F["i"]["point"][f"{key}.diff"], 1e-9), f"first attributes: overt-only − covert-only difference recomputed: {key}")
        for a_, b_, c_ in (("R", "X", "R_minus_X"), ("X", "C", "X_minus_C"), ("R", "C", "R_minus_C")):
            check(near(S["ii"]["point"][f"{key}.{a_}"] - S["ii"]["point"][f"{key}.{b_}"], S["ii"]["point"][f"{key}.{c_}"], 1e-9), f"second attributes: {c_} recomputed: {key}")
            check(near(F["ii"]["point"][f"{key}.{a_}"] - F["ii"]["point"][f"{key}.{b_}"], F["ii"]["point"][f"{key}.{c_}"], 1e-9), f"first attributes: {c_} recomputed: {key}")
    check(P5["head"]["coverage"]["is_full"] or P5_TAG != "", "an unfinished input is always labelled as a preview")
    tval = [["Individuals (n)"] + [n_(nn[g]["people"]) for g in "XRC"], ["Cases (n)"] + [n_(nn[g]["events"]) for g in "XRC"]]
    for key, lab, kind in R4D:
        tval.append([lab] + [f"{vci(F['ii']['point'][f'{key}.{g}'], F['ii']['ci'][f'{key}.{g}'], kind)} → {vci(S['ii']['point'][f'{key}.{g}'], S['ii']['ci'][f'{key}.{g}'], kind)}" for g in "XRC"])
    body15 = ("**(a) Agreement between the two models, per mention**\n\n" +
              md_table(["Attribute", "Comparison", "Mentions compared", "Agreement", "κ", "First model: value given / true", "Second model: value given / true"], ta5, ["l", "l", "r", "r", "r", "r", "r"]) +
              "\n\n**(b) Custody in three categories: first model (rows) by second model (columns), mentions**\n\n" +
              md_table(["First \\ second"] + [l for _, l in LB] + ["Total"], tct, ["l", "r", "r", "r", "r"]) +
              "\n\n**(c) The comparisons redone with the second model's attributes (differences with 95% intervals)**\n\n" +
              md_table(["Comparison", "Item", "n (first group / second group)", "First model's attributes (same individuals)", "Second model's attributes"], tcmp, ["l", "l", "r", "r", "r"]) +
              "\n\n**(d) Values in X, R and covert-only: first model's attributes → second model's attributes**\n\n" +
              md_table(["Item", "X: extortion without encryption only", "R: ransomware", "Covert-only"], tval, ["l", "r", "r", "r"]))
    # ---- five groups (X, R, E, M, O): agreement, values and differences with the second model's attributes
    FG, FA = P5["five_groups"], P5["A"]["five_groups_agreement"]
    FGS, FGF = FG["second"], FG["first_same_people"]
    check(FG["groups_total"] == {g: GM[g]["n_people"] for g in G5} and sum(FG["persons_covered_by_group"][g] for g in "EMO") == nn["C"]["people"] and
          FG["persons_covered_by_group"]["X"] == nn["X"]["people"] and FG["persons_covered_by_group"]["R"] == nn["R"]["people"], "five-group sizes equal the group sizes of Table 4; covered individuals agree with the three-group rebuild")
    check(sum(FG["persons_covered_by_group"].values()) == cov["persons_covered"], "covered individuals of the five groups add up to the covered individuals")
    check(FG["assert_p6_S2_main"]["ok"] and FG["assert_p6_S2_main"]["sizes"] == FG["groups_total"], "the five-group rebuild reproduces the main five-group run with the first model's attributes")
    check(FGS["n_units"] == FGF["n_units"] == S["ii"]["n_events_all"], "same cases in the first and second five-group runs and in the three-group rebuild")
    I6 = [(k, l, kd) for k, l, kd in R4D if k in ("age_median", "fsu", "at_large", "own_malware", "extradition", "state_link")]
    for tag, lab_ in (("first", FGF), ("second", FGS)):
        res3 = (F if tag == "first" else S)["ii"]
        for g in "XR":
            check(lab_["groups"][g]["n_people"] == FG["persons_covered_by_group"][g] and lab_["groups"][g]["n_people"] == res3["n"][g]["people"], f"covered individuals equal the three-group rebuild: {tag} {g}")
            for key, _, _ in I6:
                check(near(lab_["groups"][g]["point"][key], res3["point"][f"{key}.{g}"], 1e-9), f"five-group value equals the three-group rebuild ({tag}, {g}, {key})")
        for key in ("fsu", "at_large", "own_malware", "extradition", "state_link"):
            den_ = sum(lab_["groups"][g]["den"][key] for g in "EMO")
            check(abs(sum(lab_["groups"][g]["point"][key] * lab_["groups"][g]["den"][key] for g in "EMO") - res3["point"][f"{key}.C"] * den_) < 1e-6, f"E + M + O add up to the covert-only value of the three-group rebuild ({tag}, {key})")
        for key, _, _ in I6:
            for a_, b_, c_ in (("R", "X", "R_minus_X"), ("E", "O", "E_minus_O"), ("M", "O", "M_minus_O"), ("R", "M", "R_minus_M"), ("X", "O", "X_minus_O"), ("R", "E", "R_minus_E")):
                if lab_["diffs"][c_][key]["point"] is not None:
                    check(near(lab_["groups"][a_]["point"][key] - lab_["groups"][b_]["point"][key], lab_["diffs"][c_][key]["point"], 1e-9), f"five-group difference recomputed ({tag}, {c_}, {key})")
            check(near(lab_["diffs"]["R_minus_X"][key]["point"], res3["point"][f"{key}.R_minus_X"], 1e-9) and
                  all(near(x, y, 1e-9) for x, y in zip(lab_["diffs"]["R_minus_X"][key]["ci"], res3["ci"][f"{key}.R_minus_X"])), f"R - X (point and interval) equals the three-group rebuild ({tag}, {key})")
    for g in G5:
        c3 = FA[g]["custody3"]
        check(c3["n"] == FA[g]["n_mentions"] and near(sum(c3["crosstab_first_second"][f"{k}|{k}"] for k in ("held", "at_large", "other")) / c3["n"], c3["agree"], 1e-9), f"five-group custody agreement recomputed from its cross table: {g}")
    check(sum(FA[g]["n_mentions"] for g in G5) == FA["n_mentions"]["X"] + FA["n_mentions"]["R"] + FA["n_mentions"]["E"] + FA["n_mentions"]["M"] + FA["n_mentions"]["O"] and all(FA["n_mentions"][g] == FA[g]["n_mentions"] for g in G5), "mention counts per group")
    AGL = [("age", "Age (value agrees where both models give one;  κ of presence)", lambda d: (d["age"]["both_present"]["agree"], d["age"]["presence"]["kappa"])),
           ("nationality", "Nationality (set agrees where both models give one;  κ of presence)", lambda d: (d["nationality"]["set_equal_both_present"]["agree"], d["nationality"]["presence"]["kappa"])),
           ("residence", "Residence (value agrees where both models give one;  κ of presence)", lambda d: (d["residence"]["equal_both_present"]["agree"], d["residence"]["presence"]["kappa"])),
           ("custody3", "Custody (3 categories)", lambda d: (d["custody3"]["agree"], d["custody3"]["kappa"])),
           ("accomplices_stated", "Accomplices stated", lambda d: (d["accomplices_stated"]["agree"], d["accomplices_stated"]["kappa"])),
           ("state_link", "State link", lambda d: (d["state_link"]["agree"], d["state_link"]["kappa"])),
           ("own_malware", "Own malware", lambda d: (d["own_malware"]["agree"], d["own_malware"]["kappa"])),
           ("bought", "Bought access, tools or vulnerabilities", lambda d: (d["bought"]["agree"], d["bought"]["kappa"])),
           ("exploited_vuln", "Exploited a vulnerability", lambda d: (d["exploited_vuln"]["agree"], d["exploited_vuln"]["kappa"])),
           ("researched_target", "Researched the target", lambda d: (d["researched_target"]["agree"], d["researched_target"]["kappa"]))]
    tfa = [["Mentions compared"] + [n_(FA[g]["n_mentions"]) for g in G5]]
    for _, lab_, fn in AGL:
        row_ = [lab_]
        for g in G5:
            ag_, kp_ = fn(FA[g])
            row_.append(f"{pc(ag_)} ({'—' if kp_ is None else format(kp_, '.3f')})")
        tfa.append(row_)
    tfv = [["Individuals re-judged / in the group"] + [f"{FG['persons_covered_by_group'][g]} / {FG['groups_total'][g]}" for g in G5]]
    for key, lab_, kind in I6:
        tfv.append([lab_] + [f"{'—' if FGF['groups'][g]['point'][key] is None else vci(FGF['groups'][g]['point'][key], FGF['groups'][g]['ci'][key], kind).split(' [')[0]} → {'—' if FGS['groups'][g]['point'][key] is None else vci(FGS['groups'][g]['point'][key], FGS['groups'][g]['ci'][key], kind).split(' [')[0]}" for g in G5])
    T10 = P7["T10"]
    tfden = []
    for key, lab_, kind in I6:
        row_ = [lab_]
        for g in G5:
            check(T10["den"][g]["first"][key] == FGF["groups"][g]["den"][key] and T10["den"][g]["second"][key] == FGS["groups"][g]["den"][key], f"denominators equal the five-group runs: {g} {key}")
            check(T10["den"][g]["p7_first_check"][key] == GM[g]["den"][key], f"first-model denominators equal Table 4: {g} {key}")
            check(near(T10["values_first"][g][key], FGF["groups"][g]["point"][key], 1e-12) and near(T10["values_second"][g][key], FGS["groups"][g]["point"][key], 1e-12), f"values equal the five-group runs: {g} {key}")
            row_.append(f"{n_(T10['den'][g]['first'][key])} → {n_(T10['den'][g]['second'][key])}")
        tfden.append(row_)
    V8P = P8["V8"]
    for tag, lab_ in (("first", FGF), ("second", FGS)):
        for key, _, _ in R4D:
            if key not in ("age_median", "fsu", "at_large", "own_malware", "extradition", "state_link"):
                for a_, b_, c_ in (("R", "X", "R_minus_X"), ("E", "O", "E_minus_O"), ("M", "O", "M_minus_O"), ("R", "M", "R_minus_M"), ("X", "O", "X_minus_O"), ("R", "E", "R_minus_E")):
                    check(near(lab_["groups"][a_]["point"][key] - lab_["groups"][b_]["point"][key], lab_["diffs"][c_][key]["point"], 1e-9), f"five-group difference recomputed ({tag}, {c_}, {key})")
    for key in ("solo", "invest_any"):
        for g in G5:
            check(near(FGF["groups"][g]["point"][key], T1R["groups"][g]["point"][key], 1e-12), f"first-model values of the added items equal Table 4: {g} {key}")
        for t_, _ in DIFF6:
            check(near(FGF["diffs"][t_][key]["point"], T1R["diffs"][t_][key]["point"], 1e-12) and all(near(x, y, 1e-12) for x, y in zip(FGF["diffs"][t_][key]["ci"], T1R["diffs"][t_][key]["ci"])), f"first-model differences of the added items equal Table 4a: {t_} {key}")
    tfd = []
    for key, lab_, kind in R4D:
        row_ = [lab_]
        for t_, _ in DIFF6:
            c1, c2 = FGF["diffs"][t_][key], FGS["diffs"][t_][key]
            row_.append(f"{'—' if c1['point'] is None else dci(c1['point'], c1['ci'], kind)} → {'—' if c2['point'] is None else dci(c2['point'], c2['ci'], kind)}")
        tfd.append(row_)
    gflips = set()
    for key, lab_, kind in R4D:
        for t_, _ in DIFF6:
            c1, c2 = FGF["diffs"][t_][key], FGS["diffs"][t_][key]
            if c1["point"] is not None and c2["point"] is not None and excl0(c1["ci"]) != excl0(c2["ci"]):
                gflips.add((t_, key))
    I6K = {k_ for k_, _, _ in I6}
    check({(f["comparison"], f["item"]) for f in T10["flips"] if f["table"] == "g"} == {(t_, k_) for t_, k_ in gflips if k_ in I6K} and {(f["comparison"], f["item"]) for f in T10["flips"] if f["table"] == "c"} == {(c_, k_) for _, k_, c_ in flips},
          "the cells whose status changes (excludes 0 or not) recomputed from the intervals equal the stored list (six items in (g), and (c))")
    check(P8["V8"]["n_cells"] == 6 * len(R4D) == 48 and P8["V8"]["n_flips"] == len(P8["V8"]["flips"]) == len(gflips) == 5 and P8["V8"]["n_flips_six_items"] == len([1 for _, k_ in gflips if k_ in I6K]) == 2, "(g): 48 cells, 5 change status (2 among the six earlier items)")
    for f in P8["V8"]["flips"]:
        check((f["comparison"], f["item"]) in gflips and f["in_six_item_table"] == (f["item"] in I6K), f"(g) cell list equals the recomputed list: {f['comparison']} {f['item']}")
        a_, b_ = f["comparison"].split("_minus_")
        for tag, lab_, vals in (("first", FGF, f["first"]), ("second", FGS, f["second"])):
            dd_ = lab_["diffs"][f["comparison"]][f["item"]]
            check(near(dd_["point"], vals[0], 1e-12) and all(near(x, y, 1e-12) for x, y in zip(dd_["ci"], vals[1:])), f"(g) cell values equal the stored values ({tag}): {f['comparison']} {f['item']}")
    CMPL = {"R_minus_X": "R − X", "X_minus_C": "X − covert-only", "R_minus_C": "R − covert-only", "overt_only - covert_only": "overt-only − covert-only", "E_minus_O": "E − O", "M_minus_O": "M − O", "R_minus_M": "R − M", "X_minus_O": "X − O", "R_minus_E": "R − E"}
    LABI = {k_: l_.lower() if k_ in ("at_large", "own_malware") else l_ for k_, l_, _ in R4D}
    LABI["extradition"] = "residence in a treaty country"
    LABI["invest_any"] = "investment markers"
    LABI["solo"] = "solo"
    cells_ = {}
    for f in [f_ for f_ in T10["flips"] if f_["table"] == "c"] + P8["V8"]["flips"]:
        k_ = f["item"]
        check(f["first_excludes_zero"] != f["second_excludes_zero"] and f["first_excludes_zero"] == excl0(f["first"][1:]) and f["second_excludes_zero"] == excl0(f["second"][1:]), f"flip: status recomputed from the stored intervals: {f.get('table', 'g')} {f['comparison']} {k_}")
        e_ = cells_.setdefault((f["comparison"], k_), {"where": [], "only": "first" if f["first_excludes_zero"] else "second"})
        check(e_["only"] == ("first" if f["first_excludes_zero"] else "second"), f"the same cell has the same status change in (c) and (g): {f['comparison']} {k_}")
        e_["where"].append(f.get("table", "g"))
    n_cells_ = len(cells_)
    n_both_ = sum(1 for v_ in cells_.values() if len(v_["where"]) == 2)
    check(n_cells_ == len(flips) + len(gflips) - n_both_ == 7 and n_both_ == P8["V8"]["n_flips_new_items"] - P8["V8"]["n_flips_new_items_not_in_B15c"] == 1, "seven distinct cells change status: 3 in (c) and 5 in (g), one in both")
    flip_txt = []
    for (cmp_, k_), v_ in cells_.items():
        txt_ = f"{CMPL[cmp_]}, {LABI[k_]} (in {' and '.join('(' + w_ + ')' for w_ in v_['where'])}; the interval excludes 0 only with the {v_['only']} model's attributes)"
        if k_ == "solo" and "R" in cmp_.split("_minus_"):
            txt_ += " (solo is not read for the pairs that include R)"
        flip_txt.append(txt_)
    FLIP_NOTE = (f"The number of cells where whether the interval excludes 0 changes between the two attribute sets is {n_cells_}: {len(flips)} in (c) (marked ‡) and {len(gflips)} in (g) (6 pairs × 8 items = 48 cells), one of them in both (R − X, investment markers); "
                 + "; ".join(flip_txt) + ". ")
    body15 += ("\n\n**(e) Agreement between the two models by group (X, R, E, M, O), per mention: agreement (κ)**\n\n" +
               md_table(["Attribute"] + [G5H[g] for g in G5], tfa, ["l"] + ["r"] * 5) +
               "\n\n**(f) Values in the five groups: first model's attributes → second model's attributes (same individuals)**\n\n" +
               md_table(["Item"] + [G5H[g] for g in G5], tfv, ["l"] + ["r"] * 5) +
               "\n\nNumber of individuals for whom the value is known (first model's attributes → second model's attributes):\n\n" +
               md_table(["Item"] + [G5H[g] for g in G5], tfden, ["l"] + ["r"] * 5) +
               "\n\n**(g) Six of the ten differences of Table 4a (R − X, E − O, M − O, R − M, X − O, R − E), redone for the eight items: first model's attributes → second model's attributes (same individuals)**\n\n" +
               md_table(["Item", "Within type: R − X", "Within type: E − O", "Within type: M − O", "Across types: R − M", "Across types: X − O", "Across types: R − E"], tfd, ["l"] + ["r"] * 6))
    note15 = (f"*Post hoc.* (a) Unit: a mention (one name in one record, in scope). Agreement and Cohen's κ compare the first and second model; for age, nationality and residence the value is compared only where both models give one, "
              f"and 'presence' compares whether a value is given. {NM5} mentions were compared"
              f"{' (' + str(P5['A']['main_set_persons_mentions']['n_mentions']) + ' of them belong to individuals of the main analysis)' if 'main_set_persons_mentions' in P5['A'] else ''}. "
              f"(c) and (d) rebuild the individuals of the main analysis from the second model's attributes and repeat the comparisons of Tables 2 and 4. Replaced by the second model: age, nationality, residence, custody, accomplices stated, state link and the four investment markers. "
              "Kept from the first model: type (overt / covert), case, subtype and group name. Age: if the second model gives no age and the first model has a birth year, age is computed from the birth year, as in the first analysis. "
              f"Only individuals all of whose in-scope mentions were re-judged by the second model can be rebuilt: {cov['persons_covered']} of {cov['persons_main_set']} individuals "
              f"(X {cov['X_R_C_covered']['X']}, R {cov['X_R_C_covered']['R']}, covert-only {cov['X_R_C_covered']['C_only']}; {cov['persons_not_covered']} not covered); the first model's column uses the same individuals, so the two columns differ only in the attributes. "
              "Intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204) redrawing all cases of the rebuilt individuals together, as in Table 4a (for the pre-specified comparison, the same way as in Table 2); not corrected for multiple comparisons. "
              + STAR_NOTE + f"‡ = whether the 95% interval excludes 0 differs between the two attribute sets ({len(flips)} of {len(tcmp)} cells). " + DAG_NOTE +
              "(e) to (g) repeat the five-group split of Table 4 (X, R, E, M, O): (e) is the agreement per mention within each group, (f) and (g) use the individuals whose in-scope mentions were all re-judged by the second model "
              "(the first row of (f); all individuals were re-judged, so the first model's values equal those of Tables 4 and 4a); both models' values are for the same individuals. The second model reads one record at a time. In (g) the intervals redraw all cases together as in Table 4a, and \\* is given to each interval separately; the R − X intervals are the same as in (c). "
              "No marker is given for a change of status between the two attribute sets in (g). " + FLIP_NOTE +
              "(f) The numbers of individuals with a known value are given below its table. " +
              ("This is a preview of a partial run: the second model has coded only part of the records, and the numbers will change. " if not P5_FULL else ""))
else:
    body15 = md_table(["Attribute", "n", "Agreement", "κ"], [[a, "not yet available", "not yet available", "not yet available"] for a in AT5], ["l", "r", "r", "r"])
    note15 = "*Post hoc.* The second model re-judges the attributes of the individuals in the main analysis; the results are not yet available."
section("Table B14. Attribute re-judgment by the second model (post hoc" + ("; not yet available" if not P5_OK else ("; preview, partial" if not P5_FULL else "")) + ")", body15, note15)


# ====================================================================== B15 attributes by subtype (p6 S1)
S1R = P6["S1"]["res"]["groups"]
SUBL = {"ransomware": "ransomware", "extortion_only": "extortion without encryption", "espionage": "espionage", "bank_trojan": "bank_trojan", "stealer": "stealer", "access_broker": "access_broker",
        "market_admin": "market_admin", "skimming": "skimming", "card": "card", "db_sale": "db_sale", "other_covert": "other_covert"}
SUBKIND = {k: v["kind"] for k, v in P6["S1"]["meta"].items()}
check(list(SUBL) == list(P6["S1"]["meta"]) and len(SUBL) == 11, "11 subtypes in p6 S1")
check(S1R["ransomware|all"]["n_people"] == GM["R"]["n_people"] == 96, "ransomware: 96 individuals (= R)")
check(S1R["extortion_only|all"]["n_people"] == P2["item1"]["overt_sub"]["extortion_only"]["n"] == 47, "extortion without encryption: 47 individuals in p6 and p2 (46 in X plus one individual with both overt subtypes)")
for sub, d in P2["item1"]["covert_sub"].items():
    if sub in SUBL:
        check(S1R[f"{sub}|all"]["n_people"] == d["n"], f"p6 S1 subtype size equals p2: {sub}")
t16 = []
d16 = []
for sub, sl in SUBL.items():
    for suf, setl in (("all", "all individuals with the subtype"), ("ii", "overt-only individuals" if SUBKIND[sub] == "overt" else "covert-only individuals")):
        g = S1R[f"{sub}|{suf}"]
        t16.append([sl, setl, f"{n_(g['n_people'])} ({n_(g['n_events'])})"] + [cellv(g, key, kind) for key, _, kind in R4D])
        d16.append([sl, setl] + [n_(g["den"][key]) for key, _, _ in R4D])
check(S1R["ransomware|ii"]["n_people"] == 47 and S1R["extortion_only|all"]["n_people"] - S1R["extortion_only|ii"]["n_people"] == 16, "overt-only ransomware 47; extortion without encryption 47 - 31 = 16 with covert conduct (15 as X-only plus one with both overt subtypes)")
section("Table B15. Attributes by subtype (post hoc)",
        md_table(["Subtype", "Set", "Individuals (cases)"] + [l for _, l, _ in R4D], t16, ["l", "l", "r"] + ["r"] * 8) +
        "\n\nNumber of individuals for whom the value is known (denominators):\n\n" + md_table(["Subtype", "Set"] + [l for _, l, _ in R4D], d16, ["l", "l"] + ["r"] * 8),
        "*Post hoc* (n = 649 individuals; 312 cases). Eleven subtypes: two overt (ransomware; extortion without encryption) and nine covert, assigned by the order of rules in the codebook (an individual can carry several subtypes, so the rows overlap). "
        "For each subtype two sets are shown: all individuals with that conduct (including dual-type individuals) and the individuals with no conduct of the other type (overt-only for the overt subtypes, covert-only for the covert subtypes). "
        "The overt-only rows therefore differ in size from X and R of Table 4, which include dual-type individuals. " + T4_AGE + INT_NOTE + "Not corrected for multiple comparisons. " + DAG_NOTE + "Subtypes with few individuals (skimming: 5) yield very wide intervals.")

# ====================================================================== B16 five-group differences, two conditions
body17 = ""
for ck, cl in (("excl_largest", "Excluding the largest case"), ("doj_only", "US DOJ records only")):
    res = S2[ck]
    gg = res["groups"]
    rows = [[lab] + [celld(res["diffs"][t], key, kind) for t, _ in DIFF6] for key, lab, kind in R4D]
    body17 += (f"**{cl}**: " + ", ".join(f"{g} {gg[g]['n_people']}" for g in G5) + f" individuals; {res['n_units']} cases.\n\n" +
               md_table(["Item", "R − X", "E − O", "M − O", "R − M", "X − O", "R − E"], rows, ["l"] + ["r"] * 6) + "\n\n")
check(S2["excl_largest"]["n_units"] == 311 and S2["doj_only"]["n_units"] == 304, "cases: 311 without the largest case, 304 in the DOJ-only analysis")
check(S2["excl_largest"]["groups"]["R"]["n_people"] == 71 and S2["excl_largest"]["groups"]["X"]["n_people"] == 46, "largest case removed: R 71, X 46")
section("Table B16. Differences within and across types in two conditions (post hoc)", body17.rstrip(),
        "*Post hoc.* Six of the ten differences of Table 4a (R − X, E − O, M − O, R − M, X − O, R − E) after removing the largest case (the case with the most individuals in the main comparison, defined in the note to Table 1), and using US DOJ records only (types and attributes re-assigned from DOJ records alone). "
        + T4_AGE + INT_NOTE.replace("a case-level bootstrap", "a case-level bootstrap redrawing all cases of the condition together") + "Not corrected for multiple comparisons. " + STAR_NOTE + DAG_NOTE)

# ====================================================================== B17 differences from covert-only under nine conditions, dependence on cases
def dkey(res, tag, key):
    return res["diffs"][tag][key]


COND9C = []
for cl, res in COND9:
    if cl == "Main analysis":
        r_ = S5_["event_res_main"]
    elif cl in ("Excluding the largest case", "US DOJ records only"):
        ck = {"Excluding the largest case": "excl_largest_both_event", "US DOJ records only": "doj_only"}[cl]
        r_ = {"groups": None, "diffs": {t: {key: {"point": D4[ck]["point"][f"{key}.{t}"], "ci": D4[ck]["ci"][f"{key}.{t}"]} for key, _, _ in R4D} for t in ("X_minus_C", "R_minus_C")}, "n": D4[ck]["n"]}
    else:
        r_ = res
    COND9C.append((cl, r_))
nC = {}
for cl, r_ in COND9C:
    if r_.get("groups"):
        nC[cl] = (r_["groups"]["X"]["n_people"], r_["groups"]["R"]["n_people"], r_["groups"]["C"]["n_people"])
    else:
        nC[cl] = (r_["n"]["X"]["people"], r_["n"]["R"]["people"], r_["n"]["C"]["people"])
check(nC["Main analysis"] == (46, 96, 507) and nC["Excluding the largest case"] == (46, 71, 504), "B17: sizes in the main and largest-case-removed rows")
tb18 = {}
for tag in ("X_minus_C", "R_minus_C"):
    tb18[tag] = [[cl, n_(nC[cl][2]), n_(nC[cl][0 if tag == "X_minus_C" else 1])] + [celld(r_["diffs"][tag], key, kind) for key, _, kind in ITEM5] for cl, r_ in COND9C]
for cl, r_ in COND9C:
    for tag, (a_, b_) in (("X_minus_C", ("X", "C")), ("R_minus_C", ("R", "C"))):
        if r_.get("groups"):
            for key in KIND4:
                dd_ = r_["diffs"][tag][key]
                if dd_["point"] is not None and key in r_["groups"][a_]["point"] and r_["groups"][a_]["point"][key] is not None:
                    check(near(r_["groups"][a_]["point"][key] - r_["groups"][b_]["point"][key], dd_["point"], 1e-9), f"{tag} recomputed: {cl} {key}")
check(near(S5_["event_res_main"]["diffs"]["R_minus_C"]["age_median"]["point"], D4["main"]["point"]["age_median.R_minus_C"]) if D4 else True, "main R - covert-only age difference equals p4 D")
LOO = S5_["leave_one_out"]
check(S5_["leave_one_out_n_events"] == 312 and S5_["leave_one_out_n_R_events"] == 39, "leave-one-case-out: 312 cases, 39 containing R individuals")
tloo = []
for tag, tl in (("R_minus_C", "R − covert-only"), ("R_minus_X", "R − X")):
    for key, lab, kind in (k for k in ITEM5 if k[0] in LOO[tag]):
        d = LOO[tag][key]
        main_pt = (S5_["event_res_main"] if tag == "R_minus_C" else S2M)["diffs"][tag][key]["point"]
        check(d["min"] <= main_pt + 1e-9 and main_pt <= d["max"] + 1e-9, f"main difference lies in the leave-one-case-out range: {tag} {key}")
        check(d["R_events_only_min"] >= d["min"] - 1e-9 and d["R_events_only_max"] <= d["max"] + 1e-9, f"restricted range inside the full range: {tag} {key}")
        f = (lambda v: f"{v * 100:+.1f} pt") if kind == "pct" else (lambda v: f"{v:+.1f}")
        tloo.append([tl, lab, f(main_pt), f"{f(d['min'])} to {f(d['max'])}", f"{f(d['R_events_only_min'])} to {f(d['R_events_only_max'])}"])
CLR, EVR = S5_["cluster_res"], S5_["event_res_main"]
check(S5_["clusters"] == {"n_events": 312, "n_clusters": 281} and CLR["n_units"] == 281 and EVR["n_units"] == 312, "312 cases, 281 clusters")
tcl = []
for key, lab, kind in ITEM5:
    row = [lab]
    for tag in ("R_minus_X", "X_minus_C", "R_minus_C"):
        e_ = EVR["diffs"][tag][key]
        c_ = CLR["diffs"][tag][key]
        check(near(e_["point"], c_["point"], 1e-9), f"cluster and case runs share the point estimate: {tag} {key}")
        row += [dci(e_["point"], e_["ci"], kind), dci(c_["point"], c_["ci"], kind)]
    tcl.append(row)
ORG = S5_["org"]
rm = []
def pts(g, key, kind):
    return f"{g[key] * 100:.1f}%" if kind == "pct" else f"{g[key]:.1f}"
rm.append(["R, all individuals (main)", "—", "96 (39)"] + [pts(GM["R"]["point"], key, kind) for key, _, kind in ITEM5])
for k, dl in (("top2", "the two group names on most individuals"), ("ge10", "all group names on 10 or more individuals"), ("all", "all group names on record in the largest case")):
    o = ORG[k]
    rm.append([f"R without individuals carrying {dl}", f"{o['n_names']} names; {o['n_removed']} individuals removed", f"{o['R_rest_n']} ({o['R_rest_events']})"] + [pts(o["R_rest"], key, kind) for key, _, kind in ITEM5])
    check(o["R_rest_n"] + o["n_removed"] == 96, f"R after removal + removed = 96: {k}")
check(sum(ORG["event_group_counts"].values()) >= ORG["all"]["n_removed"] and len(ORG["event_group_counts"]) == ORG["all"]["n_names"] == 7, "seven group names on record in the largest case")
grp_txt = ", ".join(f"{k} ({v})" for k, v in ORG["event_group_counts"].items())
section("Table B17. Differences from covert-only under nine conditions, and dependence on a few cases (post hoc)",
        "**(a) X − covert-only under the nine conditions of Table 4b**\n\n" + md_table(["Condition", "Covert-only (n)", "X (n)"] + [f"X − covert-only: {l}" for _, l, _ in ITEM5], tb18["X_minus_C"], ["l", "r", "r"] + ["r"] * 5) +
        "\n\n**(b) R − covert-only under the nine conditions**\n\n" + md_table(["Condition", "Covert-only (n)", "R (n)"] + [f"R − covert-only: {l}" for _, l, _ in ITEM5], tb18["R_minus_C"], ["l", "r", "r"] + ["r"] * 5) +
        "\n\n**(c) Leaving out one case at a time (312 analyses): range of the difference**\n\n" + md_table(["Difference", "Item", "Main analysis", "Range over all 312 analyses", "Range over the 39 analyses that remove a case with R individuals"], tloo, ["l", "l", "r", "r", "r"]) +
        "\n\n**(d) Intervals resampling cases (312) or clusters of cases that share a group name (281)**\n\n" +
        md_table(["Item", "R − X, cases", "R − X, clusters", "X − covert-only, cases", "X − covert-only, clusters", "R − covert-only, cases", "R − covert-only, clusters"], tcl, ["l"] + ["r"] * 6) +
        "\n\n**(e) R after removing the individuals who carry the group names of the largest case (point estimates)**\n\n" +
        md_table(["R group", "Removed", "Individuals (cases)"] + [l for _, l, _ in ITEM5], rm, ["l", "l", "r"] + ["r"] * 5) +
        f"\n\nGroup names on record in the largest case (individuals): {grp_txt}.",
        "*Post hoc.* (a), (b) Same conditions as Table 4b. The largest case is the case with the most individuals in the main comparison (defined in the note to Table 1). 'Excluding the five cases with the most R individuals' removes the five cases that contain the most R individuals (50 of the 96); "
        "the main-analysis, largest-case and DOJ-only rows redraw all cases of the condition together, like the other rows. Years or percentage points (pt). " + INT_NOTE +
        "(c) The range runs over the 312 analyses that each remove one case; the last column keeps the 39 analyses that remove a case containing at least one R individual. Both are ranges of point estimates, not intervals. "
        "(d) A cluster joins cases that share a group name (case-insensitive, whole-word containment); resampling clusters instead of cases keeps cases of one organisation together. "
        "(e) Individuals are removed when a group name on record for them (in any record) is one of the stated names of the largest case; no intervals are given. Not corrected for multiple comparisons. " + STAR_NOTE + DAG_NOTE)

# ====================================================================== B18 how names appear, FSU x treaty, age at start, own malware, solo, extortion type, flags, position
S6C = S6_["counts"]
GL = {"X": "X", "R": "R", "C": "Covert-only"}
for g, n in (("X", 46), ("R", 96), ("C", 507)):
    c = S6C[g]
    check(c["n"] == n and c["doj_only"] <= c["doj"] <= c["n"], f"provenance counts: {g}")
    check(c["at_large"] == sum(c["at_large_by_source"].values()), f"at-large individuals by source add up: {g}")
    check(c["custody_known"] + c["custody_not_stated"] + c["custody_deceased"] == n, f"custody known + not stated + deceased = n: {g}")
check(S6C["C"]["custody_known"] == 343 and S6C["X"]["custody_known"] == 40 and S6C["R"]["custody_known"] == 66, "custody known: 40 / 66 / 343")
t19a = [[GL[g], n_(S6C[g]["n"]), n_(S6C[g]["doj"]), n_(S6C[g]["doj_only"]), n_(S6C[g]["sanction_or_nonus"]), n_(S6C[g]["custody_not_stated"]), n_(S6C[g]["custody_known"]), n_(S6C[g]["at_large"])] for g in "XRC"]
t19a2 = [[GL[g], n_(S6C[g]["at_large"]), n_(S6C[g]["at_large_by_source"]["doj_only"]), n_(S6C[g]["at_large_by_source"]["doj_and_sanction_or_nonus"]),
          n_(S6C[g]["at_large_by_source"]["sanction_or_nonus_without_doj"])] for g in "XRC"]
GL5 = {"E": "E (within covert-only)", "M": "M (within covert-only)", "O": "O (within covert-only)"}
T4C = P7["T4"]["counts"]
for g in "XR":
    for k_ in ("n", "doj", "doj_only", "sanction_or_nonus", "custody_known", "custody_not_stated", "at_large"):
        check(T4C[g][k_] == S6C[g][k_], f"provenance counts equal the earlier aggregation: {g} {k_}")
for k_ in ("n", "doj", "doj_only", "sanction_or_nonus", "custody_known", "custody_not_stated", "at_large"):
    check(sum(T4C[g][k_] for g in "EMO") == S6C["C"][k_], f"E + M + O add up to covert-only: {k_}")
for k_ in ("doj_only", "doj_and_sanction_or_nonus", "sanction_or_nonus_without_doj"):
    check(sum(T4C[g]["at_large_by_source"][k_] for g in "EMO") == S6C["C"]["at_large_by_source"][k_], f"E + M + O at-large sources add up to covert-only: {k_}")
for g in G5:
    c = T4C[g]
    check(c["n"] == GM[g]["n_people"] and c["at_large"] == sum(c["at_large_by_source"].values()) and c["doj"] >= c["doj_only"], f"provenance counts: {g}")
    check(c["custody_known"] + c["custody_not_stated"] == c["n"] and near(c["known_share"], c["custody_known"] / c["n"], 1e-12) and near(c["known_share"], P7["T5"]["known_custody_share"][g], 1e-12), f"custody known + not stated = n: {g}")
t19a += [[GL5[g], n_(T4C[g]["n"]), n_(T4C[g]["doj"]), n_(T4C[g]["doj_only"]), n_(T4C[g]["sanction_or_nonus"]), n_(T4C[g]["custody_not_stated"]), n_(T4C[g]["custody_known"]), n_(T4C[g]["at_large"])] for g in "EMO"]
t19a2 += [[GL5[g], n_(T4C[g]["at_large"]), n_(T4C[g]["at_large_by_source"]["doj_only"]), n_(T4C[g]["at_large_by_source"]["doj_and_sanction_or_nonus"]),
           n_(T4C[g]["at_large_by_source"]["sanction_or_nonus_without_doj"])] for g in "EMO"]
STG = [("制裁", "Sanction only"), ("手配", "Warrant only"), ("起訴", "Charged"), ("有罪", "Guilty plea or conviction"), ("量刑", "Sentenced")]
for g in G5:
    check(sum(T4C[g]["stage"][k_] for k_, _ in STG) == T4C[g]["n"] and T4C[g]["stage"]["記載なし"] == 0, f"every individual has a stage: {g}")
t19a3 = [[g if g in "XR" else GL5[g].split(" (")[0], n_(T4C[g]["n"])] + [n_(T4C[g]["stage"][k_]) for k_, _ in STG] for g in G5]
XA, XAU = S6_["x_age_by_residence"], S6_["x_age_by_residence_universe_X_C"]
check(S6_["x_residence_known"] == XA["groups"]["X_us"]["n_people"] + XA["groups"]["X_non_us"]["n_people"] == 40, "X with a known residence: 24 + 16 = 40")
check(S6_["x_nationality_missing"] == 26, "26 of the 46 X individuals have no nationality on record")
XAL = {"X_us": "X, residing in the US", "C_us": "Covert-only, residing in the US", "X_non_us": "X, residing outside the US", "C_non_us": "Covert-only, residing outside the US"}
XO = P7["T9"]["X_outside_US"]
check(XO["n"] == XA["groups"]["X_non_us"]["n_people"] == 16 and XO["age_known"] == XA["groups"]["X_non_us"]["den"]["age_median"] == 15 and near(XO["median_age"], XA["groups"]["X_non_us"]["point"]["age_median"]) and XO["median_age"] == 23.0, "X outside the US: 16 individuals, 15 with an age, median 23.0")
txa = [[XAL[k], n_(XA["groups"][k]["n_people"]), n_(XA["groups"][k]["den"]["age_median"]), vci(XA["groups"][k]["point"]["age_median"], XA["groups"][k]["ci"]["age_median"], "num1")] for k in XAL]
for k in XAL:
    check(near(XA["groups"][k]["point"]["age_median"], XAU["groups"][k]["point"]["age_median"]), f"same age medians in both resampling universes: {k}")
txd = []
for k, l in (("X_us_minus_C_us", "X − covert-only, residing in the US"), ("X_non_us_minus_C_non_us", "X − covert-only, residing outside the US")):
    a_, b_ = k.split("_minus_")
    check(near(XA["groups"][a_]["point"]["age_median"] - XA["groups"][b_]["point"]["age_median"], XA["diffs"][k]["age_median"]["point"], 1e-9), f"age difference recomputed: {k}")
    txd.append([l, dci(XA["diffs"][k]["age_median"]["point"], XA["diffs"][k]["age_median"]["ci"], "num1"), dci(XAU["diffs"][k]["age_median"]["point"], XAU["diffs"][k]["age_median"]["ci"], "num1")])

S11_ = P6["S11"]
SPH = [("anglo", "English-speaking"), ("fsu", "FSU"), ("other", "Other")]
check(sum(S11_["table"][k]["n"] for k, _ in SPH) == S11_["n_both_known"] == 512, "512 individuals with a language sphere and a residence status")
for k, _ in SPH:
    check(S11_["table"][k]["treaty"] + S11_["table"][k]["no_treaty"] == S11_["table"][k]["n"], f"treaty + no treaty = n: {k}")
check(S11_["table"]["anglo"]["treaty"] + S11_["table"]["fsu"]["no_treaty"] == S11_["determined_by_sphere"] == 357 and S11_["table"]["anglo"]["n"] + S11_["table"]["fsu"]["n"] == S11_["anglo_fsu_n"] == 370, "357 of 370 individuals: sphere determines treaty status")
t19b = [[l, n_(S11_["table"][k]["n"]), n_(S11_["table"][k]["treaty"]), n_(S11_["table"][k]["no_treaty"])] for k, l in SPH]
FO = S11_["fsu_only"]
check(FO["n"] == {"X": 3, "R": 65, "C": 135}, "FSU individuals only: X 3, R 65, covert-only 135")
t19b2 = [[GL[g], f"{n_(FO['res']['groups'][g]['n_people'])} ({n_(FO['res']['groups'][g]['n_events'])})", n_(FO["res"]["groups"][g]["den"]["extradition"]),
          "—" if FO["res"]["groups"][g]["point"]["extradition"] is None else vci(FO["res"]["groups"][g]["point"]["extradition"], FO["res"]["groups"][g]["ci"]["extradition"], "pct")] for g in "XRC"]
t19b3 = [[l, celld(FO["res"]["diffs"][t], "extradition", "pct")] for t, l in (("R_minus_X", "R − X"), ("X_minus_C", "X − covert-only"), ("R_minus_C", "R − covert-only"))]
check(FO["res"]["groups"]["X"]["den"]["extradition"] == 0, "no FSU X individual has a known treaty status")

S12_ = P6["S12"]
G12 = S12_["res"]["groups"]
t19c = [[GL[g], f"{n_(G12[g]['n_people'])} ({n_(G12[g]['n_events'])})", n_(G12[g]["den"]["age_start"]), vci(G12[g]["point"]["age_start"], G12[g]["ci"]["age_start"], "num1"), vci(G12[g]["point"]["lag_median"], G12[g]["ci"]["lag_median"], "num1")] for g in "XRC"]
t19c2 = [[t, celld(S12_["res"]["diffs"][t], "age_start", "num1"), celld(S12_["res"]["diffs"][t], "lag_median", "num1")] for t in ("R_minus_X", "X_minus_C", "R_minus_C")]
t19c2 = [[l] + r[1:] for l, r in zip(("R − X", "X − covert-only", "R − covert-only"), t19c2)]
AS = S12_["age_src"]
t19c3 = []
for g in "XRC":
    a = AS[g]
    check(a["stated"] + a["dob"] == a["with_age"] and a["n"] == G12[g]["n_people"], f"stated + computed = with an age: {g}")
    check(a["with_age_and_start"] == G12[g]["den"]["age_start"], f"individuals with age and start year equal the denominator: {g}")
    t19c3.append([GL[g], n_(a["n"]), n_(a["with_age"]), n_(a["stated"]), n_(a["dob"]), n_(a["with_age_and_start"]), n_(a["dob_among_with_start"])])
check(AS["R"]["dob"] == 43 and AS["R"]["with_age"] == 93, "R: 43 of 93 ages are computed from the date of birth")

S8C = P6["S8"]["counts"]
t19d = []
for g in "XRC":
    c = S8C[g]
    check(c["own_malware_with_develop"] + c["no_develop_with_own_malware"] == c["own_malware"] and c["own_malware_with_develop"] + c["develop_without_own_malware"] == c["develop"], f"own malware and develop counts add up: {g}")
    t19d.append([GL[g], n_(c["n"]), n_(c["develop"]), n_(c["own_malware"]), n_(c["own_malware_with_develop"]), n_(c["develop_without_own_malware"]), n_(c["no_develop_with_own_malware"])])
GN = P6["S7"]["group_name_counts"]
t19e = [[GL[g], n_(GN[g]["n"]), n_(GN[g]["with_group_name"]), n_(GN[g]["n"] - GN[g]["with_group_name"])] for g in "XRC"]
t19e.append(["E (within covert-only)", n_(P7["T5"]["E_n"]), n_(P7["T5"]["E_group_name"]), n_(P7["T5"]["E_n"] - P7["T5"]["E_group_name"])])
check(P7["T5"]["E_n"] == GM["E"]["n_people"] == 120 and P7["T5"]["E_group_name"] == 112, "E: 112 of 120 have a group name")
T9X = P7["T9"]["X_minus_O_solo"]
check(T9X["n_units"] == 312 and T9X["groups"]["X"]["n_people"] == 46 and T9X["groups"]["O"]["n_people"] == 313, "X − O solo: 46 and 313 individuals, 312 cases")
for g in "XO":
    check(near(T9X["groups"][g]["point"]["solo"], GM[g]["point"]["solo"], 1e-12) and all(near(a_, b_, 1e-12) for a_, b_ in zip(T9X["groups"][g]["ci"]["solo"], GM[g]["ci"]["solo"])), f"X − O solo: main definition equals Table 4: {g}")
check(near(T9X["groups"]["X"]["point"]["solo_noacc"], S7R["X"]["point"]["solo_noacc"], 1e-12) and near(T9X["groups"]["O"]["point"]["solo_noacc"], P7["T7"]["res"]["groups"]["O"]["point"]["solo_noacc"], 1e-12), "X − O solo: reference definition equals Table 4")
for kk in ("solo", "solo_noacc"):
    check(near(T9X["groups"]["X"]["point"][kk] - T9X["groups"]["O"]["point"][kk], T9X["diffs"]["X_minus_O"][kk]["point"], 1e-9), f"X − O solo difference recomputed: {kk}")
check(near(T9X["diffs"]["X_minus_O"]["solo"]["point"], T1R["diffs"]["X_minus_O"]["solo"]["point"], 1e-12) and T9X["diffs"]["X_minus_O"]["solo"]["ci"] == T1R["diffs"]["X_minus_O"]["solo"]["ci"], "X − O solo equals Table 4a")
t19e2 = [[g_, f"{n_(T9X['groups'][k_]['n_people'])} ({n_(T9X['groups'][k_]['n_events'])})", vci(T9X["groups"][k_]["point"]["solo"], T9X["groups"][k_]["ci"]["solo"], "pct"), vci(T9X["groups"][k_]["point"]["solo_noacc"], T9X["groups"][k_]["ci"]["solo_noacc"], "pct")] for k_, g_ in (("X", "X"), ("O", "O"))]
t19e2.append(["X − O", "", dci(T9X["diffs"]["X_minus_O"]["solo"]["point"], T9X["diffs"]["X_minus_O"]["solo"]["ci"], "pct"), dci(T9X["diffs"]["X_minus_O"]["solo_noacc"]["point"], T9X["diffs"]["X_minus_O"]["solo_noacc"]["ci"], "pct")])
check(GN["R"]["n"] - GN["R"]["with_group_name"] == P6["S7"]["R_no_group_name"]["n"] == 13 and P6["S7"]["R_no_group_name"]["solo_noacc_but_not_solo"] == 6, "R without a group name: 13, of whom 6 are not solo under the reference definition")
check(near(S7R["R"]["point"]["solo_noacc"], (P6["S7"]["R_no_group_name"]["n"] - P6["S7"]["R_no_group_name"]["solo_noacc_but_not_solo"]) / 96, 1e-12), "7 of the 96 R individuals are solo under the reference definition")
check(P6["S7"]["solo_noacc_ge_solo"] is True, "the reference solo share is at least the solo share in every group")
for g in "XRC":
    check(S7R[g]["point"]["solo_noacc"] >= S7R[g]["point"]["solo"] - 1e-12, f"reference solo >= solo: {g}")

T3 = S3_["table"]
check(sum(T3["R"].values()) == 96 and sum(T3["X"].values()) == 46 and S3_["n_overt_persons"] == 142, "X-or-R cross table: 96 + 46 = 142")
t19f = [[f"First model: {l}"] + [n_(T3[k][c]) for c in ("R", "X", "other_overt", "no_overt", "not_found")] + [n_(sum(T3[k].values()))] for k, l in (("R", "R (ransomware)"), ("X", "X (extortion without encryption only)"))]
agree_all = (T3["R"]["R"] + T3["X"]["X"]) / 142
check(near(agree_all, S3_["all"]["agree"], 1e-9) and S3_["all"]["n"] == 142, "agreement on the extortion type recomputed (105 of 142)")
check(T3["R"]["R"] + T3["R"]["X"] + T3["X"]["R"] + T3["X"]["X"] == S3_["both_read_overt"]["n"] == 117, "both models read 117 as X or R")
check(near((T3["R"]["R"] + T3["X"]["X"]) / 117, S3_["both_read_overt"]["agree"], 1e-9), "agreement among the 117 recomputed")


def kappa2(a, b, c, d):
    n = a + b + c + d
    po = (a + d) / n
    pe = ((a + b) * (a + c) + (c + d) * (b + d)) / n ** 2
    return (po - pe) / (1 - pe)


check(near(kappa2(T3["R"]["R"], T3["R"]["X"], T3["X"]["R"], T3["X"]["X"]), S3_["both_read_overt"]["kappa"], 1e-9), "κ among the 117 recomputed from the cross table")
colR = T3["R"]["R"] + T3["X"]["R"]
colX = T3["R"]["X"] + T3["X"]["X"]
pe_all = (96 * colR + 46 * colX) / 142 ** 2
check(near((agree_all - pe_all) / (1 - pe_all), S3_["all"]["kappa"], 1e-9), "κ over all 142 recomputed from the cross table (five second-model categories)")

FL = {k: P6["S14"][k] for k in ("X", "R", "C", "overt_only", "both")}
check(FL["X"]["n"] + FL["R"]["n"] == 142 and FL["overt_only"]["n"] + FL["both"]["n"] == 142 and FL["C"]["n"] == 507, "flag table group sizes")
check(FL["overt_only"]["thecom"] + FL["both"]["thecom"] + FL["C"]["thecom"] == 3, "3 individuals carry the youth-collective flag")
check(FL["overt_only"]["victim_individual"] + FL["both"]["victim_individual"] == FL["X"]["victim_individual"] + FL["R"]["victim_individual"] == 14 and FL["C"]["victim_individual"] == 0, "14 individuals with overt conduct carry the victims-are-individuals flag; no covert-only individual does")
GLF = [("X", "X"), ("R", "R"), ("C", "Covert-only"), ("overt_only", "Overt-only"), ("both", "Dual-type")]
t19g = [[l, n_(FL[k]["n"]), n_(FL[k]["thecom"]), n_(FL[k]["victim_individual"]), n_(FL[k]["with_age"]), n_(FL[k]["age_under_25"])] for k, l in GLF]

TP, SP = P6["S15"]["type_by_pos"], P6["S15"]["scope_by_pos"]
for q in "12345":
    for a_, b_ in ((TP[q], P3["item3"]["type_by_pos"][q]), (SP[q], P3["item3"]["scope_by_pos"][q])):
        check(a_["n"] == b_["n"] and near(a_["agree"], b_["agree"], 1e-12) and near(a_["kappa"], b_["kappa"], 1e-12), f"position-in-batch agreement equals the first-pass table: quintile {q}")
t19h = [[q, n_(TP[q]["n"]), pc(TP[q]["agree"]), f"{TP[q]['kappa']:.3f}", n_(SP[q]["n"]), pc(SP[q]["agree"]), f"{SP[q]['kappa']:.3f}"] for q in "12345"]

section("Table B18. Supporting tables for Table 4 and its notes (post hoc)",
        "**(a) How names appear: sources of records and custody**\n\n" +
        md_table(["Group", "Individuals", "With a US DOJ record", "US DOJ records only", "With a sanctions or non-US record", "Custody not stated", "Custody stated", "At large"], t19a, ["l"] + ["r"] * 7) +
        "\n\nSource of records for the at-large individuals:\n\n" + md_table(["Group", "At large", "US DOJ records only", "US DOJ and a sanctions or non-US record", "Sanctions or non-US record, no US DOJ record"], t19a2, ["l"] + ["r"] * 4) +
        f"\n\nAge of X by country of residence ({XA['groups']['X_us']['n_people']} of the 46 X individuals reside in the US, {XA['groups']['X_non_us']['n_people']} outside it; {46 - S6_['x_residence_known']} have no residence on record):\n\n" +
        md_table(["Group", "Individuals", "With an age", "Age, median [95% interval]"], txa, ["l", "r", "r", "r"]) + "\n\n" +
        md_table(["Difference (years)", "Interval redrawing all 312 cases", "Interval redrawing the cases of X and covert-only only"], txd, ["l", "r", "r"]) +
        f"\n\nThe nationality is missing for {S6_['x_nationality_missing']} of the 46 X individuals.\n\n"
        "Stage of the individual's most advanced record, by group:\n\n" + md_table(["Group", "Individuals"] + [l for _, l in STG], t19a3, ["l"] + ["r"] * 6) + "\n\n"
        "**(b) Language sphere and treaty country**\n\n" + md_table(["Language sphere", "Individuals", "Residence in a treaty country", "Residence in a country without a treaty"], t19b, ["l", "r", "r", "r"]) +
        f"\n\nIn the English-speaking and FSU groups together ({S11_['anglo_fsu_n']} individuals) the language sphere alone fixes the treaty status for {S11_['determined_by_sphere']} (English-speaking with a treaty plus FSU without). Within the FSU individuals:\n\n" +
        md_table(["Group", "Individuals (cases)", "Treaty status known", "Residence in a treaty country [95% interval]"], t19b2, ["l", "r", "r", "r"]) + "\n\n" +
        md_table(["Difference", "Treaty country"], t19b3, ["l", "r"]) +
        "\n\n**(c) Age at the start of the conduct**\n\n" + md_table(["Group", "Individuals (cases)", "With an age and a start year", "Age at the start of the conduct, median [95% interval]", "Years from the start of the conduct to the first in-scope record, median [95% interval]"], t19c, ["l", "r", "r", "r", "r"]) + "\n\n" +
        md_table(["Difference", "Age at the start of the conduct (years)", "Years from the start to the record"], t19c2, ["l", "r", "r"]) +
        "\n\nSource of the age:\n\n" + md_table(["Group", "Individuals", "With an age", "Stated age", "Computed from the date of birth", "With an age and a start year", "…of whom computed from the date of birth"], t19c3, ["l"] + ["r"] * 6) +
        "\n\n**(d) Own malware and the develop role**\n\n" + md_table(["Group", "Individuals", "With the develop role", "With the own-malware marker", "…of whom with the develop role", "Develop role, no marker", "Marker, no develop role"], t19d, ["l"] + ["r"] * 6) +
        "\n\n**(e) Solo and group names**\n\n" + md_table(["Group", "Individuals", "With a group name on record", "Without a group name"], t19e, ["l", "r", "r", "r"]) +
        "\n\nSolo, X against O (interval redrawing all 312 cases):\n\n" + md_table(["Group", "Individuals (cases)", "Solo [95% interval]", "Solo, reference definition [95% interval]"], t19e2, ["l", "r", "r", "r"]) +
        f"\n\nOf the {P6['S7']['R_no_group_name']['n']} R individuals without a group name, {P6['S7']['R_no_group_name']['solo_noacc_but_not_solo']} are not solo under the reference definition (a co-defendant is named in the same record, or an unnamed co-defendant is mentioned), and {P6['S7']['R_no_group_name']['n'] - P6['S7']['R_no_group_name']['solo_noacc_but_not_solo']} are solo under it ({pc(S7R['R']['point']['solo_noacc'])} of R).\n\n"
        "**(f) Extortion type (X or R): first model (rows) by second model (columns), individuals with overt conduct**\n\n" +
        md_table(["", "Second: R", "Second: X", "Second: other overt", "Second: no overt conduct", "Second: not found", "Total"], t19f, ["l"] + ["r"] * 6) +
        f"\n\nAgreement {pc(S3_['all']['agree'])} over the {S3_['all']['n']} individuals (κ {S3_['all']['kappa']:.3f}); {pc(S3_['both_read_overt']['agree'])} over the {S3_['both_read_overt']['n']} individuals whom both models read as X or R (κ {S3_['both_read_overt']['kappa']:.3f}).\n\n"
        "**(g) Individuals carrying the flags of two checks**\n\n" + md_table(["Group", "Individuals", "Youth-collective flag", "Victims-are-individuals flag", "With an age (reference)", "Under 25 (reference)"], t19g, ["l"] + ["r"] * 5) +
        "\n\n**(h) Agreement between the two models by position within a batch (five groups by position; US DOJ records only)**\n\n" +
        md_table(["Position (fifth)", "Name mentions", "Type agreement", "κ", "Records", "Scope agreement", "κ"], t19h, ["l"] + ["r"] * 6),
        "*Post hoc.* (a) 'US DOJ records only' = every record of the individual is a US DOJ record. E, M and O are the three parts of covert-only and add up to its row. "
        f"Of the {XO['n']} X individuals who reside outside the US (a residence is on record), {XO['age_known']} have an age on record and their median age is {XO['median_age']:.1f} years. "
        "The stage is the most advanced stage across the individual's records (sanction only, warrant only, charged, guilty plea or conviction, sentenced). "
        "(b) The language sphere is the first of FSU, English-speaking, other that applies to the nationality; treaty status follows the country of residence. FSU individuals: intervals redraw all cases of the FSU individuals together; no value for X (no known status). "
        "(c) Age at the start = age on record minus (year of the record the age was taken from minus the earliest start year of the individual's described conduct); only individuals with both an age and a start year are included. "
        "(d) The own-malware marker and the develop role are close but not identical. (e) The codebook does not count an individual with a group name on record as solo; 112 of the 120 E individuals have a group name on record, so solo is not read for E. "
        "The X − O difference in solo is shown for both definitions; its intervals redraw all cases together. "
        "(f) The first model's X or R label of an individual is the overt subtype of the main analysis; 'other overt' = another overt subtype; 'no overt conduct' = the second model reported the individual with no overt conduct; 'not found' = the second model did not report the individual. "
        f"(g) 'Under 25' is shown for reference: {FL['overt_only']['age_under_25'] + FL['both']['age_under_25'] + FL['C']['age_under_25']} individuals are under 25, against {N_THECOM} individuals who carry the youth-collective flag. Flags used by the checks 'excluding English-speaking youth collectives' and 'excluding individuals whose victims are individuals': the second flag is carried only by individuals with overt conduct, so that check can change the overt side only. "
        "(h) Quintiles of the position of the record within its batch of records read together. " + T4_AGE + INT_NOTE + DAG_NOTE)

# ====================================================================== B19 random splits by case (p7 T2, p8 V1, V2)
T2P = P7["T2"]
V1P, V2P = P8["V1"], P8["V2"]
check(T2P["n_draws"] == 4000 and T2P["seed"] == 7 and V2P["n_draws"] == 100000 and V2P["seed"] == 7 and V1P["n_draws"] == 40000 and V1P["seed"] == 7, "random splits: 100,000 draws (three splits) and 40,000 draws (type line), seed 7")
SPL = [("overt_R_vs_X", "(a) The 142 individuals with overt conduct, split into groups of 96 and 46 (observed split: R − X)", 142, (96, 46), "R_minus_X", (96, 120)),
       ("covert_E_vs_O", "(b) The 433 covert-only individuals other than M, split into groups of 120 and 313 (observed split: E − O)", 433, (120, 313), "E_minus_O", (120, 142)),
       ("covert_M_vs_O", "(c) The 387 covert-only individuals other than E, split into groups of 74 and 313 (observed split: M − O)", 387, (74, 313), "M_minus_O", (74, 87))]
shr = lambda x, nd=3: f"{x * 100:.{nd}f}%" if x < 0.01 else f"{x * 100:.1f}%"
body20 = []
check(GM["R"]["n_people"] + GM["X"]["n_people"] == 142 and GM["E"]["n_people"] + GM["O"]["n_people"] == 433 and GM["M"]["n_people"] + GM["O"]["n_people"] == 387, "split universes: 96 + 46 = 142; 120 + 313 = 433; 74 + 313 = 387")
for key in KIND4:
    check(near(abs(T2P["between_type_142_vs_507"][key]), abs(D8[key]["point"]), 1e-12), f"between-type difference equals the pooled difference of Table 3: {key}")
for sk, lab, nn_, sz, dk, rng in SPL:
    r_, v_ = T2P[sk], V2P[sk]
    check(v_["n_people"] == nn_ and tuple(v_["sizes"]) == sz and sum(sz) == nn_ and (v_["size1_min"], v_["size1_max"]) == rng, f"random split sizes and range of the first group: {sk}")
    rows = []
    for key, ilab, kind in R4D:
        it, iv = r_["items"][key], v_["items"][key]
        check(near(iv["actual"], T1R["diffs"][dk][key]["point"], 1e-12) and near(iv["actual"], it["actual"], 1e-12), f"observed difference equals Table 4a: {sk} {key}")
        check(iv["p_ge_actual_first4000_equals_p7"] is True, f"the first 4,000 of the draws reproduce the earlier 4,000-draw shares: {sk} {key}")
        check(0 <= iv["p_ge_actual"] <= 1 and near(iv["p_ge_actual"] * 100000, round(iv["p_ge_actual"] * 100000), 1e-6), f"share of draws is a count of 100,000: {sk} {key}")
        check(abs(iv["p_ge_actual"] - it["p_ge_actual"]) < 0.01, f"the 100,000-draw share is close to the 4,000-draw share: {sk} {key}")
        sc = 1 if kind == "num1" else 100
        rows.append([ilab if kind == "num1" else ilab + " (pt)", f"{iv['actual'] * sc:+.1f}", shr(iv["p_ge_actual"])])
    body20.append(f"**{lab}**\n\n" + md_table(["Item", "Observed difference of the split", "Share of random splits with an absolute difference at least as large as the observed one"], rows, ["l", "r", "r"]))
# (d) the type line: 649 individuals split into 142 and 507
check(V1P["size1_min_max"] == [142, 169], "type line: the first group has 142 to 169 individuals")
rows = []
for key, ilab, kind in R4D:
    it = V1P["items"][key]
    check(it["n_valid"] == 40000 and near(abs(it["between_type"]), abs(D8[key]["point"]), 1e-12), f"type line: between-type difference equals Table 3: {key}")
    check(near(it["eta_type_line"], T3L["a"]["eta2"][key], 1e-12), f"type line: share of variation equals Table 3b line (a): {key}")
    check(it["eta_null_median"] <= it["eta_null_p975"] and 0 <= it["p_ge_between_type"] <= 1 and 0 <= it["p_eta_ge_type_line"] <= 1, f"type line: random lines ordered: {key}")
    sc = 1 if kind == "num1" else 100
    rows.append([ilab if kind == "num1" else ilab + " (pt)", f"{abs(it['between_type']) * sc:.1f}", f"{it['null_abs_median'] * sc:.1f}", shr(it["p_ge_between_type"], 2), shr(it["eta_type_line"], 1), shr(it["eta_null_median"], 1), shr(it["eta_null_p975"], 1), shr(it["p_eta_ge_type_line"], 2)])
body20.append("**(d) The 649 individuals, split into groups of 142 and 507 (observed split: the type line, overt conduct against covert-only)**\n\n" +
              md_table(["Item", "Difference between the two types, absolute", "Median of the absolute differences of the random splits", "Share of random splits with a difference at least as large as the between-type one",
                        "Share of variation explained by the type line (Table 3b)", "Share explained by a random line, median", "Share explained by a random line, 97.5th percentile", "Share of random lines that explain at least as much as the type line"], rows, ["l"] + ["r"] * 7))
# (e) other rules for building the random splits
RC = V2P["rule_check"]
check(RC["overt_R_vs_X"]["rules"]["first"]["draws"] == RC["overt_R_vs_X"]["rules"]["first"]["used"] == 100000, "rule check: 100,000 draws with the rule of (a) to (c)")
RCROWS = [("overt_R_vs_X", "R − X", "R_minus_X", [("fsu", "FSU nationality or residence"), ("at_large", "At large"), ("own_malware", "Own malware"), ("extradition", "Resides in a treaty country")]),
          ("covert_M_vs_O", "M − O", "M_minus_O", [("fsu", "FSU nationality or residence")])]
rows = []
for sk, cl, dk, its in RCROWS:
    for key, ilab in its:
        rr = RC[sk]["rules"]
        check(near(rr["first"]["items"][key]["p_ge_actual"], V2P[sk]["items"][key]["p_ge_actual"], 1e-12), f"the rule of (a) to (c) gives the same share in the rule check: {sk} {key}")
        check(all(near(rr[k_]["items"][key]["p_ge_actual"] * rr[k_]["used"], rr[k_]["items"][key]["k_ge_actual"], 1e-6) for k_ in ("first", "second", "indep")), f"rule check shares are counts: {sk} {key}")
        rows.append([f"{cl}: {ilab}"] + [shr(rr[k_]["items"][key]["p_ge_actual"]) for k_ in ("first", "second", "indep")])
RI, RM_ = RC["overt_R_vs_X"]["rules"]["indep"], RC["covert_M_vs_O"]["rules"]["indep"]
check(RI["used"] == RM_["used"] == 100000 and RI["size1_min_max"] == [93, 99] and RM_["size1_min_max"] == [71, 77], "rule check: independent draws keep the first group within 3 of its size")
body20.append("**(e) Other rules for building the random splits (share of random splits with an absolute difference at least as large as the observed one)**\n\n" +
              md_table(["Comparison and item", "Rule of (a) to (c)", "Rule (i): cases added to the second group first", "Rule (ii): each case assigned independently"], rows, ["l", "r", "r", "r"]))
check(near(RI["accept_rate"], RI["used"] / RI["draws"], 1e-12) and near(RM_["accept_rate"], RM_["used"] / RM_["draws"], 1e-12), "rule check: share of independent draws that were used")
section("Table B19. Random splits by case compared with the observed splits (post hoc)", "\n\n".join(body20),
        "*Post hoc.* No intervals: each share is the number of random splits meeting the condition divided by the number of draws. In (a) to (c) and (e) there are 100,000 draws, in (d) 40,000 draws; seed 7. In each draw the cases of the universe are put in random order and added to the first group until it reaches the size of the observed group; the other individuals form the second group "
        "(a draw splits cases, never the individuals of one case), so the number of individuals in the first group varies: 96 to 120 in (a), 120 to 142 in (b), 74 to 87 in (c) and 142 to 169 in (d). The same random split is used for all items (it is not redrawn for each item). "
        "Differences are first group minus second group (R − X, E − O, M − O), in years or percentage points (pt). In (d), the share of variation explained is the between-group sum of squares divided by the total sum of squares over the individuals with a known value, as in Table 3b; the between-type difference is the absolute difference between the 142 individuals with overt conduct and the 507 covert-only individuals (Table 3). "
        "In (e), rule (i) adds the cases to the second group first (the first group takes what is left), and rule (ii) assigns each case to the first group independently and keeps only the draws in which the first group has the observed size plus or minus 3 individuals "
        f"({RI['draws']:,} draws for R − X and {RM_['draws']:,} for M − O were needed to keep 100,000; the first group then has 93 to 99 and 71 to 77 individuals). "
        "A small share rests on few draws, so read it by its order of magnitude, not by its digits. This is not a test: the splits were chosen after the results were seen, and the shares are not corrected for multiple comparisons. "
        "The split into M and O was chosen after the results were seen, from among many ways of pooling the subtypes; the shares in (c) do not include that choice, so they are not read as evidence. "
        "For (b): " + STATE_NOTE + "The at-large and treaty-country rows of (b) also depend on the definition of E and on how charges are recorded "
        f"(most E individuals are at the charged stage, and {P7['T5']['E_custody_not_stated']['n']} of the 120 have no custody statement; Table B20).")

# ====================================================================== B20 source of records and the espionage group (p7 T4, T5)
T4R = P7["T4"]["res"]
GD, GO_ = T4R["groups"]["doj_only"], T4R["groups"]["other"]
check(GD["n_people"] == P7["T4"]["n"]["doj_only"] == 535 and GO_["n_people"] == P7["T4"]["n"]["other"] == 114 and GD["n_people"] + GO_["n_people"] == 649 and T4R["n_units"] == 312, "535 individuals with US-DOJ-only records and 114 others, 649 in all")
check(sum(T4C[g]["doj_only"] for g in G5) == 535, "US-DOJ-only individuals add up over the five groups (535)")
check(abs(sum(T4C[g]["at_large_by_source"]["doj_only"] for g in G5) - GD["point"]["at_large"] * GD["den"]["at_large"]) < 1e-6, "at-large individuals with US-DOJ-only records: 63 = share x denominator")
for key, lab, kind in R4D:
    dd_ = T4R["diffs"]["doj_only_minus_other"][key]
    check(near(GD["point"][key] - GO_["point"][key], dd_["point"], 1e-9) and dd_["ci"][0] <= dd_["ci"][1], f"US-DOJ-only minus other recomputed: {key}")
    check(GD["den"][key] <= 535 and GO_["den"][key] <= 114, f"denominators within the group sizes: {key}")
t21a = [["Individuals (cases)", f"{n_(GD['n_people'])} ({n_(GD['n_events'])})", f"{n_(GO_['n_people'])} ({n_(GO_['n_events'])})", "", ""]]
for key, lab, kind in R4D:
    t21a.append([lab, vci(GD["point"][key], GD["ci"][key], kind), vci(GO_["point"][key], GO_["ci"][key], kind), f"{n_(GD['den'][key])} / {n_(GO_['den'][key])}", celld(T4R["diffs"]["doj_only_minus_other"], key, kind)])
CT = P7["T5"]["covert_by_state_table"]
SY, SN = CT["state_yes"], CT["state_no"]
check(SY["n"] + SN["n"] == 507 and SY["n"] == 121 and SN["n"] == 386, "covert-only 507 = 121 with a state link + 386 without")
for c_ in (SY, SN):
    check(c_["at_large"] + c_["held"] + c_["custody_not_stated"] == c_["n"] and c_["treaty_no"] + c_["treaty_yes"] + c_["residence_unknown"] == c_["n"], "custody and residence categories add up")
SS = P7["T5"]["covert_state_split"]
check(SS["n_units"] == 249 and SS["groups"]["state_yes"]["n_people"] == 121 and SS["groups"]["state_no"]["n_people"] == 386, "split of the 507: 249 cases")
check(near(SS["groups"]["state_yes"]["point"]["at_large"], SY["at_large"] / (SY["at_large"] + SY["held"]), 1e-12) and near(SS["groups"]["state_no"]["point"]["at_large"], SN["at_large"] / (SN["at_large"] + SN["held"]), 1e-12), "at-large shares recomputed from the counts")
check(near(SS["groups"]["state_yes"]["point"]["extradition"], SY["treaty_yes"] / (SY["treaty_yes"] + SY["treaty_no"]), 1e-12) and near(SS["groups"]["state_no"]["point"]["extradition"], SN["treaty_yes"] / (SN["treaty_yes"] + SN["treaty_no"]), 1e-12), "treaty-country shares recomputed from the counts")
check(P7["T5"]["state_no_known_at_large"] == {"known": SN["at_large"] + SN["held"], "at_large": SN["at_large"]} and P7["T5"]["state_no_known_at_large"]["known"] == 299, "no state link: 35 of 299 with a custody statement are at large")
check(SY["n"] == P7["T5"]["state_yes_in_E"] + 10, "121 with a state link: 111 in E and 10 elsewhere in covert-only")
SS649 = P7["T5"]["covert_state_split_universe_all_649"]
check(SS649["n_units"] == 312, "649-individual version: 312 cases")
KS = [("at_large", "At large", "pct"), ("extradition", "Resides in a treaty country", "pct"), ("fsu", "FSU nationality or residence", "pct")]
for key, _, _ in KS:
    dd_ = SS["diffs"]["yes_minus_no"][key]
    check(near(SS["groups"]["state_yes"]["point"][key] - SS["groups"]["state_no"]["point"][key], dd_["point"], 1e-9), f"state link minus no state link recomputed: {key}")
    check(near(SS649["diffs"]["yes_minus_no"][key]["point"], dd_["point"], 1e-12), f"same point estimate in the 649-individual version: {key}")
t21b1 = [["With a state link on record", n_(SY["n"]), n_(SY["at_large"]), n_(SY["held"]), n_(SY["custody_not_stated"]), n_(SY["treaty_no"]), n_(SY["treaty_yes"]), n_(SY["residence_unknown"])],
         ["Without a state link", n_(SN["n"]), n_(SN["at_large"]), n_(SN["held"]), n_(SN["custody_not_stated"]), n_(SN["treaty_no"]), n_(SN["treaty_yes"]), n_(SN["residence_unknown"])]]
t21b2 = [[lab, vci(SS["groups"]["state_yes"]["point"][key], SS["groups"]["state_yes"]["ci"][key], kind), vci(SS["groups"]["state_no"]["point"][key], SS["groups"]["state_no"]["ci"][key], kind),
          f"{n_(SS['groups']['state_yes']['den'][key])} / {n_(SS['groups']['state_no']['den'][key])}", celld(SS["diffs"]["yes_minus_no"], key, kind)] for key, lab, kind in KS]
txt649 = "; ".join(f"{lab}: {dci(SS649['diffs']['yes_minus_no'][key]['point'], SS649['diffs']['yes_minus_no'][key]['ci'], kind)}" for key, lab, kind in KS)
FIL = P7["T5"]["fill"]
check(near(FIL["obs"]["point"], T1R["diffs"]["E_minus_O"]["at_large"]["point"], 1e-12) and all(near(a_, b_, 1e-12) for a_, b_ in zip(FIL["obs"]["ci"], T1R["diffs"]["E_minus_O"]["at_large"]["ci"])), "observed E − O at large equals Table 4a")
pE, pO = T4C["E"], T4C["O"]
fE_al, fO_al = (pE["at_large"] + pE["custody_not_stated"]) / pE["n"], (pO["at_large"] + pO["custody_not_stated"]) / pO["n"]
fE_h, fO_h = pE["at_large"] / pE["n"], pO["at_large"] / pO["n"]
check(near(FIL["fill_al"]["point"], fE_al - fO_al, 1e-12) and near(FIL["fill_held"]["point"], fE_h - fO_h, 1e-12) and near(FIL["fill_al|fill_held"]["point"], fE_al - fO_h, 1e-12) and near(FIL["fill_held|fill_al"]["point"], fE_h - fO_al, 1e-12),
      "the four ways of filling the gaps recomputed from the counts of E and O")
LOO = P7["T5"]["loo"]
check(LOO["n_events"] == GM["E"]["n_events"] == 26 and LOO["min"][0] <= FIL["obs"]["point"] <= LOO["max"][0], "leave-one-case-out range contains the observed value; 26 cases with E")
X5 = P7["T5"]["excl_top5"]
check(X5["E_people_removed"] == 66 and X5["E_n"] == 120 - 66 == 54 and not X5["tie_at_5"] and len(X5["events"]) == 5, "five cases with the most E individuals: 66 removed, 54 remain")
check(P7["T5"]["until_2020"]["E_n"] + P7["T5"]["from_2021"]["E_n"] == 120, "65 + 55 = 120 E individuals by period")
ci_ = lambda d_: dci(d_["point"], d_["ci"], "pct")
t21c = [["Observed (individuals without a custody statement left out)", "120", ci_(FIL["obs"])],
        ["Custody not stated counted as at large, in both groups", "120", ci_(FIL["fill_al"])],
        ["Custody not stated counted as in custody, in both groups", "120", ci_(FIL["fill_held"])],
        ["Custody not stated counted as at large in E and as in custody in O", "120", ci_(FIL["fill_al|fill_held"])],
        ["Custody not stated counted as in custody in E and as at large in O", "120", ci_(FIL["fill_held|fill_al"])],
        [f"Leaving out one case at a time ({LOO['n_events']} analyses; range of the point estimates, no interval)", "—", f"{LOO['min'][0] * 100:+.1f} pt to {LOO['max'][0] * 100:+.1f} pt"],
        [f"Excluding the five cases with the most E individuals ({X5['E_people_removed']} E individuals; {X5['E_custody_known']} of the {X5['E_n']} remaining E have a custody statement)", n_(X5["E_n"]), ci_(X5["E_minus_O"])],
        ["First record in 2020 or earlier", n_(P7["T5"]["until_2020"]["E_n"]), ci_(P7["T5"]["until_2020"]["E_minus_O"])],
        ["First record in 2021 or later", n_(P7["T5"]["from_2021"]["E_n"]), ci_(P7["T5"]["from_2021"]["E_minus_O"])]]
EA, EN = P7["T5"]["E_at_large"], P7["T5"]["E_custody_not_stated"]
cE = T4C["E"]
check(EA["n"] == cE["at_large"] == 40 and EA["stage"]["起訴"] == 40 and EA["state_link"] == 39 and EA["doj"] == 40 and EA["doj_only"] == cE["at_large_by_source"]["doj_only"] == 26 and EA["doj_and_other"] == cE["at_large_by_source"]["doj_and_sanction_or_nonus"] == 14 and EA["doj_only"] + EA["doj_and_other"] == EA["doj"], "E at large: 40, all charged, 39 with a state link, 26 + 14 with a US DOJ record")
check(EN["n"] == cE["custody_not_stated"] == 71 and EN["stage_charged"] == 67 and EN["state_link"] == 68 and P7["T5"]["E_held"] == cE["custody_known"] - cE["at_large"] == 9, "E without a custody statement: 71 (67 charged, 68 with a state link); 9 in custody")
check(sum(c_ for _, c_ in EA["top2_events"]) == EA["top2_sum"] == 28 and [c_ for _, c_ in EA["top2_events"]] == [16, 12], "two cases hold 28 of the 40 at-large E individuals (16 and 12)")
check(cE["doj"] - cE["doj_only"] == 32 and cE["sanction_or_nonus"] == 32 + (cE["n"] - cE["doj"]), "E: 32 have a US DOJ record and another record; 4 have no US DOJ record")
t21d = [["E at large", n_(EA["n"]), n_(EA["stage"]["起訴"]), n_(EA["state_link"]), n_(EA["doj_only"]), n_(EA["doj_and_other"])],
        ["E with no custody statement", n_(EN["n"]), n_(EN["stage_charged"]), n_(EN["state_link"]), "—", "—"],
        ["All E", n_(cE["n"]), n_(cE["stage"]["起訴"]), n_(P7["T5"]["E_state_link"]), n_(cE["doj_only"]), n_(cE["doj"] - cE["doj_only"])]]
V7S = P8["V7"]["state_link"]
check(V7S["n"] == 153 == sum(v_["n"] for v_ in V7S["by_group"].values()) and V7S["custody_known"] == 60 == sum(v_["custody_known"] for v_ in V7S["by_group"].values()) and V7S["at_large"] == 55 == sum(v_["at_large"] for v_ in V7S["by_group"].values()), "state link: 153 individuals, 60 with a custody statement, 55 at large")
for g in G5:
    v_ = V7S["by_group"][g]
    check(v_["n"] == round(GM[g]["point"]["state_link"] * GM[g]["n_people"]) and v_["at_large"] <= v_["custody_known"] <= v_["n"], f"state link by group equals Table 4: {g}")
check(V7S["by_group"]["E"]["n"] == P7["T5"]["state_yes_in_E"] and V7S["by_group"]["E"]["at_large"] == EA["state_link"] == 39, "E with a state link: 111, 39 at large")
check(sum(V7S["by_group"][g]["n"] for g in "EMO") == SY["n"] and sum(V7S["by_group"][g]["at_large"] for g in "EMO") == SY["at_large"] and sum(V7S["by_group"][g]["custody_known"] for g in "EMO") == SY["at_large"] + SY["held"], "state link in E, M and O equals the covert-only table of (b)")
check(near(V7S["known_share"], 60 / 153, 1e-12) and V7S["known_events"] == 15 and V7S["known_top4_sum"] == sum(c_ for _, c_ in V7S["known_top4_events"]) == 41 and len(V7S["known_top4_events"]) == 4 and V7S["wanted"] == 4, "state link: the 60 with a custody statement belong to 15 cases, 41 of them in four")
t21e = [[G5H[g].split(":")[0], n_(V7S["by_group"][g]["n"]), n_(V7S["by_group"][g]["custody_known"]), n_(V7S["by_group"][g]["at_large"])] for g in G5] + [["All with a state link", n_(V7S["n"]), n_(V7S["custody_known"]), n_(V7S["at_large"])]]
section("Table B20. Source of records and the espionage group (post hoc)",
        "**(a) Individuals whose records are all from the US DOJ (535) and the other 114 (sanctions or non-US records)**\n\n" +
        md_table(["Item", "US DOJ records only", "Other", "Individuals with a known value (US DOJ only / other)", "US DOJ only − other"], t21a, ["l", "r", "r", "r", "r"]) +
        "\n\n**(b) The 507 covert-only individuals by state link, custody and residence**\n\n" +
        md_table(["Group", "Individuals", "At large", "In custody (arrested, extradited or held abroad)", "Custody not stated", "Residence in a country without a treaty", "Residence in a treaty country", "Residence not known"], t21b1, ["l"] + ["r"] * 7) +
        "\n\n" + md_table(["Item", "With a state link", "Without a state link", "Individuals with a known value", "With − without"], t21b2, ["l", "r", "r", "r", "r"]) +
        f"\n\nWithout a state link, {P7['T5']['state_no_known_at_large']['at_large']} of the {P7['T5']['state_no_known_at_large']['known']} individuals with a custody statement are at large ({pc(P7['T5']['state_no_known_at_large']['at_large'] / P7['T5']['state_no_known_at_large']['known'])}). "
        f"Of the {P7['T5']['E_n']} E individuals, {P7['T5']['state_yes_in_E']} have a state link; of the other {P7['T5']['E_state_no']['n']}, {P7['T5']['E_state_no']['custody_known']} have a custody statement ({P7['T5']['E_state_no']['at_large']} at large) and {P7['T5']['E_state_no']['treaty_yes']} of {P7['T5']['E_state_no']['treaty_known']} with a known residence live in a treaty country.\n\n"
        "**(c) E − O in being at large: other ways of filling the gaps, and leaving out cases or periods**\n\n" +
        md_table(["Condition", "E individuals", "E − O at large [95% interval]"], t21c, ["l", "r", "r"]) +
        "\n\n**(d) The 40 E individuals at large and the 71 E individuals without a custody statement**\n\n" +
        md_table(["Group", "Individuals", "At the charged stage", "With a state link", "US DOJ records only", "US DOJ and another record"], t21d, ["l"] + ["r"] * 5) +
        f"\n\nTwo cases hold {EA['top2_sum']} of the 40 E individuals at large ({EA['top2_events'][0][1]} and {EA['top2_events'][1][1]}); {P7['T5']['E_held']} E individuals are in custody.\n\n"
        "**(e) The 153 individuals with a state link on record, by group**\n\n" +
        md_table(["Group", "Individuals with a state link", "With a custody statement", "At large"], t21e, ["l", "r", "r", "r"]),
        "*Post hoc.* Intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204). In (a) and in the first five rows of (c), all 312 cases of the 649 individuals are redrawn together; in (b) the cases of the 507 covert-only individuals (249 cases) are redrawn together; "
        f"redrawing all 312 cases instead gives {txt649.replace(chr(42), chr(92) + chr(42))}. In the last three rows of (c), all cases of the individuals that remain are redrawn. Not corrected for multiple comparisons. " + STAR_NOTE + DAG_NOTE +
        "(a) 'US DOJ records only' = every record of the individual is a US DOJ record. (c) Custody not stated = the individual's custody is none of arrested, extradited, held abroad or at large; the pairs are written (E, O). "
        "At large is a share of the individuals with a custody statement, except in the four rows that fill the gaps (all individuals). " + STATE_NOTE +
        f"(e) The {V7S['custody_known']} individuals with a state link and a custody statement ({pc(V7S['known_share'])} of the {V7S['n']}) belong to {V7S['known_events']} cases, and the four cases with the most of them hold {V7S['known_top4_sum']}. "
        "Being at large, residence in a treaty country and the state link are largely one fact for E (a foreign defendant with a state link is charged and announced without being in custody), and we count them once. " + T4_AGE)

# ====================================================================== B21 inside R and M (p7 T6)
T6R = P7["T6"]["res"]
G6 = T6R["groups"]
check(T6R["n_units"] == 312 and P7["T6"]["covert_espionage_and_stealer_or_bank_trojan"] == 0, "no covert-only individual has both espionage and stealer or bank_trojan conduct")
check(G6["R_with"]["n_people"] + G6["R_without"]["n_people"] == G6["R"]["n_people"] == GM["R"]["n_people"] == 96 and G6["R_with"]["n_people"] == 37 and G6["R_with"]["n_events"] == 5, "R: 37 with stealer or bank_trojan conduct (5 cases) + 59 without = 96")
check(P7["T6"]["R_with_largest_event_people"] == 24 and P7["T6"]["R_with_events"][0][1] == 24 and P7["T6"]["R_with_without_largest"] == 37 - 24 == 13, "24 of the 37 are in one case; 13 remain without it")
MS = P7["T6"]["M_split_sizes"]
check(MS == {"bank_trojan_only": 29, "stealer_only": 43, "both": 2} and sum(MS.values()) == GM["M"]["n_people"] == 74 and G6["M_bank_only"]["n_people"] == 29 and G6["M_stealer_only"]["n_people"] == 43 and G6["M_bank_only"]["n_events"] == 10 and G6["M_stealer_only"]["n_events"] == 26, "M: 29 + 43 + 2 = 74")
for g in ("R", "M", "O"):
    for key in KIND4:
        check(near(G6[g]["point"][key], GM[g]["point"][key], 1e-12) and G6[g]["den"][key] == GM[g]["den"][key] and all(near(a_, b_, 1e-12) for a_, b_ in zip(G6[g]["ci"][key], GM[g]["ci"][key])), f"R, M and O of this table equal Table 4: {g} {key}")
for key, lab, kind in R4D:
    if kind == "pct":
        dn = G6["R_with"]["den"][key] + G6["R_without"]["den"][key]
        check(dn == GM["R"]["den"][key] and abs((G6["R_with"]["point"][key] * G6["R_with"]["den"][key] + G6["R_without"]["point"][key] * G6["R_without"]["den"][key]) - GM["R"]["point"][key] * dn) < 1e-6, f"R with + R without add up to R: {key}")
for t_, (a_, b_) in (("Rwith_minus_M", ("R_with", "M")), ("Rwithout_minus_M", ("R_without", "M")), ("Rwith_minus_Rwithout", ("R_with", "R_without")), ("Mbank_minus_Mstealer", ("M_bank_only", "M_stealer_only")),
                     ("R_minus_Mbank", ("R", "M_bank_only")), ("R_minus_Mstealer", ("R", "M_stealer_only"))):
    for key in KIND4:
        dd_ = T6R["diffs"][t_][key]
        check(near(G6[a_]["point"][key] - G6[b_]["point"][key], dd_["point"], 1e-9) and dd_["ci"][0] <= dd_["ci"][1], f"B21 difference recomputed from the group values: {t_} {key}")


def b22_block(gkeys, glabs, dkeys, dlabs):
    top_ = [["Individuals (cases)"] + [f"{n_(G6[g]['n_people'])} ({n_(G6[g]['n_events'])})" for g in gkeys]]
    den_ = []
    for key, lab, kind in R4D:
        top_.append([lab] + [cellv(G6[g], key, kind) for g in gkeys])
        den_.append([lab] + [n_(G6[g]["den"][key]) for g in gkeys])
    dif_ = [[lab] + [celld(T6R["diffs"][t], key, kind) for t in dkeys] for key, lab, kind in R4D]
    return (md_table(["Item"] + glabs, top_, ["l"] + ["r"] * len(gkeys)) + "\n\nNumber of individuals for whom the value is known (denominators):\n\n" +
            md_table(["Denominator"] + glabs, den_, ["l"] + ["r"] * len(gkeys)) + "\n\nDifferences:\n\n" + md_table(["Item"] + dlabs, dif_, ["l"] + ["r"] * len(dkeys)))


b22a = b22_block(["R_with", "R_without", "M"], ["R, with stealer or banking trojan conduct on record", "R, without it", "M"], ["Rwith_minus_M", "Rwithout_minus_M", "Rwith_minus_Rwithout"],
                 ["R with − M", "R without − M", "R with − R without"])
b22b = b22_block(["M_bank_only", "M_stealer_only"], ["M, banking trojan only", "M, stealer only"], ["Mbank_minus_Mstealer", "R_minus_Mbank", "R_minus_Mstealer"], ["M banking trojan only − M stealer only", "R − M banking trojan only", "R − M stealer only"])
V5P = P8["V5"]
V5G, V5D = V5P["res"]["groups"], V5P["res"]["diffs"]
check(V5P["res"]["n_units"] == 312 and V5G["bank_only"]["n_people"] == G6["M_bank_only"]["n_people"] == 29 and V5G["stealer_only"]["n_people"] == G6["M_stealer_only"]["n_people"] == 43 and V5G["O"]["n_people"] == 313, "differences from O: group sizes")
for key in KIND4:
    for a_, b_ in (("bank_only", "M_bank_only"), ("stealer_only", "M_stealer_only")):
        check(near(V5G[a_]["point"][key], G6[b_]["point"][key], 1e-12) and V5G[a_]["den"][key] == G6[b_]["den"][key] and all(near(x, y, 1e-12) for x, y in zip(V5G[a_]["ci"][key], G6[b_]["ci"][key])), f"differences from O: group values equal the table above: {a_} {key}")
    check(near(V5G["O"]["point"][key], GM["O"]["point"][key], 1e-12), f"differences from O: O equals Table 4: {key}")
    for t_, a_ in (("bank_minus_O", "bank_only"), ("stealer_minus_O", "stealer_only")):
        dd_ = V5D[t_][key]
        check(near(V5G[a_]["point"][key] - V5G["O"]["point"][key], dd_["point"], 1e-9) and dd_["ci"][0] <= dd_["ci"][1], f"differences from O recomputed: {t_} {key}")
check(V5P["bank_top2_sum"] == sum(c_ for _, c_ in V5P["bank_top2"]) == 17 and len(V5P["bank_top2"]) == 2 and V5G["bank_only"]["n_events"] == V5P["bank_events"] == 10, "banking trojan only: 29 individuals in 10 cases, 17 of them in the two cases with the most")
check(V5P["both"]["n"] == 2 == MS["both"], "M: 2 individuals have both")
b22b += "\n\nDifferences from O:\n\n" + md_table(["Item", "M banking trojan only − O", "M stealer only − O"], [[lab] + [celld(V5D[t_], key, kind) for t_ in ("bank_minus_O", "stealer_minus_O")] for key, lab, kind in R4D], ["l", "r", "r"])
RM = P7["T6"]["R_minus_M_conditions"]
check(RM["detained_only"]["n"]["R"] == P6["S6"]["detained_only"]["n"]["R"] == 30 and RM["until_2020"]["n"]["R"] == P6["S4"]["until_2020"]["n"]["R"] == 18 and RM["from_2021"]["n"]["R"] == P6["S4"]["from_2021"]["n"]["R"] == 78, "R in the three conditions equals the earlier runs")
check(RM["until_2020"]["n"]["M"] + RM["from_2021"]["n"]["M"] == 74 and RM["until_2020"]["n"]["R"] + RM["from_2021"]["n"]["R"] == 96, "periods split R and M exactly")
CONDRM = [("detained_only", "In custody only"), ("until_2020", "First record in 2020 or earlier"), ("from_2021", "First record in 2021 or later")]
t22c = [["Individuals (R / M)"] + [f"{RM[k]['n']['R']} / {RM[k]['n']['M']}" for k, _ in CONDRM]]
for key, lab, kind in R4D:
    row_ = [lab]
    for k, _ in CONDRM:
        dd_ = RM[k]["R_minus_M"][key]
        check(RM[k]["R"]["n_people"] == RM[k]["n"]["R"] and RM[k]["M"]["n_people"] == RM[k]["n"]["M"], f"group sizes of the condition: {k}")
        check(near(RM[k]["R"]["point"][key] - RM[k]["M"]["point"][key], dd_["point"], 1e-9) and dd_["ci"][0] <= dd_["ci"][1], f"R − M in the condition recomputed from the group values: {k} {key}")
        row_.append(dci(dd_["point"], dd_["ci"], kind))
    t22c.append(row_)
AB = P7["T6"]["O_access_broker"]
check(AB["n"] == 26 and near(AB["fsu"], 7 / 13, 1e-12) and near(AB["O_fsu"], GM["O"]["point"]["fsu"], 1e-12), "O: 26 access_broker individuals, FSU 53.8%; O as a whole 19.9%")
check(P7["T6"]["covert_access_broker_without_espionage"]["n"] == 32 and P7["T6"]["covert_access_broker_without_espionage"]["n_in_M"] == 6, "32 covert-only individuals with access_broker conduct and no espionage, 6 of them in M")
t22d = [["O: individuals with access_broker conduct", n_(AB["n"]), pc(AB["fsu"])], ["O as a whole", n_(GM["O"]["n_people"]), pc(GM["O"]["point"]["fsu"])]]
section("Table B21. Inside R and M (post hoc)",
        "**(a) R split by stealer or banking trojan conduct on the individual's own record, and M**\n\n" + b22a +
        "\n\n**(b) M split into banking trojan only and stealer only**\n\n" + b22b +
        "\n\n**(c) R − M under three conditions**\n\n" + md_table(["Item"] + [l for _, l in CONDRM], t22c, ["l", "r", "r", "r"]) +
        "\n\n**(d) Access brokers in O**\n\n" + md_table(["Group", "Individuals", "FSU nationality or residence (point estimate)"], t22d, ["l", "r", "r"]),
        "*Post hoc.* Intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204). In (a) and (b) all 312 cases of the 649 individuals are redrawn together; in (c) all cases of the individuals that remain in the condition are redrawn together. Not corrected for multiple comparisons. "
        + STAR_NOTE + DAG_NOTE + "(a) The 37 R individuals with stealer or banking trojan conduct on their own record belong to 5 cases, and 24 of them to one case (13 remain without it); the other 59 R individuals have no such conduct. "
        "R and M are the groups of Table 4. (b) Of the 74 M individuals, 29 have banking trojan conduct only, 43 have stealer conduct only and 2 have both; the 2 are in M but in neither column of (b). "
        f"The 29 individuals with banking trojan conduct only belong to {V5G['bank_only']['n_events']} cases, and the two cases with the most of them hold {V5P['bank_top2_sum']}. The intervals of the differences from O redraw all 312 cases together. "
        "(c) The difference R − M of Table 4a, redone for individuals in custody only (arrested, extradited or held abroad) and for the two periods of first record. "
        "(d) Point estimates only; no interval. Of the covert-only individuals without espionage conduct, 32 have access_broker conduct (6 of them in M); their FSU share is "
        f"{pc(P7['T6']['covert_access_broker_without_espionage']['fsu'])}. " + T4_AGE)

# ====================================================================== write
out = ["# Master tables (generated; do not edit by hand)\n",
       "Terms: individuals; dual-type = both overt and covert conduct on record; overlap share; pre-specified / specified before tabulation / post hoc; scoring thresholds. "
       "'pt' = percentage points. Case = connected component of individuals named in the same record.\n"]
_i3b = next(i for i, x in enumerate(SECTIONS) if x.startswith("### Table 3b."))
_i3 = next(i for i, x in enumerate(SECTIONS) if x.startswith("### Table 3."))
SECTIONS.insert(_i3 + 1, SECTIONS.pop(_i3b))
POSTHOC_IV.insert(next(i for i, (t, _) in enumerate(POSTHOC_IV) if t == "Table 3") + 1, POSTHOC_IV.pop(next(i for i, (t, _) in enumerate(POSTHOC_IV) if t == "Table 3b")))
out += SECTIONS
txt = "\n".join(out)
if "§" not in txt.replace(SEC_NOTE, ""):
    txt = txt.replace(SEC_NOTE, "")  # the marker is not used in any table of this build
for a_, b_ in (("Resides in a country with a US extradition treaty", "Resides in a treaty country (US extradition treaty)"),
               ("Country of residence (extradition-treaty status)", "Country of residence (treaty-country status)"), ("bundles", "batches"), ("bundle", "batch")):
    txt = txt.replace(a_, b_)
for bad in ("crossover", "Crossover", "persons", "Persons", "preregistered", "Preregistered", "preregistration", "p4.json", "p5.json", "p6.json", "p7.json", "pending", "first-version", "First-version", ".json", "p4.py", "p6.py", "asserted",
            "freez", "frozen", "bundle", "scoring line", "Scoring line", "bounds", "secured", "lies between", "by definition", "p7"):
    check(bad not in txt, f"forbidden word absent: {bad}")
check(re.search(r"\bp[1-8]\b", txt) is None, "no p1-p8 file labels in the output")
check(re.search(r"\bV[1-9]\b", txt) is None, "no V1-V9 section labels in the output")
check(re.search(r"\bT(?:[1-9]|10)\b", txt) is None, "no T1-T10 section labels in the output")
check(re.search(r"\bE\d{4}\b", txt) is None, "no case identifiers in the output")
check(re.search(r"\b[2-4]\d{4}\b", txt) is None, "no record identifiers in the output")
open(OUT, "w", encoding="utf-8").write(txt)
_iv_total = sum(n for _, n in POSTHOC_IV)
pend = [t for t in ("not yet available", "TODO") if t in txt]
print(f"OK: {n_assert} assertions in make_tables2.py (+ {NS['n_assert']} inherited from the first-version script); wrote tables2.md; markers used: {sorted(USED)}; contains: {pend}")
print(f"POST HOC INTERVALS: {_iv_total} bracketed intervals [lo, hi] in the bodies of {len(POSTHOC_IV)} tables labelled post hoc (title contains 'post hoc' or note starts with '*Post hoc'); "
      "counted by pattern in the table bodies, notes excluded; Table 5a and Table B4 (mixed labels) are not included"
      + ("; Table B14 and the attribute rows of Table 8 are not yet available and not counted" if not P5_OK else ("; Table B14 is counted from a partial preview" if not P5_FULL else ""))
      + ". Per table: " + ", ".join(f"{t.replace('Table ', '')} {n}" for t, n in POSTHOC_IV))
