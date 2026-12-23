#!/usr/bin/env python3
"""How far each ENI 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/eni/sens_eni_2018.py <scratch-out>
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
YV = ("FY17", "FY18", "FY19", "FY20")
OUTN = "excluded in this variant"


def each(t):
    """t: {year: EPS or None}, put into every vintage, Q4 print and recast in force from 2018 on that holds the year"""
    def fn(f):
        for v in f["history_vintages"]:
            if v["fy_label"] in ("FY16",) + YV:
                for y, e in t.items():
                    if y in v["eps_normalized"] or y in v.get("eps_excluded", {}):
                        put(v, y, e, OUTN)
        for y in (2017, 2018, 2019):
            if str(y) in t:
                q4(f, y)["eps_normalized"] = t[str(y)]
                for r in f["recasts"]:
                    if r["fy"] == y:
                        r["eps_normalized"] = t[str(y)]
    return fn


def next_day(f):
    days = sorted(raw)
    for p in f["prints"]:
        if p["published"] >= "2018-01-01" and "public by that day" in p["release_time"]:
            p["published"] = f["sources"][p["source"]]["published"] = next(d for d in days if d > p["published"])
            for x in f["guides"] + f["dividends"] + f["company_matters"]:
                if x["source"] == p["source"]:
                    x["published"] = p["published"]


def net_rate(f):
    """the barrels a day that the new conversion rates add (9 thousand in 2019, 16 thousand in 2020) taken out where a release states them"""
    for p in f["prints"]:
        x = {"Q3 2019": 9, "Q4 2019": 9, "Q3 2020": 16, "Q4 2020": 16}.get(p["quarter"])
        if x:
            p["raw"]["oe_kbd"] -= x
            p["production_pct"] = round((p["raw"]["oe_kbd"] / p["raw"]["oe_prior_kbd"] - 1) * 100, 1)


def with_adnoc(f):
    for p in f["prints"]:
        if p.get("refining_with_adnoc_mt"):
            p["raw"]["ref_mt"] = p["refining_with_adnoc_mt"]
            p["refining_pct"] = round((p["raw"]["ref_mt"] / p["raw"]["ref_prior_mt"] - 1) * 100, 1)


def intended(f):
    """the dividend each strategic plan intends for the year under way, used from the plan's date"""
    for d, x in (("2018-03-19", 0.83), ("2019-03-18", 0.86), ("2020-03-02", 0.89)):
        src = next(m["source"] for m in f["company_matters"] if m["key"] == "dividend" and m["published"] == d)
        f["dividends"].append({"published": d, "source": src, "annual": x, "note": "intended"})
        for v in f["history_vintages"]:
            if v["published"][:4] == d[:4]:
                v["dividend_annual"] = x


ADJ = {"2005": 2.46, "2006": 2.81, "2007": 2.58, "2008": 2.80, "2009": 1.44, "2010": 1.90, "2011": 1.92, "2012": 1.97, "2013": round(3854 / 3622.8, 2), "2014": round(3723 / 3610.4, 2),
       "2015": round(803 / 3601.1, 2), "2017": round(2379 / 3601, 2), "2018": round(4583 / 3601, 2), "2019": round(2876 / 3592, 2)}
T20 = facts0["total_eps_by_20f"]
V = {"FY2019 kept as reported (€0.04)": (edit(each({"2019": 0.04})), engine0, None),
     "FY2019 at the derived €0.84 without its special items": (edit(each({"2019": round((148 + 2885) / 3592, 2)})), engine0, None),
     "FY2015 at the derived €0.01 without its special items, from the 20-F for FY2017": (edit(lambda f: [put(vint(f, v), "2015", 0.01) for v in YV]), engine0, None),
     "FY2014 excluded throughout": (edit(each({"2014": None})), engine0, None),
     "FY2017 at the derived €0.70 without its special items": (edit(each({"2017": round((3374 - 839) / 3601, 2)})), engine0, None),
     "the company's adjusted EPS, FY2016 and FY2020 (losses) excluded": (edit(each(ADJ)), engine0, None),
     "EPS with the discontinued operations (2012 to 2014)": (edit(each({y: T20["2016"][y] for y in ("2012", "2013", "2014")})), engine0, None),
     "2009 excluded, its days out of the window": (edit(each({"2009": None})), engine0,
                                                    ('assert y0 not in h.get("eps_excluded", {}), (as_of, y0, "an excluded year leaves the ten: decide its text first")', 'h["eps_excluded"].pop(y0, None)')),
     "BASE on the latest quarter's production growth": (facts0, engine0, ('    fwd = [latest["sales_pct"]] * 2\n', '    fwd = [latest["production_pct"]] * 2\n')),
     "a five-year P/E window": (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and")),
     "no net share change in BASE": (facts0, engine0.replace("+ MARGIN_CONTRIB + BUYBACK,", "+ MARGIN_CONTRIB,"), None),
     "eleven years kept from a Q4 release to the 20-F": (facts0, engine0, ("while len(reported(h)) > 10:", "while len(reported(h)) > 11:")),
     "the March statements not used before the 20-F": (edit(lambda f: f.update(recasts=[r for r in f["recasts"] if r["published"] < "2018"])), engine0, None),
     "production without the new conversion rates": (edit(net_rate), engine0, None),
     "refining throughputs of Q1 and Q2 2020 with ADNOC Refining, against none a year ago": (edit(with_adnoc), engine0, None),
     "the 13 Friday releases moved to the next trading day": (edit(next_day), engine0, None),
     "only the Board's proposals as dividends (no €0.36 before 2021-02-19, no €0.86 from 2021-07-30)": (
         edit(lambda f: f.update(dividends=[d for d in f["dividends"] if d["published"] not in ("2020-07-31", "2021-07-30")])), engine0, None),
     "the dividends the strategic plans intend, from the plans' dates": (edit(intended), engine0, None)}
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
