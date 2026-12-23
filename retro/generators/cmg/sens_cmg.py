#!/usr/bin/env python3
"""How far each CMG judgement call moves the classes: rebuild the dates with one encoding changed (in memory, into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/cmg/sens_cmg.py <scratch-out> [START END [PART PARTS]]      # default 2008-01-01 2009-12-31; 2010-01-04 2013-12-31, 2014-01-06 2017-12-31,
                                                                                       # 2018-01-01 2021-12-31 and 2022-01-03 2026-12-18 add their ranges' calls

PART of PARTS (1 2, then 2 2) runs a share of the list, so that no run is long.
"""
import collections, contextlib, copy, functools, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_cmg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

T.chart = functools.lru_cache(None)(T.chart)          # a pure function, cached for speed

START, END = sys.argv[2:4] if len(sys.argv) > 3 else ("2008-01-01", "2009-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("CMG"), load_series("^GSPC")
dates = weekly_dates(START, END, sorted(raw), facts0["prints"])
tax = T.load_taxonomy()
SRC = open(B.__file__, encoding="utf-8").read()


def module(*pairs):
    """A copy of build_cmg with passages of its source replaced (the module on disk is untouched)."""
    src = SRC
    for a, b in pairs:
        assert src.count(a) == 1, a
        src = src.replace(a, b)
    m = types.ModuleType("variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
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


def from_2005(f):        # the history without 2004, the first year after the losses
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_usd_m", "diluted_shares_m"):
            v[k].pop("2004", None)
        v["eps_first_excluded"]["2004"] = 0.24


def shares(f, table):
    for v in f["history_vintages"]:
        v["diluted_shares_m"].update({y: x for y, x in table.items() if y in v["diluted_shares_m"]})


FWD = 'fwd = [latest["revenue_pct"]] * 2'
NOW = "    eps_now = eps_hist[last_fy]\n"
WIN = 'window = [d for d in days if d > minus_years(as_of, 10) and d >= h["listing"]]'
BB = "BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))"
XB = '    "XBULL": max(_cagr(EPS_NORM[y - 2], EPS_NORM[y], 2) for y in _FY[2:] if y - 2 in EPS_NORM),'
XB0 = '    "XBULL": max([_cagr(EPS_NORM[y - 2], EPS_NORM[y], 2) for y in _FY[2:] if y - 2 in EPS_NORM] or [0]),'
SCORE = "def score_signal(val, base_f, bull_f, xbull_f, hib):\n"
V = [("base", None, None, None),
     ("2005 as reported ($1.43)", lambda f: eps(f, {"2005": 1.43}), None, None),
     ("2005 excluded", lambda f: [v["eps_normalized"].pop("2005", None) for v in f["history_vintages"]],
      ('revenue_usd_m=trim(h["revenue_usd_m"])', 'revenue_usd_m=h["revenue_usd_m"]'),
      (("min(0.0, min(EPS_YOY))", "min(0.0, min(EPS_YOY or [0]))"), ("for y in _FY[2:] if y - 2", "for y in _FY[1:] if y - 2"))),
     ("2004 taxed at 2005's 42.6% rate ($0.14)", lambda f: eps(f, {"2004": 0.14}), None, None),
     ("the history from 2005, without 2004", from_2005, None, (XB, XB0)),
     ("the last four quarters' EPS as current-year EPS", None, (NOW, '    eps_now = {2: 1.93, 3: 2.13}.get(len(public)) or round(sum(p["eps_q"] for p in public[-4:]), 2)\n'), None),
     ("current-year EPS at the long-term words' 25% on the last full year", None, (NOW, "    eps_now = round(eps_hist[last_fy] * 1.25, 2)\n"), None),
     ("no net share issuance in BASE", None, None, (BB, "BUYBACK           = 0.0")),
     ("net share issuance from 2006, after the listing", lambda f: shares(f, {"2004": 32.465, "2005": 32.465}), None, None),
     ("BASE growth 3 points lower", None, (FWD, 'fwd = [round(latest["revenue_pct"] - 3, 1)] * 2'), None),
     ("BASE growth 3 points higher", None, (FWD, 'fwd = [round(latest["revenue_pct"] + 3, 1)] * 2'), None),
     ("a one-year P/E window", None, (WIN, 'window = [d for d in days if d > minus_years(as_of, 1) and d >= h["listing"]]'), None),
     ("the P/E window without the first six months of trading", None, (WIN, 'window = [d for d in days if d > minus_years(as_of, 10) and d >= "2006-07-26"]'), None),
     ("rule T on 2002-2006, without the prospectus's 2001", None, None,
      (('-60.0, 90.0, 230.0, 540.0', '0.0, 120.0, 240.0, 540.0'), ('11.0, 31.0, 52.0, 94.0', '13.0, 31.0, 49.0, 56.0'), ('20.0, 260.0, 500.0, 1160.0', '140.0, 260.0, 380.0, 1020.0')))]
if END > "2010":              # the calls of 2010-2013
    prelim = '    if [w for w in facts["quarter_words"] if w["published"] <= as_of and w["quarter"] not in {p["quarter"] for p in public}]:\n'
    V += [("the EPS of FY11 without the $0.05 investment loss ($6.81)", lambda f: eps(f, {"2011": 6.81}), None, None),
          ("the EPS of FY12 with the $0.10 of 2012 tax credits booked in 2013 ($8.85)", lambda f: eps(f, {"2012": 8.85}), None, None),
          ("the preliminary Q4 2012 figures as fields: $6.80 plus $1.92-1.97, revenue +17.2%", None,
           ((NOW, NOW + prelim + "        eps_now = 8.745\n"), (FWD, FWD + "\n" + prelim + "        fwd = [17.2] * 2")), None),
          ("the net share change since FY06, after the listing year", None, None,
           (BB, "BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[max(2006, min(SHARES_HIST))], max(SHARES_HIST) - max(2006, min(SHARES_HIST)))"))]
if START > "2014":            # the calls of 2014-2017
    V = [v for v in V if not v[0].startswith(("current-year EPS at the long-term words", "the preliminary Q4 2012"))]      # not of this range
    ttm = 'round(sum(p["eps_q"] for p in public[-4:]), 2)'
    GD = '        eps_now = guided[0]["eps"]\n'
    said = '    for w in [w for w in facts["quarter_words"] if w["published"] <= as_of and w["quarter"][:2] == "Q4" and w["quarter"] not in {p["quarter"] for p in public}]:\n'
    V += [("the 2017 EPS target unused: FY16's $0.77 stands", lambda f: f["guides"].clear(), None, None),
          ("the 2017 EPS target replaced by the last four quarters' EPS from the Q3 2017 print on", None, (GD, GD + f'        if latest["quarter"] == "Q3 2017":\n            eps_now = {ttm}\n'), None),
          ("the 2017 EPS target replaced by the last four quarters' EPS throughout", None, (GD, f"        eps_now = {ttm}\n"), None),
          ("FY16 without the ShopHouse charge ($1.04)", lambda f: eps(f, {"2016": 1.04}), None, None),
          ("FY16 left out of the history and its days out of the window", None,
           (('    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}\n', '    eps_hist = {int(k): v for k, v in h["eps_normalized"].items() if k != "2016"}\n'),
            ("    cur_fy = last_fy + 1\n", '    cur_fy = max(int(k) for k in h["eps_normalized"]) + 1\n'),
            (WIN, WIN + "\n    if cur_fy >= 2017:\n        window = [d for d in window if d[:4] != '2016']")), None),
          ("FY16's days out of the P/E window, the year kept in the history", None, (WIN, WIN + "\n    if cur_fy >= 2017:\n        window = [d for d in window if d[:4] != '2016']"), None),
          ("the nine months plus the expected or preliminary Q4 EPS as current-year EPS (2015, 2016)", None,
           (NOW, NOW + said + '        q4 = {"CG53": 2.65, "CG54": 1.80, "CG62": 0.54}.get(w["source"])\n        eps_now = round(sum(p["eps_q"] for p in public[-3:]) + q4, 2) if q4 else eps_now\n'), None)]
if START >= "2018":           # the calls of 2018-2021; those on years no longer in the history, and on quarters before the range, leave
    V = [v for v in V if not v[0].startswith(("2004", "2005", "the history from 2005", "net share issuance from 2006", "the net share change since FY06", "the nine months plus",
                                              "the P/E window without the first six months"))]
    TOT = {"Q2 2018": (41939, 0), "Q3 2018": (26038, 30000), "Q4 2018": (22728, 0), "Q1 2019": (7531, 0), "Q2 2019": (24336, 41939), "Q3 2019": (12513, 26039), "Q4 2019": (9938, 22728),
           "Q1 2020": (12793, 7531), "Q2 2020": (3698, 24336), "Q3 2020": (35648, 12513), "Q4 2020": (14033, 9938), "Q1 2021": (28550, 12793), "Q2 2021": (27780, 3698), "Q3 2021": (9343, 35648)}

    def op_adj(f):            # the releases' total non-GAAP adjustments before tax, USD thousands, added back to income from operations
        for p in f["prints"]:
            u, w = p["raw"]["cur"], p["raw"]["prior"]
            a, b = TOT.get(p["quarter"], (0, 0))
            u["op"] += a
            w["op"] += b
            p.update(op_margin=round(B.op_margin(u) + 0.0, 2), op_margin_bp=round((B.op_margin(u) - B.op_margin(w)) * 100 + 0.0, 1))

    REP = {"2017": 6.17, "2018": 6.31, "2019": 12.38, "2020": 12.52}
    V += [("EPS as reported for every year (FY17 $6.17, FY18 $6.31, FY19 $12.38, FY20 $12.52)", lambda f: eps(f, REP), None, None),
          ("FY17 at the reported $6.17 throughout", lambda f: eps(f, {"2017": 6.17}), None, None),
          ("FY17 at $6.81 from its own release on, before the company published it", lambda f: eps(f, {"2017": 6.81}), None, None),
          ("FY17 without its $0.21 tax benefit ($5.96, then $6.60)", lambda f: [eps(f, {"2017": 5.96}), [v["eps_normalized"].update({"2017": 6.60}) for v in f["history_vintages"] if v["fy_label"] in ("FY18", "FY19", "FY20")]], None, None),
          ("the operating margin signal without the releases' one-offs", op_adj, None, None),
          ("one quarter's comparable sales words of 2021 as BASE growth (17%, 29%, 12.5%)", None,
           (FWD, FWD + '\n    fwd = [{"Q4 2020": 17.0, "Q1 2021": 29.0, "Q2 2021": 12.5, "Q3 2021": 12.5}.get(latest["quarter"], fwd[0])] * 2'), None)]
if START >= "2022":           # the calls of 2022-2026; those on facts no longer in force leave
    V = [v for v in V if not v[0].startswith(("the 2017 EPS target", "FY17 ", "EPS as reported", "one quarter's comparable sales words of 2021", "the EPS of FY11"))]
    TOT.update({"Q4 2021": (28037, 14033), "Q1 2022": (3653, 28550), "Q2 2022": (323, 27780), "Q3 2022": (6999, 9343), "Q4 2022": (5716, 28037), "Q1 2023": (0, 3653), "Q2 2023": (11995, 323),
                "Q3 2023": (1334, 6999), "Q4 2023": (5591, 5716), "Q1 2024": (13275, 0), "Q2 2024": (9791, 11995), "Q3 2024": (-21115, 1334), "Q4 2024": (11574, 5591), "Q1 2025": (11877, 13275),
                "Q2 2025": (16897, 9791), "Q3 2025": (8058, -21115), "Q4 2025": (-828, 11574), "Q1 2026": (17647, 11877), "Q2 2026": (18204, 16897), "Q3 2026": (5814, 8058)})

    def reported(f):          # each year at the reported EPS, on the share basis of the 10-K it comes from
        for v in f["history_vintages"]:
            v["eps_normalized"] = {y: v["eps_gaap"][y] for y in v["eps_normalized"]}
            if "shares_sources" in v:
                v["eps_sources"] = dict(v["shares_sources"])
        for p in f["prints"]:
            if p.get("fy_actual") and p["fy"] == 2021:
                p["fy_actual"]["eps_normalized"] = 22.90

    def fy23(f):              # FY23 at $44.86 / 50 after the split, not at the $0.90 the Q4 2024 release prints
        for v in f["history_vintages"]:
            if v["eps_normalized"].get("2023") == 0.9:
                v["eps_normalized"]["2023"] = 44.86 / 50

    def rlm26(f):             # Q1 2026 at the release's margin without the legal costs in labor, 23.7%
        for p in f["prints"]:
            if p["quarter"] == "Q1 2026":
                p["raw"]["cur"]["labor"] -= 11875
                u, w = p["raw"]["cur"], p["raw"]["prior"]
                p.update(rl_margin=round(B.rl_margin(u) + 0.0, 2), rl_margin_bp=round((B.rl_margin(u) - B.rl_margin(w)) * 100 + 0.0, 1))

    V += [("EPS as reported for every year", reported, None, None),
          ("FY23 at $0.8972 on the new share basis throughout", fy23, None, None),
          ("Q1 2026's restaurant level margin without the legal costs in labor", rlm26, None, None),
          ("the comparable sales words for Q2 2022 (10% to 12%) as BASE growth", None, (FWD, FWD + '\n    fwd = [10.0, 12.0] if latest["quarter"] == "Q1 2022" else fwd'), None),
          ("BULL from FY17, the year after FY16, from the FY25 vintage on", None, None,
           ('    "BULL":  _cagr(EPS_NORM[_FY[0]], EPS_NORM[_FY[-1]], _FY[-1] - _FY[0]),', '    "BULL":  _cagr(EPS_NORM[max(_FY[0], 2017)], EPS_NORM[_FY[-1]], _FY[-1] - max(_FY[0], 2017)) if _FY[0] == 2016 else _cagr(EPS_NORM[_FY[0]], EPS_NORM[_FY[-1]], _FY[-1] - _FY[0]),'))]
for lab, n in (("BEAR", 1), ("XBULL", 4)):
    V.append((f"every data signal at {lab}", None, None, (SCORE, SCORE + f"    if xbull_f != 4.0:\n        return {n}\n")))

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
    for x, y in ((ee if isinstance(ee[0], tuple) else (ee,)) if ee else ()):
        assert eng.count(x) == 1, x
        eng = eng.replace(x, y)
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
