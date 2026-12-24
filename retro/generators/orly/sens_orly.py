#!/usr/bin/env python3
"""ORLY sensitivities, 2008-2009 (retro/README.md, "ORLY"): rebuild the 105 dates with one encoding changed, classify them offline and count the
classes and tiers that move. No outcome is read. The variants use figures of the sheet or, where named, of a filing public on the date.

    python3 retro/generators/orly/sens_orly.py <scratch folder>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_orly as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ORLY"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(*subs):
    """A copy of build_orly with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in subs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_orly_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engine, out)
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
json.dump(base, open(os.path.join(OUT, "main_orly.json"), "w"), indent=0)
V = {}


def facts(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def setsales(p, g):
    """another measure of sales growth for one print: BASE, the growth signal and the inventory gap follow (check_print is told the same)"""
    p["sales_pct"] = g
    p["inventory_gap_pp"] = round(p["inventory_pct"] - g, 1)


SP = "sp = round((r[\"sales_k\"] / r[\"sales_prior_k\"] - 1) * 100, 1)"
FREE = (SP, "sp = p[\"sales_pct\"]")
MERGED = ("Q3 FY08", "Q4 FY08", "Q1 FY09", "Q2 FY09", "Q3 FY09")


# 1. growth without the acquisition: comparable store sales in the quarters CSK is in and the year-ago quarter is not (or in part)
def on_comps(f):
    for p in f["prints"]:
        if p["quarter"] in MERGED:
            setsales(p, p["comps_pct"])


V["comparable store sales as the growth of the five quarters CSK swells"] = (facts(on_comps), engine0, FREE)


# 2. the Q3 2008 10-Q's pro forma growth (sales 1,136,603 against 1,129,311, as if CSK had been owned in both quarters) for Q3 FY08, then comparable sales
def pro_forma(f):
    on_comps(f)
    setsales(next(p for p in f["prints"] if p["quarter"] == "Q3 FY08"), 0.6)


V["pro forma growth (+0.6%) for Q3 FY08, comparable store sales after it"] = (facts(pro_forma), engine0, FREE)


# 3. comparable store sales as the growth of every quarter
def all_comps(f):
    for p in f["prints"]:
        setsales(p, p["comps_pct"])


V["comparable store sales as the growth of every quarter"] = (facts(all_comps), engine0, FREE)


# 4./5. EPS as reported
def gaap_history(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_gaap"])
    for p in f["prints"]:
        if p.get("fy_actual"):
            p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_gaap"]


def gaap_guides(f, years=(2008, 2009)):
    for g in f["guides"]:
        if "eps_guide_gaap" in g and g["fy"] in years:
            g["eps_guide"] = g["eps_guide_gaap"]


V["EPS as reported throughout (2004, 2005, 2008 and the guides)"] = (facts(lambda f: (gaap_history(f), gaap_guides(f))), engine0, None)
V["the 2009 guides as reported: the trade-name amortization read as recurring"] = (facts(lambda f: gaap_guides(f, (2009,))), engine0, None)


# 6. no EPS guide: the last full year's figure stands
def no_guides(f):
    f["guides"] = [g for g in f["guides"] if "eps_guide" not in g]


V["no EPS guide used, the last full year's figure standing"] = (facts(no_guides), engine0, None)


# 7. each release from the trading day after the evening it was announced for ("after 5:30 p.m. Central"), not from its 8-K's acceptance
def dateline(f):
    d = {"OR14": "2007-04-25", "OR15": "2007-07-25", "OR16": "2007-10-24", "OR17": "2008-02-20", "OR18": "2008-04-23", "OR19": "2008-07-23", "OR20": "2008-10-30",
         "OR21": "2009-02-19", "OR22": "2009-04-30", "OR23": "2009-07-30", "OR24": "2009-10-29"}
    for x in f["prints"] + f["guides"]:
        if x["source"] in d:
            x["published"] = d[x["source"]]
            f["sources"][x["source"]]["published"] = d[x["source"]]


V["releases dated by the evening announced for them, not by their 8-Ks (same 105 dates)"] = (facts(dateline), engine0, None)
# 8. five years of P/E
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10)]", "if d > minus_years(as_of, 5)]"))
# 9. the EPP floor at the 10th-percentile P/E instead of the median of the yearly lows
FL = "EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))"
assert engine0.count(FL) == 1
V["the EPP floor at the 10th-percentile P/E"] = (facts0, engine0.replace(FL, 'EPP_MIN_PE = float(math.floor(PE_PCTL["p10"]))'), None)
# 10. no dilution term
BB = "BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))"
assert engine0.count(BB) == 1
V["no share-count term in BASE"] = (facts0, engine0.replace(BB, "BUYBACK           = 0.0"), None)
# 11./12. every data signal at its BEAR or XBULL value
def at_values(vals):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['LATEST["comps_pct"]', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["sales_pct"])', 'float(LATEST["inventory_gap_pp"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])']
    for key, val in zip(keys, vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    return e[:i0] + blk + e[i1:]


WORST = at_values(("0.0", "-170.0", "4.0", "51.0", "-520.0"))
V["every data signal at its BEAR value"] = (facts0, WORST, None)
V["every data signal at its XBULL value"] = (facts0, at_values(("10.0", "130.0", "95.0", "-8.0", "130.0")), None)
# 13./14. together: the growth without the acquisition and the shorter window; and the first with every signal at BEAR
V["comparable store sales as growth (as in the first line) and a five-year P/E window"] = (facts(on_comps), engine0, [FREE, ("if d > minus_years(as_of, 10)]", "if d > minus_years(as_of, 5)]")])
V["comparable store sales as growth of every quarter and every data signal at its BEAR value"] = (facts(all_comps), WORST, FREE)


def one(i):
    name = list(V)[i]
    f, e, sub = V[name]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", variant_module(*(sub if isinstance(sub, list) else [sub])) if sub else B))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line, flush=True)
