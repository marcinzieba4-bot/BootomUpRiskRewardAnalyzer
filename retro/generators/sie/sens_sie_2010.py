#!/usr/bin/env python3
"""How far each SIE 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. A date whose model does not change keeps its class without a second run.

    PART=0/4 python3 retro/generators/sie/sens_sie_2010.py <scratch-out>        (PART=k/n: every nth variant, a separate <scratch-out> for each part)
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_sie as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series(B.SYMBOL), load_series("^GSPC")
dates = weekly_dates("2009-12-31", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
_chart = T.chart(B.SYMBOL)      # read once
T.chart = lambda *a, **k: _chart
BASE_TXT, BASE = {}, {}


def variant_module(*pairs):
    """A copy of build_sie with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_sie_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify(d, mp):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        g = runpy.run_path(mp, run_name="__retro__")
    return T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)["price_state"], g["RESULT"]["signal_short"]


def classify_all(facts, engine, mod=B):
    out = os.path.join(OUT, "v")
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engine, out)
        mp = os.path.join(out, d, "model.py")
        txt = open(mp, encoding="utf-8").read()
        if txt == BASE_TXT.get(d):
            res[d] = BASE[d]
            continue
        res[d] = classify(d, mp)
        if engine is engine0 and facts is facts0 and mod is B:
            BASE_TXT[d] = txt
    return res


def base_from_archive():
    """The main case: the committed analysis.json of each date, whose model.py must equal what the builder writes now."""
    out = os.path.join(OUT, "main")
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts0, raw, spx, engine0, out)
        BASE_TXT[d] = open(os.path.join(out, d, "model.py"), encoding="utf-8").read()
        assert BASE_TXT[d] == open(os.path.join(B.OUT, d, "model.py"), encoding="utf-8").read(), d
        a = json.load(open(os.path.join(B.OUT, d, "analysis.json"), encoding="utf-8"))
        BASE[d] = (a["classification"]["price_state"], a["legacy_signal_short"])


def drop(f, years, src="SI1"):
    for v in f["history_vintages"]:
        for y in years:
            if y in v["eps_normalized"]:
                del v["eps_normalized"][y]
                v["excluded_years"] = {**v["excluded_years"], y: {"source": src, "note": "variant"}}
    return f


def eps(f, new):
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: new.get(y, x) for y, x in v["eps_normalized"].items()}
    return f


def keep08(f):
    for v in f["history_vintages"]:
        if v["excluded_years"].pop("2008", None):
            v["eps_normalized"] = dict(sorted({**v["eps_normalized"], "2008": v["eps_as_published"]["2008"]}.items()))
    return f


def guide(f, sid, **kw):
    """Change an outlook (keys set to None leave it)."""
    for x in f["guides"]:
        if x["source"] == sid:
            x.update(kw)
            for k in [k for k, v in x.items() if v is None]:
                del x[k]
    return f


C = lambda: copy.deepcopy(facts0)
V = {}
V["FY2001 left out with its days (its EPS without special items is 0.10)"] = (drop(C(), ["2001"]), engine0, B)
V["FY2008 kept at its reported EPS"] = (keep08(C()), engine0, B)
V["FY2001 left out and FY2008 kept"] = (keep08(drop(C(), ["2001"])), engine0, B)
V["FY2000 and FY2001 as reported (9.96, 2.36)"] = (eps(C(), {"2000": 9.96, "2001": 2.36}), engine0, B)
NOFIG = dict(income_growth=None, income_growth_range=None, income_base_m=None, income_quote=None)
V["FY2011's 'at least 25% to 35%' read as a bound: FY2010's EPS stands"] = (guide(guide(C(), "SI24", **NOFIG), "SI26", **NOFIG), engine0, B)
f = C()
for s in ("SI27", "SI28"):
    guide(f, s, income_lo_m=7500.0, income_hi_m=7500.0, income_quote="variant")
V["FY2011's 'at least 7.5 billion' as a figure"] = (f, engine0, B)
V["FY2012's goal 'based on' 7.0 less 1.0 billion as a figure (6.0)"] = (guide(C(), "SI29", income_lo_m=6000.0, income_hi_m=6000.0, income_quote="variant"), engine0, B)
f = C()
AREVA = lambda x: round(x - 1000 / 873.098, 2)                       # over the year's basic weighted shares
for p in f["prints"]:
    if p["quarter"] == "Q4 FY11":
        p["fy_actual"]["eps_normalized"] = AREVA(p["fy_actual"]["eps_normalized"])
for v in f["history_vintages"]:
    if "2011" in v["eps_normalized"]:
        v["eps_normalized"]["2011"] = AREVA(v["eps_normalized"]["2011"])
V["FY2011 without the 1.0 billion of Areva"] = (f, engine0, B)
V["FY2013's outlook of May 2013 after its burden (4.0 instead of 4.5 billion)"] = (guide(C(), "SI39", income_lo_m=4000.0, income_hi_m=4000.0), engine0, B)
V["FY2014's 'at least 15%' as a figure (5.84)"] = (guide(C(), "SI42", income_lo_m=5.08 * 1.15 * 843.138, income_hi_m=5.08 * 1.15 * 843.138, income_quote="variant"), engine0, B)
f = C()
for x in f["guides"]:
    for k in ("income_growth", "income_growth_range", "income_lo_m", "income_hi_m", "income_quote", "income_base_m"):
        x.pop(k, None)
V["no outlook sets EPS: the last full year stands"] = (f, engine0, B)
NET = {"SI9": {"2003": 2.71, "2004": 3.66, "2005": 2.62, "2006": 3.51, "2007": 4.10, "2009": 2.63}}
NET["SI25"] = {**NET["SI9"], "2010": 4.44}
NET["SI30"] = {**NET["SI25"], "2011": 6.96}
NET["SI37"] = {**NET["SI30"], "2012": 5.04}
NET["SI43"] = {**NET["SI37"], "2009": 2.57, "2010": 4.23, "2011": 6.48, "2012": 4.69, "2013": 5.03}      # net income, diluted, as the same 20-Fs print it
f = C()
for v in f["history_vintages"][2:]:
    s = max((s for s in v["sources"] if s in NET), key=lambda s: int(s[2:]))
    v["eps_normalized"] = {y: NET[s].get(y, x) for y, x in v["eps_normalized"].items()}
for p in f["prints"]:
    n = {"Q4 FY10": 4.44, "Q4 FY11": 6.96, "Q4 FY12": 5.04, "Q4 FY13": 5.03}.get(p["quarter"])
    if n:
        p["fy_actual"]["eps_normalized"] = n
V["net income EPS instead of continuing operations"] = (f, engine0, B)
f, first = C(), {}
for v in f["history_vintages"]:
    for y, x in v["eps_normalized"].items():
        first.setdefault(y, x)
    v["eps_normalized"] = {y: first[y] for y in v["eps_normalized"]}
V["each year's EPS as first published, no recast"] = (f, engine0, B)
f = C()
for v in f["history_vintages"]:
    for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
        v[k] = {y: x for y, x in v[k].items() if int(y) >= 2005}
    v["pe_window_start"] = "2004-10-01"
V["IFRS years only: history and window from FY2005"] = (f, engine0, B)
V["BASE on reported revenue growth"] = (facts0, engine0, variant_module('    g_now = latest["organic_pct"]\n', '    g_now = latest["sales_pct"]\n'))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net buyback in BASE"] = (facts0, e, B)
V["a five-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 5)'))
V["closes before the OSRAM spin-off put on the later basis (/1.03196)"] = (facts0, engine0, variant_module(
    '(tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc)', "hlc", "    check_price_basis(facts, px, as_of)\n    facts = copy", "    facts = copy"))
f = C()
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2011-12-02"]
V["the four Sectors only from the FY2012 20-F"] = (f, engine0, B)
f = C()
for v in f["history_vintages"]:
    v["kind"] = "DURABLE"
V["DURABLE instead of CYCLICAL"] = (f, engine0, B)
for lab, vals in (("BEAR", ("-37.0", "-540.0", "-31.0", "-470.0", "-1650.0")), ("XBULL", ("20.0", "310.0", "19.0", "270.0", "480.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["orders_pct"])', 'float(LATEST["op_margin_bp"])', 'float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
if __name__ == "__main__":
    PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]
    base_from_archive()
    for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
        r = classify_all(f, e, m)
        mv = {}
        for d in dates:
            if r[d][0] != BASE[d][0]:
                k = f"{BASE[d][0]}->{r[d][0]}"
                mv[k] = mv.get(k, 0) + 1
        ch = [d for d in dates if r[d][0] != BASE[d][0]]
        print(f"{name}: {len(ch)} classes, {sum(r[d][1] != BASE[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}", flush=True)
