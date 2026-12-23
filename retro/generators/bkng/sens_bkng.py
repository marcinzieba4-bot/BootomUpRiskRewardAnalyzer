#!/usr/bin/env python3
"""How far each BKNG 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bkng/sens_bkng.py <scratch-out> [i/n]      # i/n: every n-th variant, so that parts can run side by side

The figures the variants restore are the filings' own: FY2003-FY2005 from the FY2005 and FY2006 10-Ks, the pro forma EPS and ranges from
the releases.
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_bkng as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("BKNG"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()
# FY2003-FY2005 as the FY2005 and FY2006 10-Ks print them
EARLY = {"eps_normalized": {"2003": 0.27, "2004": 0.76, "2005": 4.21},
         "revenue_usd_b": {"2003": 0.863661, "2004": 0.914372, "2005": 0.96266},
         "diluted_shares_m": {"2003": 39.009, "2004": 42.327, "2005": 46.436}}


def classify_all(facts, engine, tag):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
        mp = os.path.join(out, d, "model.py")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(mp, run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


def diff(a, b):
    mv = {}
    for d in dates:
        if a[d][0] != b[d][0]:
            k = f"{a[d][0]}->{b[d][0]}"
            mv[k] = mv.get(k, 0) + 1
    ch = [d for d in dates if a[d][0] != b[d][0]]
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_bkng.json"), "w"), indent=0)
V = {}
# variants 1 and 2 open the window on 2003-01-01, before the reverse split of 2003-06-16: every per-share figure they add comes from a
# 10-K published after it, so the builder's check of the window's start does not apply to them
_basis = B.check_basis
B.check_basis = lambda f, d: None if f["history_vintages"][0]["pe_window_start"] == "2003-01-01" else _basis(f, d)
# 1. FY2005 kept at GAAP $4.21 (no mirror-test exclusion): the latest loss year (2002) takes the years before it
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k, add in EARLY.items():
        v[k] = {**add, **v[k]}
    v["pe_window_start"] = "2003-01-01"
V["FY2005 kept at GAAP $4.21: history and window from FY2003"] = (f, engine0)
# 2. FY2005 a gap only (FY2003-FY2004 kept, FY2005's days out of the window)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k, add in EARLY.items():
        v[k] = {**({y: x for y, x in add.items() if y != "2005"} if k == "eps_normalized" else add), **v[k]}
    v["eps_excluded"] = {"2005": "a gap"}
    v["pe_window_start"] = "2003-01-01"
V["FY2005 a gap only: FY2003-FY2004 kept"] = (f, engine0)
# 3. no EPS guide: the last full year's EPS stands
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("eps_guide", None)
V["no EPS guide used: the last full year's EPS"] = (f, engine0)


def add_guide(f, doc, fy, lo, hi):
    g0 = next(g for g in f["guides"] if g["doc"] == doc)
    f["guides"].append({"fy": fy, "published": g0["published"], "source": g0["source"], "doc": doc, "eps_guide": [lo, hi],
                        "eps_guide_note": "variant", "eps_quote": "variant"})
    f["guides"].sort(key=lambda g: g["published"])


# 4. a Q3 release's nine months plus its fourth-quarter GAAP range, instead of the fiscal-year range it no longer states
f = copy.deepcopy(facts0)
add_guide(f, "Q3 2007 release", 2007, 2.79 + 0.51, 2.79 + 0.59)
add_guide(f, "Q3 2008 release", 2008, 3.25 + 0.55, 3.25 + 0.65)
V["Q3 releases: nine months + the Q4 range instead of the standing range"] = (f, engine0)
# 5. the FY2007 range dropped (overtaken by the nine months' EPS): FY06's $1.68 on the January 2008 dates
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (g.get("eps_guide") and g["fy"] == 2007)]
V["the FY2007 range dropped: FY06's $1.68 to 2008-02-08"] = (f, engine0)
# 6. BASE on the latest quarter's revenue growth instead of the next-quarter guide
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not g.get("quarter")]
V["BASE on the latest quarter's revenue growth (no next-quarter guide)"] = (f, engine0)
# 7. the company's pro forma EPS (without stock-based compensation, amortization and non-cash taxes) in history and guides
f = copy.deepcopy(facts0)
PF = {"2006": 2.03, "2007": 4.04, "2008": 5.96}
for v in f["history_vintages"]:
    v["eps_normalized"] = {y: PF[y] for y in v["eps_normalized"]}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps_normalized"] = PF[str(p["fy_actual"]["fy"])]
PG = iter([[3.50, 3.65], [4.80, 5.10], [5.25, 5.65], [5.50, 5.85]])
for g in f["guides"]:
    if g.get("eps_guide"):
        g["eps_guide"] = next(PG)
V["the company's pro forma EPS instead of GAAP"] = (f, engine0)
# 8. FY08 less the convertible-note accounting's $15.5M net of tax ($0.32 a share, derived: the numerator only) from the Q1 2009 release
f = copy.deepcopy(facts0)
v8 = copy.deepcopy(f["history_vintages"][-1])
q1 = next(p for p in f["prints"] if p["quarter"] == "Q1 2009")
v8.update(published=q1["published"], sources=v8["sources"] + [q1["source"]])
v8["eps_normalized"] = {"2006": round(1.68 - 3.2 / 44.722, 2), "2007": round(3.42 - 16.6 / 45.504, 2), "2008": round(3.98 - 15.5 / 48.671, 2)}
f["history_vintages"].append(v8)
V["FY06-FY08 EPS less the FSP APB 14-1 interest (derived) from 2009-05-13"] = (f, engine0)
# 9./10. every data signal at its BEAR or XBULL value
KEYS = ["bookings_pct", "nights_pct", "gross_margin_bp", "adv_gap", "op_margin_bp"]
for lab, vals in (("BEAR", (-52.0, 22.0, -550.0, 18.0, -510.0)), ("XBULL", (52.0, 240.0, 1560.0, -167.0, 19410.0))):
    e = engine0
    for key, val in zip(KEYS, vals):
        old = f'float(LATEST["{key}"])'
        assert e.count(old) == 1, old
        e = e.replace(old, str(val))
    V[f"every data signal at its {lab} value"] = (facts0, e)
part = sys.argv[2] if len(sys.argv) > 2 else "1/1"
k, n = map(int, part.split("/"))
for i, (name, (f, e)) in enumerate(V.items()):
    if i % n == k - 1:
        c, t, mv, span = diff(base, classify_all(f, e, f"v{i}"))
        print(f"{name}: {c} classes {mv}, {t} tiers" + (f", {span[0]} to {span[1]}" if span else ""), flush=True)
