#!/usr/bin/env python3
"""
Generate retro/facts/TDG.json (TransDigm Group Incorporated, NYSE: TDG, CIK 1260221) from the company's SEC filings (retro/README.md, "TDG").

    python3 retro/tools/edgar.py index 1260221 DIR
    python3 retro/tools/edgar.py fetch 1260221 DIR --from 2006-03-01 --to 2009-12-31 --forms 8-K 8-K/A 10-K 10-Q 10-Q/A 424B4
    python3 -I retro/generators/tdg/gen_tdg.py DIR            # -> retro/facts/TDG.json, DIR/checklist_tdg.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_tdg.json

Every figure is read from its own labelled row of its own filing, every guide from its own bullet, and every quotation is asserted word for
word. The generator asserts: each year-ago quarter equals that quarter's own release; the quarters add to the year; each full year agrees
between the Q4 release and the 10-K that follows; the organic growth the release words agrees with the sign of its sentence; each guide's
'previously in the range of' equals the guide before it; and the quarterly high and low prices of the 10-Ks equal Yahoo's within 1.1%.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day.

Extending: append the later filings to SRC, PRINTS, VINTAGES and CAPITAL and keep every earlier entry as it is. Beware that filings of
2010 onward are never sources for a date before them.
"""
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "retro"))
from build_acn import load_series  # noqa: E402

OUT = os.path.join(ROOT, "retro", "facts", "TDG.json")
DIR = os.path.abspath(sys.argv[1])
ET = ZoneInfo("America/New_York")
PX = load_series("TDG")
DAYS = sorted(PX)
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json"), encoding="utf-8"))}
norm = lambda s: re.sub(r"\s+", " ", s).strip()

# ── sources: accession, folder, document pattern, title, what it supports ──
R, K = "EX-99*", "10-K__*"
SRC = {
    "TD1": ("0001047469-06-003436", "other", "424B4__*", "Prospectus of the initial public offering (424B4)",
            "the listing; rule T's FY2002-FY2004 changes (FY2003 the prospectus's combined twelve months)"),
    "TD2": ("0001193125-07-171305", "eightk", R, "Q3 FY07 results (8-K)", "the Q3 FY07 print and the FY2007 guide"),
    "TD3": ("0001193125-07-249831", "eightk", R, "Q4 and full-year FY07 results (8-K)", "the Q4 FY07 print and the FY2008 guide"),
    "TD4": ("0001193125-07-252212", "tenk", K, "FY2007 Form 10-K", "the FY2007 history vintage; rule T's FY2005-FY2007 changes; the business and risk sentences"),
    "TD5": ("0001193125-08-023101", "eightk", R, "Q1 FY08 results (8-K)", "the Q1 FY08 print and the FY2008 guide"),
    "TD6": ("0001193125-08-071366", "eightk", R, "CEF Industries agreement (8-K)", "the purchase of CEF Industries"),
    "TD7": ("0001193125-08-103177", "eightk", R, "Q2 FY08 results (8-K)", "the Q2 FY08 print and the FY2008 guide"),
    "TD8": ("0001193125-08-165721", "eightk", R, "Q3 FY08 results (8-K)", "the Q3 FY08 print and the FY2008 guide"),
    "TD9": ("0001193125-08-202055", "eightk", R, "Unison product line purchase (8-K)", "the purchase of Unison Industries' magneto and harness product line"),
    "TD10": ("0001193125-08-217018", "eightk", "8-K__*", "Share repurchase program (8-K)", "the $50 million repurchase program"),
    "TD11": ("0001193125-08-239697", "eightk", R, "Q4 and full-year FY08 results (8-K)", "the Q4 FY08 print, the FY2008 figures and the FY2009 guide"),
    "TD12": ("0001193125-08-243231", "tenk", K, "FY2008 Form 10-K", "the FY2008 history vintage; the business and risk sentences"),
    "TD13": ("0001193125-08-255871", "eightk", R, "Aircraft Parts Corporation purchase (8-K)", "the purchase of Aircraft Parts Corporation"),
    "TD14": ("0001193125-09-016937", "eightk", R, "Q1 FY09 results (8-K)", "the Q1 FY09 print and the FY2009 guide"),
    "TD15": ("0001193125-09-098763", "eightk", R, "Q2 FY09 results (8-K)", "the Q2 FY09 print and the FY2009 guide"),
    "TD16": ("0001193125-09-157855", "eightk", R, "Acme purchase (8-K)", "the purchase of Acme"),
    "TD17": ("0001193125-09-162937", "eightk", R, "Q3 FY09 results (8-K)", "the Q3 FY09 print and the FY2009 guide"),
    "TD18": ("0001193125-09-170874", "eightk", R, "Woodward valve product line purchase (8-K)", "the purchase of a valve product line of Woodward Governor"),
    "TD19": ("0001193125-09-200607", "eightk", R, "Notes offering and planned special dividend (8-K)", "the planned special dividend and the $425 million of notes that fund it"),
    "TD20": ("0001193125-09-204396", "eightk", R, "Special dividend declared (8-K)", "the one-time special dividend of $7.65"),
    "TD21": ("0001193125-09-237974", "eightk", R, "Q4 and full-year FY09 results (8-K)", "the Q4 FY09 print, the FY2009 figures and the FY2010 guide"),
    "TD22": ("0001193125-09-241477", "tenk", K, "FY2009 Form 10-K", "the FY2009 history vintage; the business and risk sentences"),
    "TD23": ("0001193125-09-246075", "eightk", R, "Dukes agreement (8-K)", "the purchase of Dukes"),
}
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid):
    if sid not in TXT:
        acc, folder, pat = SRC[sid][:3]
        fs = [f for f in glob.glob(os.path.join(DIR, folder, acc, pat)) if f.endswith(".rows.txt")]
        assert len(fs) == 1, (sid, fs)
        t = open(fs[0], encoding="utf-8", errors="replace").read()
        FILE[sid], TXT[sid], ROWS[sid] = fs[0], norm(t), [norm(x) for x in t.splitlines()]
    return sid


def need(sid, s):
    """The string must be in the document, word for word; it goes on the checklist."""
    load(sid)
    assert norm(s) in TXT[sid], (sid, "not in the filing", s)
    c = CHECK.setdefault(FILE[sid], [])
    if s not in c:
        c.append(s)
    return s


def num(c):
    c = c.replace("$", "").replace("%", "").replace(",", "").strip()
    if c in ("-", "–", "—"):
        return 0.0
    m = re.fullmatch(r"\(\s*([\d.]+)\s*\)?", c)
    return -float(m[1]) if m else float(c)


is_num = lambda c: re.fullmatch(r"\$?\s*\(?\s*\$?\s*[\d,]*\.?\d+\s*\)?%?", c) is not None or c in ("-", "–", "—")


def row(sid, label, n, nth=0, after=None):
    """The numbers of the nth row whose first cell matches the label (after the first row matching 'after'), at least n of them."""
    load(sid)
    on, hits = after is None, []
    for line in ROWS[sid]:
        if not on:
            on = re.search(after, line) is not None
            continue
        c = line.split(" | ")
        if re.fullmatch(label, c[0], re.I):
            v = [x for x in c[1:] if is_num(x)]
            if len(v) >= n:
                hits.append((line, v))
    assert len(hits) > nth, (sid, label, len(hits))
    need(sid, hits[nth][0])
    return [num(x) for x in hits[nth][1][:n]], hits[nth][0]


def published(sid):
    t = dt.datetime.fromisoformat(ACC[SRC[sid][0]][1].replace("Z", "+00:00")).astimezone(ET)
    d = t.date().isoformat()
    if t.hour >= 16:
        return next(x for x in DAYS if x > d), f"accepted by EDGAR {t:%Y-%m-%d %H:%M} ET, after the close: counts from the next trading day", t
    return d, f"accepted by EDGAR {t:%Y-%m-%d %H:%M} ET, " + ("before the open" if (t.hour, t.minute) < (9, 30) else "during market hours"), t


def release_time(sid):
    d, _, t = published(sid)
    return f"after the close: counts from {d}" if t.hour >= 16 else "before the open" if (t.hour, t.minute) < (9, 30) else "during market hours"


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
share = lambda x, s: round(x / s * 100 + 0.0, 2)
usd = lambda v: f"${v / 1000:,.1f}M"

# ── prints: source, quarter, fiscal year, quarter number, the organic sentence and its figure, the outlook quote, the next print ──
PRINTS = [
    ("TD2", "Q3 FY07", 2007, 3, "The organic net sales growth was approximately 13%.", 13,
     "We continued to see strong organic growth in both our commercial aerospace aftermarket and our business/regional jet OEM market.", "Q4 FY07 print (November 2007)"),
    ("TD3", "Q4 FY07", 2007, 4, "Organic net sales growth was approximately 17%.", 17,
     "We saw strong organic growth across all commercial aerospace markets and improving trends in our defense business.", "Q1 FY08 print (February 2008)"),
    ("TD5", "Q1 FY08", 2008, 1, "Organic net sales growth was approximately 7.5%.", 7.5,
     "This organic growth was negatively impacted by a large one-time commercial aftermarket shipment in the prior year quarter.", "Q2 FY08 print (May 2008)"),
    ("TD7", "Q2 FY08", 2008, 2, "Organic net sales growth was approximately 10%.", 10,
     "Our 46% EBITDA As Defined margin was achieved in spite of the impact from acquisition dilution and additional 787 development expenses.", "Q3 FY08 print (August 2008)"),
    ("TD8", "Q3 FY08", 2008, 3, "Organic net sales growth was approximately 12%.", 12,
     "it appears increasingly possible that fiscal 2009 could see modest, if any, growth in worldwide air traffic", "Q4 FY08 print (November 2008)"),
    ("TD11", "Q4 FY08", 2008, 4, "Organic net sales growth was approximately 6%.", 6,
     "The aerospace market outlook is more uncertain than usual as we begin our 2009 fiscal year.", "Q1 FY09 print (February 2009)"),
    ("TD14", "Q1 FY09", 2009, 1, "Organic net sales growth was approximately 3%.", 3,
     "strong defense sales which offset modestly lower commercial aftermarket sales versus the prior year quarter as well as the negative impact of the Boeing strike", "Q2 FY09 print (May 2009)"),
    ("TD15", "Q2 FY09", 2009, 2, "partially offset by a 1.5% decline in organic net sales.", -1.5,
     "Our organic revenue growth will remain a challenge in this difficult economic cycle", "Q3 FY09 print (August 2009)"),
    ("TD17", "Q3 FY09", 2009, 3, "partially offset by a 5.5% decline in organic net sales.", -5.5,
     "a significant decline of over 30% in business jet OEM and aftermarket demand, while other commercial sales were down modestly", "Q4 FY09 print (November 2009)"),
    ("TD21", "Q4 FY09", 2009, 4, "partially offset by a 4.6% decline in organic net sales.", -4.6,
     "We go into fiscal 2010 with considerable market uncertainty", "Q1 FY10 print (February 2010)"),
]
QUARTERS = {}


def quarter_print(sid, q, fy, n, organic_words, organic, quote, nxt):
    pub, filed, _ = published(sid)
    raw, rows = {}, {}
    for key, label in (("sales_k", r"NET SALES"), ("gp_k", r"GROSS PROFIT"), ("int_k", r"INTEREST EXPENSE ?[-—–] ?Net"),
                       ("ebitda_k", r"EBITDA As Defined"), ("ni_k", r"NET INCOME(/\(LOSS\))?")):
        (a, b), line = row(sid, label, 2)
        raw[key], raw[key.replace("_k", "_prior_k")] = a, b
        rows[key] = line
    lab = r"Diluted( earnings(/\(loss\))? per share)?|Diluted Earnings/?\(?(Loss)?\)? per Share"
    (a, b), line = next((v, l) for i in range(6) for v, l in [row(sid, lab, 2, i)] if abs(v[0]) < 100)
    raw["eps_q"], raw["eps_q_prior"], rows["eps"] = a, b, line
    (a, b), line = next((v, l) for i in range(6) for v, l in [row(sid, r"Diluted", 2, i)] if v[0] > 1000)
    raw["dil_sh_k"], raw["dil_sh_prior_k"], rows["shares"] = a, b, line
    (a, b), rows["adj_eps"] = row(sid, r"Adjusted Diluted Earnings per Share", 2)
    raw["adj_eps_q"], raw["adj_eps_q_prior"] = a, b
    (cash, _), rows["cash"] = row(sid, r"Cash and cash equivalents", 2)
    (debt, _), rows["debt"] = row(sid, r"Long-Term Debt", 2)
    need(sid, organic_words)
    need(sid, quote)
    s, s0 = raw["sales_k"], raw["sales_prior_k"]
    p = {"quarter": q, "fy": fy, "q": n, "published": pub, "source": sid, "release": f"{published(sid)[2]:%Y-%m-%d}", "release_time": release_time(sid),
         "raw": raw, "rows": rows, "sales_m": round(s / 1000, 3), "sales_pct": pct(s0, s), "organic_pct": organic, "organic_quote": organic_words,
         "ebitda_m": share(raw["ebitda_k"], s), "ebitda_bp": round((share(raw["ebitda_k"], s) - share(raw["ebitda_prior_k"], s0)) * 100, 1),
         "gm": share(raw["gp_k"], s), "gm_bp": round((share(raw["gp_k"], s) - share(raw["gp_prior_k"], s0)) * 100, 1),
         "int_share": share(raw["int_k"], s), "int_bp": round((share(raw["int_k"], s) - share(raw["int_prior_k"], s0)) * 100, 1),
         "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": round(raw["dil_sh_k"] / 1000, 3),
         "sales_note": f"net sales {usd(s)} against {usd(s0)}, organic: '{organic_words}'",
         "margin_note": f"EBITDA As Defined {usd(raw['ebitda_k'])} and gross profit {usd(raw['gp_k'])}",
         "cash_note": f"cash {usd(cash)}, long-term debt {usd(debt)}",
         "eps_note": f"${a_or_loss(raw['eps_q'])} GAAP diluted; the company's adjusted ${raw['adj_eps_q']:.2f} also leaves out stock-based compensation (display only)",
         "outlook_quote": quote, "next_print": nxt}
    if n == 4:
        p["fy_actual"] = year_actual(sid, fy)
    QUARTERS[(fy, n)] = raw
    return p


a_or_loss = lambda v: f"{v:.2f}" if v >= 0 else f"({-v:.2f})"


def year_actual(sid, fy):
    """The full year in a Q4 release: the third and fourth columns of its statement of income (the year and the year before)."""
    g = lambda label, i=0: row(sid, label, 4, i)[0][2:]
    s, s0 = g(r"NET SALES")
    e, e0 = g(r"EBITDA As Defined")
    pti, _ = g(r"INCOME BEFORE INCOME TAXES")
    tax, _ = g(r"INCOME TAX PROVISION")
    eps = next(v for i in range(6) for v in [g(r"Diluted( earnings per share)?", i)] if abs(v[0]) < 100)
    sh = next(v for i in range(6) for v in [g(r"Diluted", i)] if v[0] > 1000)
    return {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps[0], "revenue_usd_b": round(s / 1e6, 6), "diluted_shares_m": round(sh[0] / 1000, 3),
            "op_margin": share(e, s), "op_margin_note": f"FY{fy % 100:02d} EBITDA As Defined {usd(e)} on net sales {usd(s)}, from the Q4 release",
            "pretax_margin": share(pti, s), "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes {usd(pti)} on net sales, from the Q4 release",
            "sales_growth": pct(s0, s), "tax_rate": round(tax / pti, 4), "tax_note": f"FY{fy % 100:02d} income tax provision over income before income taxes",
            "normalization_note": f"FY{fy % 100:02d} ${eps[0]:.2f}, GAAP diluted, from the Q4 release"}


# ── guides: every release's fiscal-year outlook (net sales, GAAP EPS; net income, EBITDA As Defined and adjusted EPS display only) ──
RNG = r"in the range of \$([\d.]+)( million)? to \$([\d.]+)"


def guide(sid, fy, prev, doc):
    load(sid)
    rowof = lambda pat: next(l for l in ROWS[sid] if re.search(pat, l) and "in the range of" in l)
    out = {}
    for k, pat in (("rev", r"^(• \| )?(Revenues|Net sales) are anticipated"), ("ni", r"^(• \| )?Net income is anticipated"),
                   ("ebitda", r"^(• \| )?EBITDA As Defined is anticipated"), ("eps", r"^(• \| )?Earnings per share are expected"),
                   ("adj", r"^(• \| )?Adjusted earnings per share are expected")):
        line = rowof(pat)
        m = re.search(RNG, line)
        out[k] = [float(m[1]), float(m[3])]
        need(sid, m[0])
        b = re.search(r"previously in the range of \$([\d.]+)( million)? to \$([\d.]+)", line)
        if b and prev:
            assert [float(b[1]), float(b[3])] == prev[k], (sid, k, "the release's previous range differs", prev[k])
        if k == "eps":
            quote = need(sid, re.search(r"Earnings per share are expected to be in the range of \$[\d.]+ to \$[\d.]+ per share", line)[0])
    pub, _, _ = published(sid)
    y = f"fiscal {fy}"
    return out, {"fy": fy, "published": pub, "source": sid, "doc": doc, "quote": quote, "eps_guide": out["eps"], "eps_guide_note": "GAAP diluted",
                 "rev_guide_usd_b": [round(x / 1000, 6) for x in out["rev"]],
                 "display": (f"for {y} the {doc} also gives net income ${out['ni'][0]:g}-{out['ni'][1]:g}M, EBITDA As Defined ${out['ebitda'][0]:g}-{out['ebitda'][1]:g}M "
                             f"and the company's adjusted EPS ${out['adj'][0]:.2f}-{out['adj'][1]:.2f} (display only)"),
                 "adj_eps_guide": out["adj"]}


# ── the history vintages ──
WHY = {
    "TD4": ("the FY2007 10-K", "approximately 73% of our net sales for fiscal year 2007", "approximately 24% of our net sales were attributable to the defense aerospace sector", [73, 24, 3],
            "Our sales to manufacturers of large aircraft are cyclical, and a downturn in sales to these manufacturers may adversely affect us.",
            "We estimate that approximately 60% of our net sales in fiscal year 2007 were generated from aftermarket sales",
            "As of September 30, 2007, our total indebtedness was approximately $1,357.9 million", "approximately 73.6% of our total capitalization"),
    "TD12": ("the FY2008 10-K", "approximately 70% of our net sales for fiscal year 2008", "approximately 27% of our net sales were attributable to the defense aerospace sector", [70, 27, 3],
             "Our sales to manufacturers of large aircraft are cyclical, and a downturn in sales to these manufacturers may adversely affect us.",
             "We estimate that approximately 60% of our net sales in fiscal year 2008 were generated from aftermarket sales",
             "As of September 30, 2008, our total indebtedness was approximately $1,357.2 million", "approximately 67.5% of our total capitalization"),
    "TD22": ("the FY2009 10-K", "approximately 65% of our net sales for fiscal year 2009", "approximately 32% of our net sales were attributable to the defense aerospace sector", [65, 32, 3],
             "Our sales to manufacturers of aircraft are cyclical, and a downturn in sales to these manufacturers may adversely affect us.",
             "We estimate that approximately 60% of our net sales in fiscal year 2009 were generated from aftermarket sales",
             "As of September 30, 2009, our total indebtedness was approximately $1,356.8 million", "approximately 62.4% of our total capitalization"),
}
LEAD = "We believe we are a leading global designer, producer and supplier of highly engineered aircraft components for use on nearly all commercial and military aircraft in service today."
HOURS = "Our business is sensitive to the number of flight hours that our customers’ planes spend aloft, the size and age of the worldwide aircraft fleet and our customers’ profitability."
NODIV = "We do not anticipate declaring or paying regular cash dividends on our common stock in the near future."


NOTES09 = "in October 2009, TransDigm Inc. issued $425 million aggregate principal amount of 7 3/4% senior subordinated notes"
PRO09 = "represents approximately 81% of our capitalization"
LATER_DEBT = {"TD22": (f"; '{NOTES09}', which paid the one-time special dividend of $7.65 a share; with both, pro forma, total indebtedness '{PRO09}'")}


def vintage(sid, fy):
    doc, com, dfn, groups, cyc, after, debt, cap = WHY[sid]
    pub, filed, _ = published(sid)
    if sid == "TD22":
        need(sid, NOTES09), need(sid, PRO09)
    for s in (LEAD, HOURS, NODIV, cyc, after, debt, cap, com, dfn, "approximately 3% of our net sales during this period"):
        need(sid, s)
    cols = list(range(fy, fy - 4, -1))                       # Item 6: the latest year first; four full years are read
    sel = "SELECTED FINANCIAL DATA$"
    first = lambda label, n=4, i=0: row(sid, label, n, i, after=r"^ITEM 6\. \| SELECTED FINANCIAL DATA")[0]
    sales = first(r"Net Sales")
    sh = first(r"Weighted-average common shares outstanding ?\(\d\)", 4, 1)
    eps = first(r"Net income (\(loss\) )?per share ?\(\d\)", 4, 1)
    ebitda = first(r"EBITDA As Defined ?\(\d\)")
    pti, tax = row(sid, r"INCOME BEFORE INCOME TAXES", 3)[0], row(sid, r"INCOME TAX PROVISION", 3)[0]
    cfo, capex = first(r"Operating activities"), first(r"Capital expenditures")
    ys = [y for y in cols if y >= 2007]                      # the history starts with FY2007
    assert sales[cols.index(2006)] == 435164 and eps[cols.index(2006)] == 0.53, (sid, "FY2006")
    y2 = f"FY{fy % 100:02d}"
    return {
        "fy_label": y2, "published": pub, "filed": filed, "sources": [sid], "company": "TransDigm Group Incorporated",
        "business_line": "proprietary aircraft components for commercial and military aircraft",
        "fiscal_year_ends": {str(y): f"{y}-09-30" for y in ys}, "pe_window_start": "2006-10-01",
        "eps_normalized": {str(y): eps[cols.index(y)] for y in sorted(ys)},
        "eps_first_excluded": {"2006": "$0.53 GAAP, distorted by $48.6M of refinancing costs, more than its net income"},
        "eps_excluded": {},
        "revenue_usd_b": {str(y): round(sales[cols.index(y)] / 1e6, 6) for y in sorted(ys)},
        "diluted_shares_m": {str(y): round(sh[cols.index(y)] / 1000, 3) for y in sorted(ys)},
        "normalization": (f"GAAP diluted EPS, {doc}; the history starts with FY2007: FY2006's $48.6M of refinancing costs exceed its $25.1M net income "
                          "and no filing to date gives its EPS without them alone"),
        "shares_note": f"diluted weighted-average shares, millions ({doc})",
        "prev_fy_op_margin": share(ebitda[0], sales[0]), "prev_fy_op_margin_note": f"{y2} EBITDA As Defined {usd(ebitda[0])} on net sales {usd(sales[0])}",
        "check_pretax_margin": share(pti[0], sales[0]), "check_pretax_note": f"{y2} income before income taxes {usd(pti[0])} on net sales",
        "tax_rate": round(tax[0] / pti[0], 4), "tax_note": f"{y2} income tax provision over income before income taxes",
        "prev_fy_sales_growth": pct(sales[1], sales[0]), "dividend_annual": 0.0, "dividend_note": f"no regular dividend: '{NODIV}' ({doc})",
        "fcf_m": round((cfo[0] - capex[0]) / 1000, 1), "fcf_label": y2, "fcf_note": "cash provided by operating activities less capital expenditures",
        "debt_text": f"debt high by design: '{debt}', '{cap}' ({doc})" + LATER_DEBT.get(sid, ""), "groups": [[n, g] for n, g in zip(("Commercial aerospace", "Defense aerospace", "Other industries"), groups)],
        "groups_basis": f"{y2} approximate shares of net sales ({doc})", "margin_signal_name": "EBITDA As Defined margin", "kind": "CYCLICAL",
        "kind_text": "An indebted aircraft components maker",
        "why": (f"{doc}: '{LEAD}'; '{after}'; '{cyc}'; '{HOURS}'"),
    }


# ── capital events between the prints: purchases, the repurchase program, the special dividend (text only) ──
CAPITAL = [
    ("TD6", "an agreement to buy CEF Industries (actuators) for about $83 million", "for approximately $83 million in cash"),
    ("TD9", "Unison Industries' aerospace ignition product line bought for about $69 million", "for approximately $69 million in cash"),
    ("TD10", "a repurchase program of up to $50 million", "authorized the repurchase of up to $50 million, in the aggregate, of the Company’s outstanding common stock"),
    ("TD13", "Aircraft Parts Corporation (starter generators) bought for about $68 million", "for approximately $68 million in cash"),
    ("TD16", "Acme Aerospace (batteries) bought for about $40 million", "for approximately $40 million in cash"),
    ("TD18", "a valve product line of Woodward Governor bought for about $48 million", "for approximately $48 million in cash"),
    ("TD19", "$425 million of notes offered to fund a special dividend of about $7.50 to $7.70 a share", "in the approximate range of $7.50 to $7.70 per share"),
    ("TD20", "a one-time special dividend of $7.65 a share declared (not a rate), record date October 16", "a one-time special cash dividend of $7.65 on each outstanding share of common stock"),
    ("TD23", "an agreement to buy Dukes for about $96 million", "for approximately $96 million in cash"),
]


# ── rule T: annual changes from the latest filing public on 2008-01-04 that reports both years ──
def rule_t():
    P = "TD1"
    load(P)
    sel = r"^SELECTED CONSOLIDATED FINANCIAL DATA$"
    S = lambda label, i=0: row(P, label, 8, i, after=sel)[0]       # two quarters, FY2005, FY2004, two parts of FY2003, FY2002, FY2001
    ns, gp, it, eb = S(r"Net sales"), S(r"Gross profit ?\(1\)"), S(r"Interest expense, net"), S(r"EBITDA As Defined ?\(6\)")
    comb = lambda v: v[4] + v[5]
    c03, _ = row(P, r"Net Sales", 7, 0, after="Non-GAAP Combined")                                     # the prospectus's own combined twelve months
    i03, _ = row(P, r"Interest expense, net", 7, 0, after="Non-GAAP Combined")
    assert c03[4] == comb(ns) == 293268 and i03[4] == comb(it) == 42457, "the combined FY2003"
    lev = {y: dict(sales=a, gp=b, int=c, ebitda=d) for y, a, b, c, d in
           ((2001, ns[7], gp[7], it[7], eb[7]), (2002, ns[6], gp[6], it[6], eb[6]), (2003, comb(ns), comb(gp), comb(it), comb(eb)), (2004, ns[3], gp[3], it[3], eb[3]))}
    T = lambda label: row("TD4", label, 4, 0, after=r"^ITEM 6\. \| SELECTED FINANCIAL DATA")[0]
    k = (T(r"Net Sales"), T(r"Gross profit ?\(1\)"), T(r"Interest expense, net"), T(r"EBITDA As Defined ?\(8\)"))
    new = {y: dict(sales=k[0][i], gp=k[1][i], int=k[2][i], ebitda=k[3][i]) for i, y in enumerate((2007, 2006, 2005, 2004))}
    assert new[2004] == lev[2004], "FY2004 agrees between the prospectus and the FY2007 10-K"
    lev.update(new)
    org = {}
    for y, sid, prior, change, acq, words in (
            (2004, P, 293.3, 7.4, 12.8, ["Net sales increased by $7.4 million, or 2.5%, to $300.7 million for fiscal year 2004 from $293.3 million",
                                         "$12.8 million of increased sales due to the acquisitions of Norco in February 2003 and Avionic in July 2004"]),
            (2005, P, 300.7, 73.6, 40.0, ["Net sales increased by $73.6 million, or 24.5%, to $374.3 million for fiscal year 2005 from $300.7 million",
                                          "net sales attributable to the Acquisitions totaling $40.0 million"]),
            (2006, "TD4", 374.3, 40.0, 0.0, ["Sales growth excluding acquisitions was $40.0 million and represented a 10.7% increase over the prior year.", "from $374.3 million for fiscal year 2005"]),
            (2007, "TD4", 435.2, 61.5, 0.0, ["Sales growth excluding acquisitions was $61.5 million and represented a 14.1% increase over the prior year.", "from $435.2 million for fiscal year 2006"])):
        for w in words:
            need(sid, w)
        org[str(y)] = {"prior_m": prior, "change_m": change, "acquired_m": acq, "source": sid, "words": words}
    raw = {"organic": org}
    for key, lv in (("ebitda", "ebitda"), ("sales", None), ("gm", "gp"), ("interest", "int")):
        raw[key] = {str(y): ({"sales_k": [lev[y - 1]["sales"], lev[y]["sales"]]} | ({"level_k": [lev[y - 1][lv], lev[y][lv]]} if lv else {})
                             | {"source": "TD1" if y <= 2004 else "TD4"}) for y in range(2002, 2008)}

    def val(key, r):
        if key == "organic":
            return round((r["change_m"] - r["acquired_m"]) / r["prior_m"] * 100 + 0.0, 2)
        s0, s1 = r["sales_k"]
        if key == "sales":
            return round((s1 / s0 - 1) * 100 + 0.0, 2)
        return round((r["level_k"][1] / s1 - r["level_k"][0] / s0) * 10000 + 0.0, 1)
    out = {"_doc": "rule T (retro/README.md): BULL the median, XBULL the best and BASE the worst annual change, BEAR one median-to-worst step beyond the worst"}
    for key, unit, lower in (("organic", 1, False), ("ebitda", 10, False), ("sales", 1, False), ("gm", 10, False), ("interest", 10, True)):
        vals = {y: val(key, r) for y, r in raw[key].items()}
        v = sorted(vals.values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        rd = lambda x: math.floor(x / unit + 0.5) * unit
        out[key] = {"unit": unit, "lower_is_better": lower, "raw": raw[key], "values": vals,
                    "thresholds": {"BEAR": rd(2 * worst - med), "BASE": rd(worst), "BULL": rd(med), "XBULL": rd(best)}}
    return out


def main():
    prints = [quarter_print(*p) for p in PRINTS]
    for (fy, n), r in QUARTERS.items():                        # each year-ago quarter equals that quarter's own release
        if (fy + 1, n) in QUARTERS:
            q = QUARTERS[(fy + 1, n)]
            for k in ("sales", "gp", "int", "ebitda", "ni"):
                assert q[f"{k}_prior_k"] == r[f"{k}_k"], (fy, n, k)
            assert (q["eps_q_prior"], q["dil_sh_prior_k"], q["adj_eps_q_prior"]) == (r["eps_q"], r["dil_sh_k"], r["adj_eps_q"]), (fy, n)
    vint = [vintage("TD4", 2007), vintage("TD12", 2008), vintage("TD22", 2009)]
    act = {p["fy"]: p["fy_actual"] for p in prints if p.get("fy_actual")}
    for v, fy in zip(vint, (2007, 2008, 2009)):
        a = act[fy]
        assert (v["eps_normalized"][str(fy)], v["revenue_usd_b"][str(fy)], v["diluted_shares_m"][str(fy)]) == (a["eps_normalized"], a["revenue_usd_b"], a["diluted_shares_m"]), fy
        assert (v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"]) == (a["op_margin"], a["pretax_margin"], a["tax_rate"]), fy
        if fy > 2007:
            assert abs(sum(QUARTERS[(fy, n)]["sales_k"] for n in (1, 2, 3, 4)) - a["revenue_usd_b"] * 1e6) < 1.5, (fy, "the quarters add to the year")
    guides, prev, last = [], None, None
    for sid, fy, doc in (("TD2", 2007, "Q3 FY07 release"), ("TD3", 2008, "Q4 FY07 release"), ("TD5", 2008, "Q1 FY08 release"), ("TD7", 2008, "Q2 FY08 release"),
                         ("TD8", 2008, "Q3 FY08 release"), ("TD11", 2009, "Q4 FY08 release"), ("TD14", 2009, "Q1 FY09 release"), ("TD15", 2009, "Q2 FY09 release"),
                         ("TD17", 2009, "Q3 FY09 release"), ("TD21", 2010, "Q4 FY09 release")):
        prev, g = guide(sid, fy, prev if last == fy else None, doc)
        last = fy
        guides.append(g)
    guides[-1]["display"] += "; '" + need("TD21", "The fiscal 2010 Net Income will be negatively impacted by the amortization and interest expense relating to the recent bond offering "
                                          "and costs associated with the one-time special dividend") + "'"
    # the 10-Ks' quarterly high and low prices against Yahoo's
    n = 0
    for sid in ("TD4", "TD12", "TD22"):
        load(sid)
        rows = [re.fullmatch(r"For Quarter ended (\w+ \d+, \d{4}) \| ([\d.]+) \| ([\d.]+)", l) for l in ROWS[sid]]
        ends = [(dt.datetime.strptime(m[1], "%B %d, %Y").date().isoformat(), float(m[2]), float(m[3]), m[0]) for m in rows if m]
        for (e0, *_), (e1, hi, lo, line) in zip(ends, ends[1:]):
            d = [x for x in DAYS if e0 < x <= e1]
            hi_y, lo_y = max(PX[x][0] for x in d), min(PX[x][1] for x in d)
            assert max(abs(hi_y / hi - 1), abs(lo_y / lo - 1)) < 0.011, (sid, e1, hi, hi_y, lo, lo_y)   # the widest: a low of $35.15 against $35.53
            need(sid, line)
            n += 1
    need("TD1", "Public offering price | $21.00 | $230,045,970")
    need("TD4", "Common Stock | New York Stock Exchange")
    capital = [{"published": published(s)[0], "filed": published(s)[1], "source": s, "text": t, "quote": need(s, q)} for s, t, q in CAPITAL]
    sources = {}
    for sid, (acc, _, _, title, sup) in SRC.items():
        pub, filed, t = published(sid)
        sources[sid] = {"published": pub, "filed": filed, "title": f"TransDigm Group Incorporated, {title}",
                        "url": f"https://www.sec.gov/Archives/edgar/data/1260221/{acc.replace('-', '')}/{acc}.txt", "supports": sup}
    facts = {
        "_doc": ("Dated fact sheet for TransDigm Group Incorporated (NYSE: TDG, CIK 1260221), generated by retro/generators/tdg/gen_tdg.py from SEC filings; "
                 "do not edit by hand. Every value carries its source and publication date (retro/README.md, 'TDG')."),
        "ticker": "TDG", "cik": "0001260221", "sources": sources,
        "listings": [{"effective": "2006-03-15", "published": published("TD1")[0], "source": "TD1", "exchange": "NYSE", "symbol": "TDG",
                      "note": "listed on the New York Stock Exchange since 2006-03-15"}],
        "splits": [], "events": [], "dividends": [], "capital": capital, "history_vintages": vint, "prints": prints, "guides": guides, "rule_t": rule_t()}
    text = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
    with open(os.path.join(DIR, "checklist_tdg.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    if "--check" in sys.argv:
        same = open(OUT, encoding="utf-8").read() == text
        print("identical" if same else "DIFFERENT")
        sys.exit(0 if same else 1)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"{OUT}: {len(sources)} sources, {len(prints)} prints, {len(guides)} guides, {len(vint)} vintages; {n} quarterly price ranges agree with Yahoo's; "
          f"{sum(map(len, CHECK.values()))} strings to check")
    for k, v in facts["rule_t"].items():
        if k != "_doc":
            print(k, v["values"], v["thresholds"])


main()
