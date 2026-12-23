#!/usr/bin/env python3
"""How far each judgement call of the TGT 2018-2021 build moves the point-in-time classes (retro/README.md, "TGT 2018-2021"). Reads no outcome.

    python3 retro/generators/tgt/sens_tgt_2018.py <scratch> [PART/PARTS]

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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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


def growth(p, g):
    p["sales_pct"] = p["raw"]["company_growth_pct"] = round(g, 1)
    p["inventory_gap_pp"] = round(p["inventory_pct"] - p["sales_pct"], 1)


def reported(f):                                 # reported EPS from continuing operations, with the reported ranges
    for v in f["history_vintages"]:
        if v["published"] >= "2018":
            v["eps_normalized"] = dict(v["eps_gaap"])
    old = [v for v in f["history_vintages"] if v["published"] < "2018"][-1]
    old["eps_normalized"] = dict(old["eps_gaap"])
    for q, e in (("Q4 FY17", 5.32), ("Q4 FY18", 5.50), ("Q4 FY19", 6.34), ("Q4 FY20", 8.64)):
        P(f, q)["fy_actual"]["eps_normalized"] = e
    for sid, r in (("TG95", [4.38, 4.58]), ("TG112", [5.41, 5.61]), ("TG116", [6.27, 6.47])):
        next(x for x in f["guides"] if x["source"] == sid)["eps_guide"] = r


def points_out(f):                               # the 5.6 points the release gives for the extra week, out of the reported +10.0%
    growth(P(f, "Q4 FY17"), 4.4)


def weeks13(f):                                  # the $1,167M of the extra week, a figure of the Q4 FY18 release, out of the year-ago quarter
    p = P(f, "Q4 FY18")
    growth(p, (p["raw"]["rev_m"] / (p["raw"]["rev_prior_m"] - 1167) - 1) * 100)


def withdrawn_early(f):                          # the withdrawal on the day the company announced it, in no filing before the Q1 FY20 release
    w = next(x for x in f["guides"] if x.get("withdrawn"))
    f["guides"].append({**w, "published": "2020-03-26", "source": "TG125"})
    f["guides"].sort(key=lambda x: x["published"])


def stands(f):
    next(x for x in f["guides"] if x.get("withdrawn")).pop("withdrawn")


def no_recasts(f):                               # the two 8-K vintages of May 2018 left out: the FY2017 10-K until the FY2018 10-K
    f["history_vintages"] = [v for v in f["history_vintages"] if "events_from" not in v]


def twelve_months(f):                            # derived: the last four reported quarters' adjusted EPS from the withdrawal on, where no guide stands
    for day, sid, fy, e in (("2020-05-20", "TG118", 2020, 1.82 + 1.36 + 1.69 + 0.59), ("2020-08-19", "TG119", 2020, 1.36 + 1.69 + 0.59 + 3.38), ("2020-11-18", "TG120", 2020, 1.69 + 0.59 + 3.38 + 2.79),
                            ("2021-05-19", "TG122", 2021, 3.38 + 2.79 + 2.67 + 3.69), ("2021-08-18", "TG123", 2021, 2.79 + 2.67 + 3.69 + 3.64), ("2021-11-17", "TG124", 2021, 2.67 + 3.69 + 3.64 + 3.03)):
        f["guides"].append({"fy": fy, "published": day, "source": sid, "doc": "test", "eps_guide": [round(e, 2)] * 2, "eps_guide_note": "test"})
    f["guides"].sort(key=lambda x: x["published"])


def operating_income(f):                         # the company's operating income margin from Q1 FY18, net other income out
    OI = {"Q1 FY18": (1041, 1155), "Q2 FY18": (1133, 1093), "Q3 FY18": (819, 847), "Q4 FY18": (1117, 1129), "Q1 FY19": (1135, 1041), "Q2 FY19": (1324, 1133), "Q3 FY19": (1002, 819),
          "Q4 FY19": (1198, 1117), "Q1 FY20": (468, 1135), "Q2 FY20": (2300, 1324), "Q3 FY20": (1935, 1002), "Q4 FY20": (1836, 1198), "Q1 FY21": (2374, 468), "Q2 FY21": (2467, 2300), "Q3 FY21": (2010, 1935)}
    for q, (a, b) in OI.items():
        p = P(f, q)
        r = p["raw"]
        assert abs(a - r["ebit_m"]) < 400 and abs(b - r["ebit_prior_m"]) < 40, q
        r["ebit_m"], r["ebit_prior_m"] = a, b
        o, o0 = a / r["rev_m"] * 100, b / r["rev_prior_m"] * 100
        p["op_margin"], p["op_margin_bp"] = round(o, 2), round((o - o0) * 100, 1)


variant("EPS as reported throughout, with the reported ranges", reported)
variant("no EPS guide read, the last full year's EPS standing", lambda f: f.update(guides=[x for x in f["guides"] if "eps_guide" not in x]))
variant("the last four quarters' adjusted EPS where no guide stands, fiscal 2020 and 2021 (derived)", twelve_months)
variant("the fiscal 2020 guide withdrawn from 2020-03-26, before a filing says so", withdrawn_early)
variant("the fiscal 2020 guide standing after the withdrawal", stands)
variant("Q4 FY17 growth +4.4%, the extra week's stated points taken out", points_out)
variant("Q4 FY18 growth on 13 weeks, +5.3% (derived)", weeks13)
variant("no vintages from the two recasts of May 2018", no_recasts)
variant("operating margin on operating income, net other income out", operating_income)
variant("the 8 percent operating margin of 2021-08-18 read as a guide", sub=("""    margin_guided = False                          # no margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_op_margin"]""", """    margin_guided = as_of >= "2021-08-18"
    fy_margin_base = 8.0 if margin_guided else h["prev_fy_op_margin"]"""))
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
