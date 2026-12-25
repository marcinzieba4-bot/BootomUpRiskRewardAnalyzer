#!/usr/bin/env python3
"""How far each BNY 2010-2013 judgement call moves the classes: rebuild the dates with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bny/sens_bny_2010.py <scratch-out>

The encodings tried are BNY's own (retro/README.md, "BNY 2010-2013"); copy the pattern, not the cases, for another ticker.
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
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
        a = p.get("fy_actual")
        if a and str(a["fy"]) in new:
            a.update(eps_normalized=new[str(a["fy"])], excluded_note="SENS")
    return f


GAAP = {"2003": 1.36, "2006": 2.04, "2007": 2.35, "2008": 1.21}


def edit(qs, **kw):
    """Some prints' fields changed, their restatements' too."""
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        if p["quarter"] in qs:
            for x in [p] + p.get("restated", []):
                x.update(kw)
    return f


def later_only(new, first):
    """EPS replaced only in the vintages published from `first` on (the FY2009 10-K: 2010-03-01)."""
    f = with_eps(new)
    for i, v in enumerate(f["history_vintages"]):
        if v["published"] < first:
            f["history_vintages"][i] = copy.deepcopy(facts0["history_vintages"][i])
    return f


variants = {}
variants["2006-2008 at the GAAP figures the later 10-Ks reprint (2.04, 2.35, 1.21), from the FY2009 10-K"] = (later_only({k: v for k, v in GAAP.items() if k != "2003"}, "2010-03-01"), engine0, True)
variants["GAAP in every year (2003, 2006-2008), every vintage"] = (with_eps(GAAP), engine0, True)
variants["FY2008 at the Q4 2008 release's $2.38"] = (with_eps({"2008": 2.38}), engine0, True)
variants["FY2008 excluded too (FY07's $2.64 stands in 2010)"] = (with_eps({"2008": None}), engine0, True)
SHR = 1178.907
for lab, e in (("the release's net income without one-offs and securities losses, less amortization ((2,540 - 265)M / 1,178.9M shares)", round((2540 - 265) / SHR, 2)),):
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if "2009" in v["eps_excluded"]:
            v["eps_excluded"] = {}
            v["eps_normalized"]["2009"] = e
    for p in f["prints"]:
        if (p.get("fy_actual") or {}).get("fy") == 2009:
            p["fy_actual"]["eps_normalized"] = e
    variants[f"FY2009 kept at ${e}, {lab}: no filing prints it"] = (f, engine0, True)
Q3 = ("Q3 2010",)
variants["Q3 2010: BASE on the third quarter's revenue without securities losses, as the release prints it (+3.1%)"] = (edit(Q3, ytd_sales_pct=round((3429 / 3326 - 1) * 100, 1)), engine0, False)
variants["Q3 2010: BASE on the nine months' revenue without securities losses (+3.2%)"] = (edit(Q3, ytd_sales_pct=round((10053 / 9737 - 1) * 100, 1)), engine0, False)
variants["Q3 2010: BASE growth 0%"] = (edit(Q3, ytd_sales_pct=0.0), engine0, False)
variants["Q3 2010: BASE on Q2 2010's +13.6%"] = (edit(Q3, ytd_sales_pct=13.6), engine0, False)
g = round((3304 / 4105 - 1) * 100, 1)
variants[f"Q4 2009 to Q2 2010 on revenue without securities gains and losses ({g}%, +4.4%, +3.1%)"] = (edit(("Q4 2009",), sales_pct=g), engine0, False)
for q, x in (("Q1 2010", round((3348 / 3206 - 1) * 100, 1)), ("Q2 2010", round((3312 / 3213 - 1) * 100, 1))):
    for p in variants[list(variants)[-1]][0]["prints"]:
        if p["quarter"] == q:
            for y in [p] + p.get("restated", []):
                y["sales_pct"] = x
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p.pop("restated", None)
variants["Q1 2010 as the release printed it, its 10-Q's restatement ignored"] = (f, engine0, True)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] = 1000.0
variants["no share-count term in BASE (the 2007 merger's shares not read as dilution)"] = (f, engine0, True)
f = copy.deepcopy(facts0)
FEES = {"Q1 2011": (1694, 1331), "Q2 2011": (1764, 1392), "Q3 2011": (1794, 1618), "Q4 2011": (1584, 1730), "Q1 2012": (1633, 1694), "Q2 2012": (1668, 1764),
        "Q3 2012": (1678, 1794), "Q4 2012": (1595, 1584), "Q1 2013": (1651, 1633), "Q2 2013": (1742, 1668), "Q3 2013": (1738, 1678)}
for p in f["prints"]:
    if p["quarter"] in FEES:
        n, o = FEES[p["quarter"]]
        p["fee_pct"] = round((n / o - 1) * 100, 1)
variants["from Q1 2011 the releases' total of investment services fees, treasury services in, for the fee signal"] = (f, engine0, False)
f = copy.deepcopy(facts0)
ACQ = {"Q3 2010": None, "Q4 2010": (3751 - 253, 3301), "Q1 2011": (3646 - 270, 3359)}
for p in f["prints"]:
    if ACQ.get(p["quarter"]):
        n, o = ACQ[p["quarter"]]
        p["sales_pct"] = round((n / o - 1) * 100, 1)
variants["the acquisitions' revenue ($253M, $270M) out of Q4 2010 and Q1 2011"] = (f, engine0, False)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"].pop("restates_revenue", None)
variants["the year before's revenue as its 10-K prints it until the next 10-K"] = (f, engine0, True)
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
