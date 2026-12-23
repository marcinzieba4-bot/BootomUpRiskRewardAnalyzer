#!/usr/bin/env python3
"""How far each judgement call of the TGT 2022-2026 build moves the point-in-time classes (retro/README.md, "TGT 2022-2026"). Reads no outcome.

    python3 retro/generators/tgt/sens_tgt_2022.py <scratch> [PART/PARTS]

Each variant alters the facts or one frozen setting in memory, builds the range's models in <scratch>, runs the ones whose text differs from the
main build and counts the classes and tiers that change. Nothing in the repository is written. PART/PARTS (1/3) takes every third variant, so that a
run stays short.
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, sys, types  # noqa: E401
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_tgt as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("TGT"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()
V = {}


def variant(name, fn=None, engine=None, sub=None):
    f = copy.deepcopy(facts0)
    if fn:
        fn(f)
    V[name] = (f, engine or engine0, sub)


def module(sub):
    """a copy of build_tgt with one line of its source replaced (the module on disk is untouched)"""
    if not sub:
        return B
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(sub[0]) == 1, sub[0]
    m = types.ModuleType("build_tgt_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(*sub), B.__file__, "exec"), m.__dict__)
    return m


def P(f, q):
    return next(p for p in f["prints"] if p["quarter"] == q)


def growth(p, g):
    p["sales_pct"] = p["raw"]["company_growth_pct"] = round(g, 1)
    p["inventory_gap_pp"] = round(p["inventory_pct"] - p["sales_pct"], 1)


def G(f, sid):
    return next(x for x in f["guides"] if x["source"] == sid)


def reported(f):                                 # reported EPS, with the reported ranges
    for v in f["history_vintages"]:
        if v["published"] >= "2021":
            v["eps_normalized"] = dict(v["eps_gaap"])
    for q, e in (("Q4 FY21", 14.10), ("Q4 FY22", 5.98), ("Q4 FY23", 8.94), ("Q4 FY24", 8.86), ("Q4 FY25", 8.13)):
        P(f, q)["fy_actual"]["eps_normalized"] = e
    for sid, r in (("TG144", [8.0, 10.0]), ("TG145", [8.0, 10.0]), ("TG146", [7.7, 8.7])):
        G(f, sid)["eps_guide"] = r


def no_margin(f, sids=("TG132", "TG147", "TG149", "TG150")):
    for sid in sids:
        for k in ("op_margin_guide_pct", "op_margin_guide_bp"):
            G(f, sid).pop(k, None)


def high_single(f):                              # 'high-single digit growth in Adjusted Earnings per Share' read as 7-9%, until the Q1 FY22 release's 6 percent margin
    G(f, "TG131").update(eps_guide=[round(13.56 * 1.07, 2), round(13.56 * 1.09, 2)], eps_guide_note="test")
    G(f, "TG132").update(withdrawn=["eps_guide"], withdrawn_quote="test")


def low_mid(f):                                  # words on fiscal 2022 revenue as 1-6%
    for sid in ("TG131", "TG132", "TG133"):
        G(f, sid).update(rev_guide=[1.0, 6.0], rev_guide_note="test")


def year_margin(f):                              # fiscal 2022: the reported quarters and the guided ones as a year (derived): 4.5 from August, 3.5 from November
    for sid, m in (("TG133", 4.5), ("TG134", 3.5)):
        G(f, sid).update(op_margin_guide_pct=[m, m], fy_margin_guide_base=8.44, fy_margin_guide_note="test", margin_note="test")


def q4range(f):                                  # fiscal 2023 as three quarters ($5.96) plus the fourth's range
    G(f, "TG138").update(eps_guide=[7.86, 8.56], eps_guide_note="test")


def weeks(f):                                    # the extra week's $1,715M, a figure of the Q4 FY23 release, out of both ends
    p = P(f, "Q4 FY23")
    growth(p, ((p["raw"]["rev_m"] - 1715) / p["raw"]["rev_prior_m"] - 1) * 100)
    p = P(f, "Q4 FY24")
    growth(p, (p["raw"]["rev_m"] / (p["raw"]["rev_prior_m"] - 1715) - 1) * 100)


def decline(f, r):                               # fiscal 2025: 'a low-single digit decline in sales' read as numbers, or the +1% void and the quarter's growth instead
    for sid in ("TG144", "TG145", "TG146"):
        if r:
            G(f, sid).update(rev_guide=r, rev_guide_note="test")
        else:
            G(f, sid).pop("rev_words")
    if not r:
        G(f, "TG144").update(withdrawn=["rev_guide"], withdrawn_quote="test")


def ex_eps(f):                                   # fiscal 2026 without the tariff refunds (derived): $8.75, then $11.025 less $2.14
    G(f, "TG149")["eps_guide"] = [8.25, 9.25]
    G(f, "TG150")["eps_guide"] = [8.51, 9.26]


def ex_margin(f):                                # the Q3 FY26 margin without the refunds (derived): 6.2 less 1.1
    G(f, "TG150")["op_margin_guide_pct"] = [5.1, 5.1]


def with_refunds(f):                             # the Q2 FY26 margin with the refunds, the release's 'around 6 percent'
    G(f, "TG149").pop("op_margin_guide_bp")
    G(f, "TG149")["op_margin_guide_pct"] = [6.0, 6.0]


def history_base(f):                             # the fiscal 2026 step from 2025's reported margin in the history, 4.97%
    for sid in ("TG147", "TG149", "TG150"):
        g = G(f, sid)
        if "op_margin_guide_bp" in g:
            m = 4.6 + g.pop("op_margin_guide_bp")[0] / 100
            g["op_margin_guide_pct"] = [m, m]
        g["fy_margin_guide_base"] = 4.97


def adjusted_margin(f):                          # quarters' margins without the one-off items the releases list (settlement gains, transformation costs, tariff refunds)
    for q, a, b in (("Q1 FY25", -593, 0), ("Q3 FY25", 161, 0), ("Q4 FY25", 89, 0), ("Q1 FY26", 0, -593), ("Q2 FY26", -994, 0), ("Q3 FY26", -301, 161), ("Q1 FY22", 0, -335)):
        p = P(f, q)
        r = p["raw"]
        r["ebit_m"] += a
        r["ebit_prior_m"] += b
        o, o0 = r["ebit_m"] / r["rev_m"] * 100, r["ebit_prior_m"] / r["rev_prior_m"] * 100
        p["op_margin"], p["op_margin_bp"] = round(o, 2), round((o - o0) * 100, 1)
        if q in ("Q2 FY26", "Q3 FY26"):
            r["cogs_m"] -= a
            m, m0 = (r["sales_m"] - r["cogs_m"]) / r["sales_m"] * 100, (r["sales_prior_m"] - r["cogs_prior_m"]) / r["sales_prior_m"] * 100
            p["gross_margin"], p["gross_margin_bp"] = round(m, 2), round((m - m0) * 100, 1)


variant("EPS as reported throughout, with the reported ranges", reported)
variant("no EPS guide read, the last full year's EPS standing", lambda f: [x.pop("eps_guide", None) for x in f["guides"]])
variant("no operating margin guide read, no guided step", no_margin)
variant("fiscal 2022: no guided step ('centered around 6 percent' as words)", lambda f: no_margin(f, ("TG132",)))
variant("fiscal 2022: the year's margin from the reported and guided quarters (derived, 4.5% then 3.5%)", year_margin)
variant("fiscal 2022: 'high-single digit growth' in EPS as 7-9% to the Q1 release", high_single)
variant("fiscal 2022: revenue words as +1-6%", low_mid)
variant("fiscal 2023 as three quarters plus the fourth's range from 2023-11-15 (derived)", q4range)
variant("the extra week's sales out of Q4 FY23 and its comparison (derived)", weeks)
variant("fiscal 2025: the sales decline in words as -1% to -3%", lambda f: decline(f, [-3.0, -1.0]))
variant("fiscal 2025: the +1% void from 2025-05-21, the quarter's growth instead", lambda f: decline(f, None))
variant("fiscal 2026: EPS without the tariff refunds (derived)", ex_eps)
variant("fiscal 2026: the Q3 margin without the refunds (derived, 5.1%)", ex_margin)
variant("fiscal 2026: EPS and the Q3 margin without the refunds (derived)", lambda f: (ex_eps(f), ex_margin(f)))
variant("fiscal 2026: the Q2 margin with the refunds, 6.0%", with_refunds)
variant("fiscal 2026: the step from 2025's reported 4.97%", history_base)
variant("fiscal 2026: no guided step", lambda f: no_margin(f, ("TG147", "TG149", "TG150")))
variant("no sales guide in numbers read, the quarter's growth throughout", lambda f: [x.pop("rev_guide", None) for x in f["guides"]])
variant("the quarters' margins without the listed one-offs (derived)", adjusted_margin)
variant("no ECOMMERCE on the watch list", lambda f: f.update(events=[]))
variant("a five-year P/E window", sub=("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
FL = "EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))"
assert engine0.count(FL) == 1
variant("the EPP floor at the 10th-percentile P/E", engine=engine0.replace(FL, 'EPP_MIN_PE = float(math.floor(PE_PCTL["p10"]))'))
for lab, vals in (("BEAR", ("-2.0", "-80.0", "4.0", "17.0", "-60.0")), ("XBULL", ("6.0", "90.0", "13.0", "-6.0", "140.0"))):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = engine0[i0:i1]
    for key, val in zip(('LATEST["comps_pct"]', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["sales_pct"])', 'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    variant(f"every data signal at its {lab} value", engine=engine0[:i0] + blk + engine0[i1:])
PART, PARTS = map(int, (sys.argv[2] if len(sys.argv) > 2 else "1/1").split("/"))
NAMES = list(V)[PART - 1::PARTS]
OUT = os.path.join(OUT, f"part{PART}")


def classify(folder):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ns = runpy.run_path(os.path.join(folder, "model.py"), run_name="__retro__")
    q = T.retro_classify(dict(ns["RESULT"], report=buf.getvalue()), ns["PIT_PROFILE"], tax)
    return q["price_state"], ns["RESULT"]["signal_short"]


def job(a):
    """one date: the main model, and every variant whose text differs from it"""
    d = a
    read = lambda t: open(os.path.join(OUT, t, d, "model.py"), encoding="utf-8").read()  # noqa: E731
    with contextlib.redirect_stdout(io.StringIO()):
        B.build(d, facts0, raw, spx, engine0, os.path.join(OUT, "main"))
    main, base = read("main"), classify(os.path.join(OUT, "main", d))
    res = {}
    for i, n in enumerate(NAMES):
        f, e, _ = V[n]
        with contextlib.redirect_stdout(io.StringIO()):
            MODS[i].build(d, f, raw, spx, e, os.path.join(OUT, f"v{i}"))
        res[n] = base if read(f"v{i}") == main else classify(os.path.join(OUT, f"v{i}", d))
    return d, base, res


MODS = [module(V[n][2]) for n in NAMES]
if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        R = pool.map(job, dates, chunksize=4)
    for n in NAMES:
        ch = [(d, b, r[n]) for d, b, r in R if b[0] != r[n][0]]
        mv = {}
        for _, b, x in ch:
            mv[f"{b[0]}->{x[0]}"] = mv.get(f"{b[0]}->{x[0]}", 0) + 1
        print(f"{n}: {len(ch)} classes, {sum(b[1] != r[n][1] for _, b, r in R)} tiers {mv} {(ch[0][0], ch[-1][0]) if ch else ''}")
