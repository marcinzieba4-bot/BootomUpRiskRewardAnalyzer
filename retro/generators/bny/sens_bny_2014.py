#!/usr/bin/env python3
"""How far each BNY 2014-2017 judgement call moves the classes: rebuild the dates with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bny/sens_bny_2014.py <scratch-out>

The encodings tried are BNY's own (retro/README.md, "BNY 2014-2017"); copy the pattern, not the cases, for another ticker.
"""
import contextlib
import copy
import io
import json
import multiprocessing
import os
import runpy
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_bny as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("BNY"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()
CHECK0 = B.check_print


def classify_all(facts, engine, tag, check=True):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    B.check_print = CHECK0 if check else (lambda p, as_of=None: None)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    B.check_print = CHECK0
    return res


def diff(a, b):
    cls = sum(a[d][0] != b[d][0] for d in dates)
    tier = sum(a[d][1] != b[d][1] for d in dates)
    moves = {}
    for d in dates:
        if a[d][0] != b[d][0]:
            k = f"{a[d][0]}->{b[d][0]}"
            moves[k] = moves.get(k, 0) + 1
    return cls, tier, moves


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)

def with_eps(new):
    """The facts with some years' EPS replaced in every vintage that holds them (None: the year excluded, its days out of the window)."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y, e in new.items():
            if y in v["eps_normalized"]:
                if e is None:
                    v["eps_normalized"].pop(y)
                    v["eps_excluded"] = {**v["eps_excluded"], y: "SENS"}
                else:
                    v["eps_normalized"][y] = e
    for p in f["prints"]:
        for a in [x["fy_actual"] for x in [p] + p.get("restated", []) if x.get("fy_actual") and str(x["fy_actual"]["fy"]) in new]:
            a.update(eps_normalized=new[str(a["fy"])], excluded_note="SENS")
    return f


def edit(new, f=None):
    """Some prints' revenue growth replaced, their restatements' too."""
    f = f or copy.deepcopy(facts0)
    for p in f["prints"]:
        if p["quarter"] in new:
            for x in [p] + p.get("restated", []):
                x["sales_pct"] = new[p["quarter"]]
    return f


OLD = {"2003": 1.36, "2006": 2.04, "2007": 2.35, "2008": 1.21}
variants = {}
f = with_eps({"2013": 1.73, "2014": 2.15, "2015": 2.71, "2016": 3.15})
for v in f["history_vintages"]:
    if v["fy_label"] == "FY13":
        v["eps_normalized"]["2013"] = 1.74
for p in f["prints"]:
    if p["quarter"] == "Q4 2013":
        p["fy_actual"]["eps_normalized"] = 1.74
    if p["quarter"] == "Q4 2014":
        p["fy_actual"]["eps_normalized"] = 2.67        # its restatement has 2.15
variants["GAAP from FY2013 on (1.74 then 1.73, 2.67 then 2.15, 2.71, 3.15)"] = (f, engine0, True)
variants["GAAP in every year, 2003 and 2006-2008 too"] = ({**copy.deepcopy(f)}, engine0, True)
for v in variants[list(variants)[-1]][0]["history_vintages"]:
    v["eps_normalized"].update({y: e for y, e in OLD.items() if y in v["eps_normalized"]})
variants["2003 and 2006-2008 at GAAP (1.36, 2.04, 2.35, 1.21), 2013-2016 as built"] = (with_eps(OLD), engine0, True)
variants["FY2013 at the $2.28 of the Q4 2014 release from the start"] = (with_eps({"2013": 2.28}), engine0, True)
variants["FY2008 at the Q4 2008 release's $2.38"] = (with_eps({"2008": 2.38}), engine0, True)
variants["FY2008 excluded too"] = (with_eps({"2008": None}), engine0, True)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2009" in v["eps_excluded"]:
        v["eps_excluded"] = {}
        v["eps_normalized"]["2009"] = 1.93
for p in f["prints"]:
    if (p.get("fy_actual") or {}).get("fy") == 2009:
        p["fy_actual"]["eps_normalized"] = 1.93
variants["FY2009 kept at $1.93 (the 2010-2013 section's own computation; no filing prints it)"] = (f, engine0, True)
A14, A15 = round((3752 / 3775 - 1) * 100, 1), round((3795 / 3752 - 1) * 100, 1)       # the releases' revenue without the gains
variants[f"Q3 2014 on revenue without the two gains ({A14:+.1f}%)"] = (edit({"Q3 2014": A14}), engine0, False)
variants[f"Q3 2015 on revenue without the year-ago gains ({A15:+.1f}%)"] = (edit({"Q3 2015": A15}), engine0, False)
late = [p["quarter"] for p in facts0["prints"] if p["published"] >= "2015-04-14"]
for lab, g in (("Flat", 4.0), ("Normalizing", 7.0)):
    variants[f"revenue growth at the middle of the 2015-2017 goals, '{lab}' case ({g:.0f}%), from the Q1 2015 print"] = (edit({q: g for q in late}), engine0, False)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2014":
        p.pop("restated")
variants["Q4 2014 as first released, the adjustment of 2015-02-17 ignored until the 10-K"] = (f, engine0, True)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] = 1000.0
        for x in p.get("restated", []):
            x["fy_actual"]["diluted_shares_m"] = 1000.0
variants["no share-count term in BASE (the 2007 merger's shares not read as dilution)"] = (f, engine0, True)
f = copy.deepcopy(facts0)
FEES = {"Q4 2013": (1682, 1595), "Q1 2014": (1699, 1651), "Q2 2014": (1720, 1742), "Q3 2014": (1819, 1738), "Q4 2014": (1704, 1682), "Q1 2015": (1751, 1699),
        "Q2 2015": (1785, 1720), "Q3 2015": (1852, 1819), "Q4 2015": (1707, 1704), "Q1 2016": (1765, 1751), "Q2 2016": (1792, 1785), "Q3 2016": (1890, 1852),
        "Q4 2016": (1774, 1707), "Q1 2017": (1829, 1765), "Q2 2017": (1860, 1792), "Q3 2017": (1917, 1890)}
for p in f["prints"]:
    if p["quarter"] in FEES:
        n, o = FEES[p["quarter"]]
        for x in [p] + p.get("restated", []):
            x["fee_pct"] = round((n / o - 1) * 100, 1)
variants["the releases' total of investment services fees, treasury services in, for the fee signal"] = (f, engine0, False)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p.get("fy_actual"):
        for x in [p] + p.get("restated", []):
            x["fy_actual"].pop("restates_revenue", None)
variants["FY2013 revenue as its 10-K prints it until the FY2014 10-K"] = (f, engine0, True)
for lab in ("BEAR", "XBULL"):
    e = engine0
    s0, s1 = e.index("SIGNALS = ["), e.index("WEIGHTS = [")
    new = e[s0:s1]
    j = {"BEAR": 0, "XBULL": 3}[lab]
    vals = [str(float(B.ENGINE_THRESHOLDS[k][j])) for k in ("revenue", "custody", "expense_gap", "fee", "pretax_margin")]
    keys = [f'_val("{k}")' for k in ("sales_pct", "custody_pct", "expense_gap_pp", "fee_pct")] + [
        'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _val("pretax_margin_bp")']
    for key, val in zip(keys, vals):
        assert new.count(key) == 1, key
        new = new.replace(key, val)
    variants[f"every data signal at its {lab} value"] = (facts0, e[:s0] + new + e[s1:], True)


def run(kv):
    i, (lab, (f, e, chk)) = kv
    return lab, diff(base, classify_all(f, e, f"v{i}", chk))


if __name__ == "__main__":
    with multiprocessing.Pool(4) as pool:
        for lab, (c, t, m) in pool.imap(run, enumerate(variants.items())):
            print(f"{lab}: {c} classes {m}, {t} tiers")
