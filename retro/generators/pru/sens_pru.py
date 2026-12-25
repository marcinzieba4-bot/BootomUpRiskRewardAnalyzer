#!/usr/bin/env python3
"""How far each PRU 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pru/sens_pru.py <scratch-out> [--part 1/2]
"""
import contextlib
import copy
import io
import json
import multiprocessing
import os
import re
import runpy
import shutil
import sys
import types
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import build_pru as B  # noqa: E402
import retro_tool as T  # noqa: E402

argv = sys.argv[1:]
opt = lambda k, x: (argv.pop(argv.index(k) + 1), argv.remove(k))[0] if k in argv else x
PART, PARTS = map(int, opt("--part", "1/1").split("/"))
OUT = argv[0]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
# the two ranges the series was built in: it has 2008-12-31 and no 2009-01-02
dates = [d for r in (("2008-01-01", "2008-12-31"), ("2009-01-05", "2009-12-31")) for d in B.weekly_dates(*r, sorted(raw), facts0["prints"])]
assert len(dates) == 105
tax = T.load_taxonomy()


def variant(*pairs):
    """A copy of build_pru with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_pru_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def facts_with(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def set_eps(f, m):
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: e for y, e in m.items() if y in v["eps_normalized"]})


def guided(f):
    """The company's adjusted operating income per share: 2002-2006 from the investor day slides of 2007-12-04 (2006 as in the release of
    2008-02-06), 2007 from that release, 2008 from the release of 2009-02-04 (a profit on that basis, so the year is back in), and
    every guide on it."""
    set_eps(f, {"2002": 2.00, "2003": 2.51, "2004": 3.59, "2005": 4.81, "2006": 6.06, "2007": 7.31})
    v = f["history_vintages"][2]
    v["eps_normalized"].update({"2007": 7.21, "2008": 2.69})
    v["eps_excluded"] = {}
    for g in f["guides"]:
        m = re.search(r"range of \$([\d.]+) to \$([\d.]+)", g["text"])
        if m:
            g["eps_lo"], g["eps_hi"] = float(m.group(1)), float(m.group(2))


def from_year(f, y0):
    for v in f["history_vintages"]:
        v["pe_window_start"] = f"{y0}-01-01"
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_sources", "shares_sources"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}


def flat(f):
    for v in f["history_vintages"]:
        v["diluted_shares_m"] = {y: 480.0 for y in v["diluted_shares_m"]}


def ex_aoci(f):
    for p in f["prints"]:
        a, b = [float(x) for x in re.findall(r"\d+\.\d\d", p["rows"][-1])][:2]
        p["raw"]["bvps"], p["raw"]["bvps_prior"] = a, b
        p["bvps_pct"] = B.derived(p["raw"])["bvps_pct"]


def with_other(f):
    """The premium line with asset management fees and other income in it (MET's three lines), at the frozen thresholds."""
    for p in f["prints"]:
        r = p["raw"]
        p["pf_pct"] = round(((r["premiums_m"] + r["fees_m"] + r["other_m"]) / (r["premiums_prior_m"] + r["fees_prior_m"] + r["other_prior_m"]) - 1) * 100, 1)


def eps_from_release(f):
    """FY2007's EPS as the anchor from its results release, three weeks before the 10-K."""
    f["guides"].append({"published": "2008-02-07", "source": "PR13", "fy": 2007, "eps_lo": 7.58, "eps_hi": 7.58, "text": "test"})


def early(f):
    """Every quarter and the 10-K's year at the day of the results release (their GAAP lines were not public then: a test only)."""
    rel = {s["quarter"]: s["published"] for s in f["releases"]}
    for p in f["prints"]:
        p["published"] = rel.get(p["quarter"], p["published"])
    f["history_vintages"][1]["published"], f["history_vintages"][2]["published"] = rel["Q4 2007"], rel["Q4 2008"]
    for s in f["sources"].values():
        s["published"] = min(s["published"], next((rel[p["quarter"]] for p in f["prints"] if f["sources"][p["source"]] is s and p["quarter"] in rel), s["published"]))


def keep_2008(f):
    """FY2008 not excluded: its loss cannot carry a P/E, so FY2008's days keep FY07's EPS (the window without a gap)."""
    v = f["history_vintages"][2]
    v["eps_normalized"]["2008"], v["eps_excluded"] = 7.58, {}


def consolidated(f):
    """Total revenues, premiums, benefits, investment income and pre-tax income of the whole company, the Closed Block Business in."""
    COL = {"revenue": "Total revenues", "premiums": "Premiums", "fees": "Policy charges", "nii": "Net investment income", "benefits": "Policyholders’ benefits",
           "pretax": "INCOME"}
    cells = lambda r: [0.0 if c.strip() == "—" else float(re.sub(r"[^\d.]", "", c)) * (-1 if "(" in c else 1) for c in r.split("|")[1:]]
    for p in f["prints"]:
        for k, lab in COL.items():
            rows = [cells(r) for r in p["rows"] if (r.startswith(lab) and "per share" not in r and len(r.split("|")) == 7)]
            now, prior = rows[0][2], rows[0][5]
            if p["q"] == 4:
                now, prior = now - rows[1][2], prior - rows[1][5]
            p["raw"][f"{k}_m"], p["raw"][f"{k}_prior_m"] = now, prior
        p["raw"]["revenue_prev_q_m"] = None
        p.update(B.derived(p["raw"]))
    tot = {"2002": 25.707, "2003": 27.298, "2004": 27.813, "2005": 31.347, "2006": 32.268, "2007": 34.401, "2008": 29.275}   # the selected data
    for v in f["history_vintages"]:
        v["revenue_usd_b"] = {y: tot[y] for y in v["revenue_usd_b"]}


FWD = '    fwd = [latest["sales_pct"]] * 2\n'
WIN = '    window = [d for d in days if d > minus_years(as_of, 10) and'
KEYS = ("pf_pct", "ben_bp", "nii_pct", "bvps_pct", "pretax_margin_bp")


def signals(vals):
    e = engine0
    for k, v in zip(KEYS, vals):
        if v is not None:
            assert e.count(f'_val("{k}")') == 1, k
            e = e.replace(f'_val("{k}")', v)
    return e


V = {
    "main": (facts0, engine0, B),
    "EPS and guides at the company's adjusted operating income": (facts_with(guided), engine0, B),
    "EPS at net income per share, discontinued operations in": (facts_with(lambda f: set_eps(f, {"2002": 1.25, "2003": 1.98, "2004": 3.31, "2005": 6.34, "2006": 6.50, "2007": 7.61})), engine0, B),
    "FY2007's EPS from its release (3 dates earlier)": (facts_with(eps_from_release), engine0, B),
    "every quarter and year dated from its release": (facts_with(early), engine0, B),
    "history and window from 2003": (facts_with(lambda f: from_year(f, 2003)), engine0, B),
    "FY2008's days kept in the P/E window at FY07's EPS": (facts_with(keep_2008), engine0, B),
    "the whole company's statement, the Closed Block Business in": (facts_with(consolidated), engine0, B),
    "BASE on premiums and policy charges": (facts0, engine0, variant((FWD, '    fwd = [latest["pf_pct"]] * 2\n'))),
    "asset management fees and other income in the premium line": (facts_with(with_other), engine0, variant(("        check_print(p)\n", "        pass\n"))),
    "a five-year P/E window": (facts0, engine0, variant((WIN, WIN.replace("10)", "5)")))),
    "a flat share history": (facts_with(flat), engine0, B),
    "book value without unrealized gains and losses": (facts_with(ex_aoci), engine0, B),
    "the benefit signal at BASE": (facts0, signals((None, "240.0", None, None, None)), B),
    "every data signal at its BEAR value": (facts0, signals(("-10.0", "620.0", "-13.0", "1.0", "-350.0")), B),
    "every data signal at its XBULL value": (facts0, signals(("14.0", "-260.0", "19.0", "9.0", "450.0")), B),
}
NAMES = ["main"] + list(V)[1:][PART - 1::PARTS]


def job(name):
    try:
        return run(name)
    except SystemExit as e:                            # the builder refuses with sys.exit, which a pool never returns
        raise RuntimeError(f"{name}: {e}")


def run(name):
    f, e, mod = V[name]
    out, res = os.path.join(OUT, f"v{list(V).index(name)}_{PART}"), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            mod.build(d, f, raw, spx, e, out)
            buf.seek(0), buf.truncate()
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return res


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        base, *rest = pool.map(job, NAMES, chunksize=1)
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, r in zip(NAMES[1:], rest):
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {(ch[0], ch[-1]) if ch else ''}")
