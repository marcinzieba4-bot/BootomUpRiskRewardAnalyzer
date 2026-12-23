#!/usr/bin/env python3
"""How far each judgement call of the TGT 2014-2017 build moves the point-in-time classes (retro/README.md, "TGT 2014-2017"). Reads no outcome.

    python3 retro/generators/tgt/sens_tgt_2014.py <scratch>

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
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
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


def addg(f, day, sid, fy, rng):
    f["guides"].append({"fy": fy, "published": day, "source": sid, "doc": "test", "eps_guide": rng, "eps_guide_note": "test"})
    f["guides"].sort(key=lambda x: x["published"])


def growth(p, g):
    p["sales_pct"] = p["raw"]["company_growth_pct"] = round(g, 1)
    p["inventory_gap_pp"] = round(p["inventory_pct"] - p["sales_pct"], 1)


def later(f):
    return [v for v in f["history_vintages"] if v["published"] >= "2014"]


def fy(f, q, e):
    P(f, q)["fy_actual"]["eps_normalized"] = e


def reported(f):                                 # reported EPS (continuing operations once Canada is discontinued), with the reported ranges the releases give or state as a difference
    for v in later(f):
        v["eps_normalized"] = dict(v["eps_gaap"])
    for q, e in (("Q4 FY14", 3.83), ("Q4 FY15", 5.25), ("Q4 FY16", 4.58)):
        fy(f, q, e)
    for sid, r in (("TG80", [3.78, 4.08]), ("TG81", [3.53, 3.83]), ("TG82", [2.62, 2.82]), ("TG83", [2.70, 2.80]), ("TG90", [4.36, 4.76]), ("TG91", [4.67, 4.87]), ("TG94", [4.35, 4.55]), ("TG95", [4.38, 4.58])):
        setg(f, sid, r)


def adjusted(f):                                 # the company's adjusted EPS before Canada is discontinued too, the segment left out
    v = later(f)[0]
    v["eps_normalized"].update({"2009": 3.26, "2010": 3.86, "2011": 4.41, "2012": 4.76, "2013": 4.38})
    v0 = [x for x in f["history_vintages"] if x["published"] < "2014"][-1]
    v0["eps_normalized"].update({"2009": 3.26, "2010": 3.86, "2011": 4.41, "2012": 4.76})
    fy(f, "Q4 FY13", 4.38)
    setg(f, "TG59", [4.59, 4.69])


def canada_in(f):                                # derived: the adjusted $4.38 less the Canadian dilution of $1.13 the same release states
    later(f)[0]["eps_normalized"]["2013"] = 3.25
    fy(f, "Q4 FY13", 3.25)


def pharmacy(f):                                 # derived from the dollars the releases state (the first quarter of fiscal 2015: $2,128M less $1,055M)
    p = P(f, "Q4 FY15")
    growth(p, ((p["raw"]["rev_m"] + 550) / p["raw"]["rev_prior_m"] - 1) * 100)
    for q, x in (("Q1 FY16", 1073), ("Q2 FY16", 1055), ("Q3 FY16", 1112), ("Q4 FY16", 574)):
        p = P(f, q)
        growth(p, (p["raw"]["rev_m"] / (p["raw"]["rev_prior_m"] - x) - 1) * 100)


def weeks13(f):                                  # the FY2012 10-K's 1.7 points of the year's sales, out of the year-ago quarter
    p = P(f, "Q4 FY13")
    growth(p, (p["raw"]["rev_m"] / (p["raw"]["rev_prior_m"] - 0.017 * 68466) - 1) * 100)


SEG = {"Q4 FY13": (1413 - 329, 1821 - 148), "Q1 FY14": (1072 - 211, 1239 - 205), "Q2 FY14": (1160 - 204, 1330 - 169), "Q3 FY14": (927 - 211, 977 - 238), "Q4 FY14": (1603, 1413),
       "Q1 FY15": (1261, 1053), "Q2 FY15": (1350, 1149), "Q3 FY15": (962, 916), "Q4 FY15": (1554, 1590), "Q1 FY16": (1323, 1261), "Q2 FY16": (1241, 1350), "Q3 FY16": (1057, 962),
       "Q4 FY16": (1344, 1554), "Q1 FY17": (1178, 1323), "Q2 FY17": (1114, 1241), "Q3 FY17": (869, 1057)}


def segment(f):                                  # the company's segment earnings before interest and taxes, one-offs out
    for q, (a, b) in SEG.items():
        p = P(f, q)
        r = p["raw"]
        r["ebit_m"], r["ebit_prior_m"] = a, b
        o, o0 = a / r["rev_m"] * 100, b / r["rev_prior_m"] * 100
        p["op_margin"], p["op_margin_bp"] = round(o, 2), round((o - o0) * 100, 1)


def old_reported(f):                             # 2009-2012 as reported from continuing operations, the adjusted figures from fiscal 2013 only
    for v in later(f)[1:]:
        for y in ("2009", "2010", "2011", "2012"):
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = v["eps_gaap"][y]


variant("EPS as reported throughout, with the reported ranges", reported)
variant("the company's adjusted EPS also before Canada is discontinued", adjusted)
variant("fiscal 2013 with Canada but without the one-offs, $3.25 (derived)", canada_in)
variant("2009-2012 as reported from continuing operations", old_reported)
variant("no EPS guide read, the last full year's EPS standing", lambda f: f.update(guides=[x for x in f["guides"] if x["published"] < "2013-02" or "eps_guide" not in x]))
variant("fiscal 2014 without Canada from 2015-01-15: nine pro forma months plus the fourth quarter's range, $3.78-3.82", lambda f: addg(f, "2015-01-15", "TG97", 2014, [3.78, 3.82]))
variant("fiscal 2015 at the unfiled $4.45-4.65 from 2015-03-04", lambda f: addg(f, "2015-03-04", "TG84", 2015, [4.45, 4.65]))
variant("fiscal 2016 at three quarters plus the unfiled $1.45-1.55 from 2017-01-18", lambda f: addg(f, "2017-01-18", "TG91", 2016, [5.01, 5.11]))
variant("Q4 FY13 growth on 13 weeks (derived)", weeks13)
variant("sales growth without the pharmacy and clinic businesses (derived)", pharmacy)
variant("operating margin on the company's segment earnings", segment)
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
