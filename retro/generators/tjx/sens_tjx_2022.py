#!/usr/bin/env python3
"""How far each TJX 2022-2026 encoding choice moves the classes (retro/README.md, "TJX 2022-2026"): the 259 dates are rebuilt in a scratch folder with one
choice changed and classified; the repository is untouched and no outcome is read.

    python3 retro/generators/tjx/sens_tjx_2022.py <scratch folder> [K N]      # K N: the Kth of N shares of the variants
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
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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
    if "gross_margin_published" in r:
        a, c = r["gross_margin_published"]
        p.update(gross_margin=round(a, 2), gross_margin_bp=round((a - c) * 100, 1))
    p["inventory_gap_pp"] = round(p["inventory_pct"] - p["sales_pct"], 1)


P = lambda f, q: next(p for p in f["prints"] if p["quarter"] == q)
G = lambda f, doc: next(g for g in f["guides"] if g["doc"] == doc)
SPLIT = facts0["splits"][-1]["effective"]


def rep(f, years, docs=None):
    """the listed fiscal years at reported EPS, wherever they stand (each on the shares of the filing that reports it), and the listed guides"""
    for v in f["history_vintages"]:
        if v["published"] >= "2021-01-01":
            for y in set(years) & set(v["eps_normalized"]):
                v["eps_normalized"][y], v["eps_published"][y] = v["eps_gaap"][y], v["eps_gaap_published"][y]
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


def step(f, fy, bp):
    """the guided margin step of one fiscal year moved by bp"""
    for g in f["guides"]:
        if g["fy"] == fy and "op_margin_guide_bp" in g:
            g["op_margin_guide_bp"] = [x + bp for x in g["op_margin_guide_bp"]]


def v_week53(f, history=True):
    if history:
        at(f, {"2013": 2.47 / 2, "2018": (4.04 - 0.11) / 2, "2024": 3.76})
        step(f, 2025, 10)
    step(f, 2024, -10)
    for g in f["guides"]:
        if g["fy"] == 2024:
            g["eps_guide"] = [round(x - 0.10, 2) for x in g["eps_guide"]]


def v_weeks(f):
    """the 14-week quarter at 13/14 of its net sales, for the growth rate and the margin change of Q4 FY24 and Q4 FY25"""
    for q, k in (("Q4 FY24", 0), ("Q4 FY25", 1)):
        r = P(f, q)["raw"]
        for x in (("rev_k", "cogs_k", "op_k"), ("rev_prior_k", "cogs_prior_k", "op_prior_k"))[k]:
            r[x] *= 13 / 14
        for x in ("pretax_k", "interest_k"):
            r[x][k] *= 13 / 14
        reprint(P(f, q))


def v_margins(f):
    """quarterly margins as reported: every one-off back in, the guided steps left alone"""
    for p in f["prints"]:
        p["raw"].pop("gross_margin_published", None)
        x = p["raw"].pop("one_offs_k", [0, 0])
        p["raw"]["op_k"] -= x[0]
        p["raw"]["op_prior_k"] -= x[1]
        if p["published"] >= "2021-06-01":
            reprint(p)


def v_anchor(f):
    for g in f["guides"]:
        if g["fy"] >= 2022:
            g.pop("eps_guide", None)


def v_nostep(f):
    for g in f["guides"]:
        g.pop("op_margin_guide_bp", None)


def v_base(f):
    """the guided step from the year's pretax margin as computed from the statement, not as the company states it (to a decimal)"""
    act = {p["fy"]: p["fy_actual"] for p in f["prints"] if p.get("fy_actual")}
    for g in f["guides"]:
        if "op_margin_guide_bp" in g:
            a = act[g["fy"] - 1]
            b = a["op_margin"] - a["net_interest_b"] / a["revenue_usd_b"] * 100
            g["op_margin_guide_bp"] = [round((x - b) * 100, 1) for x in g["pretax_margin_guide_pct"]]


CLOSED = {"Q3 FY22": ("Q3 FY20", 2), "Q4 FY22": ("Q4 FY20", 2), "Q1 FY23": ("Q1 FY20", 3), "Q2 FY23": ("Q2 FY20", 3)}


def v_fy20(f):
    """the quarters whose year-ago quarter had closed stores: a year's rate against the same quarter of fiscal 2020"""
    for q, (q0, n) in CLOSED.items():
        x = ((P(f, q)["raw"]["rev_k"] / P(f, q0)["raw"]["rev_k"]) ** (1 / n) - 1) * 100
        G(f, q + " release").update(rev_guide=[x, x], rev_guide_note="test")


OUTLOOK = {"Q4 FY22": [3, 4], "Q1 FY23": [1, 2], "Q2 FY23": [-3, -2], "Q3 FY23": [-2, -1], "Q4 FY23": [2, 3], "Q1 FY24": [2, 3], "Q2 FY24": [3, 4], "Q3 FY24": [4, 5], "Q4 FY24": [2, 3], "Q1 FY25": [2, 3],
           "Q2 FY25": [3, 3], "Q3 FY25": [3, 3], "Q4 FY25": [2, 3], "Q1 FY26": [2, 3], "Q2 FY26": [3, 3], "Q3 FY26": [4, 4], "Q4 FY26": [2, 3], "Q1 FY27": [3, 4], "Q2 FY27": [3, 4], "Q3 FY27": [4, 4]}


def v_comps(f):
    for d, r in OUTLOOK.items():
        g = G(f, d + " release")
        assert all(str(abs(x)) + "%" in g["rev_words"] for x in r), (d, g["rev_words"])
        g.update(rev_guide=r, rev_guide_note="test")


FIRST = ("2014", "2015", "2017", "2019")
G23 = {"Q1 FY23 release": [2.94, 3.01], "Q2 FY23 release": [2.87, 2.95], "Q3 FY23 release": [2.93, 2.97]}
G27 = {"Q2 FY27 release": [5.31, 5.36], "Q3 FY27 release": [5.33, 5.36]}
V["reported EPS throughout, the guides too"] = (facts(lambda f: rep(f, (*FIRST, "2022", "2023", "2026"), {**G23, **G27})), engine0, None)
V["fiscal 2022 at the reported $2.70"] = (facts(lambda f: rep(f, ("2022",))), engine0, None)
V["fiscal 2023 with the write-down and its tax benefit, the guides too"] = (facts(lambda f: rep(f, ("2023",), G23)), engine0, None)
V["fiscal 2026 with the settlement's gain, the fiscal 2027 guides with the tariff refunds"] = (facts(lambda f: rep(f, ("2026",), G27)), engine0, None)
V["no 53rd week (the fiscal 2024 guides less $0.10 and 0.1 point, fiscal 2024 at $3.76, fiscal 2018 less $0.11, fiscal 2013 at $2.47)"] = (facts(v_week53), engine0, None)
V["the 53rd week out of the fiscal 2024 guides alone"] = (facts(lambda f: v_week53(f, False)), engine0, None)
V["the last full year's EPS as the anchor, not the guide's midpoint"] = (facts(v_anchor), engine0, None)
V["no guided margin step, the margin signal on the latest quarter's change"] = (facts(v_nostep), engine0, None)
MS = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'
assert engine0.count(MS) == 1
V["the guided step in BASE, the margin signal on the latest quarter's change"] = (facts0, engine0.replace(MS, 'float(LATEST["op_margin_bp"])'), None)
V["the guided step from the computed pretax margin, not the stated one"] = (facts(v_base), engine0, None)
V["fiscal 2021 kept at the reported $0.07"] = (facts(lambda f: at(f, {"2021": 0.07})), engine0, None)
V["fiscal 2021 kept at $0.26, the release's own size of the debt charge taken out"] = (facts(lambda f: at(f, {"2021": 0.26})), engine0, None)
V["fiscal 2021's days kept in the P/E window at $2.67"] = (facts0, engine0, ("    window = [d for d in window if fy(d) not in excluded]", "    eps.update({y: eps_hist[max(k for k in eps_hist if k < y)] for y in excluded})"))
V["growth over quarters with closed stores as a year's rate against fiscal 2020 (Q3 FY22 to Q2 FY23)"] = (facts(v_fy20), engine0, None)
V["the last full year's net sales growth as forward growth"] = (facts0, engine0, ('fwd = [latest["sales_pct"]] * 2', 'fwd = [h["prev_fy_sales_growth"]] * 2'))
V["the year's comparable store sales outlook as forward growth"] = (facts(v_comps), engine0, None)
V["Q4 FY24 and Q4 FY25 with the 14-week quarter at 13 weeks"] = (facts(v_weeks), engine0, None)
V["comparable store sales of fiscal 2023, U.S. stores only, as not reported"] = (facts(lambda f: [P(f, f"Q{k} FY23").update(comps_pct=None) for k in (1, 2, 3, 4)]), engine0, None)
V["open-only comparable store sales as the signal (Q3 and Q4 FY22)"] = (facts(lambda f: [P(f, q).update(comps_pct=x) for q, x in (("Q3 FY22", 14), ("Q4 FY22", 10))]), engine0, None)
V["quarterly margins as reported, the one-offs in"] = (facts(v_margins), engine0, None)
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
        k, n = map(int, sys.argv[2:4]) if len(sys.argv) > 3 else (0, 1)
        res = pool.imap(one, range(k, len(V), n))
        base = r0.get()
        cnt, tiers = {}, {}
        for d in dates:
            cnt[base[d][0]], tiers[base[d][1]] = cnt.get(base[d][0], 0) + 1, tiers.get(base[d][1], 0) + 1
        print("main:", cnt, tiers, flush=True)
        for name, r in res:
            c, t, mv, span = diff(base, r)
            print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
