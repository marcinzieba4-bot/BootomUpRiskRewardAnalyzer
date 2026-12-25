#!/usr/bin/env python3
"""How far each DIS 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier (sens_dis.py's machinery). No outcome is read. Four processes, about five minutes.

    python3 retro/generators/dis/sens_dis_2022.py SCRATCH
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_dis.py"), encoding="utf-8").read()
_src = _src[:_src.index("q = {p[")].replace('"2008-01-01", "2009-12-31"', '"2022-01-03", "2026-12-18"').replace("== 105", "== 259")
exec(compile(_src, os.path.join(HERE, "sens_dis.py"), "exec"))

P = {p["quarter"]: p for p in facts0["prints"]}
QS = [f"Q{q} FY{y:02d}" for y in range(20, 27) for q in (1, 2, 3, 4)]


def own(p):
    """The company's quarterly figure without its items: the print's EPS to Q1 FY19, the one named in the note after."""
    m = re.search(r"the company's \$(\()?([\d.]+)", p["items_note"])
    return p["eps_q"] if not m else float(m[2]) * (-1 if m[1] else 1)


TTM = {QS[i]: round(sum(own(P[x]) for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
RQ = {QS[i]: round((sum(P[x]["raw"]["rev_m"] for x in QS[i - 3:i + 1]) / sum(P[x]["raw"]["rev_prior_m"] for x in QS[i - 3:i + 1]) - 1) * 100, 1) for i in range(3, len(QS))}
g_ = lambda a, b: round((a / b - 1) * 100, 1)
R = {q: P[q]["raw"] for q in QS}
LIC = {"Q2 FY22": g_(R["Q2 FY22"]["rev_m"] + 1023, R["Q2 FY22"]["rev_prior_m"]), "Q2 FY23": g_(R["Q2 FY23"]["rev_m"], R["Q2 FY23"]["rev_prior_m"] + 1023)}      # without the content licence reduction
WEEK = {"Q4 FY26": g_(R["Q4 FY26"]["rev_m"] - 1630, R["Q4 FY26"]["rev_prior_m"])}      # without the company's own estimate of the 53rd week
part = lambda q, name: float(re.search(name + r"(?: revenue [^(]*?(?:\([^)]*M\)[^(]*?)?\(| )([+-][\d.]+)%", P[q]["segments_note"])[1])
SPLIT = QS[QS.index("Q4 FY23"):QS.index("Q4 FY25") + 1]
LINEAR, SPORTS = {q: part(q, "Linear Networks") for q in SPLIT}, {q: part(q, "Sports") for q in SPLIT}
ENT = {q: part(q, "Entertainment") for q in QS[-4:]}
ADJ = {"Q1 FY24": 4.60, "Q2 FY24": round(3.76 * 1.25, 2), "Q3 FY24": round(3.76 * 1.30, 2), "Q2 FY25": 5.75, "Q3 FY25": 5.85, "Q2 FY26": round(5.93 * 1.16, 2), "Q3 FY26": round(5.93 * 1.16, 2)}      # the guides that give a number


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


def no_recast(f):
    f["history_vintages"] = [v for v in f["history_vintages"] if "Form 10-K" in v["doc"] and "8-K" not in v["doc"]]


pf = lambda **k: facts_with(lambda f: put(f, {y[1:]: v for y, v in k.items()}))
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("media_pct", "parks_pct", "sales_pct", "seg_margin_bp", "op_margin_bp")]
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
REFILE = 'discounted, weak = pe_now_pctl <= 30, latest["media_pct"] < floor'
FLOOR = [("EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))", "EPP_MIN_PE = float(math.floor(PE_PCTL['p10']))")]
MEDIA = 'float(LATEST["media_pct"])'
CO = dict(y2019=5.77, y2020=2.02, y2021=2.29, y2022=3.53, y2023=3.76, y2024=4.97, y2025=5.93, y2026=7.02)      # the company's figures
DE = dict(y2019=5.04, y2020=0.85, y2021=1.30, y2022=2.56, y2023=2.93, y2024=4.30, y2025=5.29, y2026=6.51)      # its figures with the amortization put back
NOW = "    eps_now = eps_hist[last_fy]\n"
fwd = lambda m: [(FWD, f'    fwd = [{m!r}.get(latest["quarter"], latest["sales_pct"])] * 2\n')]
line = lambda m: sub(engine0, [(MEDIA, f'float({m!r}.get(LATEST["quarter"], LATEST["media_pct"]))')])
V = [
    ("main", facts0, engine0, [], None),
    ("the company's figure in every year from 2019", pf(**CO), engine0, [], None),
    ("the company's figures, and its adjusted EPS guides as current-year EPS", pf(**CO), engine0, [(NOW, f"    eps_now = {ADJ!r}.get(latest['quarter'], eps_hist[last_fy])\n")], None),
    ("2019-2026 without one-offs, derived", pf(**DE), engine0, [], None),
    ("fiscal 2023 kept at the reported $1.29", pf(y2023=1.29), engine0, [], None),
    ("fiscal 2023 kept at the company's $3.76", pf(y2023=3.76), engine0, [], None),
    ("fiscal 2023 kept at the derived $2.93", pf(y2023=2.93), engine0, [], None),
    ("fiscal 2020 kept at the company's $2.02", pf(y2020=2.02), engine0, [], None),
    ("fiscal 2025 without its one-offs, derived $5.29", pf(y2025=5.29), engine0, [], None),
    ("the last four quarters' EPS, company's figures, as current-year EPS", facts0, engine0, [(NOW, f"    eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("the last four quarters' revenue growth in BASE", facts0, engine0, [(FWD, f"    fwd = [{RQ!r}[latest['quarter']]] * 2\n")], None),
    ("Q2 FY22 and Q2 FY23 growth without the content licence reduction", facts0, engine0, fwd(LIC), None),
    ("Q4 FY26 growth without the 53rd week", facts0, engine0, fwd(WEEK), None),
    ("Linear Networks alone as the networks' line, Q4 FY23 to Q4 FY25", facts0, line(LINEAR), [], None),
    ("Sports alone as the networks' line from Q4 FY23", facts0, line(SPORTS), [], None),
    ("Entertainment as the networks' line in fiscal 2026", facts0, line(ENT), [], None),
    ("the segment recasts not vintages", facts_with(no_recast), engine0, [], None),
    ("one half-year's dividend as the year's rate", facts_with(one_half), engine0, [], None),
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
    print("last four quarters' revenue growth:", RQ, "without the licence reduction:", LIC, "without the 53rd week:", WEEK, "lines:", LINEAR, SPORTS, ENT, flush=True)
    base = run(V[0])[1]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())), flush=True)
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        for name, r in pool.imap(run, V[1:], chunksize=1):
            ch = [d for d in dates if r[d][0] != base[d][0]]
            print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
                  f"{sum(r[d][1] != base[d][1] for d in dates)} tiers", flush=True)
