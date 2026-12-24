#!/usr/bin/env python3
"""How far each COST judgement call moves the classes: rebuild the dates with one encoding changed (in memory, into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/cost/sens_cost.py <scratch-out> [START END [PART PARTS]]      # default 2008-01-01 2009-12-31

From 2010 on, and again from 2014, 2018 and 2022 on, the list is the later range's own; PART of PARTS (1 2, then 2 2) runs a share of it, so that no run is long.
"""
import collections, contextlib, copy, functools, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_cost as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

T.chart = functools.lru_cache(None)(T.chart)          # pure functions, cached for speed
B.fiscal_year = functools.lru_cache(None)(B.fiscal_year)

START, END = sys.argv[2:4] if len(sys.argv) > 3 else ("2008-01-01", "2009-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("COST"), load_series("^GSPC")
dates = weekly_dates(START, END, sorted(raw), facts0["prints"])
tax = T.load_taxonomy()
SRC = open(B.__file__, encoding="utf-8").read()


def module(*pairs):
    """A copy of build_cost with passages of its source replaced (the module on disk is untouched)."""
    src = SRC
    for a, b in pairs:
        assert src.count(a) == 1, a
        src = src.replace(a, b)
    m = types.ModuleType("variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    m.fiscal_year = functools.lru_cache(None)(m.fiscal_year)
    return m


def eps(f, table):       # {year: EPS} in every vintage that holds the year, and in a Q4 release's year
    for v in f["history_vintages"]:
        for y, e in table.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in table:
            a["eps_normalized"] = table[str(a["fy"])]


def reported(f):         # the quarters' growth and margins as reported, nothing taken out of the year-ago quarter
    for p in f["prints"]:
        r = p["raw"]
        zero = dict(ns=0, mf=0, cogs=0, op=0)
        gm = lambda s: (r["ns" + s] - r["cogs" + s]) / r["ns" + s] * 100
        om = lambda s: r["op" + s] / r["ns" + s] * 100
        r1, r2 = lambda x: round(x + 0.0, 1), lambda x: round(x + 0.0, 2)
        p.update(adjust=zero, adjust_prior=zero, adjust_note="", sales_pct=p["sales_pct_reported"], membership_pct=r1((r["mf"] / r["mf0"] - 1) * 100),
                 gross_margin=r2(gm("")), gross_margin_bp=r1((gm("") - gm("0")) * 100), op_margin=r2(om("")), op_margin_bp=r1((om("") - om("0")) * 100))


GAAP = {"1999": 1.11, "2005": 2.18, "2007": 2.37}
V = [("base", None, None, None)]
V.append(("EPS as reported in fiscal 1999, 2005 and 2007 ($1.11, $2.18, $2.37)", lambda f: eps(f, GAAP), None, None))
V.append(("fiscal 1999 alone as reported ($1.11)", lambda f: eps(f, {"1999": 1.11}), None, None))
V.append(("fiscal 2005 alone as reported ($2.18)", lambda f: eps(f, {"2005": 2.18}), None, None))
V.append(("fiscal 2007 alone as reported ($2.37)", lambda f: eps(f, {"2007": 2.37}), None, None))
V.append(("fiscal 2008 without its LIFO charge and settlement ($2.96)", lambda f: eps(f, {"2008": 2.96}), None, None))
V.append(("quarters as reported (nothing taken out of the year-ago quarter)", reported, None, None))
FX = {"Q1 FY09": 3, "Q2 FY09": 8, "Q3 FY09": 9, "Q1 FY10": 0}        # comparable sales without currency (and gasoline) less as reported
V.append(("BASE growth plus the comps' stated currency and gasoline effect", None,
          ('fwd = [latest["sales_pct"]] * 2', f'fwd = [round(latest["sales_pct"] + {FX!r}.get(latest["quarter"], 0), 1)] * 2'), None))
CX = {"Q1 FY09": 4, "Q2 FY09": 5, "Q3 FY09": 2, "Q1 FY10": 3}
V.append(("comparable sales without currency and gasoline from Q1 FY09 as the signal",
          lambda f: [p.update(comps_pct=CX[p["quarter"]]) for p in f["prints"] if p["quarter"] in CX], None, None))
V.append(("Q4 FY09 comparable sales at BEAR instead of n/r",
          lambda f: [p.update(comps_pct=-9, comps_us=-9, comps_intl=-9) for p in f["prints"] if p["quarter"] == "Q4 FY09"], None, None))
V.append(("BASE growth 3 points lower", None, ('fwd = [latest["sales_pct"]] * 2', 'fwd = [round(latest["sales_pct"] - 3, 1)] * 2'), None))
V.append(("BASE growth 3 points higher", None, ('fwd = [latest["sales_pct"]] * 2', 'fwd = [round(latest["sales_pct"] + 3, 1)] * 2'), None))
V.append(("a five-year P/E window", None, ("window = [d for d in days if d > minus_years(as_of, 10)]", "window = [d for d in days if d > minus_years(as_of, 5)]"), None))
SCORE = "def score_signal(val, base_f, bull_f, xbull_f, hib):\n"
for lab, n in (("BEAR", 1), ("XBULL", 4)):
    V.append((f"every data signal at {lab}", None, None, (SCORE, SCORE + f"    if xbull_f != 4.0:\n        return {n}\n")))

if START >= "2010":          # ── 2010-2013: the calls of that range (retro/README.md, "COST 2010-2013") ──
    RATE = 'fwd = [latest["sales_pct"]] * 2'
    r1 = lambda x: round(x + 0.0, 1)

    def growth(f, table):    # {quarter: (net sales factor or points, membership fee factor)}: the signals and, through sales_pct, BASE; the raw figures
        for p in f["prints"]:     # stay, so the variant skips check_print
            if p["quarter"] in table:
                p.update(table[p["quarter"]](p))

    NOCHECK = ("        check_print(p)\n", "        pass\n")
    scale = lambda a, b: lambda p: dict(sales_pct=r1(((1 + p["sales_pct"] / 100) * a / b - 1) * 100), membership_pct=r1(((1 + p["membership_pct"] / 100) * a / b - 1) * 100))
    WEEKS = {"Q4 FY12": scale(16, 17), "Q4 FY13": scale(17, 16)}
    MEXICO = {f"Q{q} FY11": (lambda p: dict(sales_pct=r1(p["sales_pct"] - 3))) for q in (1, 2, 3, 4)}      # "approximately three percentage points"
    ex = lambda p: int(re.search(r"([+-]\d+)%$", p["comps_ex"]).group(1))
    two = lambda n, x: (lambda f: eps(f, {n: x}))
    V = [V[0],
         ("fiscal 2007 as reported ($2.37)", two("2007", 2.37), None, None),
         ("fiscal 2005 as reported ($2.18)", two("2005", 2.18), None, None),
         ("fiscal 2011 without its LIFO charge ($3.42)", two("2011", 3.42), None, None),
         ("fiscal 2013 without the dividend's tax benefit ($4.49)", two("2013", 4.49), None, None),
         ("fiscal 2012 at 52/53 of its 53-week EPS ($3.82)", two("2012", 3.82), None, None),
         ("Q4 FY12 and Q4 FY13 growth at equal weeks", lambda f: growth(f, WEEKS), NOCHECK, None),
         ("fiscal 2011 quarters without the Mexico joint venture (3 points of net sales growth)", lambda f: growth(f, MEXICO), NOCHECK, None),
         ("BASE growth plus the comps' stated currency and gasoline effect", None,
          (RATE, 'fwd = [round(latest["sales_pct"] + int(__import__("re").search(r"([+-]\\d+)%$", latest["comps_ex"] or "+0%").group(1)) - (latest["comps_pct"] or 0), 1)] * 2'), None),
         ("comparable sales without currency and gasoline as the signal", lambda f: [p.update(comps_pct=ex(p)) for p in f["prints"] if p["published"] >= "2010"], None, None),
         ("closes before the special dividend's ex-date (2012-12-06) less the dividend, in proportion", None,
          ("    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}\n",
           "    px = {d: tuple(v * fx * (1 - 7 / raw['2012-12-05'][2] if d < '2012-12-06' <= as_of else 1) for v in hlc) for d, hlc in raw.items()}\n"), None),
         *[v for v in V if v[0].startswith(("BASE growth 3", "a five-year", "every data"))]]
if START >= "2014":          # ── 2014-2017: the calls of that range (retro/README.md, "COST 2014-2017") ──
    ex = lambda p: float(re.search(r"([+-][\d.]+)%$", p["comps_ex"]).group(1))
    SPECIAL = {"2012-12-06": 7, "2015-02-05": 5, "2017-05-08": 7}      # Yahoo's ex-dates
    many = lambda t: (lambda f: eps(f, t))

    def early(f):            # the Q2 FY14 release at its own date instead of its 8-K's
        next(p for p in f["prints"] if p["quarter"] == "Q2 FY14")["published"] = f["sources"]["CO48"]["published"] = "2014-03-06"

    keep = [v for v in V if v[0].startswith(("BASE growth 3", "a five-year", "every data", "fiscal 2007 as", "fiscal 2005 as", "fiscal 2013 without", "fiscal 2012 at"))]
    V = [V[0], *keep,
         ("fiscal 2015 without the dividend's tax benefit ($5.24)", many({"2015": 5.24}), None, None),
         ("fiscal 2017 without its tax benefit and legal and other matters ($5.82)", many({"2017": 5.82}), None, None),
         ("fiscal 2017 at 52/53 of its 53-week EPS ($5.97)", many({"2017": 5.97}), None, None),
         ("fiscal 2013, 2015 and 2017 without their priced items", many({"2013": 4.49, "2015": 5.24, "2017": 5.82}), None, None),
         ("Q4 FY17 growth at equal weeks", lambda f: growth(f, {"Q4 FY17": scale(16, 17)}), NOCHECK, None),
         ("the Q2 FY14 release at its own date, March 6, 2014", early, None, None),
         ("BASE growth plus the comps' stated currency and gasoline effect", None,
          (RATE, 'fwd = [round(latest["sales_pct"] + float(__import__("re").search(r"([+-][\\d.]+)%$", latest["comps_ex"]).group(1)) - latest["comps_pct"], 1)] * 2'), None),
         ("comparable sales without currency and gasoline as the signal", lambda f: [p.update(comps_pct=ex(p)) for p in f["prints"] if p["published"] >= "2010"], None, None),
         ("closes before each special dividend's ex-date less the dividend, in proportion", None,
          ("    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}\n",
           "    _cut = lambda d: math.prod(1 - a / raw[max(x for x in raw if x < e)][2] for e, a in %r.items() if d < e <= as_of)\n"
           "    _f = {e: _cut(e) for e in [min(raw)] + sorted(%r)}\n"
           "    px = {d: tuple(v * fx * _f[max(e for e in _f if e <= d)] for v in hlc) for d, hlc in raw.items()}\n" % (SPECIAL, SPECIAL)), None),
         ("ECOMMERCE left off the watch list", None, ('    if "ECOMMERCE" in [k for _, k, _ in live]:\n', '    if False:\n'), None)]
if START >= "2018":          # ── 2018-2021: the calls of that range (retro/README.md, "COST 2018-2021") ──
    SPECIAL = {**SPECIAL, "2020-12-01": 10}
    ITEMS = {"2013": 4.49, "2015": 5.24, "2017": 5.82, "2018": 7.00, "2019": 8.19, "2020": 9.96, "2021": 12.10}
    keep = [v for v in V if v[0].startswith(("BASE growth", "a five-year", "every data", "comparable sales without", "ECOMMERCE left", "fiscal 2012 at", "fiscal 2017 at"))]
    V = [V[0], *keep,
         ("fiscal 2018 without its stock-compensation tax benefit ($7.00)", many({"2018": 7.00}), None, None),
         ("fiscal 2019 without its non-recurring net benefit ($8.19)", many({"2019": 8.19}), None, None),
         ("fiscal 2020 without its COVID-19 costs ($9.96)", many({"2020": 9.96}), None, None),
         ("fiscal 2021 without its COVID-19 wages, asset write-off and special-dividend tax benefit ($12.10)", many({"2021": 12.10}), None, None),
         ("fiscal 2013, 2015 and 2017 to 2021 without their priced items", many(ITEMS), None, None),
         ("Q4 FY18 growth at equal weeks", lambda f: growth(f, {"Q4 FY18": scale(17, 16)}), NOCHECK, None),
         ("current-FY EPS as the last four quarters' EPS instead of the last full year's", None,
          ("        eps_now = eps_hist[last_fy]\n", '        eps_now = round(sum(p["eps_q"] for p in public[-4:]), 2)\n'), None),
         ("closes before each special dividend's ex-date less the dividend, in proportion", None,
          ("    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}\n",
           "    _cut = lambda d: math.prod(1 - a / raw[max(x for x in raw if x < e)][2] for e, a in %r.items() if d < e <= as_of)\n"
           "    _f = {e: _cut(e) for e in [min(raw)] + sorted(%r)}\n"
           "    px = {d: tuple(v * fx * _f[max(e for e in _f if e <= d)] for v in hlc) for d, hlc in raw.items()}\n" % (SPECIAL, SPECIAL)), None)]
if START >= "2022":          # ── 2022-2026: the calls of that range (retro/README.md, "COST 2022-2026") ──
    SPECIAL = {**SPECIAL, "2023-12-27": 15, "2026-11-24": 30}
    LATE = {"2022": 13.26, "2023": 14.69, "2024": 16.11, "2025": 17.99, "2026": 20.45}
    keep = [v for v in V if v[0].startswith(("BASE growth", "a five-year", "every data", "comparable sales without", "ECOMMERCE left", "current-FY EPS as"))]

    def no_ev(f):            # EV read as out of scope instead of on the watch list
        f["events"] = [e for e in f["events"] if e["theme"] != "EV"]
        for v in f["history_vintages"]:
            v.setdefault("theme_reads", {}).setdefault("EV", "EV is read as out of scope")

    CHARTER = 298 / 52604 * 1e4            # Q3 FY23's charge to merchandise costs, bp of net sales; the next year's quarter is read against it
    V = [V[0], *keep,
         ("fiscal 2022 without its priced items ($13.26)", many({"2022": 13.26}), None, None),
         ("fiscal 2023 without its charter shipping charges and tax benefit ($14.69)", many({"2023": 14.69}), None, None),
         ("fiscal 2024 without its tax benefits ($16.11)", many({"2024": 16.11}), None, None),
         ("fiscal 2025 without its tax benefit ($17.99)", many({"2025": 17.99}), None, None),
         ("fiscal 2026 without its tax benefit and tariff refunds ($20.45)", many({"2026": 20.45}), None, None),
         ("fiscal 2013, 2015 and 2017 to 2026 without their priced items", many({**ITEMS, **LATE}), None, None),
         ("fiscal 2023 at 52/53 of its 53-week EPS ($13.89)", many({"2023": 13.89}), None, None),
         ("Q4 FY23 and Q4 FY24 growth at equal weeks", lambda f: growth(f, {"Q4 FY23": scale(16, 17), "Q4 FY24": scale(17, 16)}), NOCHECK, None),
         ("Q3 FY23 margins without the charter shipping charge", lambda f: growth(f, {
             "Q3 FY23": lambda p: dict(gross_margin_bp=r1(p["gross_margin_bp"] + CHARTER), op_margin_bp=r1(p["op_margin_bp"] + CHARTER)),
             "Q3 FY24": lambda p: dict(gross_margin_bp=r1(p["gross_margin_bp"] - CHARTER), op_margin_bp=r1(p["op_margin_bp"] - CHARTER))}), NOCHECK, None),
         ("EV left off the watch list", no_ev, None, None),
         ("closes before each special dividend's ex-date less the dividend, in proportion", None,
          ("    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}\n",
           "    _cut = lambda d: math.prod(1 - a / raw[max(x for x in raw if x < e)][2] for e, a in %r.items() if d < e <= as_of)\n"
           "    _f = {e: _cut(e) for e in [min(raw)] + sorted(%r)}\n"
           "    px = {d: tuple(v * fx * _f[max(e for e in _f if e <= d)] for v in hlc) for d, hlc in raw.items()}\n" % (SPECIAL, SPECIAL)), None)]
if len(sys.argv) > 5:
    part, parts = int(sys.argv[4]), int(sys.argv[5])
    V = [V[0]] + V[1:][part - 1::parts]


def task(t):
    """One variant over every fourth date: {date: (model text, class, tier, gap)}; a model equal to the base's is not run again."""
    k, part, base = t
    name, ff, mm, ee = V[k]
    f = copy.deepcopy(facts0)
    if ff:
        ff(f)
    mod, eng = module(*(mm if isinstance(mm[0], tuple) else (mm,))) if mm else B, engine0
    if ee:
        assert eng.count(ee[0]) == 1
        eng = eng.replace(*ee)
    out, res = os.path.join(OUT, f"v{k}_{part}"), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates[part::4]:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, f, raw, spx, eng, out)
        path = os.path.join(out, d, "model.py")
        txt = open(path, encoding="utf-8").read()
        if base and base[d][0] == txt:
            res[d] = base[d]
            continue
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(path, run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (txt, q["price_state"], g["RESULT"]["signal_short"], g["RESULT"]["adj_gap"])
    shutil.rmtree(out)
    return k, res


if __name__ == "__main__":
    R = [{} for _ in V]
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for _, x in pool.imap_unordered(task, [(0, i, None) for i in range(4)]):
            R[0].update(x)
        for k, x in pool.imap_unordered(task, [(k, i, {d: R[0][d] for d in dates[i::4]}) for k in range(1, len(V)) for i in range(4)]):
            R[k].update(x)
    R = [{d: r[d][1:] for d in dates} for r in R]
    b = R[0]
    print("base:", dict(collections.Counter(x[0] for x in b.values())), dict(collections.Counter(x[1] for x in b.values())))
    for (name, *_), r in list(zip(V, R))[1:]:
        ch = [d for d in dates if r[d][0] != b[d][0]]
        mv = dict(collections.Counter(f"{b[d][0]}->{r[d][0]}" for d in ch))
        print(f"{name}: {len(ch)} classes, {sum(r[d][1] != b[d][1] for d in dates)} tiers {mv}" + (f" {ch[0]}..{ch[-1]}" if ch else ""))
