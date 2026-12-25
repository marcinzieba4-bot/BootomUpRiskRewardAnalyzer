#!/usr/bin/env python3
"""How far each TJX 2018-2021 encoding choice moves the classes (retro/README.md, "TJX 2018-2021"): the 209 dates are rebuilt in a scratch folder with one
choice changed and classified; the repository is untouched and no outcome is read.

    python3 retro/generators/tjx/sens_tjx_2018.py <scratch folder>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_tjx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("TJX"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_tjx with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_tjx_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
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


V = {}


def facts(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def reprint(p):
    """a print's rates re-derived from its (altered) raw figures, as check_print expects them"""
    r = p["raw"]
    b = [(r["rev_k"], r["cogs_k"], r["op_k"]), (r["rev_prior_k"], r["cogs_prior_k"], r["op_prior_k"])]
    for k, key in enumerate(("adjusted_m", "adjusted_m_prior")):
        if key in r:
            b[k] = (r[key]["net_sales"], r[key]["cost_of_sales"], r[key]["pretax"] + r[key]["interest"])
    m, o = [(1 - c / v) * 100 for v, c, _ in b], [x / v * 100 for v, _, x in b]
    p.update(sales_pct=round((r["rev_k"] / r["rev_prior_k"] - 1) * 100, 1), sales_b=round(r["rev_k"] / 1e6, 3), gross_margin=round(m[0], 2), gross_margin_bp=round((m[0] - m[1]) * 100, 1),
             op_margin=round(o[0], 2), op_margin_bp=round((o[0] - o[1]) * 100, 1))
    p["inventory_gap_pp"] = round(p["inventory_pct"] - p["sales_pct"], 1)


P = lambda f, q: next(p for p in f["prints"] if p["quarter"] == q)
G = lambda f, doc: next(g for g in f["guides"] if g["doc"] == doc)
SPLIT = facts0["splits"][-1]["effective"]


def rep(f, years, docs=None):
    """the listed fiscal years at reported EPS, wherever they stand (each on the shares of the filing that reports it), and the listed guides"""
    for v in f["history_vintages"]:
        if v["published"] >= "2017-01-01":
            gp = v.get("eps_gaap_published", v["shares_published"])
            for y in set(years) & set(v["eps_normalized"]):
                v["eps_normalized"][y], v["eps_published"][y] = v["eps_gaap"][y], gp[y]
    for p in f["prints"]:
        if p.get("fy_actual") and str(p["fy"]) in years:
            p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_reported"]
    for d, r in (docs or {}).items():
        G(f, d)["eps_guide"] = list(r)


def at(f, vals):
    """fiscal years at other figures, given on the shares after the split of 2018"""
    for v in f["history_vintages"]:
        for y, x in vals.items():
            if y in v["eps_normalized"] or y in v.get("eps_excluded", {}):
                b = 2 if v["eps_published"].get(y, v["published"]) < SPLIT else 1
                v["eps_normalized"][y] = x * b
                v.get("eps_excluded", {}).pop(y, None)
    for p in f["prints"]:
        if p.get("fy_actual") and str(p["fy"]) in vals:
            p["fy_actual"]["eps_normalized"] = vals[str(p["fy"])] * (2 if p["published"] < SPLIT else 1)


def v_week53(f):
    at(f, {"2013": 2.47 / 2, "2018": (4.04 - 0.11) / 2})
    for g in f["guides"]:
        if g["fy"] == 2018:
            g["eps_guide"] = [round(x - 0.11, 2) for x in g["eps_guide"]]


NOTAX = {"Q4 FY18 release": [4.00, 4.08], "Q1 FY19 release": [4.04, 4.10], "Q2 FY19 release": [4.10, 4.14], "Q3 FY19 release": [2.08, 2.09]}
OUTLOOK = {"Q3 FY18": [1, 2], "Q4 FY18": [1, 2], "Q1 FY19": [1, 2], "Q2 FY19": [3, 4], "Q3 FY19": [5, 5], "Q4 FY19": [2, 3], "Q1 FY20": [2, 3], "Q2 FY20": [2, 3], "Q3 FY20": [3, 3], "Q4 FY20": [2, 3]}


def v_comps(f):
    for d, r in OUTLOOK.items():
        g = G(f, d + " release")
        w = f"{r[0]}% to {r[1]}%" if r[0] != r[1] else f"{r[0]}%"
        assert g["rev_words"].endswith(w), (d, g["rev_words"])
        g.update(rev_guide=r, rev_guide_note="test")


def v_weeks(f):
    """the 14-week quarter at 13/14 of its net sales, for the growth rate and the margin change of Q4 FY18 and Q4 FY19"""
    for q, k in (("Q4 FY18", 0), ("Q4 FY19", 1)):
        r = P(f, q)["raw"]
        for x in (("rev_k", "cogs_k", "op_k"), ("rev_prior_k", "cogs_prior_k", "op_prior_k"))[k]:
            r[x] *= 13 / 14
        for x in ("pretax_k", "interest_k", "one_offs_k"):
            r[x][k] *= 13 / 14
        reprint(P(f, q))


def v_margins(f):
    for p in f["prints"]:
        x = p["raw"].pop("one_offs_k", None)
        if x:
            p["raw"]["op_k"] -= x[0]
            p["raw"]["op_prior_k"] -= x[1]
            reprint(p)


def v_anchor(f):
    for g in f["guides"]:
        if g["fy"] >= 2018:
            g.pop("eps_guide", None)


BASE20 = {"Q1 FY22": "Q1 FY20", "Q2 FY22": "Q2 FY20", "Q3 FY22": "Q3 FY20"}


def v_fy20(f, years, signals=False):
    """fiscal 2022's quarters against the same quarter of fiscal 2020: the forward growth alone, or every rate"""
    for q, q0 in BASE20.items():
        a, b = P(f, q), P(f, q0)
        x = ((a["raw"]["rev_k"] / b["raw"]["rev_k"]) ** (1 / years) - 1) * 100
        G(f, q + " release").update(rev_guide=[x, x], rev_guide_note="test")
        if signals:
            for k in ("rev", "cogs", "op"):
                a["raw"][f"{k}_prior_k"] = b["raw"][f"{k}_k"]
            for k in ("pretax_k", "interest_k", "one_offs_k"):
                if k in a["raw"] or k in b["raw"]:
                    a["raw"][k] = [a["raw"].get(k, [0, 0])[0], b["raw"].get(k, [0, 0])[0]]
            a["raw"]["inv_prior_m"] = b["raw"]["inv_m"]
            a["inventory_pct"] = round((a["raw"]["inv_m"] / a["raw"]["inv_prior_m"] - 1) * 100, 1)
            reprint(a)


OPEN = {"Q2 FY21": -3, "Q3 FY21": -5, "Q4 FY21": -3, "Q1 FY22": 16, "Q2 FY22": 20, "Q3 FY22": 14}
V["reported EPS throughout (2009, 2011, 2012, 2014, 2015, 2017, 2019)"] = (facts(lambda f: rep(f, ("2009", "2011", "2012", "2014", "2015", "2017", "2019"))), engine0, None)
V["fiscal 2019 at the reported $2.43"] = (facts(lambda f: rep(f, ("2019",))), engine0, None)
V["fiscal 2018 at $3.97, the release's own sizes of the tax benefit and the impairment taken out"] = (facts(lambda f: at(f, {"2018": 3.97 / 2})), engine0, None)
V["fiscal 2018 at the company's $3.85, without the 53rd week too"] = (facts(lambda f: at(f, {"2018": 3.85 / 2})), engine0, None)
V["the fiscal 2019 guides without the lower tax rate"] = (facts(lambda f: rep(f, (), NOTAX)), engine0, None)
V["no 53rd week (the fiscal 2018 guides and fiscal 2018 less $0.11, fiscal 2013 at $2.47)"] = (facts(v_week53), engine0, None)
V["the last full year's EPS as the anchor, not the guide's midpoint"] = (facts(v_anchor), engine0, None)
V["fiscal 2021 kept at the reported $0.07"] = (facts(lambda f: at(f, {"2021": 0.07})), engine0, None)
V["fiscal 2021 kept at $0.26, the release's own size of the debt charge taken out"] = (facts(lambda f: at(f, {"2021": 0.26})), engine0, None)
V["fiscal 2021's days kept in the P/E window at $2.67"] = (facts0, engine0, ("    window = [d for d in window if fy(d) not in excluded]", "    eps.update({y: eps_hist[full_fy] for y in excluded})"))
V["the year's comparable store sales outlook as forward growth, while there is one"] = (facts(v_comps), engine0, None)
V["the last full year's net sales growth as forward growth"] = (facts0, engine0, ('fwd = [latest["sales_pct"]] * 2', 'fwd = [h["prev_fy_sales_growth"]] * 2'))
V["fiscal 2022's forward growth against fiscal 2020 (+8.7%, +23.5%, +19.9%)"] = (facts(lambda f: v_fy20(f, 1)), engine0, None)
V["fiscal 2022's forward growth against fiscal 2020, a year's rate (+4.3%, +11.1%, +9.5%)"] = (facts(lambda f: v_fy20(f, 2)), engine0, None)
V["the same, with the four signals against fiscal 2020 too"] = (facts(lambda f: v_fy20(f, 2, True)), engine0, None)
V["Q4 FY18 and Q4 FY19 with the 14-week quarter at 13 weeks"] = (facts(v_weeks), engine0, None)
V["open-only comparable store sales as the signal from Q2 FY21"] = (facts(lambda f: [P(f, q).update(comps_pct=x) for q, x in OPEN.items()]), engine0, None)
V["quarterly margins as reported, the impairment, pension and debt charges in"] = (facts(v_margins), engine0, None)
V["no ECOMMERCE on the watch list"] = (facts(lambda f: f["events"].clear()), engine0, None)
RD = "int(round(SCENARIO_EPS[k] * eps_mult * pe[k]))"
assert engine0.count(RD) == 1
V["scenario prices not rounded to whole dollars"] = (facts0, engine0.replace(RD, "round(SCENARIO_EPS[k] * eps_mult * pe[k], 2)"), None)
# five years of P/E
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
V["a three-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 3) and"))
# the EPP floor at the 10th-percentile P/E instead of the median of the yearly lows
FL = "EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))"
assert engine0.count(FL) == 1
V["the EPP floor at the 10th-percentile P/E"] = (facts0, engine0.replace(FL, 'EPP_MIN_PE = float(math.floor(PE_PCTL["p10"]))'), None)
# every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1.0", "-170.0", "5.0", "31.0", "-160.0")), ("XBULL", ("6.0", "190.0", "14.0", "-12.0", "170.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['LATEST["comps_pct"]', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["sales_pct"])', 'LATEST["inventory_gap_pp"]',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])']
    for key, val in zip(keys, vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


def one(i):
    name = list(V)[i]
    f, e, sub = V[name]
    return name, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B)


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(os.cpu_count()) as pool:
        r0 = pool.apply_async(classify_all, (facts0, engine0, "main"))
        res = pool.imap(one, range(len(V)))
        base = r0.get()
        cnt, tiers = {}, {}
        for d in dates:
            cnt[base[d][0]], tiers[base[d][1]] = cnt.get(base[d][0], 0) + 1, tiers.get(base[d][1], 0) + 1
        print("main:", cnt, tiers, flush=True)
        for name, r in res:
            c, t, mv, span = diff(base, r)
            print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
