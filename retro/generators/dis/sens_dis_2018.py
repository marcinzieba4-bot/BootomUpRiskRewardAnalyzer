#!/usr/bin/env python3
"""How far each DIS 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier (sens_dis.py's machinery). No outcome is read. Four processes, about ten minutes.

    python3 retro/generators/dis/sens_dis_2018.py SCRATCH
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_dis.py"), encoding="utf-8").read()
_src = _src[:_src.index("q = {p[")].replace('"2008-01-01", "2009-12-31"', '"2018-01-01", "2021-12-31"').replace("== 105", "== 209")
exec(compile(_src, os.path.join(HERE, "sens_dis.py"), "exec"))

P = {p["quarter"]: p for p in facts0["prints"]}
QS = [f"Q{q} FY{y:02d}" for y in range(16, 22) for q in (1, 2, 3, 4)]


def own(p):
    """The company's quarterly figure without its items: the print's EPS to Q1 FY19, the one named in the note after."""
    m = re.search(r"the company's \$(\()?([\d.]+)", p["items_note"])
    return p["eps_q"] if not m else float(m[2]) * (-1 if m[1] else 1)


TTM = {QS[i]: round(sum(own(P[x]) for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
RQ = {QS[i]: round((sum(P[x]["raw"]["rev_m"] for x in QS[i - 3:i + 1]) / sum(P[x]["raw"]["rev_prior_m"] for x in QS[i - 3:i + 1]) - 1) * 100, 1) for i in range(3, len(QS))}
r20, r21 = P["Q4 FY20"]["raw"], P["Q4 FY21"]["raw"]
WEEK = {"Q4 FY20": round((r20["rev_m"] * 13 / 14 / r20["rev_prior_m"] - 1) * 100, 1), "Q4 FY21": round((r21["rev_m"] / (r21["rev_prior_m"] * 13 / 14) - 1) * 100, 1)}
FOX = {q: P["Q2 FY19"]["sales_pct"] for q in ("Q3 FY19", "Q4 FY19", "Q1 FY20", "Q2 FY20")}
SEG = {q: float(re.search(r"Entertainment Distribution revenue [^(]*?\(([+-][\d.]+)%\)", P[q]["segments_note"])[1]) for q in QS[-4:]}


def put(f, vals):
    """Years at other figures in every vintage, on the Q4 print that reports them and where a release restates them; an excluded year returns."""
    for y, v in vals.items():
        for h in f["history_vintages"]:
            if y in h["eps_normalized"] or y in h.get("eps_excluded", {}):
                h["eps_normalized"] = dict(sorted({**h["eps_normalized"], y: v}.items()))
                h["eps_detail"][y] = {"printed": v, "source": "SENS", "gaap": v, "gaap_source": "SENSG", "basis": "SENS"}
                h["eps_excluded"] = {k: x for k, x in h.get("eps_excluded", {}).items() if k != y}
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and str(a["fy"]) == y:
                a["eps_normalized"] = v
                a.pop("excluded_note", None), a.pop("basis_note", None)
            if y in p.get("restates", {}):
                p["restates"][y]["eps_normalized"] = v


def one_half(f):
    for d in f["dividends"]:
        if "twice" in d["note"]:
            d["annual"] = round(d["annual"] / 2, 2)


def goes_on(f):
    """The suspension of the dividend ignored."""
    for d in f["dividends"]:
        d["annual"] = d["annual"] or 1.76


def no_recast(f):
    f["history_vintages"] = [v for v in f["history_vintages"] if "Form 10-K" in v["doc"] and "8-K" not in v["doc"]]


pf = lambda **k: facts_with(lambda f: put(f, {y[1:]: v for y, v in k.items()}))
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("media_pct", "parks_pct", "sales_pct", "seg_margin_bp", "op_margin_bp")]
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
REFILE = 'discounted, weak = pe_now_pctl <= 30, latest["media_pct"] < floor'
FLOOR = [("EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))", "EPP_MIN_PE = float(math.floor(PE_PCTL['p10']))")]
MEDIA = 'float(LATEST["media_pct"])'
V = [
    ("main", facts0, engine0, [], None),
    ("the company's figure in every year (2019 $5.77, 2020 $2.02, 2021 $2.29)", pf(y2019=5.77, y2020=2.02, y2021=2.29), engine0, [], None),
    ("fiscal 2019 alone at the company's $5.77", pf(y2019=5.77), engine0, [], None),
    ("fiscal 2020 kept at the company's $2.02", pf(y2020=2.02), engine0, [], None),
    ("fiscal 2021 alone at the company's $2.29", pf(y2021=2.29), engine0, [], None),
    ("2019-2021 without one-offs, derived (2019 $5.04, 2020 $0.85, 2021 $1.30)", pf(y2019=5.04, y2020=0.85, y2021=1.30), engine0, [], None),
    ("every year as reported", facts_with(lambda f: put(f, {y: d["gaap"] for v in f["history_vintages"] for y, d in v["eps_detail"].items() if d["basis"] != "GAAP"})), engine0, [], None),
    ("fiscal 2018 at the reported $8.36", pf(y2018=8.36), engine0, [], None),
    ("the last four quarters' EPS, company's figures, as current-year EPS", facts0, engine0, [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("the last four quarters' revenue growth in BASE", facts0, engine0, [(FWD, f"    fwd = [{RQ!r}[latest['quarter']]] * 2\n")], None),
    ("BASE without the acquired revenue (Q2 FY19 growth to Q2 FY20)", facts0, engine0, [(FWD, f'    fwd = [{FOX!r}.get(latest["quarter"], latest["sales_pct"])] * 2\n')], None),
    ("Q4 FY20 and Q4 FY21 growth on equal weeks", facts0, engine0, [(FWD, f'    fwd = [{WEEK!r}.get(latest["quarter"], latest["sales_pct"])] * 2\n')], None),
    ("the whole media segment as the networks' line from Q1 FY21", facts0, sub(engine0, [(MEDIA, f'float({SEG!r}.get(LATEST["quarter"], LATEST["media_pct"]))')]), [], None),
    ("the segment recasts not vintages", facts_with(no_recast), engine0, [], None),
    ("one half-year's dividend as the year's rate", facts_with(one_half), engine0, [], None),
    ("the dividend's suspension ignored", facts_with(goes_on), engine0, [], None),
    ("STREAMING never re-filed", facts0, engine0, [(REFILE, "discounted, weak = False, False")], None),
    ("STREAMING re-filed throughout", facts0, engine0, [(REFILE, "discounted, weak = False, True")], None),
    ("a five-year P/E window", facts0, engine0, years(5), None),
    ("a three-year P/E window", facts0, engine0, years(3), None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("EPP floor at the 10th-percentile P/E", facts0, sub(engine0, FLOOR), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [], None),
]
if __name__ == "__main__":
    print("last four quarters' EPS, company's figures:", TTM)
    print("last four quarters' revenue growth:", RQ, "on equal weeks:", WEEK, "media segment:", SEG, flush=True)
    base = run(V[0])[1]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())), flush=True)
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        for name, r in pool.imap(run, V[1:], chunksize=1):
            ch = [d for d in dates if r[d][0] != base[d][0]]
            print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
                  f"{sum(r[d][1] != base[d][1] for d in dates)} tiers", flush=True)
