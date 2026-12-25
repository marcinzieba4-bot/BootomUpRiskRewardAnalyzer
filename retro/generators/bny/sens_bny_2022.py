#!/usr/bin/env python3
"""How far each BNY 2022-2026 judgement call moves the classes: rebuild the dates with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bny/sens_bny_2022.py <scratch-out>

The encodings tried are BNY's own (retro/README.md, "BNY 2022-2026"); copy the pattern, not the cases, for another ticker.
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
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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
E = {"2013": 1.73, "2014": 2.15, "2015": 2.71, "2016": 3.15, "2017": 3.72, "2018": 4.04, "2019": 4.51, "2020": 3.83, "2021": 4.14, "2022": 2.90, "2023": 3.89, "2024": 5.80,
     "2025": 7.40}
variants["GAAP from FY2013 on"] = (with_eps(E), engine0, True)
variants["GAAP for FY2022-FY2025 alone (2.90, 3.89, 5.80, 7.40)"] = (with_eps({y: E[y] for y in ("2022", "2023", "2024", "2025")}), engine0, True)
variants["FY2022 alone at GAAP's $2.90"] = (with_eps({"2022": 2.90}), engine0, True)
variants["FY2022 excluded as distorted"] = (with_eps({"2022": None}), engine0, True)
variants["FY2023 alone at GAAP ($3.89)"] = (with_eps({"2023": 3.89}), engine0, True)
variants["FY2021 at $4.24 from its Q4 release on"] = (with_eps({"2021": 4.24}), engine0, True)
variants["FY2021 at GAAP's $4.14 on every date"] = (with_eps({"2021": 4.14}), engine0, True)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:            # the same release's figure for the year before, taken from its own day
    if v["published"] == "2022-02-25":
        nv = copy.deepcopy(v)
        nv.update(published="2023-01-13", tenk_published="2022-02-25")
        nv["eps_normalized"]["2021"] = 4.24
f["history_vintages"] = sorted(f["history_vintages"] + [nv], key=lambda v: v["published"])
variants["FY2021 at $4.24 from the Q4 2022 release, not the 10-K"] = (f, engine0, True)
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2024-03-26"]
for p in f["prints"]:
    if p["quarter"] == "Q4 2023":
        p["restated"] = p["restated"][:1]
variants["the revised supplement of 2024-03-26 ignored"] = (f, engine0, True)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p.pop("restated", None) if p["quarter"] == "Q4 2023" else None
variants["Q4 2023 as first reported to the next release"] = (f, engine0, True)
f = copy.deepcopy(facts0)
f["guides"] = []
variants["2026 without its revenue guide: the latest quarter's growth (the UNP rule)"] = (f, engine0, True)
g = lambda a, b: round((b / a - 1) * 100, 1)
C22 = g(12977 + 2618 + 336, 12977 * 1.07 + 2618 * 1.10 + 336)          # the outlook's two components, investment and other revenue flat
variants[f"2022 on the outlook's components summed ({C22:+.1f}%)"] = (edit({q: C22 for q in ("Q4 2021", "Q1 2022", "Q2 2022", "Q3 2022")}), engine0, False)
C24 = g(12872 + 4345 + 285, 12872 + 4345 * 0.90 + 285)                # net interest revenue down 10%, all else flat
variants[f"2024 on the outlook's one component, all else flat ({C24:+.1f}%)"] = (edit({q: C24 for q in ("Q4 2023", "Q1 2024", "Q2 2024", "Q3 2024")}), engine0, False)
X = {"Q1 2022": g(3921, 4014), "Q4 2022": g(4015, 4378), "Q4 2023": g(4378, 4461), "Q4 2024": 8.0, "Q1 2023": g(4014, 4363), "Q1 2025": 5.0}     # the releases' revenue without notable items
for q, x in X.items():
    variants[f"{q} on revenue without the notable items ({x:+.1f}%)"] = (edit({q: x}), engine0, False)
variants["those six prints together"] = (edit(X), engine0, False)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q3 2022":            # without the goodwill impairment of $680 million
        p["pretax_margin_bp"] = round(((630 + 680) / 4279 - 1162 / 4035) * 10000, 1)
        p["expense_gap_pp"] = round(((3679 - 680) / 2918 - 4279 / 4035) * 100, 1)
    if p["quarter"] == "Q3 2023":
        p["pretax_margin_bp"] = round((1282 / 4374 - (630 + 680) / 4279) * 10000, 1)
        p["expense_gap_pp"] = round((3089 / (3679 - 680) - 4374 / 4279) * 100, 1)
variants["the goodwill impairment out of the margin and expense signals (Q3 2022, Q3 2023)"] = (f, engine0, False)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] = 1000.0
        for x in p.get("restated", []):
            if x.get("fy_actual"):
                x["fy_actual"]["diluted_shares_m"] = 1000.0
variants["no share-count term in BASE (repurchases not read as growth)"] = (f, engine0, True)
for lab, val in (("BASE (no value)", None), ("BEAR", -8.0), ("XBULL", 33.0)):
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        if p["published"] >= "2022-01-01":
            p["fee_pct"] = 6.0 if val is None else val - (1 if val < 0 else 0)
    variants[f"the fee signal at {lab} on every print of the range"] = (f, engine0, False)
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
