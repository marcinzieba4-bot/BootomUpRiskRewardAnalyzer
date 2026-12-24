#!/usr/bin/env python3
"""How far each RTX 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/rtx/sens_rtx_2022.py SCRATCH [PART PARTS]     # e.g. 0 4 .. 3 4, side by side; each part builds the main case too
"""
import contextlib
import copy
import io
import json
import os
import runpy
import shutil
import sys
import types
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_rtx as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259 and not any(B.gate(d, facts0) for d in dates)
tax = T.load_taxonomy()
# the company's adjusted figures: the change of the segment margin (bp) and Pratt & Whitney's sales growth (gen_rtx_2022.py writes them to DIR/adjusted_margins_2022.json)
ADJ_BP = {'Q4 2021': 191.0,
 'Q1 2022': 220.0,
 'Q2 2022': -15.0,
 'Q3 2022': 62.0,
 'Q4 2022': 75.0,
 'Q1 2023': 45.0,
 'Q2 2023': 115.0,
 'Q3 2023': 24.0,
 'Q4 2023': 76.0,
 'Q1 2024': -24.0,
 'Q2 2024': 101.0,
 'Q3 2024': 97.0,
 'Q4 2024': 179.0,
 'Q1 2025': 127.0,
 'Q2 2025': 25.0,
 'Q3 2025': 77.0,
 'Q4 2025': -32.0,
 'Q1 2026': 64.0,
 'Q2 2026': 45.0,
 'Q3 2026': 303.0}
ADJ_PW = {'Q4 2021': 13.8,
 'Q1 2022': 12.4,
 'Q2 2022': 16.1,
 'Q3 2022': 13.9,
 'Q4 2022': 10.5,
 'Q1 2023': 15.5,
 'Q2 2023': 14.7,
 'Q3 2023': 17.6,
 'Q4 2023': 13.9,
 'Q1 2024': 23.4,
 'Q2 2024': 19.3,
 'Q3 2024': 14.4,
 'Q4 2024': 17.5,
 'Q1 2025': 14.1,
 'Q2 2025': 12.2,
 'Q3 2025': 16.4,
 'Q4 2025': 25.5,
 'Q1 2026': 11.0,
 'Q2 2026': 16.5,
 'Q3 2026': 9.6}


def sub(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


def run(v):
    name, facts, eng, pairs = v
    out = os.path.join(OUT, "".join(c if c.isalnum() else "_" for c in name)[:60])
    shutil.rmtree(out, ignore_errors=True)
    mod = B
    if pairs:
        mod = types.ModuleType("build_rtx_variant")
        mod.__file__ = B.__file__
        exec(compile(sub(open(B.__file__, encoding="utf-8").read(), pairs), B.__file__, "exec"), mod.__dict__)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            mod.build(d, facts, raw, spx, eng, out)
            buf.seek(0), buf.truncate()
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return name, res


def facts_with(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def guides(f, fn):
    for g in f["guides"]:
        fn(g)


def recast(f):
    return [h for h in f["history_vintages"] if h.get("basis")]


def set_eps(h, y, eps):
    h["eps_normalized"] = dict(sorted({**h["eps_normalized"], str(y): eps}.items()))
    h["eps_detail"][str(y)] = {"printed": eps, "source": "UT104", "divided_by": 1}
    h["shares_detail"].setdefault(str(y), {"printed_m": h["diluted_shares_m"][str(y)], "source": "UT104", "times": 1})
    h["eps_excluded"].pop(str(y), None)


def year(f, y, eps):
    """A year's EPS replaced in each filing that has it (eps None: the year left out with its days, as a distorted one)."""
    for h in recast(f):
        if str(y) in h["revenue_usd_b"] and int(h["fy_label"][2:]) >= y - 2000:
            if eps is None:
                h["eps_normalized"].pop(str(y))
                h["eps_excluded"][str(y)] = "SENSITIVITY"
            else:
                set_eps(h, y, eps)
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] == y:
            a["eps_normalized"] = eps
            a.pop("excluded_note", None)
            if eps is None:
                a["excluded_note"] = "SENSITIVITY"


def adj_guides(f):
    guides(f, lambda g: g.update(eps_guide=g["adj_only"], eps_guide_note="adjusted") if g.get("adj_only") else None)


def company_basis(f):
    """The company's adjusted EPS without recurring amortization, history and guides."""
    for y, e in {2019: 4.95, 2020: 2.73, 2021: 4.27, 2022: 4.78, 2023: 5.06, 2024: 5.73, 2025: 6.29}.items():
        year(f, y, e)
    adj_guides(f)


def adjusted_2023_sales(f, only_base=True):
    for h in recast(f):
        if "2023" in h["revenue_usd_b"]:
            h["revenue_usd_b"]["2023"] = 74.305
    next(p for p in f["prints"] if p["quarter"] == "Q4 2023")["fy_actual"]["revenue_usd_b"] = 74.305


def adjusted_2023_guide(f):
    guides(f, lambda g: g.update(rev_guide_usd_b={"UT127": [73.0, 74.0], "UT128": [74.0, 74.0]}[g["source"]]) if g["source"] in ("UT127", "UT128") else None)


def keep(f):
    for h in recast(f):
        for y, e in ((2015, 1.02), (2018, 1.50)):
            if str(y) in h["revenue_usd_b"]:
                set_eps(h, y, e)


sig = lambda v: [(f'_f(LATEST["{k}"])', v) for k in ("carrier_pct", "pw_pct", "sales_pct", "segm_bp", "ptm_bp")]
WIN = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
ADJ = [('_f(LATEST["segm_bp"])', f'{ADJ_BP!r}.get(LATEST["quarter"], LATEST["segm_bp"])'), ('_f(LATEST["pw_pct"])', f'{ADJ_PW!r}.get(LATEST["quarter"], LATEST["pw_pct"])')]
NOBUY = [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]
# only days on the share's own basis in the window
OWNWIN = [("window = [d for d in window if d < since or fy(d) not in excluded]", "window = [d for d in window if d >= since and fy(d) not in excluded]")]
V = [
    ("main", facts0, engine0, []),
    ("2023 left out, as if distorted: $3.51 stands for 2024", facts_with(lambda f: year(f, 2023, None)), engine0, []),
    ("2023 at $3.99, computed without its items", facts_with(lambda f: year(f, 2023, 3.99)), engine0, []),
    ("the adjusted ranges as the EPS guide, the history as built", facts_with(adj_guides), engine0, []),
    ("the company's adjusted EPS throughout: 2019-2025 and the ranges", facts_with(company_basis), engine0, []),
    ("2023's sales without the charge ($74.3B) as the base of the 2024 guide", facts_with(adjusted_2023_sales), engine0, []),
    ("the adjusted 2023 sales guide from September 2023", facts_with(adjusted_2023_guide), engine0, []),
    ("2015 and 2018 kept as reported", facts_with(keep), engine0, []),
    ("the segment margin and Pratt & Whitney on the company's adjusted figures", facts0, sub(engine0, ADJ), []),
    ("no revenue guide: the latest quarter's growth throughout", facts_with(lambda f: guides(f, lambda g: g.update(rev_guide_usd_b=None))), engine0, []),
    ("no net buyback in BASE", facts0, sub(engine0, NOBUY), []),
    ("a five-year P/E window", facts0, engine0, WIN(5)),
    ("a three-year P/E window", facts0, engine0, WIN(3)),
    ("a P/E window from 2020-04-03 only", facts0, engine0, OWNWIN),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), []),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), []),
]
if len(sys.argv) > 2:
    k, n = int(sys.argv[2]), int(sys.argv[3])
    V = V[:1] + V[1:][k::n]
    OUT = os.path.join(OUT, f"part{k}")
if __name__ == "__main__":
    R = dict(map(run, V))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
