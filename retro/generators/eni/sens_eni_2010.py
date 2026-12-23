#!/usr/bin/env python3
"""How far each ENI 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/eni/sens_eni_2010.py <scratch-out>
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
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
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


def eps(table, vintages=None):
    """every EPS of the years in table, in the vintages, the Q4 releases and the recasts"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y, e in table.items():
            if y in v["eps_normalized"] and (vintages is None or v["fy_label"] in vintages):
                v["eps_normalized"][y] = e
    if vintages is None:
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a:
                a["eps_normalized"] = table.get(str(a["fy"]), a["eps_normalized"])
                for y, x in a.get("restates", {}).items():
                    x["eps_normalized"] = table.get(y, x["eps_normalized"])
        for r in f["recasts"]:
            r["eps_normalized"] = table.get(str(r["fy"]), r["eps_normalized"])
    return f


def from2004():
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_eur_b", "diluted_shares_m"):
            v[k] = {y: x for y, x in v[k].items() if y >= "2004"}
        v["pe_window_start"] = "2004-01-01"
    return f


def edit(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def next_day(f):
    days = sorted(raw)
    for p in f["prints"]:
        if p["published"] >= "2010-01-01" and "public by that day" in p["release_time"]:
            p["published"] = f["sources"][p["source"]]["published"] = next(d for d in days if d > p["published"])
            for x in f["guides"] + f["dividends"] + f["company_matters"]:
                if x["source"] == p["source"]:
                    x["published"] = p["published"]


def as_reported(f):
    """production on the updated conversion rates, against the year-ago figure on the old one"""
    for p in f["prints"]:
        if "net of updating" in p["production_note"]:
            p["raw"]["oe_kbd"] = float(p["production_note"].split(" vs ")[0].replace(",", ""))
            p["production_pct"] = round((p["raw"]["oe_kbd"] / p["raw"]["oe_prior_kbd"] - 1) * 100, 1)


ADJ = {str(y): round(facts0["adjusted_net_profit_m"][str(y)] / n, 2) for y, n in ((2001, 3911.9), (2002, 3826.9), (2003, 3778.4), (2004, 3771.7))}
ADJ.update({"2005": 2.46, "2006": 2.81, "2007": 2.58, "2008": 2.80, "2009": 1.44, "2010": 1.90, "2011": 1.92, "2012": 1.97})
V = {"EPS with the discontinued operations (2012 at €2.15)": (eps(facts0["total_eps"]), engine0, None),
     "the company's adjusted EPS for 2001-2012": (eps(ADJ), engine0, None),
     "2012 alone at the company's adjusted EPS (€1.97)": (eps({"2012": 1.97}), engine0, None),
     "IFRS years only: history and window from 2004": (from2004(), engine0, None),
     "2001 without its non-recurring items, derived (€1.47)": (eps({"2001": 1.47}), engine0, None),
     "BASE on the latest quarter's production growth": (facts0, engine0, ('    fwd = [latest["sales_pct"]] * 2\n', '    fwd = [latest["production_pct"]] * 2\n')),
     "a five-year P/E window": (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and")),
     "no net share change in BASE": (facts0, engine0.replace("+ MARGIN_CONTRIB + BUYBACK,", "+ MARGIN_CONTRIB,"), None),
     "eleven years kept from a Q4 release to the 20-F": (facts0, engine0, ('while len(h["eps_normalized"]) > 10:', 'while len(h["eps_normalized"]) > 11:')),
     "the March statements and the interim report not used before the 20-F": (edit(lambda f: f.update(recasts=[])), engine0, None),
     "production as reported, the new conversion rates included": (edit(as_reported), engine0, None),
     "the five Friday releases moved to the next trading day": (edit(next_day), engine0, None),
     "the €1.10 dividend intended for 2013 used from 2013-03-15": (edit(lambda f: f["dividends"].append(
         {"published": "2013-03-15", "source": "EN55", "annual": 1.10, "note": "intended"})), engine0, None)}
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
