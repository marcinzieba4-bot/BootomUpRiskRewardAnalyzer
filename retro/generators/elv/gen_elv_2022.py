#!/usr/bin/env python3
"""
Extend retro/facts/ELV.json (Anthem, Inc., NYSE: ANTM, from 2022-06-29 Elevance Health, Inc., NYSE: ELV; CIK 1156039) with 2022-2026: the
facts public from 2022-01-01 to 2026-12-18, from the company's own filings.

    python3 -I retro/generators/elv/gen_elv_2018.py <dir>             # the 2008-2021 sheet, the base (after gen_elv.py, _2010, _2014)
    python3 -I retro/generators/elv/gen_elv_2022.py <dir> [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_elv_2022.json

<dir> is the download directory (edgar.py's default generic client name; never the owner's email); this script needs only
    python3 retro/tools/edgar.py index 1156039 <dir>
    python3 retro/tools/edgar.py fetch 1156039 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-K 10-K/A "DEF 14A"

Every earlier fact is asserted unchanged; this script only appends. As in gen_elv.py each figure is read from its own labelled row, every
identity a statement carries is asserted, every rate is computed, and every quotation is asserted word for word in its own filing.

Rules (retro/README.md, "ELV 2022-2026"; decided before any 2022-2026 model was built or scored):
  - 'greater than' and 'at least' are bounds, no field ('eps_bound'); a point ('approximately $26.50') and a range are fields;
  - revenue outlooks in words ('Flat to low-single digit growth') give no field (the UNP rule); the words are in the note;
  - no 10-K of the range has a five-year table: each vintage takes three years from its statements, earlier years keep the latest 10-K
    that reported them (the ACN rule);
  - insurance accounting changes in 2023: a print compares its quarter with the restated year-ago quarter of the same release; 2021 and
    2022 EPS are restated in the history only from the FY2023 10-K, the first 10-K that reports them;
  - the name and symbol change on 2022-06-29, the session after the 8-K that reports the new name ('company_names');
  - deals, litigation and the notice from CMS are text ('deals').
"""
import copy
import datetime as dt
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_elv as G0  # noqa: E402

OUT = os.path.abspath(os.path.join(HERE, "..", "..", "facts", "ELV.json"))
D = next(a for a in sys.argv[1:] if not a.startswith("--"))
CHECK = "--check" in sys.argv
START, CUT, NBASE = "2022-01-01", "2026-12-18", 116
LISTS = ("history_vintages", "prints", "guides", "dividends", "deals", "company_names")
Doc, pct, MON = G0.Doc, lambda x, y, n=1: round((y / x - 1) * 100 + 0.0, n), G0.MON
dec = lambda v: f"{v:,.0f}" if v == int(v) else f"{v:,.1f}"
m_ = lambda v: f"${dec(v)}M" if v >= 0 else f"$({dec(-v)})M"
AP = "[’']"

text0 = open(OUT, encoding="utf-8").read()
B = json.loads(text0)
B["sources"] = {k: v for k, v in B["sources"].items() if int(k[2:]) <= NBASE}
for k in LISTS:
    B[k] = [x for x in B[k] if x["published"] < START]
B["theme_readings"] = B["theme_readings"][:11]
B.pop("_doc_2022_2026", None)
assert len(B["sources"]) == NBASE and [len(B[k]) for k in LISTS] == [15, 59, 79, 9, 29, 1] and len(B["theme_readings"]) == 11, [len(B[k]) for k in LISTS]
BASE = copy.deepcopy(B)
ROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}
SRC, sid = B["sources"], {}
RENAMED = "2022-06-29"
LATE = {"0001156039-22-000009": "2022-02-17", "0001193125-22-183957": "2022-06-29", "0001156039-23-000007": "2023-02-16", "0001156039-23-000054": "2023-04-20",
        "0001156039-24-000015": "2024-02-22", "0001156039-24-000122": "2024-10-18", "0001156039-22-000047": "2022-04-04"}   # filed after the close: the next trading day


def dated(acc):
    t = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
    d, hm = t.date(), t.strftime("%H:%M")
    assert START <= d.isoformat() <= CUT, acc
    if hm < "09:30":
        return d.isoformat(), f"accepted {d} {hm} ET, before the open"
    if hm < "16:00":
        return d.isoformat(), f"accepted {d} {hm} ET, during the session"
    n = d + dt.timedelta(days=1 if d.weekday() < 4 else 7 - d.weekday())
    assert LATE.get(acc) == n.isoformat(), (acc, n)
    return n.isoformat(), f"accepted {d} {hm} ET, after the close: counts from {n}"


def source(key, acc, title, supports):
    pub_, filed = dated(acc)
    n = f"EL{len(SRC) + 1}"
    who = "Anthem, Inc." if pub_ <= RENAMED else "Elevance Health, Inc."
    SRC[n] = dict(published=pub_, filed=filed, title=f"{who} {title}", url=G0.URL.format(nodash=acc.replace("-", ""), acc=acc), supports=supports)
    sid[key] = n


pub = lambda key: SRC[sid[key]]["published"]


def vals(d, rx, i=0, j=None):
    """The figures of one labelled row, percentages and 'NM' left out."""
    for ln in d.lines[i:j]:
        if re.match(rx, ln.strip()):
            s = re.sub(r"\s*\|\s*(\)|%\))", r"\1", ln.strip())
            G0.record(d.file, ln.strip())
            return [v for v in (G0.num(c) for c in s.split("|")[1:]) if v is not None]
    raise AssertionError((d.acc, "row not found", rx))


LAB = {"prem": r"Premiums \|", "fees": r"(?:Administrative fees and other revenue|Service fees) \|", "prod": r"Product revenue \|",
       "rev": r"Total operating revenue \|", "inv": r"Net investment income \|", "ben": r"Benefit expense \|", "cost": r"Cost of products sold \|",
       "sga": r"(?:Selling, general and administrative|Operating) expense \|", "pti": r"Income before income tax expense \|",
       "tax": r"Income tax (?:expense|\(benefit\) expense|expense \(benefit\)|benefit) \|", "ni": r"Net income \|",
       "nci": r"Net [a-z()/ ]*attributable to noncontrolling interests \|",
       "shni": rf"Shareholders{AP} net income \|"}


def lines(d, i, j, cols):
    """Every labelled line of one statement at the columns asked; its identities are asserted."""
    s = {k: [vals(d, rx, i, j)[c] for c in cols] for k, rx in LAB.items()}
    s["fee"] = [a + b for a, b in zip(s["fees"], s["prod"])]
    s["og"] = [round(s["rev"][k] - s["ben"][k] - s["cost"][k] - s["sga"][k], 1) for k in range(len(cols))]
    for k in range(len(cols)):
        assert s["prem"][k] + s["fee"][k] == s["rev"][k] and s["pti"][k] - s["tax"][k] == s["ni"][k] and s["ni"][k] + s["nci"][k] == s["shni"][k], (d.acc, k, {x: v[k] for x, v in s.items()})
    return s


# ── the 10-Ks of FY2021-FY2025 ──
TENK = {2021: "0001156039-22-000009", 2022: "0001156039-23-000007", 2023: "0001156039-24-000015", 2024: "0001156039-25-000010", 2025: "0001156039-26-000013"}
K = {y: Doc(D, acc, "10-K__") for y, acc in TENK.items()}
for y, acc in TENK.items():
    source(("10-K", y), acc, f"FY{y} 10-K", "statements of income and balance sheets, segments, Items 1, 1A and 5; history vintage")
ST, SH = {}, {}
for y, d in K.items():
    i = [i for i, ln in enumerate(d.lines) if ln.strip().lower() == "consolidated statements of income"
         and any(x.strip().startswith("Premiums |") for x in d.lines[i:i + 12])][-1]
    j = next(k for k in range(i, i + 50) if d.lines[k].strip().startswith("Diluted |")) + 1
    assert re.search(rf"\b{y} \| {y - 1} \| {y - 2}\b", "\n".join(d.lines[i:i + 5])), y
    s = lines(d, i, j, (0, 1, 2))
    s["eps"] = vals(d, r"Diluted \|", i, j)[:3]
    ST[y] = s
    v = vals(d, r"Denominator for diluted (?:shareholders’ )?earnings per share \|")
    SH.update({(y, y - k): v[k] for k in range(3)})
    assert "Selected Financial Data" not in d.flat or "[Reserved]" in d.flat or "RESERVED" in d.flat, y           # no five-year table
    low = d.flat.lower()
    assert not any(w in low for w in ("cyclical", "offshore", "off-shore", "e-commerce", "ecommerce", "amazon", "streaming", "electric vehicle", "crypto", "bitcoin",
                                      "blockchain", "digital currenc", "national economy", "glp-1", "ozempic", "obesity", "semaglutide")), y
    assert ("artificial intelligence" in low) == (y >= 2023) and ("generative" in low) == (y == 2025), y
R_OF = {int(a): b for a, b in BASE["history_vintages"][-1]["revenue_usd_b"].items()}
E_OF = {int(a): b for a, b in BASE["history_vintages"][-1]["eps_normalized"].items()}
RESTATED = {(2023, 2022): (24.81, 24.28), (2023, 2021): (24.73, 24.95), (2024, 2022): (24.81, 24.28)}        # (10-K, year): first, restated
for y, s in ST.items():
    for k in range(3):
        yy = y - k
        assert R_OF.setdefault(yy, s["rev"][k] / 1000) == s["rev"][k] / 1000, (y, yy)            # no 10-K restates revenue
        first = E_OF.setdefault(yy, s["eps"][k])
        assert s["eps"][k] == RESTATED.get((y, yy), (0, first))[1] and first == RESTATED.get((y, yy), (first, 0))[0], (y, yy, first, s["eps"][k])
for (y, yy), v in SH.items():
    assert all(SH.get((z, yy), v) == v for z in TENK) and BASE["history_vintages"][-1]["diluted_shares_m"].get(str(yy), v) == v, (y, yy)

# ── the releases, Q4 2021 to Q3 2026, and the 10-Qs that follow ──
REL = [("Q4 2021", "0001193125-22-017585", None), ("Q1 2022", "0001193125-22-110122", "0001156039-22-000051"),
       ("Q2 2022", "0001193125-22-197362", "0001156039-22-000081"), ("Q3 2022", "0001193125-22-264838", "0001156039-22-000084"),
       ("Q4 2022", "0001193125-23-014676", None), ("Q1 2023", "0001193125-23-105591", "0001156039-23-000054"),
       ("Q2 2023", "0001193125-23-189147", "0001156039-23-000088"), ("Q3 2023", "0001193125-23-258013", "0001156039-23-000109"),
       ("Q4 2023", "0001193125-24-013498", None), ("Q1 2024", "0001193125-24-099824", "0001156039-24-000066"),
       ("Q2 2024", "0001156039-24-000101", "0001156039-24-000104"), ("Q3 2024", "0001156039-24-000119", "0001156039-24-000122"),
       ("Q4 2024", "0001156039-25-000007", None), ("Q1 2025", "0001156039-25-000056", "0001156039-25-000057"),
       ("Q2 2025", "0001156039-25-000111", "0001156039-25-000114"), ("Q3 2025", "0001193125-25-244191", "0001156039-25-000136"),
       ("Q4 2025", "0001156039-26-000006", None), ("Q1 2026", "0001156039-26-000039", "0001156039-26-000043"),
       ("Q2 2026", "0001156039-26-000058", "0001156039-26-000060"), ("Q3 2026", "0001156039-26-000068", "0001156039-26-000071")]
E = {q: Doc(D, acc, "EX-99.1") for q, acc, _ in REL}
T = {q: Doc(D, acc, "10-Q__") for q, _, acc in REL if acc}
AGAIN = Doc(D, "0001193125-22-115193", "EX-99.1")
assert AGAIN.flat == E["Q1 2022"].flat, "the 8-K/A of 2022-04-22 refiles the same release under Item 2.02"
for q, acc, _ in REL:
    source(q, acc, f"{q} earnings release (8-K, exhibit 99.1)", "the quarter's statement of income, the outlook")
    assert "before the open" in SRC[sid[q]]["filed"], q
NEXT = {1: "Q2 {y} print (the quarter ends in Jun)", 2: "Q3 {y} print (the quarter ends in Sep)", 3: "Q4 {y} print (the quarter ends in Dec)",
        4: "Q1 {n} print (the quarter ends in Mar)"}
END = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def statement(q, year=False):
    """The quarter's statement of income, or the year's: a table of its own, or the third and fourth figures of a joint one."""
    d, y = E[q], int(q[3:])
    heads = [i for i, ln in enumerate(d.lines) if ln.strip() == "Consolidated Statements of Income" and any(x.strip().startswith("Premiums |") for x in d.lines[i:i + 12])]
    top = lambda i: " ".join(d.lines[i:i + 7])
    i = next(i for i in heads if re.search(r"Twelve Months" if year else r"Three Months", top(i)))
    assert re.search(rf"{y} \| {y - 1}\b", top(i)), (q, "columns")
    cols = (2, 3) if year and "Three Months" in top(i) else (0, 1)
    j = next(k for k in range(i, i + 50) if d.lines[k].strip().startswith("Diluted shares |")) + 4
    s = lines(d, i, j, cols)
    s["eps"] = [vals(d, rf"Shareholders{AP} (?:net income|earnings) per diluted share \|", i, j)[c] for c in cols]
    s["sh"] = [vals(d, r"Diluted shares \|", i, j)[c] for c in cols]
    s["restated"] = "(Restated)" in top(i)
    for rx, n_, b_ in ((r"Benefit expense as a percentage of premiums", "ben", "prem"),
                       (r"(?:Selling, general and administrative|Operating) expense as a percentage of total operating revenue", "sga", "rev")):
        ln = next(ln for ln in d.lines[i:j] if re.match(rx, ln.strip()))
        shown = [float(x) for x in re.findall(r"([\d.]+)%", ln)]
        for k in range(2):
            assert abs(s[n_][k] / s[b_][k] * 100 - shown[cols[k]]) < 0.0562, (q, ln)
        G0.record(d.file, ln.strip())
    return s


ORD = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
BULLETS = [r"{o} quarter GAAP net income was \$\d+\.\d\d per share, including net negative adjustment items of \$\d+\.\d\d per share",
           r"GAAP net income was \$\d+\.\d\d per share in the {l} quarter, including net negative adjustment items of \$\d+\.\d\d per share",
           r"{n}Q {y} (?:GAAP )?diluted EPS\d of \$\d+\.\d\d"]
ITEMS = {"Q3 2023": (r"Business optimization charges \|", 697, "operating expense holds $697M of business optimization charges"),
         "Q3 2024": (r"Litigation and settlement expenses1 \|", 669, "operating expense holds $669M of litigation and settlement expenses, and $268M of business optimization charges"),
         "Q1 2026": (r"Accrual related to CMS notice1,2 \|", 935, "operating expense holds a $935M accrual related to the CMS notice")}
STQ, prev_rev = {}, BASE["prints"][-1]["raw"]["rev_m"]
RAW_OF = {p["quarter"]: p for p in BASE["prints"]}
for q, acc, tenq in REL:
    n, y = int(q[1]), int(q[3:])
    d, s = E[q], statement(q)
    STQ[q] = s
    ago = f"Q{n} {y - 1}"               # the year-ago column against that quarter's own release
    keys = (("prem", "prem"), ("fee", "fee"), ("rev", "rev"), ("ben", "ben"), ("cost", "drugs"), ("sga", "sga"), ("og", "og"), ("pti", "pretax"), ("inv", "inv"))
    old = {k: STQ[ago][k][0] for k, _ in keys} if ago in STQ else {k: RAW_OF[ago]["raw"][f"{nm}_m"] for k, nm in keys}
    moved = {k for k, v in old.items() if abs(v - s[k][1]) > 0.01}
    old_eps = STQ[ago]["eps"][0] if ago in STQ else RAW_OF[ago]["eps_q"]
    if y == 2023:                       # the insurance accounting of 2023 restates benefit and operating expense of 2022, nothing else
        assert moved == {"ben", "sga", "og", "pti"} and s["eps"][1] != old_eps and s["restated"] == (n != 4), (q, moved)
    else:
        assert not moved and s["eps"][1] == old_eps, (q, moved)
    if tenq:                            # the 10-Q's statement of income equals the release's, both quarters, on every line used
        t = T[q]
        i = t.at("Total operating revenue |") - 6
        j = next(k for k in range(i, i + 60) if t.lines[k].strip().startswith("Diluted |")) + 1
        assert all(vals(t, LAB[k], i, j)[:2] == s[k] for k in LAB) and vals(t, r"Diluted \|", i, j)[:2] == s["eps"], (q, "10-Q against the release")
    raw = {}
    for k, nm in (("prem", "prem"), ("fee", "fee"), ("rev", "rev"), ("ben", "ben"), ("sga", "sga"), ("og", "og"), ("pti", "pretax"), ("inv", "inv")):
        raw[f"{nm}_m"], raw[f"{nm}_prior_m"] = s[k]
    raw.update(drugs_m=s["cost"][0], drugs_prior_m=s["cost"][1], rev_prev_q_m=prev_rev)
    bp = lambda a_, b_: round((s[a_][0] / s[b_][0] - s[a_][1] / s[b_][1]) * 10000 + 0.0, 1)
    ratio = lambda a_, b_: round(s[a_][0] / s[b_][0] * 100 + 0.0, 2)
    mem = vals(d, r"Total Medical Membership \|")[0]
    call = d.find(r"conference call and webcast today at \d:\d\d a\.m\. Eastern (?:Standard|Daylight) Time").group(0)
    rx = next(rx for rx in (b.format(o=ORD[n], l=ORD[n].lower(), n=n, y=y) for b in BULLETS) if re.search(rx, d.flat))
    bullet = d.find(rx).group(0)
    assert f"${s['eps'][0]:.2f}" in bullet, (q, bullet)
    note = f"medical members {mem / 1000:.1f}M at the quarter's end"
    note += f"; the cost of products sold ({m_(s['cost'][0])} vs {m_(s['cost'][1])}) is subtracted in operating gain, as the company defines it"
    note += f"; EPS is on shareholders' net income of {m_(s['shni'][0])}, after noncontrolling interests"
    if y >= 2023:
        note += "; the SG&A expense ratio is the company's operating expense ratio, the same line under the name it uses from the Q1 2023 release"
    if y == 2023:
        note += (f"; the year-ago quarter is restated for new insurance accounting (EPS ${s['eps'][1]:.2f}, first published as ${old_eps:.2f}), so both quarters are on one basis")
    if q in ITEMS:
        rx_, amt, w = ITEMS[q]
        assert vals(d, rx_)[0] == amt, q
        if q == "Q3 2024":
            assert vals(d, r"Business optimization charges1 \|")[0] == 268
        note += "; " + w
    fee_name = "service fees" if y >= 2023 else "administrative fees and other revenue"
    p = dict(quarter=q, fy=y, q=n, published=pub(q), source=sid[q], release=f"{MON[int(pub(q)[5:7]) - 1]} {int(pub(q)[8:])}",
             release_time=f"8-K {SRC[sid[q]]['filed']}; '{call}'", period_end=f"{y}-{END[n]}", raw=raw,
             sales_b=round(s["rev"][0] / 1000, 4), sales_pct=pct(s["rev"][1], s["rev"][0]), seq_pct=pct(prev_rev, s["rev"][0]),
             prem_pct=pct(s["prem"][1], s["prem"][0]), fee_pct=pct(s["fee"][1], s["fee"][0]), ber=ratio("ben", "prem"),
             ber_bp=bp("ben", "prem"), sgar=ratio("sga", "rev"), sgar_bp=bp("sga", "rev"), op_margin=ratio("og", "rev"),
             op_margin_bp=bp("og", "rev"), inv_pct=pct(s["inv"][1], s["inv"][0]), eps_q=s["eps"][0], eps_q_prior=s["eps"][1],
             diluted_shares_m=s["sh"][0], members_m=round(mem / 1000, 1),
             sales_note=f"operating revenue {m_(s['rev'][0])} vs {m_(s['rev'][1])} a year earlier, {m_(prev_rev)} the quarter before "
                        "(premiums, fees, product and other revenue)",
             mix_note=f"premiums {m_(s['prem'][0])} ({pct(s['prem'][1], s['prem'][0]):+.1f}%), product revenue {m_(s['prod'][0])}, {fee_name} {m_(s['fees'][0])} "
                      f"({pct(s['fee'][1], s['fee'][0]):+.1f}% together); net investment income {m_(s['inv'][0])} "
                      f"({pct(s['inv'][1], s['inv'][0]):+.1f}%), outside operating revenue",
             eps_note=f"diluted EPS ${s['eps'][0]:.2f} vs ${s['eps'][1]:.2f} a year earlier (GAAP net income per share; '{bullet}')",
             shares_note=f"diluted shares {s['sh'][0]:.1f}M vs {s['sh'][1]:.1f}M a year earlier", note=note, item_quotes=[bullet],
             next_print=NEXT[n].format(y=y, n=y + 1))
    if n == 4:
        t, k10 = statement(q, year=True), ST[y]
        diff = [k for k in ("prem", "fee", "rev", "ben", "cost", "sga", "pti", "tax", "ni", "shni") if t[k][0] != k10[k][0]]
        assert not diff and t["sh"][0] == SH[(y, y)] and t["eps"][0] == k10["eps"][0], (q, "release against the 10-K", diff)
        p["fy_actual"] = dict(fy=y, fy_label=f"FY{y % 100:02d}", eps_normalized=t["eps"][0], revenue_usd_b=round(t["rev"][0] / 1000, 4),
                              diluted_shares_m=t["sh"][0], normalization_note=f"FY{y % 100:02d} ${t['eps'][0]:.2f} (GAAP, {q} release)",
                              op_margin=round(t["og"][0] / t["rev"][0] * 100, 2),
                              op_margin_note=f"operating revenue less benefit, product and SG&A costs / operating revenue {m_(t['rev'][0])} ({q} release)",
                              pretax_margin=round(t["pti"][0] / t["rev"][0] * 100, 2),
                              pretax_margin_note=f"income before income taxes {m_(t['pti'][0])} / operating revenue {m_(t['rev'][0])} ({q} release)",
                              ber=round(t["ben"][0] / t["prem"][0] * 100, 2), sgar=round(t["sga"][0] / t["rev"][0] * 100, 2),
                              sales_growth=pct(t["rev"][1], t["rev"][0]), premium_growth=pct(t["prem"][1], t["prem"][0]),
                              tax_rate=round(t["tax"][0] / t["pti"][0], 4), tax_note=f"tax {m_(t['tax'][0])} on pre-tax {m_(t['pti'][0])} ({q} release)")
    B["prints"].append(p)
    prev_rev = s["rev"][0]

# ── the guides: the outlook table of every release (GAAP and adjusted), and the revenue outlook of every Q4 release ──
ROW = rf"Shareholders{AP} (?:net income|earnings) per diluted share \| (?:Greater|At least|Approximately|\$\d+\.\d\d to)[^|]*(?:\| [\d.]+)?"
clean = lambda x: re.sub(r"\s+", " ", x.split("|", 1)[1].replace("|", " ")).strip().replace("$ ", "$")
REVW = {"Q4 2023": ("Total Operating Revenue | $170.2 billion | Flat to low-single digit growth", "Flat to low-single digit growth"),
        "Q4 2024": ("Total Operating Revenue | $175.2 billion | High single to low double digit growth", "High single to low double digit growth"),
        "Q4 2025": ("Total Operating Revenue | $197.6 billion | Low single digit decline", "Low single digit decline")}
REVN = {"Q4 2021": ("Operating revenue is expected to be approximately $152 billion", 152.0), "Q4 2022": ("Operating Revenue | $155.7 billion | $164 billion", 164.0)}
words = None
for q, _, _ in REL:
    n, y = int(q[1]), int(q[3:])
    fy, d = y + (n == 4), E[q]
    i = next(i for i, ln in enumerate(d.lines) if re.fullmatch(rf"Full Year ?{fy} Outlook", ln.strip()) and any(re.match(ROW, x.strip()) for x in d.lines[i:i + 4]))
    gl = next(x.strip() for x in d.lines[i:i + 4] if re.match(ROW, x.strip()))
    al = next(x.strip() for x in d.lines[i:i + 16] if x.strip().startswith("Adjusted shareholders"))
    G0.record(d.file, gl)
    G0.record(d.file, al)
    gx, ax = clean(gl), clean(al)
    figs = [float(x) for x in re.findall(r"\$?(\d+\.\d\d)", gx)]
    g = dict(fy=fy, published=pub(q), source=sid[q], doc=f"{q} release", quotes=[gl])
    if re.match(r"Greater than|At least", gx):
        assert len(figs) == 1
        g["eps_bound"] = f"{gx[0].lower()}{gx[1:].replace(' ' + str(figs[0]), ' $' + format(figs[0], '.2f')) if '$' not in gx else gx[1:]} per share"
        assert re.fullmatch(r"(?:greater than|at least) \$\d+\.\d\d per share", g["eps_bound"]), g["eps_bound"]
    else:
        assert re.fullmatch(r"Approximately \$\d+\.\d\d|\$\d+\.\d\d to \$\d+\.\d\d", gx), (q, gx)
        g.update(eps_guide=[figs[0], figs[-1]], eps_guide_note=("net income per share, GAAP" if len(figs) == 2 else "'approximately', net income per share, GAAP"))
    notes = [f"beside it, not used: adjusted net income per share '{ax if '$' in ax else re.sub(r'(?<= )(?=[0-9])', '$', ax)}'"]
    if q in REVN:
        w, v = REVN[q]
        d.quote(w)
        g.update(rev_guide_usd_b=[v, v], rev_label="operating revenue")
        g["quotes"].append(w)
    if n == 4:
        words = None
    if q in REVW:
        w, words = REVW[q]
        d.quote(w)
        g["quotes"].append(w)
    if words:
        notes.append(f"operating revenue is guided in words only ('{words}', {'this' if q in REVW else 'the Q4 ' + str(fy - 1)} release), which give no field")
    g["quotes"].append(al)
    g["note"] = "; ".join(notes)
    B["guides"].append(g)
new = B["guides"][79:]
assert [(g["doc"][:7], g["eps_guide"]) for g in new if "eps_guide" in g] == [("Q3 2024", [26.5, 26.5]), ("Q4 2024", [30.4, 31.1]), ("Q1 2025", [28.3, 29.0]),
                                                                              ("Q2 2025", [24.1, 24.1]), ("Q3 2025", [24.7, 24.7])]
assert [float(g["eps_bound"].split("$")[1].split()[0]) for g in new if "eps_bound" in g] == [26.75, 26.43, 25.28, 25.33, 29.8, 29.5, 29.09, 26.4, 34.29, 34.05, 34.05, 22.3, 19.85, 20.1, 22.0]

# ── dividends: annual rates, each from the first filing that states it (every Q4 release) ──
for q, ann, qtr, w in (("Q4 2021", 5.12, 1.28, "On an annualized basis, the new quarterly dividend equates to $5.12 per share"),
                       ("Q4 2022", 5.92, 1.48, "On an annualized basis, the new quarterly dividend equates to $5.92 per share"),
                       ("Q4 2023", 6.52, 1.63, "Quarterly dividend increased by 10.1% to $1.63 per share"),
                       ("Q4 2024", 6.84, 1.71, "Quarterly dividend increased by 5% to $1.71 per share"),
                       ("Q4 2025", 6.88, 1.72, "declared a first quarter 2026 dividend to shareholders of $1.72 per share")):
    E[q].quote(w)
    assert round(qtr * 4, 4) == ann
    B["dividends"].append(dict(published=pub(q), annual=ann, quarterly=qtr, source=sid[q], quote=w, note=f"${ann:.2f} a year (a quarterly ${qtr:.2f}; '{w}', {q} release)"))
for q, _, _ in REL:                     # no other release states another rate
    m = re.search(r"declared a (?:first|second|third|fourth) quarter 20\d\d dividend to shareholders of \$(\d\.\d\d) per share", E[q].flat)
    assert m or q == "Q4 2023", q
    if m:
        assert float(m.group(1)) == [x["quarterly"] for x in B["dividends"] if x["published"] <= pub(q)][-1], q

# ── the change of name and symbol ──
source("8-K name", "0001193125-22-183957", "8-K of 2022-06-28 (Item 5.03)", "the change of name to Elevance Health, Inc. and the symbol ELV")
source("proxy", "0001156039-22-000047", "2022 proxy statement", "the symbol the new name takes")
N8, PX = Doc(D, "0001193125-22-183957", "8-K__"), None
import glob  # noqa: E402
_f = glob.glob(os.path.join(D, "other", "0001156039-22-000047", "DEF 14A__*.rows.txt"))
assert len(_f) == 1
_t = G0.norm(open(_f[0], encoding="utf-8").read())
wq = ["to change the name of the Company to Elevance Health, Inc.", "The amended Articles were effective on June 27, 2022", "Common Stock | ELV | NYSE"]
for w in wq:
    N8.quote(w)
wp = "We expect that our common stock will begin trading under a new NYSE symbol, “ELV”, which we have already reserved, at the time we effect our name change."
assert wp in _t
G0.record(_f[0], wp)
assert pub("8-K name") == RENAMED
B["company_names"].append(dict(published=RENAMED, name="Elevance Health, Inc.", symbol="ELV", source=sid["8-K name"], symbol_source=sid["proxy"], quotes=[*wq, wp]))


# ── deals, litigation and the CMS notice, text only: each state from the filing that reports it; a closed one has no note ──
def deal(name, key, note, *quotes):
    if key not in sid:
        if key == "8-K CMS":
            source(key, "0001156039-26-000022", "8-K of 2026-03-02 (Item 8.01)", "the notice from CMS")
        else:
            source(key, dict((a, c) for a, _, c in REL)[key[5:]], f"{key[5:]} 10-Q", "the states of the deals and of the litigation text")
    d_ = K[key[1]] if key[0] == "10-K" else Doc(D, "0001156039-26-000022", "8-K__") if key == "8-K CMS" else T[key[5:]]
    for w in quotes:
        d_.quote(w)
    B["deals"].append(dict(deal=name, published=pub(key), source=sid[key], note=note, quotes=list(quotes)))


BC, LEAD = "Blue Cross Blue Shield antitrust suit", "the Blue Cross Blue Shield antitrust suit: "
w1 = "In November 2020, the Court issued an order preliminarily approving the Subscriber Settlement Agreement"
deal(BC, ("10-K", 2021), f"{LEAD}a settlement with the subscribers, 'subject to final approval by the Court' (FY2021 10-K)", w1, "All terms of the Subscriber Settlement Agreement are subject to final approval by the Court.")
w1, w2 = "In August 2022, the Court issued a final approval order for the Subscriber Settlement Agreement.", "for an aggregate settlement payment by the Company of $596"
deal(BC, "10-Q Q3 2022", f"{LEAD}'{w1[:-1]}', '{w2}' (in $ millions), with appeals still possible (Q3 2022 10-Q)", w1, w2)
w1, w2 = "In October 2023, the Eleventh Circuit affirmed the Final Approval Order.", "Petitions for rehearing filed by certain appellants in November 2023 and December 2023 remain pending."
deal(BC, ("10-K", 2023), f"{LEAD}the subscriber settlement was affirmed on appeal and '{w2[:-1]}' (FY2023 10-K)", w1, w2)
w1 = "The Subscriber Settlement Agreement became effective on June 24, 2024"
deal(BC, "10-Q Q2 2024", f"{LEAD}'{w1}'; the providers' class is not settled (Q2 2024 10-Q)", w1)
w1 = "the Provider Settlement Agreement will require the defendants to make a monetary settlement payment, our portion of which is estimated to be $666"
deal(BC, "10-Q Q3 2024", f"{LEAD}a settlement with the providers awaits the court; '{w1}' (in $ millions; Q3 2024 10-Q)", w1)
w2 = "The Court granted preliminary approval of the provider settlement on December 4, 2024."
deal(BC, ("10-K", 2024), f"{LEAD}'{w2[:-1]}', our portion 'estimated to be $666' (in $ millions; FY2024 10-K)".replace("our portion", "the company's portion"), w2, w1)
w1 = "our portion of which was $666 and was paid on September 19, 2025"
deal(BC, "10-Q Q3 2025", f"{LEAD}the provider settlement was approved in August 2025, '{w1}' (in $ millions; Q3 2025 10-Q)", "a Final Order of Approval was issued in August 2025", w1)
deal(BC, ("10-K", 2025), None, "The effective date of the Provider Settlement Agreement was September 19, 2025.")
w1 = "On November 10, 2021, we announced our entrance into an agreement with Personal Touch Holding Corporation to acquire Integra Managed Care (“Integra”)."
deal("Integra Managed Care", ("10-K", 2021), f"a pending purchase: '{w1[:-1]}' (FY2021 10-K)", w1)
deal("Integra Managed Care", "10-Q Q2 2022", None, "On May 5, 2022, we completed our acquisition of Integra Managed Care (“Integra”)")
w1 = "On January 23, 2023, we announced our entrance into an agreement to acquire Louisiana Health Service & Indemnity Company, d/b/a Blue Cross and Blue Shield of Louisiana"
deal("Blue Cross and Blue Shield of Louisiana", ("10-K", 2022), f"a pending purchase: '{w1}' (FY2022 10-K)", w1)
assert "Louisiana Health Service" in T["Q1 2024"].flat and "Louisiana Health Service" not in T["Q2 2024"].flat      # no filing read reports its end; the list drops it
deal("Blue Cross and Blue Shield of Louisiana", "10-Q Q2 2024", None, "Pending Acquisitions and Divestitures On December 31, 2023, we entered into an agreement to acquire Centers Plan for Healthy Living LLC")
w1 = "On March 28, 2023, we announced our entrance into an agreement to sell our life and disability businesses to StanCorp Financial Group, Inc. (“The Standard”)"
deal("Life and disability businesses", "10-Q Q1 2023", f"a pending sale: '{w1}' (Q1 2023 10-Q)", w1)
deal("Life and disability businesses", "10-Q Q1 2024", None, "On April 1, 2024, we completed the sale of our life and disability businesses to StanCorp Financial Group, Inc. (“The Standard”)")
w1 = "On January 4, 2024, we announced our entrance into an agreement to acquire Paragon Healthcare, Inc."
deal("Paragon Healthcare", ("10-K", 2023), f"a pending purchase: '{w1}' (FY2023 10-K)", w1)
deal("Paragon Healthcare", "10-Q Q1 2024", None, "On March 11, 2024, we completed our acquisition of Paragon Healthcare, Inc. (“Paragon”).")
w1 = "On December 31, 2023, we entered into an agreement to acquire Centers Plan for Healthy Living LLC and Centers for Specialty Care Group IPA, LLC (“Centers”)."
deal("Centers Plan for Healthy Living", ("10-K", 2023), f"a pending purchase: '{w1[:-1]}' (FY2023 10-K)", w1)
deal("Centers Plan for Healthy Living", ("10-K", 2024), None, "On December 31, 2024, we completed our acquisition of Centers Plan for Healthy Living LLC and Centers for Specialty Care Group IPA, LLC (“Centers”).")
w1 = "On October 15, 2024, we entered into an agreement to acquire RSV QOZB LTSS, Inc. and certain affiliated entities (d/b/a CareBridge)"
deal("CareBridge", "10-Q Q3 2024", f"a pending purchase: '{w1}' (Q3 2024 10-Q)", w1)
deal("CareBridge", ("10-K", 2024), None, "On December 10, 2024, we completed our acquisition of RSV QOZB LTSS, Inc. and certain affiliated entities (d/b/a CareBridge)")
w1 = "its intent to impose intermediate sanctions suspending enrollment of Medicare beneficiaries into the Company’s Medicare Advantage-Prescription Drug (“MA-PD”) plans"
CMS = "the notice from the Centers for Medicare & Medicaid Services: "
deal("CMS notice", "8-K CMS", f"{CMS}'{w1}' from March 31, 2026 unless the issues are addressed (8-K of 2026-03-02)", w1, "The sanctions are scheduled to take effect on March 31, 2026")
w1 = "the Company recorded an accrual of approximately $935 representing its current best estimate of the identified potential exposure"
deal("CMS notice", "10-Q Q1 2026", f"{CMS}'{w1}' (in $ millions; Q1 2026 10-Q)", w1)
w1 = "sanctions will not be imposed and the enforcement process for this matter has been closed"
deal("CMS notice", "10-Q Q2 2026", f"{CMS}'{w1}', with $593M of the $935M accrual still unpaid (Q2 2026 10-Q)", w1, "On May 27, 2026 we paid CMS $342, leaving an accrual balance of $593 as of June 30, 2026.")
B["deals"].sort(key=lambda x: x["published"])

# ── the history vintages: the ten fiscal years to the 10-K's year ──
SIZE = {y: f"We are one of the largest health {k} in the United States in terms of medical membership, serving {n} million medical members through our affiliated health plans as of December 31, {y}."
        for y, k, n in ((2021, "benefits companies", "greater than 45"), (2022, "insurers", "approximately 47.5"), (2023, "insurers", "approximately 47"),
                        (2024, "insurers", "approximately 45.7"), (2025, "insurers", "approximately 45.2"))}
c22 = "Our profitability depends on accurately predicting and pricing healthcare costs and our ability to manage future healthcare costs through medical management, product design, negotiation of favorable provider contracts and underwriting criteria."
COST = {2021: "Our profitability depends in large part on accurately predicting and pricing healthcare costs and on our ability to manage future healthcare costs through medical management, product design, negotiation of favorable provider contracts and underwriting criteria.",
        2022: c22, 2023: c22, 2024: "Our profitability depends on accurately predicting and pricing for healthcare costs.",
        2025: "Our profitability depends on our ability to appropriately predict and price for healthcare costs."}
TAIL = "particularly in states where we have large regional concentrations, could have an adverse effect on our business, cash flows, financial condition and results of operations."
ENROL = {y: "A significant reduction in the enrollment in our health benefits programs" + (" or PBM products or services, " if y <= 2022 else ", pharmacy services or diversified products and services, ") + TAIL for y in TENK}
DIVN = {2021: (5.12, "On January 25, 2022, our Audit Committee declared a quarterly cash dividend to shareholders of $1.28 per share"),
        2022: (5.92, "On January 24, 2023, our Audit Committee declared a quarterly cash dividend to shareholders of $1.48 per share"),
        2023: (6.52, "On January 23, 2024, our Audit Committee declared a quarterly cash dividend to shareholders of $1.63 per share"),
        2024: (6.84, "On January 22, 2025, our Audit Committee declared a quarterly cash dividend to shareholders of $1.71 per share"),
        2025: (6.88, "On January 27, 2026, our Audit Committee declared a quarterly cash dividend to shareholders of $1.72 per share")}
OLDSEG = ["Commercial & Specialty Business", "Government Business"]
NEWSEG = ["Health Benefits", "CarelonRx", "Carelon Services", "Total", "Corporate & Other", "Eliminations", "Total"]
COLS = {2021: [*OLDSEG, "IngenioRx", "Other", "Eliminations", "Total"], 2022: [*OLDSEG, "CarelonRx", "Other", "Eliminations", "Total"], 2023: NEWSEG, 2024: NEWSEG, 2025: NEWSEG}
VEND = {2021: "certain cloud infrastructure and multi-cloud management services", **{y: "multi-cloud management services" for y in range(2022, 2026)}}
CSP = "third parties (including cloud service providers)"
CTECH = "third-party systems, hardware, infrastructure and cloud technologies"
AI23 = "artificial intelligence and business processes supported by large language models that are used by businesses and consumers may not operate as expected"
AI24 = "We anticipate that fast-evolving AI technologies will play an increasingly significant role in our information systems and technology products."
NOTE17 = re.search(r"2017 is GAAP, with a one-time.*", BASE["history_vintages"][-1]["normalization"]).group(0)
NOTE80 = "1-800 CONTACTS is a discontinued operation from the FY2013 10-K; with it, net income per share is "
OLDNET = {2012: "2012 $8.18", 2013: "2013 $8.20", 2014: "2014 $8.99"}
for y, d in K.items():
    key, s, old, L = ("10-K", y), ST[y], B["history_vintages"][-1], f"FY{y % 100:02d}"
    ys = [str(yy) for yy in range(y - 9, y + 1)]
    n3 = {y, y - 1, y - 2}
    new = lambda prior, fn: {yy: (fn(int(yy)) if int(yy) in n3 else old[prior][yy]) for yy in ys}
    i = d.at("Financial data by reportable segment for the years ended December 31")
    cols = COLS[y]
    h = next(k for k in range(i, i + 8) if d.lines[k].strip() == " | ".join(cols))
    G0.record(d.file, d.lines[h].strip())
    yr = lambda z: next(k for k in range(h, h + 60) if re.match(rf"Year [Ee]nded December 31, {z}", d.lines[k].strip()))
    i1, i0 = yr(y), yr(y - 1)
    rx = r"Operating revenue - unaffiliated \|"
    g1, g0 = vals(d, rx, i1, i0), vals(d, rx, i0, i0 + 14)
    ogk = vals(d, r"Operating gain( \(loss\))? \|", i1, i0)
    assert len(g1) == len(g0) == len(cols) and g1[-1] == s["rev"][0] and g0[-1] == s["rev"][1] and ogk[-1] == s["og"][0], (y, "segments")
    keep = [k for k, nm in enumerate(cols) if nm != "Total" and g1[k] != 0]
    assert sum(g1[k] for k in keep) == g1[-1], y
    ann, dq = DIVN[y]
    d.quote(dq)
    assert round(float(re.search(r"\$(\d\.\d+) per share", dq).group(1)) * 4, 4) == ann
    who, sy = ("Anthem, Inc.", "ANTM") if y == 2021 else ("Elevance Health, Inc.", "ELV")
    sym = d.find(rf"under the symbol “{sy}").group(0)
    why = [d.quote(x) for x in (SIZE[y], COST[y], ENROL[y])]
    growth = lambda v0, v1: pct(v0, v1) if v0 > 0 else 0.0        # eliminations are negative: no rate
    # cash and investments as the company's own table defined it to FY2020 (cash, fixed maturity and equity securities, current and long-term)
    b = next(k for k, ln in enumerate(d.lines) if ln.strip().lower() == "consolidated balance sheets" and any(x.strip().startswith("Cash and cash equivalents |") for x in d.lines[k:k + 12]))
    e_ = next(k for k in range(b, b + 40) if d.lines[k].strip().startswith("Other invested assets |") and k > next(m for m in range(b, b + 40) if d.lines[m].strip().startswith("Long-term investments")))
    fixed = [ln.strip() for ln in d.lines[b:e_] if ln.strip().startswith("Fixed maturity securities (")]
    assert len(fixed) == 2, y
    cash = [vals(d, r"Cash and cash equivalents \|", b, e_), vals(d, r"Equity securities \|", b, e_),
            *[vals(d, re.escape(ln.split("|")[0]) + r"\|", b, e_) for ln in fixed]]
    total = [round(sum(c[k] for c in cash), 1) for k in (0, 1)]
    assert total[1] == round(old["cash_inv_b"] * 1000, 1), (y, "the year-ago sum equals the earlier vintage's figure", total)
    norm_ = "GAAP diluted net income per share from continuing operations, each year from the latest 10-K that reports it"
    left = [OLDNET[z] for z in OLDNET if z >= y - 9]
    norm_ += f" ({NOTE80}{', '.join(left)})" if left else ""
    if y >= 2023:
        a, b_ = RESTATED[(2023, 2021)], RESTATED[(2023, 2022)]
        norm_ += f"; 2021 and 2022 as restated in the FY2023 10-K for new insurance accounting (${a[1]} and ${b_[1]}, first published as ${a[0]} and ${b_[0]})"
    norm_ += "; " + NOTE17
    d.quote(VEND[y])
    ctext = f"names cloud only in vendors' services to the company ('{VEND[y]}'" + (f", '{d.quote(CSP)}'" if y >= 2022 else "") + (f", '{d.quote(CTECH)}'" if y >= 2024 else "") + ")"
    v = dict(
        published=pub(key), sources=sorted({*new("eps_sources", lambda _: sid[key]).values(), *new("shares_sources", lambda _: sid[key]).values()}, key=lambda x: int(x[2:])),
        fy_label=L, kind="DURABLE", why=" ".join(f"'{x}'" for x in why), eps_normalized=new("eps_normalized", lambda yy: s["eps"][y - yy]),
        eps_sources=new("eps_sources", lambda _: sid[key]), eps_published=new("eps_published", lambda _: pub(key)),
        eps_excluded=dict(old["eps_excluded"]), revenue_usd_b=new("revenue_usd_b", lambda yy: round(s["rev"][y - yy] / 1000, 4)),
        revenue_sources=new("revenue_sources", lambda _: sid[key]), diluted_shares_m=new("diluted_shares_m", lambda yy: SH[(y, yy)]),
        shares_sources=new("shares_sources", lambda _: sid[key]), shares_published=new("shares_published", lambda _: pub(key)),
        normalization=norm_, margin_signal_name="Operating gain margin change", dividend_annual=ann, dividend_note=f"${ann:.2f} a year: '{dq}' ({L} 10-K)",
        business_line="health benefits: " + ", ".join(cols[k] for k in keep if cols[k] != "Eliminations"),
        groups=[[cols[k], round(g1[k] / 1000, 4), growth(g0[k], g1[k])] for k in keep],
        groups_basis=f"{L} operating revenue ({L} growth)", company=who, exchange="NYSE", listed_symbol=sy, listing_quote=sym, pe_window_start="2001-10-30",
        fiscal_year="the calendar year", prev_fy_op_margin=round(s["og"][0] / s["rev"][0] * 100, 2),
        prev_fy_op_margin_note=f"operating gain {m_(s['og'][0])} / operating revenue {m_(s['rev'][0])} (FY{y} 10-K)",
        prev_fy_pretax_margin=round(s["pti"][0] / s["rev"][0] * 100, 2),
        prev_fy_pretax_margin_note=f"income before income taxes {m_(s['pti'][0])} / operating revenue {m_(s['rev'][0])} (FY{y} 10-K)",
        prev_fy_ber=round(s["ben"][0] / s["prem"][0] * 100, 2), prev_fy_sgar=round(s["sga"][0] / s["rev"][0] * 100, 2),
        prev_fy_sales_growth=pct(s["rev"][1], s["rev"][0]), prev_fy_premium_growth=pct(s["prem"][1], s["prem"][0]),
        tax_rate=round(s["tax"][0] / s["pti"][0], 4), tax_note=f"tax {m_(s['tax'][0])} on pre-tax {m_(s['pti'][0])} (FY{y} 10-K)",
        cash_inv_b=round(total[0] / 1000, 4), cfo_b=round(vals(d, r"Net cash provided by operating activities \|")[0] / 1000, 4),
        debt_to_cap=float(d.find(r"Our consolidated debt-to-capital ratio was ([\d.]+)% and [\d.]+% as of December 31, " + str(y)).group(1)),
        cloud_words=VEND[y], cloud_text=ctext)
    if y == 2023:
        v["ai_text"] = f"names artificial intelligence only as a risk of technology in general ('{d.quote(AI23)}')"
    elif y >= 2024:
        v["ai_text"] = f"names artificial intelligence only in its own systems and their risks ('{d.quote(AI24)}')"
    B["history_vintages"].append(v)

# ── theme readings: each theme live in the range, against its registered scope and the company's own 10-Ks ──
NOT = "no FY2021-FY2025 10-K of the company names {} (asserted by the generator)"
last = [sid[("10-K", y)] for y in TENK]
CLIM = "climate change could result in certain types of natural disasters occurring more frequently or with more intense effects"
WEIGHT = "wellness initiatives like weight-loss programs and smoking cessation treatments"
for d in K.values():
    d.quote(CLIM)
    d.quote(WEIGHT)
AGAIN_ = "read again for 2022-2026: its registered scope is "
for t, live, basis in (
        ("CLOUD", "2012-10-30", AGAIN_ + f"on-premise hardware, storage, legacy databases and data-center outsourcing; the 10-Ks name cloud only in vendors' services to the company ('{VEND[2022]}')"),
        ("ECOMMERCE", "2015-01-01", AGAIN_ + "physical retail, malls, grocery and distribution; " + NOT.format("e-commerce or Amazon")),
        ("STREAMING", "2015-08-04", AGAIN_ + "linear TV networks and pay-TV bundles; " + NOT.format("streaming")),
        ("ENERGY_TRANSITION", "2015-12-12", AGAIN_ + f"oil, gas and coal reserves and refining; the 10-Ks name climate change only as a cause of natural disasters ('{CLIM}'), not a substitute for the product"),
        ("EV", "2020-01-01", AGAIN_ + "combustion powertrains, auto parts and fuel retail; " + NOT.format("electric vehicles")),
        ("CRYPTO", "2020-10-21", AGAIN_ + "payments networks, banks, exchanges and remittance; " + NOT.format("cryptocurrency, digital currency or blockchain")),
        ("GENAI", "2022-11-30", "its registered scope is AI that substitutes software seats, IT services and BPO hours, professional information, search, education content and mobility; the FY2021 and FY2022 "
                                f"10-Ks do not name artificial intelligence, the FY2023 one names it as a risk of technology in general ('{AI23}'), and the FY2024 and FY2025 ones only in the company's own systems "
                                f"('{AI24}'); none calls it a substitute for health benefits"),
        ("GLP1", "2023-08-08", "its registered scope is snacks, beverages and sleep-apnea, diabetes and cardio devices, whose demand the drugs reduce; for a health insurer they are a drug cost. " + NOT.format("GLP-1 drugs or obesity")
                               + f"; weight loss is named only in '{WEIGHT}'")):
    B["theme_readings"].append(dict(theme=t, live_from=live, applies=False, basis=basis, sources=last))
B["_doc_2022_2026"] = ("2022-2026 appended by retro/generators/elv/gen_elv_2022.py (sources EL117 on); every earlier fact is unchanged. The company takes the name Elevance Health, Inc. and the symbol ELV on "
                       "2022-06-29 ('company_names'). 'sga_m' is the line the company calls operating expense from the Q1 2023 release. Each 2023 print's year-ago figures are the release's own restated ones. "
                       "'deals' also carries the notice from CMS (text only); 'ai_text' says where a 10-K names artificial intelligence.")

for k in BASE:                          # every earlier fact unchanged
    if k == "sources":
        assert all(B[k][x] == BASE[k][x] for x in BASE[k])
    elif k in (*LISTS, "theme_readings"):
        assert B[k][:len(BASE[k])] == BASE[k], k
    else:
        assert B[k] == BASE[k], k
for k in LISTS:
    assert all(START <= x["published"] <= CUT for x in B[k][len(BASE[k]):]), k
    assert [x["published"] for x in B[k]] == sorted(x["published"] for x in B[k]), k
txt = json.dumps(B, ensure_ascii=False, indent=1) + "\n"
if CHECK:
    print("identical" if txt == text0 else "DIFFERS")
    sys.exit(0 if txt == text0 else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(txt)
with open(os.path.join(D, "checklist_elv_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(G0.CHECK, fh, ensure_ascii=False, indent=1)
print({k: len(B[k]) - len(BASE[k]) for k in LISTS}, len(B["sources"]), "sources;", sum(map(len, G0.CHECK.values())), "strings")
