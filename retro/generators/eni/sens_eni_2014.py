#!/usr/bin/env python3
"""How far each ENI 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/eni/sens_eni_2014.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_eni as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series(B.SYMBOL), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_eni with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_eni_variant")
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
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def diff(a, b):
    mv = {}
    for d in dates:
        if a[d][0] != b[d][0]:
            k = f"{a[d][0]}->{b[d][0]}"
            mv[k] = mv.get(k, 0) + 1
    ch = [d for d in dates if a[d][0] != b[d][0]]
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


def edit(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def put(h, y, e, note=None):
    """one year's EPS in a vintage (e None: the year is excluded)"""
    h["eps_normalized"].pop(y, None)
    x = h.setdefault("eps_excluded", {})
    x.pop(y, None)
    if e is None:
        x[y] = note
    else:
        h["eps_normalized"][y] = e
        h["eps_normalized"] = dict(sorted(h["eps_normalized"].items(), key=lambda kv: int(kv[0])))


vint = lambda f, fy: next(v for v in f["history_vintages"] if v["fy_label"] == fy)
q4 = lambda f, y: next(p for p in f["prints"] if p["quarter"] == f"Q4 {y}")["fy_actual"]
NEW = [y for y in ("FY13", "FY14", "FY15", "FY16")]


def keep_2014(f):
    """FY2014 at the EPS each document reports: 0.37, 0.36, 0.03 and 0.48"""
    q4(f, 2014)["eps_normalized"] = 0.37
    next(r for r in f["recasts"] if r["fy"] == 2014)["eps_normalized"] = 0.36
    put(vint(f, "FY14"), "2014", 0.36)
    put(vint(f, "FY15"), "2014", 0.03)
    q4(f, 2015)["restates"]["2014"] = {"revenue_eur_b": 93.187, "eps_normalized": 0.03}


def table(t):
    """t: vintage or Q4 year -> {year: EPS}; years not named keep theirs"""
    def fn(f):
        for v in f["history_vintages"]:
            for y, e in t.get(v["fy_label"], {}).items():
                if y in v["eps_normalized"] or y in v.get("eps_excluded", {}):
                    put(v, y, e)
        for y in (2013, 2014, 2015, 2016):
            e = t.get(f"Q4 {y}", {})
            a = q4(f, y)
            if str(y) in e:
                a["eps_normalized"] = e[str(y)]
            for yy, z in e.items():
                if yy != str(y):
                    x = a["restates"].setdefault(yy, {})
                    x.pop("excluded_note", None)
                    x["eps_normalized"] = z
            for r in f["recasts"]:
                if r["fy"] == y and str(y) in e:
                    r["eps_normalized"] = e[str(y)]
    return fn


def next_day(f):
    days = sorted(raw)
    for p in f["prints"]:
        if p["published"] >= "2014-01-01" and "public by that day" in p["release_time"]:
            p["published"] = f["sources"][p["source"]]["published"] = next(d for d in days if d > p["published"])
            for x in f["guides"] + f["dividends"] + f["company_matters"]:
                if x["source"] == p["source"]:
                    x["published"] = p["published"]


def net_rate(f):
    """the 5 thousand barrels a day the new conversion rate adds in 2016 taken out"""
    for p in f["prints"]:
        if p["fy"] == 2016:
            p["raw"]["oe_kbd"] -= 5
            p["production_pct"] = round((p["raw"]["oe_kbd"] / p["raw"]["oe_prior_kbd"] - 1) * 100, 1)


old = {str(y): round(facts0["adjusted_net_profit_m"][str(y)] / n, 2) for y, n in ((2004, 3771.7),)}
old.update({"2005": 2.46, "2006": 2.81, "2007": 2.58, "2008": 2.80, "2009": 1.44, "2010": 1.90, "2011": 1.92, "2012": 1.97})
S13, S14, S15 = 1.22, 1.03, round(336 / 3601.1, 2)          # the releases' adjusted figures; 2015 with Saipem's and Versalis's intercompany effects put back (standalone)
ADJ = {"FY12": old, "FY13": {**old, "2013": S13}, "FY14": {**old, "2013": S13, "2014": S14}, "FY15": {**old, "2013": round(3854 / 3622.8, 2), "2014": round(3854 / 3610.4, 2), "2015": S15},
       "FY16": {**old, "2013": round(3854 / 3622.8, 2), "2014": round(3723 / 3610.4, 2), "2015": round(803 / 3601.1, 2)},
       "Q4 2013": {"2013": S13, "2012": 1.97}, "Q4 2014": {"2014": S14}, "Q4 2015": {"2015": S15}}
T20 = facts0["total_eps_by_20f"]
TOT = {"FY12": facts0["total_eps"], "FY13": {**facts0["total_eps"]}, "FY14": {**facts0["total_eps"]},
       "FY15": {**facts0["total_eps"], **{y: T20["2015"][y] for y in ("2011", "2012", "2013")}}, "FY16": {**facts0["total_eps"], "2012": T20["2016"]["2012"], "2013": T20["2016"]["2013"], "2014": T20["2016"]["2014"]}}
out14 = "excluded in this variant"
V = {"FY2014 kept as reported throughout (€0.37, 0.36, 0.03)": (edit(keep_2014), engine0, None),
     "FY2014 still excluded in the 20-F for FY2016 (€1.60 of 2013 stands)": (edit(lambda f: put(vint(f, "FY16"), "2014", None, out14)), engine0, None),
     "FY2015 at the derived €0.15 without its special items, from the Q4 2016 release": (edit(lambda f: (q4(f, 2016)["restates"].update({"2015": {"revenue_eur_b": 72.286, "eps_normalized": 0.15}}),
                                                                                            put(vint(f, "FY16"), "2015", 0.15))), engine0, None),
     "FY2012 excluded in the 20-F for FY2015 (€0.58)": (edit(lambda f: put(vint(f, "FY15"), "2012", None, out14)), engine0, None),
     "2009 excluded, its days out of the window": (edit(lambda f: [put(v, "2009", None, out14) for v in f["history_vintages"] if v["fy_label"] in ("FY12", "FY13", "FY14", "FY15", "FY16")]), engine0, None),
     "the company's adjusted EPS, FY2016 (a loss) excluded": (edit(table(ADJ)), engine0, None),
     "EPS with the discontinued operations": (edit(table(TOT)), engine0, None),
     "BASE on the latest quarter's production growth": (facts0, engine0, ('    fwd = [latest["sales_pct"]] * 2\n', '    fwd = [latest["production_pct"]] * 2\n')),
     "a five-year P/E window": (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and")),
     "no net share change in BASE": (facts0, engine0.replace("+ MARGIN_CONTRIB + BUYBACK,", "+ MARGIN_CONTRIB,"), None),
     "eleven years kept from a Q4 release to the 20-F": (facts0, engine0, ("while len(reported(h)) > 10:", "while len(reported(h)) > 11:")),
     "the March statements and the interim report not used before the 20-F": (edit(lambda f: f.update(recasts=[r for r in f["recasts"] if r["published"] < "2014"])), engine0, None),
     "production without the new conversion rate of 2016": (edit(net_rate), engine0, None),
     "the six Friday releases moved to the next trading day": (edit(next_day), engine0, None),
     "the €0.80 dividend intended for 2015 used from 2015-03-16": (edit(lambda f: f["dividends"].append(
         {"published": "2015-04-08", "source": "EN79", "annual": 0.80, "note": "intended"}) or f["dividends"].append({"published": "2015-03-16", "source": "EN79", "annual": 0.80, "note": "intended"})), engine0, None)}
for lab, k in (("BEAR", 0), ("XBULL", 3)):       # every data signal at its BEAR or XBULL value
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = engine0[i0:i1]
    keys = {"production": 'float(LATEST["production_pct"])', "gas": 'float(LATEST["gas_pct"])', "revenue": 'float(LATEST["sales_pct"])',
            "refining": 'float(LATEST["refining_pct"])',
            "pretax_margin": 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'}
    for name, key in keys.items():
        assert blk.count(key) == 1, key
        blk = blk.replace(key, f"{B.ENGINE_THRESHOLDS[name][k]}.0")
    V[f"every data signal at its {lab} value"] = (facts0, engine0[:i0] + blk + engine0[i1:], None)


def one(i):
    if i < 0:
        return classify_all(facts0, engine0, "main")
    f, e, sub = V[list(V)[i]]
    return classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B)


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        res = pool.imap(one, range(-1, len(V)))
        base = next(res)
        cnt = lambda j: {k: sum(x[j] == k for x in base.values()) for k in sorted({x[j] for x in base.values()})}
        print("main:", cnt(0), cnt(1), flush=True)
        for name, r in zip(V, res):
            c, t, mv, span = diff(base, r)
            print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
