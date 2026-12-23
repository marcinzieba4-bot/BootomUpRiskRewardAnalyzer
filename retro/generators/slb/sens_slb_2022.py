#!/usr/bin/env python3
"""How far each SLB 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/slb/sens_slb_2022.py SCRATCH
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
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_slb as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
source0 = open(B.__file__, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2022-01-01", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def sub(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


def run(job):
    name, facts, eng, pairs, part = job
    out = os.path.join(OUT, "".join(c if c.isalnum() else "_" for c in name)[:60] + f"_{part}")
    shutil.rmtree(out, ignore_errors=True)
    mod = B
    if pairs:
        mod = types.ModuleType("build_slb_variant")
        mod.__file__ = B.__file__
        exec(compile(sub(source0, pairs), B.__file__, "exec"), mod.__dict__)
    res = {}
    for d in dates[part::4]:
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


def set_eps(f, y, v, vintages=None):
    for h in f["history_vintages"]:
        if y in h["eps_normalized"] and (vintages is None or h["fy_label"] in vintages):
            h["eps_normalized"][y] = v
            h["eps_detail"][y]["printed"] = v * h["eps_detail"][y]["divided_by"]


def gaap(f):
    """GAAP in every year whose GAAP figure is a profit; the loss years (2016, 2017, 2019 and 2020) keep the company's figure here, and the
    variants below leave them out."""
    for h in f["history_vintages"]:
        for y, d in h["eps_detail"].items():
            if d["gaap"] > 0:
                set_eps(f, y, d["gaap"], [h["fy_label"]])
    for p in f["prints"]:
        a = p.get("fy_actual", {})
        if a and a["eps_gaap"] > 0:
            a["eps_normalized"] = a["eps_gaap"]


def dividend_intent(f):
    """The $0.25 dividend from the day the company said it intends it (8-K of 2022-11-03), not from the board's approval."""
    d = next(x for x in f["dividends"] if x["quarterly"] == 0.25)
    d.update(published="2022-11-04", source="SL115")


def without(years):
    """The years left out of the EPS history and their days out of the P/E window; the last year kept stands as the current one's EPS."""
    return [('    eps_now = eps_hist[last_fy]\n', f'    eps_hist = {{y: v for y, v in eps_hist.items() if y not in {years!r}}}\n    eps_now = eps_hist[max(eps_hist)]\n'),
            ('or d >= h["pe_window_start"])]', 'or d >= h["pe_window_start"]) and fy(d) in eps]')]


# growth without the acquired revenue: ChampionX's from the releases; the Aker subsea business's $484M (Q4 2024 release), then the growth the releases state without it
# (Q1 2024: international +10%)
AKER = {"Q4 2023": (8990 - 484) / 7879, "Q1 2024": (5985 * 1.10 + 1598 + 53) / 7736, "Q2 2024": 1.07, "Q3 2024": 1.04}
CHX = {"Q3 2025": (8928 - 579) / 9159, "Q4 2025": (9745 - 879) / 9284, "Q1 2026": (8721 - 838) / 8490, "Q2 2026": (8972 - 870) / 8546, "Q3 2026": (9449 - 956) / (8928 - 579)}
q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
QS = [p["quarter"] for p in facts0["prints"]]
TTM = {QS[i]: round(sum(q[x] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("na_pct", "intl_pct", "sales_pct", "ofs_margin_bp", "pretax_margin_bp")]
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
BUY = "BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))"
GROW = lambda t: [(FWD, f'    fwd = [round(({t!r}.get(latest["quarter"], 1 + latest["sales_pct"] / 100) - 1) * 100, 1)] * 2\n')]
DATED = lambda a, b, v: [(FWD, f'    fwd = [{v} if {a!r} <= as_of < {b!r} else latest["sales_pct"]] * 2\n')]
V = [
    ("main", facts0, engine0, []),
    ("BASE without the Aker subsea business, Q4 2023 to Q3 2024", facts0, engine0, GROW(AKER)),
    ("BASE without ChampionX, Q3 2025 to Q3 2026", facts0, engine0, GROW(CHX)),
    ("the 2022 revenue floor of $27 billion read as a guide (+17.8%), 2022-07-22 to 2023-01-13", facts0, engine0, DATED("2022-07-22", "2023-01-20", round((27 / 22.929 - 1) * 100, 1))),
    ("the 2022 words on revenue as numbers (14%, then 15%), 2022-03-11 to 2022-07-15", facts0, engine0,
     [(FWD, '    fwd = [14.0 if "2022-03-08" <= as_of < "2022-04-22" else 15.0 if "2022-04-22" <= as_of < "2022-07-22" else latest["sales_pct"]] * 2\n')]),
    ("'flattish sequentially' of 2025-06-24 read as a guide (-7.1%)", facts0, engine0, DATED("2025-06-24", "2025-07-18", round((8490 / 9139 - 1) * 100, 1))),
    ("the $0.25 dividend from the intention of 2022-11-03", facts_with(dividend_intent), engine0, []),
    ("GAAP diluted EPS in every year with a GAAP profit", facts_with(gaap), engine0, []),
    ("the four GAAP loss years left out", facts0, engine0, without((2016, 2017, 2019, 2020))),
    ("2020 left out", facts0, engine0, without((2020,))),
    ("2016 left out", facts0, engine0, without((2016,))),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")]),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}[latest['quarter']]\n")]),
    ("no net dilution in BASE", facts0, sub(engine0, [(BUY, "BUYBACK           = 0.0")]), []),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), []),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), []),
]
if __name__ == "__main__":
    print("last four quarters' EPS:", TTM)
    print("growth without the acquired revenue:", {k: round((v - 1) * 100, 1) for k, v in {**AKER, **CHX}.items()})
    R = {}
    with Pool(os.cpu_count() or 1) as pool:
        for name, res in pool.imap_unordered(run, [(*v, i) for v in V for i in range(4)]):
            R.setdefault(name, {}).update(res)
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
