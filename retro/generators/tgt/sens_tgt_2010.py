#!/usr/bin/env python3
"""How far each judgement call of the TGT 2010-2013 build moves the point-in-time classes (retro/README.md, "TGT 2010-2013"). Reads no outcome.

    python3 retro/generators/tgt/sens_tgt_2010.py <scratch>

Each variant alters the facts or one frozen setting in memory, builds the range's models in <scratch>, runs the ones whose text differs from the
main build and counts the classes and tiers that change. Nothing in the repository is written.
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
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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


def setg(f, sid, rng):
    next(x for x in f["guides"] if x["source"] == sid)["eps_guide"] = rng


def addg(f, day, fy, rng):
    f["guides"].append({"fy": fy, "published": day, "source": "TG55" if fy == 2012 else "TG69" if day > "2012" else "TG51", "doc": "test", "eps_guide": rng, "eps_guide_note": "test"})
    f["guides"].sort(key=lambda x: x["published"])


def growth(p, g):
    p["sales_pct"] = p["raw"]["company_growth_pct"] = round(g, 1)
    p["inventory_gap_pp"] = round(p["inventory_pct"] - p["sales_pct"], 1)


def history(f, eps, since):
    """EPS of the years in eps from the Q4 releases and vintages published on or after since[year]"""
    for v in f["history_vintages"]:
        for y, e in eps.items():
            if y in v["eps_normalized"] and v["published"] >= since[y]:
                v["eps_normalized"][y] = e
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in eps and p["published"] >= since[str(a["fy"])]:
            a["eps_normalized"] = eps[str(a["fy"])]


def adjusted(f):                                 # the company's adjusted EPS from the first filing that gives each year's
    history(f, {"2009": 3.26, "2010": 3.86, "2011": 4.41, "2012": 4.76}, {"2009": "2012-03-15", "2010": "2012-02-23", "2011": "2012-02-23", "2012": "2013-02-27"})
    for sid, r in (("TG52", [4.55, 4.75]), ("TG53", [4.60, 4.80]), ("TG54", [4.65, 4.85]), ("TG56", [4.85, 5.05]), ("TG57", [4.70, 4.90]), ("TG58", [4.70, 4.90]), ("TG59", [4.59, 4.69])):
        setg(f, sid, r)


def oneoffs(f):                                  # derived, not published: the adjusted figures less the Canadian dilution the same releases state
    history(f, {"2009": 3.26, "2010": 3.86, "2011": 4.24, "2012": 4.28}, {"2009": "2012-03-15", "2010": "2012-02-23", "2011": "2012-02-23", "2012": "2013-02-27"})
    for sid, r in (("TG54", [4.15, 4.35]), ("TG56", [4.40, 4.60]), ("TG57", [4.25, 4.45]), ("TG58", [3.88, 4.08]), ("TG59", [3.54, 3.74])):
        setg(f, sid, r)


def three_plus(f):                               # the three reported quarters plus the fourth-quarter range
    addg(f, "2011-11-16", 2011, [4.27, 4.37])
    addg(f, "2012-01-05", 2011, [4.19, 4.27])
    addg(f, "2012-11-15", 2012, [4.51, 4.61])


def retail(f):
    for p in f["prints"]:
        if p["published"] > "2010":
            growth(p, (p["raw"]["sales_m"] / p["raw"]["sales_prior_m"] - 1) * 100)


def weeks13(f):                                  # the FY2012 10-K's 1.7 points of the year's sales, out of the fourth quarter (from the release, a test only)
    p = P(f, "Q4 FY12")
    r = p["raw"]
    growth(p, ((r["rev_m"] - 0.017 * 68466) / r["rev_prior_m"] - 1) * 100)


def gains(f):                                    # earnings before interest and taxes without the gains on the receivables
    for q, a, b in (("Q3 FY12", 156, 0), ("Q4 FY12", 5, 0), ("Q1 FY13", 391, 0), ("Q3 FY13", 0, 156)):
        p = P(f, q)
        r = p["raw"]
        r["ebit_m"] -= a
        r["ebit_prior_m"] -= b
        o, o0 = r["ebit_m"] / r["rev_m"] * 100, r["ebit_prior_m"] / r["rev_prior_m"] * 100
        p["op_margin"], p["op_margin_bp"] = round(o, 2), round((o - o0) * 100, 1)


def words(f):                                    # the outlook words as sales growth ranges: 'mid-single digit' as 4-6%, comparable-store sales of 4 to 5 percent
    for sid, r in (("TG40", [4, 6]), ("TG41", [4, 5])):
        next(x for x in f["guides"] if x["source"] == sid).update(rev_guide=r, rev_guide_note="test")


variant("the company's adjusted EPS, from the first filing that gives each year's", adjusted)
variant("EPS without the one-offs but with Canada (derived)", oneoffs)
variant("no EPS guide read, the last full year's EPS standing", lambda f: f.update(guides=[x for x in f["guides"] if x["published"] < "2010" or "eps_guide" not in x]))
variant("fiscal 2011 and 2012 as three quarters plus the fourth's range", three_plus)
variant("the Q2 FY13 release's '95 cents lower' unread, $4.12-4.32 standing", lambda f: setg(f, "TG58", [4.12, 4.32]))
variant("the same at the low end, $3.75", lambda f: setg(f, "TG58", [3.75, 3.75]))
variant("retail sales growth, credit card revenues out", retail)
variant("Q4 FY12 growth on 13 weeks (derived)", weeks13)
variant("operating margin without the gains on the receivables", gains)
variant("the FY2009 and FY2010 10-Ks' outlook words as sales growth ranges", words)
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
NAMES = list(V)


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
