#!/usr/bin/env python3
"""How far each BNY 2018-2021 judgement call moves the classes: rebuild the dates with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bny/sens_bny_2018.py <scratch-out>

The encodings tried are BNY's own (retro/README.md, "BNY 2018-2021"); copy the pattern, not the cases, for another ticker.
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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


variants = {}
E17 = {"2013": 1.73, "2014": 2.15, "2015": 2.71, "2016": 3.15, "2017": 3.72, "2018": 4.04, "2019": 4.51, "2020": 3.83}
variants["GAAP from FY2013 on"] = (with_eps(E17), engine0, True)
variants["GAAP from FY2013 on, 2007 and 2008 too"] = (with_eps({**E17, "2007": 2.35, "2008": 1.21}), engine0, True)
variants["GAAP from FY2017 on alone (3.72, 4.04, 4.51, 3.83)"] = (with_eps({y: E17[y] for y in ("2017", "2018", "2019", "2020")}), engine0, True)
variants["GAAP once a 10-K prints the year (the release's own figure only until its 10-K), FY2017 as built"] = (copy.deepcopy(facts0), engine0, True)
for v in variants[list(variants)[-1]][0]["history_vintages"]:
    v["eps_normalized"].update({y: E17[y] for y in ("2018", "2019", "2020") if y in v["eps_normalized"]})
variants["FY2017 at $3.57 from its Q4 release on"] = (with_eps({"2017": 3.57}), engine0, True)
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if not v.get("tenk_published")]
variants["FY2017 at GAAP's $3.72 until the FY2018 10-K (the investor day's figure not taken)"] = (f, engine0, True)
f = with_eps({"2017": 3.72})
variants["FY2017 at GAAP's $3.72 on every date"] = (f, engine0, True)
variants["FY2008 at the Q4 2008 release's $2.38"] = (with_eps({"2008": 2.38}), engine0, True)
variants["FY2008 excluded too"] = (with_eps({"2008": None}), engine0, True)
variants["FY2009 kept at $1.93 (the 2010-2013 section's own computation; no filing prints it)"] = (copy.deepcopy(facts0), engine0, True)
for v in variants[list(variants)[-1]][0]["history_vintages"]:
    if "2009" in v["eps_excluded"]:
        v["eps_excluded"] = {}
        v["eps_normalized"]["2009"] = 1.93
g = lambda a, b: round((b / a - 1) * 100, 1)
X = {"Q4 2017": g(3790, 4048), "Q4 2018": g(4048, 4007), "Q4 2019": g(4007, 3988), "Q4 2020": g(3988, 3904)}      # the releases' revenue without notable items
for q, x in X.items():
    variants[f"{q} on revenue without the notable items ({x:+.1f}%)"] = (edit({q: x}), engine0, False)
variants["the four Q4 prints on revenue without the notable items"] = (edit(X), engine0, False)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2019-01-16" and p["published"] < "2020-01-16":
        p["sales_pct"] = 4.5
variants["2019 on the investor day's profile: revenue growth 'slightly up vs. 2017' read as 4.5%, no margin step"] = (f, engine0, False)
f2 = copy.deepcopy(facts0)
for p in f2["prints"]:
    if p["published"] >= "2019-01-16" and p["published"] < "2020-01-16":
        p["sales_pct"] = round(((1.045) * (1 + 0.875 / 31.67) - 1) * 100, 1)      # the margin step as growth: 87.5bp on the 2018 margin of 31.67%
variants["the same with its margin step of 75-100bp"] = (f2, engine0, False)
late = {p["quarter"]: 0.0 for p in facts0["prints"] if p["published"] >= "2021-01-20"}
variants["2021 on flat revenue (the outlook slide's words read as 0%)"] = (edit(late), engine0, False)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] = 1000.0
        for x in p.get("restated", []):
            x["fy_actual"]["diluted_shares_m"] = 1000.0
variants["no share-count term in BASE (repurchases not read as growth)"] = (f, engine0, True)
f = copy.deepcopy(facts0)
FEES = {"Q4 2017": (1864, 1774), "Q1 2018": (1980, 1829), "Q2 2018": (1955, 1860), "Q3 2018": (1964, 1917), "Q4 2018": (1940, 1864), "Q1 2019": (1903, 1990),
        "Q2 2019": (1982, 1964), "Q3 2019": (2035, 1974), "Q4 2019": (1980, 1949), "Q1 2020": (2041, 1903), "Q2 2020": (2025, 1982), "Q3 2020": (2012, 2035),
        "Q4 2020": (1969, 1980), "Q1 2021": (2056, 2041), "Q2 2021": (2076, 2025), "Q3 2021": (2091, 2012)}
for p in f["prints"]:
    if p["quarter"] in FEES:
        n, o = FEES[p["quarter"]]
        p["fee_pct"] = round((n / o - 1) * 100, 1)
variants["the releases' total of investment services fees, treasury services in, for the fee signal"] = (f, engine0, False)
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
