#!/usr/bin/env python3
"""
Generate retro/facts/AMGN.json (Amgen Inc., Nasdaq: AMGN, CIK 318154) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/amgn/gen_amgn.py FILINGS_DIR [--check]

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 318154 DIR
    python3 retro/tools/edgar.py fetch 318154 DIR --from 2006-10-01 --to 2010-02-28 --forms 8-K 10-Q 10-K
    python3 retro/tools/edgar.py fetch 318154 DIR --from 1997-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
Every figure is read from its own row (a release's three-month statement of operations, its product sales table, a 10-K's
five-year summary, statement of operations, geographic note and product sales table), every rate is computed, every quoted
sentence is asserted present in its own filing, and DIR/checklist.json is written for retro/tools/verbatim.py. Each source's
date comes from EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET, the next trading day (AMGN's
own price series); before 2003 EDGAR gives the filing date only. --check compares the output with the committed fact sheet.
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
OUT = os.path.join(ROOT, "retro", "facts", "AMGN.json")
ET = ZoneInfo("America/New_York")
CIK = "318154"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

# ── the AMGN trading days (Yahoo cache, retro_tool) for the acceptance-time rule ──
sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("AMGN")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1][11:19] in ("05:00:00", "04:00:00") and acc[:10] in ("0000318154", "0000898430"):   # EDGAR gives the date only
        return day, f"filed {day} (EDGAR gives the filing date only)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        nxt = next(d for d in DAYS if d > day)
        return nxt, f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    if hm < "09:30":
        return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, before the open"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, during the session"


def path(sub, acc, pat):
    ps = sorted(glob.glob(os.path.join(D, sub, acc, pat)))
    assert len(ps) == 1, (acc, pat, ps)
    return ps[0]


def text(p):
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


norm = lambda s: re.sub(r"\s+", " ", s)


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:120])
    CHECKLIST.setdefault(p, []).append(s)
    return s


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").replace(" ", "")
    neg = t.startswith("(")
    t = t.strip("()")
    v = float(t)
    return -v if neg else v


def nums(row):
    """The numbers of a converted row's cells after the label (footnote markers and dashes dropped)."""
    out = []
    for c in row.split("|")[1:]:
        c = c.strip()
        m = re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?(\s*\(?[a-z]\)?)?", c)
        if m:
            out.append(num(re.sub(r"\s*\(?[a-z]\)?$", "", c) if re.search(r"[a-z]\)?$", c) else c))
    return out


def dollars(row):
    """The dollar cells of a product sales table row (whole numbers; the change cells are percents)."""
    return [num(c) for c in (c.strip() for c in row.split("|")[1:]) if re.fullmatch(r"[\d,]+", c)]


def row(p, label, nth=0):
    """The nth row of p whose first cell starts with label; asserted and its numbers returned."""
    exact = label.endswith(" |")
    lab = label[:-2] if exact else label
    rows = [l for l in text(p).split("\n") if "|" in l and (l.split("|")[0].strip() == lab if exact else l.split("|")[0].strip().startswith(lab))]
    assert len(rows) > nth, (p, label)
    r = rows[nth]
    quote(p, r)
    return nums(r)


def txt_row(p, regex):
    """A plain-text filing's line (old 10-Ks): the first match of regex, asserted, its numbers returned."""
    m = re.search(regex, text(p))
    assert m, (p, regex)
    line = m.group(0)
    quote(p, line)
    return [num(x) for x in re.findall(r"\(?\$?\s*[\d,]+\.\d+\)?", line)]


def url_for(acc, docfile):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1]
    doc = doc.replace(".rows.txt", ".htm") if doc.endswith(".rows.txt") and os.path.exists(p.replace(".rows.txt", ".htm")) else doc
    if not re.search(r"\.(htm|txt)$", doc):
        doc = f"{acc}.txt"           # a plain-text 10-K: the full submission
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. Rule T: fiscal 1997-2006, each change from the latest 10-K published by the first built date (2008-01-04) that
#    reports both years: the FY(Y+1) 10-K, and the FY2006 10-K for 2006. Geographic revenues (the note: product sales by
#    customer location, other revenues by domicile), total revenues, product sales, cost of sales and income before
#    income taxes ($ millions).
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {   # fiscal year -> (accession, primary file pattern)
    1998: ("0000898430-99-000950", "10-K__1"), 1999: ("0000898430-00-000676", "10-K405__1"),
    2000: ("0000898430-01-000873", "10-K__0001.txt"), 2001: ("0000898430-02-000744", "10-K__d10k.txt"),
    2002: ("0000898430-03-001854", "10-K__d10k.rows.txt"), 2003: ("0000950148-04-000549", "10-K__v96430e10vk.rows.txt"),
    2004: ("0000950129-05-002159", "10-K__v06403e10vk.rows.txt"), 2005: ("0001104659-06-015851", "10-K__a06-5805_110k.rows.txt"),
    2006: ("0001193125-07-042586", "10-K__d10k.rows.txt"), 2007: ("0001193125-08-040431", "10-K__d10k.rows.txt"),
    2008: ("0001193125-09-041091", "10-K__d10k.rows.txt")}
TENK_ID = {1998: "AM1", 1999: "AM2", 2000: "AM3", 2001: "AM4", 2002: "AM5", 2003: "AM6", 2004: "AM7", 2005: "AM8",
           2006: "AM9", 2007: "AM20", 2008: "AM30"}
P10K = {}
for fy, (acc, pat) in TENK.items():
    sup = ("rule T: geographic note (revenues by location), statement of operations"
           if fy <= 2005 else "rule T and history vintage: five-year summary, statements of operations and cash flows, balance "
                              "sheet, product sales table, geographic note, Items 1 and 1A")
    P10K[fy] = source(TENK_ID[fy], acc, "tenk", pat, f"Amgen FY{fy} {'10-K405' if fy == 1999 else '10-K'}", sup)

RT = {}   # change year -> raw dict


def stmt_plain(fy):
    """Statement of operations of a plain-text 10-K (FY1998-FY2001): three years each line, newest first."""
    p = P10K[fy]
    g = lambda lab: txt_row(p, lab + r"[ .]*\$?\s*\(?[\d,]+\.\d\)?\s+\$?\s*\(?[\d,]+\.\d\)?\s+\$?\s*\(?[\d,]+\.\d\)?")
    return {"product": g(r"Product sales\.+\s+"), "revenues": g(r"Total revenues[ .]+"),
            "cos": g(r"Cost of sales[ .]+"), "pretax": g(r"Income before income taxes[ .]+")}


def geo_plain(fy):
    p = P10K[fy]
    us = txt_row(p, r"(United States and possessions|U\.S\. and possessions)\.+ \$[\d,]+\.\d\s+\$[\d,]+\.\d\s+\$[\d,]+\.\d")
    fo = txt_row(p, r"Foreign countries\.+\s+[\d,]+\.\d\s+[\d,]+\.\d\s+[\d,]+\.\d")
    return us, fo


for y in range(1997, 2007):
    fy = min(y + 1, 2006)
    i = 0 if fy == y else 1          # column of year y (newest first); y-1 is the next column
    p = P10K[fy]
    if fy <= 2001:
        s = stmt_plain(fy)
        us, fo = geo_plain(fy)
    else:
        lab = "(Loss) income before income taxes" if fy == 2002 else "Income (loss) before income taxes" \
            if fy in (2003, 2004) else "Income before income taxes"
        s = {"product": row(p, "Product sales", {2002: 1, 2003: 1, 2004: 1, 2005: 1, 2006: 1}[fy]) if False else None}
        # the statement of operations: the first 'Total revenues' row with three columns after the five-year summary
        stm = [l for l in text(p).split("\n") if l.startswith(lab)]
        pre = nums(quote(p, stm[0]))
        # the statement's product sales, total revenues and cost of sales rows sit just above it
        lines = text(p).split("\n")
        k = lines.index(stm[0])
        blk = lines[k - 25:k]
        pick = lambda pre_: [l for l in blk if l.startswith(pre_)][-1]
        s = {"product": nums(quote(p, pick("Product sales"))), "revenues": nums(quote(p, pick("Total revenues"))),
             "cos": nums(quote(p, pick("Cost of sales"))), "pretax": pre}
        gi = [j for j, l in enumerate(lines) if l.startswith("Geographic information")][-1]
        us = nums(quote(p, next(l for l in lines[gi:] if l.startswith("United States |"))))
        fo = nums(quote(p, next(l for l in lines[gi:] if l.startswith("Foreign countries |"))))
    for v in s.values():
        assert len(v) == 3, (fy, s)
    tot = [a + b for a, b in zip(us, fo)]
    assert all(abs(a - b) < 0.15 for a, b in zip(tot, s["revenues"])), (fy, "geography adds to total revenues", tot, s)
    two = lambda v: [v[i + 1], v[i]]
    RT[str(y)] = {"source": TENK_ID[fy], "us_m": two(us), "total_m": two(s["revenues"]), "revenues_m": two(s["revenues"]),
                  "product_sales_m": two(s["product"]), "cost_of_sales_m": two(s["cos"]), "pretax_m": two(s["pretax"])}
# the same year reported by two 10-Ks must agree (each value is read once more from the next filing)
for y in range(1998, 2007):
    a, b = RT[str(y - 1)], RT[str(y)]
    for k in ("total_m", "product_sales_m", "cost_of_sales_m", "pretax_m", "us_m"):
        assert abs(a[k][1] - b[k][0]) < 1.0, (y, k, a[k], b[k])


def rt_value(k, r):
    if k == "us":
        return round((r["us_m"][1] / r["us_m"][0] - 1) * 100, 2)
    if k == "intl":
        (u0, u1), (t0, t1) = r["us_m"], r["total_m"]
        return round(((t1 - u1) / (t0 - u0) - 1) * 100, 2)
    if k == "sales":
        return round((r["revenues_m"][1] / r["revenues_m"][0] - 1) * 100, 2)
    if k == "gross_margin":
        (a0, a1), (c0, c1) = r["product_sales_m"], r["cost_of_sales_m"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
    (a0, a1), (p0, p1) = r["revenues_m"], r["pretax_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


RULE_T = {"_doc": ("Rule T over fiscal 1997-2006 (the decade of the FY2006 10-K, the vintage public on 2008-01-04): each change "
                   "from the latest 10-K published by then that reports both years (the FY(Y+1) 10-K, the FY2006 10-K for 2006). "
                   "U.S. and international: the geographic note's revenues (product sales by the customer's location, other "
                   "revenues by the earning entity's domicile; international is total revenues less the United States); total "
                   "revenues, product sales, cost of sales and income before income taxes from the statements of operations. "
                   "The gross margin is product sales less cost of sales over product sales (cost of sales excludes the "
                   "amortization of acquired intangible assets, as published); the pre-tax margin is income before income taxes "
                   "over total revenues. Seams stay in, as published (Immunex from July 2002, its $2,992M of in-process R&D in "
                   "2002's pre-tax loss). Thresholds: XBULL the best value, BULL the median, BASE the worst, BEAR one "
                   "median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp.")}
for k, unit in (("us", 1), ("intl", 1), ("sales", 1), ("gross_margin", 10), ("pretax_margin", 10)):
    vals = {y: rt_value(k, r) for y, r in RT.items()}
    v = sorted(vals.values())
    n = len(v)
    med = (v[n // 2 - 1] + v[n // 2]) / 2
    rnd = lambda x: math.floor(x / unit + 0.5) * unit
    th = {"BEAR": rnd(v[0] + (v[0] - med)), "BASE": rnd(v[0]), "BULL": rnd(med), "XBULL": rnd(v[-1])}
    keys = {"us": ("us_m", "total_m"), "intl": ("us_m", "total_m"), "sales": ("revenues_m",),
            "gross_margin": ("product_sales_m", "cost_of_sales_m"), "pretax_margin": ("revenues_m", "pretax_m")}[k]
    RULE_T[k] = {"unit": unit, "lower_is_better": False, "values": vals,
                 "raw": {y: {"source": r["source"], **{kk: r[kk] for kk in keys}} for y, r in RT.items()},
                 "thresholds": th}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. History vintages: the FY2006, FY2007 and FY2008 10-Ks
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def five_year(fy):
    """Five-year summary (Item 6): product sales, total revenues, net income, diluted EPS, newest first."""
    p = P10K[fy]
    lines = text(p).split("\n")
    i = next(j for j, l in enumerate(lines) if re.match(r"Consolidated Statement of (Operations|Income) Data:", l))
    hdr = [int(x) for x in re.findall(r"\b(20\d\d)\b", lines[i])]
    blk = lines[i:i + 20]
    g = lambda lab: nums(quote(p, next(l for l in blk if l.startswith(lab))))
    return hdr, {"product": g("Product sales"), "revenues": g("Total revenues"), "net_income": g("Net income"),
                 "eps": g("Diluted earnings")}


def statement(fy):
    """Statement of operations (three years, newest first) of the FY2005-FY2008 10-Ks."""
    p = P10K[fy]
    lines = text(p).split("\n")
    k = [j for j, l in enumerate(lines) if l.startswith("Income before income taxes |")][0]
    blk = lines[k - 25:k + 12]
    g = lambda lab, after=False: nums(quote(p, [l for l in (lines[k:k + 12] if after else blk) if l.startswith(lab)][0]))
    pick = lambda lab: nums(quote(p, [l for l in blk if l.startswith(lab)][-1]))
    return {"product": pick("Product sales"), "revenues": pick("Total revenues"), "cos": pick("Cost of sales"),
            "pretax": g("Income before income taxes"), "tax": g("Provision for income taxes", True),
            "shares": g("Diluted |", True)[0:3] if False else
            nums(quote(p, [l for l in lines[k:k + 12] if l.startswith("Diluted |")][1]))}


def product_table(fy):
    p = P10K[fy]
    lines = text(p).split("\n")
    i = next(j for j, l in enumerate(lines) if l.startswith("Total product sales |"))
    blk = lines[i - 9:i + 4]
    grp = []
    for l in blk[:blk.index(lines[i])]:
        cells = [c.strip() for c in l.split("|")]
        name = re.sub(r"[®™]", "", cells[0]).strip()
        if name in ("Aranesp", "EPOGEN", "Neulasta/NEUPOGEN", "ENBREL", "Sensipar", "Vectibix", "Other"):
            v = dollars(l)
            quote(p, l)
            grp.append((name, v[0], v))
    us = dollars(quote(p, next(l for l in blk if l.startswith("Total U.S. |"))))
    intl = dollars(quote(p, next(l for l in blk if l.startswith("Total International |"))))
    assert len(us) == 3 and len(intl) == 3, (fy, us, intl)
    return grp, us, intl


S5 = {fy: statement(fy) for fy in (2005, 2006, 2007, 2008)}
FIVE = {fy: five_year(fy) for fy in (2006, 2007, 2008)}
CASHFLOW = {}
for fy in (2006, 2007, 2008):
    p = P10K[fy]
    ocf = row(p, "Net cash provided by operating activities")
    capex = row(p, "Purchases of property, plant and equipment")
    rep = [nums(quote(p, l)) for l in text(p).split("\n") if l.startswith("Repurchases of common stock |") and "—" in l]
    cash = row(p, "Cash and cash equivalents |")
    mkt = row(p, "Marketable securities |")
    CASHFLOW[fy] = {"ocf": ocf[0], "capex": capex[0], "repurchase": rep[-1][-1], "cash": cash[0], "mkt": mkt[0]}

WHY_PAT = [
    r"Amgen Inc\. \(including its subsidiaries[^.]*\.[^.]*?We operate in one business segment — human therapeutics\.",
    r"Our sales depend on (payment|coverage) and reimbursement from third-party payo?e?rs[^.]*\.",
]
BIOSIM = {2006: r"Certain of our products are expected to face competition in certain geographic areas from biosimilar products\.",
          2007: r"We expect to face increasingly intense competition, including new and existing technologies and competitive "
                r"pressures associated with biosimilar and other products\.",
          2008: r"Certain of our marketed products are under increased competitive pressures, including from biosimilar and other "
                r"products in Europe[^.]*\."}


def vintage(fy, published_src):
    p = P10K[fy]
    hdr, fv = FIVE[fy]
    st = S5[fy]
    eps, rev, shares, eps_src, rev_src, sh_src = {}, {}, {}, {}, {}, {}
    # each year from the latest filing that reports it: the five-year summary for EPS and revenues, the statements for shares
    for f in sorted(FIVE):
        if f > fy:
            continue
        h, v = FIVE[f]
        for j, y in enumerate(h):
            if y >= 2003:
                eps[str(y)], rev[str(y)] = v["eps"][j], round(v["revenues"][j] / 1000, 3)
                eps_src[str(y)] = rev_src[str(y)] = TENK_ID[f]
    for f in sorted(S5):
        if f > fy:
            continue
        for j in range(3):
            y = f - j
            if y >= 2003:
                shares[str(y)] = S5[f]["shares"][j]
                sh_src[str(y)] = TENK_ID[f]
    # 2002 is a loss: it is excluded, and the years before it with it (the P/E window starts at 2003)
    assert hdr[-1] <= 2003 or fy == 2008
    loss = {2006: FIVE[2006][1]["eps"][4], 2007: None, 2008: None}[fy]
    grp, us, intl = product_table(fy)
    tot_ps = st["product"][0]
    assert abs(sum(g[1] for g in grp) - tot_ps) < 1.5, (fy, "products add to total product sales")
    assert abs(us[0] + intl[0] - tot_ps) < 1.5
    cf = CASHFLOW[fy]
    why = []
    t = norm(text(p))
    for pat in WHY_PAT + [BIOSIM[fy]]:
        m = re.search(pat, t)
        assert m, (fy, pat)
        why.append(f"'{quote(p, m.group(0))}' (FY{fy} 10-K)")
    rep_text = {2006: "repurchases of common stock $5,021M in 2006", 2007: "repurchases of common stock $5,123M in 2007",
                2008: "repurchases of common stock $2,294M in 2008"}[fy]
    assert str(int(abs(cf["repurchase"]))) in rep_text.replace(",", "")
    groups = []
    for name, v, vv in grp:
        prior = vv[1] if len(vv) > 1 else None
        groups.append([name, round(v / 1000, 3), pct(v, prior) if prior else None])
    groups.sort(key=lambda g: -g[1])
    v = {
        "published": SOURCES[TENK_ID[fy]]["published"], "sources": sorted({*eps_src.values(), *sh_src.values()},
                                                                         key=lambda s: int(s[2:])),
        "company": "Amgen Inc.", "exchange": "Nasdaq", "fy_label": f"FY{fy % 100:02d}",
        "business_line": "biotechnology: human therapeutics in supportive cancer care, nephrology and inflammation",
        "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_gaap": dict(eps), "eps_normalized": dict(eps), "eps_sources": eps_src,
        "revenue_usd_b": rev, "revenue_sources": rev_src, "revenue_label": "total revenues",
        "diluted_shares_m": shares, "shares_sources": sh_src,
        "shares_note": "weighted-average shares for diluted EPS, millions (each 10-K's statement of operations)",
        "pe_window_start": "2003-01-01",
        "eps_first_excluded": {"2002": "a loss: $(1.21) a diluted share (FY2006 10-K, Item 6, the latest filing that reports "
                                       "the year), after the $2,992M write-off of acquired in-process R&D in the Immunex "
                                       "acquisition (its footnote 3); a loss has no P/E, and no filing read publishes the year's "
                                       "EPS excluding only its one-offs, so 2002 is excluded and the years before it with it "
                                       "(the MU, NEM and HON rule)"},
        "normalization": ("diluted EPS, GAAP, each year from the latest filing that reports it (the five-year summaries); 2002 "
                          "is a loss with no figure excluding only one-offs, so the history and the P/E window start with "
                          "2003; the company's 'adjusted' EPS excludes stock option expense and the amortization of acquired "
                          "intangible assets (primarily ENBREL, from the Immunex acquisition), which recur, besides acquired "
                          "in-process R&D, restructuring and other items, so it is shown only (the NKE FY2007, PFE, BMY and "
                          "LLY rule); no year from 2003 has listed one-off items larger than its net income"),
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(st["pretax"][0] / st["revenues"][0] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${st['pretax'][0]:,.0f}M / total revenues "
                                      f"${st['revenues'][0]:,.0f}M (FY{fy} 10-K)",
        "prev_fy_gross_margin": round((st["product"][0] - st["cos"][0]) / st["product"][0] * 100, 2),
        "prev_fy_sales_growth": pct(st["revenues"][0], st["revenues"][1]),
        "prev_fy_us_pct": pct(us[0], us[1]), "prev_fy_intl_pct": pct(intl[0], intl[1]),
        "tax_rate": round(st["tax"][0] / st["pretax"][0], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes ${st['tax'][0]:,.0f}M / pre-tax ${st['pretax'][0]:,.0f}M "
                    f"(FY{fy} 10-K)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((cf["ocf"] + cf["capex"]) / 1000, 2),
        "fcf_note": f"net cash provided by operating activities ${cf['ocf']:,.0f}M less purchases of property, plant and "
                    f"equipment ${-cf['capex']:,.0f}M",
        "cash_b": round((cf["cash"] + cf["mkt"]) / 1000, 2),
        "cash_note": f"cash and cash equivalents ${cf['cash']:,.0f}M and marketable securities ${cf['mkt']:,.0f}M at December 31",
        "dividend_annual": 0.0,
        "dividend_note": "no dividend ('Cash dividends declared per share' is '—' in every year of the five-year summary)",
        "cash_return_text": f"no dividend; {rep_text} (FY{fy} 10-K, statement of stockholders' equity)",
        "groups": groups,
        "groups_basis": f"FY{fy % 100:02d} product sales by product (FY{fy} 10-K, MD&A product sales table)",
        "why": "; ".join(why),
    }
    if fy == 2006:
        quote(p, "Cash dividends declared per share | — | — | — | — | —")
        assert loss == -1.21
    return v


VINTAGES = [vintage(fy, None) for fy in (2006, 2007, 2008)]

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. Earnings releases: prints and guides
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print, exhibit
    ("Q4 2006", "0001193125-07-013058", "AM10", None),
    ("Q1 2007", "0001193125-07-087718", "AM11", None),
    ("8-K 2007-05-25", "0001193125-07-123468", "AM12", None),
    ("Q2 2007", "0001193125-07-163069", "AM13", "Q3 2007 print (late October)"),
    ("8-K 2007-08-15", "0001193125-07-183978", "AM14", None),
    ("Q3 2007", "0001193125-07-224785", "AM15", "Q4 2007 print (late January)"),
    ("Q4 2007", "0001193125-08-011479", "AM21", "Q1 2008 print (late April)"),
    ("Q1 2008", "0001193125-08-089358", "AM22", "Q2 2008 print (late July)"),
    ("Q2 2008", "0001193125-08-159077", "AM23", "Q3 2008 print (late October)"),
    ("Q3 2008", "0001193125-08-214434", "AM24", "Q4 2008 print (late January)"),
    ("Q4 2008", "0001193125-09-011135", "AM31", "Q1 2009 print (late April)"),
    ("Q1 2009", "0001193125-09-085797", "AM32", "Q2 2009 print (late July)"),
    ("Q2 2009", "0001193125-09-155812", "AM33", "Q3 2009 print (late October)"),
    ("Q3 2009", "0001193125-09-211129", "AM34", "Q4 2009 print (late January)"),
]
PREL = {}
for q, acc, sid, _ in REL:
    title = (f"Amgen {q} earnings release (8-K, Exhibit 99.1)" if q.startswith("Q")
             else f"Amgen {q} (Exhibit 99.1)")
    PREL[q] = source(sid, acc, "eightk", "EX-99.1__*.rows.txt", title, "")
SOURCES["AM12"]["title"] = "Amgen 8-K of 2007-05-25 (convertible notes offering; Exhibit 99.1, the 2007 GAAP EPS guidance)"
SOURCES["AM14"]["title"] = "Amgen 8-K of 2007-08-15 (restructuring; Exhibit 99.1, the 2007 adjusted and GAAP EPS guidance)"

FX = re.compile(r"Excluding the impact of foreign exchange, total product sales (increased|decreased) (\d+) percent"
                r"|Excluding the impact of foreign exchange, total product sales were relatively unchanged")
PRINTS, GUIDES = [], []
prev_cur = {}
for q, acc, sid, nxt in REL:
    p = PREL[q]
    pub, filed = dated(acc)
    t = norm(text(p))
    if q.startswith("Q") and q not in ("Q4 2006", "Q1 2007"):
        g0 = lambda lab: row(p, lab)
        ps, rv, cos, pre = g0("Product sales"), g0("Total revenues"), g0("Cost of sales"), g0("Income before income taxes")
        eps = row(p, "Diluted (")
        sh = row(p, "Diluted (", 1)
        assert len(ps) == 4 and len(rv) == 4 and len(cos) == 6 and len(pre) == 6, (q, ps, rv, cos, pre)
        assert abs(pre[0] + pre[1] - pre[2]) < 1.5 and abs(pre[3] + pre[4] - pre[5]) < 1.5, (q, pre)
        raw = {"rev_m": rv[0], "rev_prior_m": rv[2], "ps_m": ps[0], "ps_prior_m": ps[2], "cos_m": cos[0], "cos_prior_m": cos[3],
               "pretax_m": pre[0], "pretax_prior_m": pre[3], "diluted_shares_m": sh[0]}
        # the product sales table: U.S. and international (three months: the first two columns)
        lines = text(p).split("\n")
        i = next(j for j, l in enumerate(lines) if l.startswith("Total product sales |") and j > lines.index(
            [l2 for l2 in lines if l2.startswith("Diluted earnings per share |")][0]))
        us = nums(quote(p, next(l for l in lines[i:i + 4] if l.startswith("U.S. |"))))
        it = nums(quote(p, next(l for l in lines[i:i + 4] if l.startswith("International |"))))
        raw.update(us_m=us[0], us_prior_m=us[1], intl_m=it[0], intl_prior_m=it[1])
        assert abs(us[0] + it[0] - ps[0]) < 1.5 and abs(us[1] + it[1] - ps[2]) < 1.5, (q, "U.S. + international")
        m = FX.search(t)
        assert m, q
        lc = 0.0 if "relatively unchanged" in m.group(0) else (1 if m.group(1) == "increased" else -1) * float(m.group(2))
        quote(p, m.group(0))
        gm, gm0 = (ps[0] - cos[0]) / ps[0] * 100, (ps[2] - cos[3]) / ps[2] * 100
        tm, tm0 = pre[0] / rv[0] * 100, pre[3] / rv[2] * 100
        rep = re.search(r"During the (?:\w+) quarter of 20\d\d, Amgen repurchased approximately [^.]*?\$[\d.,]+ (?:b|m)illion\.", t)
        cash_ret = (f"'{quote(p, rep.group(0))}'" if rep else "the release reports no share repurchases")
        call = re.search(r"conference call, scheduled for (\d[\d:]* p\. ?m\. Pacific Time)", t)
        if call:
            quote(p, call.group(0))
        assert "after the close" in filed, (q, filed)
        pr = {"quarter": q, "fy": int(q[-4:]), "q": int(q[1]), "published": pub, "source": sid,
              "release": dt.date.fromisoformat(ALLROWS[acc][1][:10]).strftime("%b %d").replace(" 0", " "),
              "release_time": f"8-K accepted {filed}; " + (f"the release states its conference call at '{call.group(1)}'"
                              if call else "the release states no conference-call time") +
                              f", so it is public before the open of the next trading day {pub}",
              "period_end": {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[int(q[1])],
              "raw": raw,
              "sales_b": round(rv[0] / 1000, 3), "sales_pct": pct(rv[0], rv[2]),
              "us_pct": pct(us[0], us[1]), "intl_pct": pct(it[0], it[1]),
              "geo_note": (f"U.S. product sales ${us[0]:,.0f}M against ${us[1]:,.0f}M, international ${it[0]:,.0f}M against "
                           f"${it[1]:,.0f}M (the release's product sales table)"),
              "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1),
              "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
              "eps_q": eps[0], "eps_q_prior": eps[2], "diluted_shares_m": sh[0],
              "lc_pct": lc, "lc_note": f"'{m.group(0)}'", "cash_return_text": cash_ret, "next_print": nxt,
              "eps_note": f"GAAP diluted EPS ${eps[0]:.2f} against ${eps[2]:.2f}; the company's adjusted ${eps[1]:.2f} against "
                          f"${eps[3]:.2f} (shown only)"}
        pr["period_end"] = f"{q[-4:]}-{pr['period_end']}"
        if prev_cur.get(int(q[1])) is not None:     # a year-ago column must equal the year-ago release's own (or say why)
            y0 = prev_cur[int(q[1])]
            if int(q[-4:]) - 1 == y0["fy"]:
                same = (y0["raw"]["rev_m"], y0["raw"]["ps_m"], y0["raw"]["cos_m"]) == (rv[2], ps[2], cos[3])
                assert same, (q, "year-ago revenue and cost of sales as first published")
                if abs(y0["raw"]["pretax_m"] - pre[3]) > 0.5:
                    pr["note"] = (f"the year-ago quarter's pre-tax income and EPS are restated in this release for FSP APB "
                                  f"14-1 (convertible debt, adopted 2009-01-01, applied retrospectively): ${pre[3]:,.0f}M and "
                                  f"${eps[2]:.2f}, first published as ${y0['raw']['pretax_m']:,.0f}M and ${y0['eps_q']:.2f}; "
                                  f"each print reads its own release's columns, as published")
        prev_cur[int(q[1])] = pr
        PRINTS.append(pr)
    # ── guides in this release (fiscal-year GAAP and adjusted EPS ranges, the total revenue range) ──
    lines = text(p).split("\n")
    ge = [l for l in lines if l.startswith("GAAP earnings per share guidance")]
    ga = [l for l in lines if l.startswith("“Adjusted” earnings per share guidance") or l.startswith('"Adjusted" earnings per share guidance')]
    gfy = int(q[-4:]) + (1 if q.startswith("Q4") else 0) if q.startswith("Q") else 2007
    if ge:
        quote(p, ge[0])
        quote(p, ga[0])
        gv = [v for v in re.findall(r"\d+\.\d\d", ge[0])]
        av = [v for v in re.findall(r"\d+\.\d\d", ga[0])]
        g = {"fy": gfy, "published": pub, "source": sid, "doc": q if not q.startswith("Q") else f"{q} release",
             "eps_guide": [float(gv[0]), float(gv[-1])], "eps_adj": [float(av[0]), float(av[-1])]}
        if q.startswith("8-K"):
            g["doc"] = f"the {q}"
        rr = re.search(r"(?:expects total revenue for 20\d\d to be in the range of|revenue guidance range (?:from the previously "
                       r"provided range of \$[\d.]+ billion to \$[\d.]+ billion )?to an increased range of|now expects total "
                       r"revenue for 20\d\d to be in the range of|reaffirmed its 20\d\d Revenue guidance range of) \$([\d.]+)"
                       r"(?: billion)? to \$([\d.]+) billion", t)
        if rr:
            g["rev_guide_usd_b"] = [float(rr.group(1)), float(rr.group(2))]
            g["rev_label"] = "total revenue"
            g["rev_quote"] = quote(p, rr.group(0))
        if q == "Q1 2007":
            g["rev_withdrawn"] = quote(p, "Revenue guidance is up for review at this time")
        if q in ("Q2 2009", "Q3 2009"):
            w = re.search(r"[Rr]evenues for 2009 are trending towards the upper end of the current guidance range of "
                          r"\$14\.4 to \$14\.8 billion", t)
            g["note"] = f"revenue in words: '{quote(p, w.group(0))}' (the last numeric range stands)"
        GUIDES.append(g)
    elif q.startswith("Q"):
        raise SystemExit(f"{q}: no GAAP EPS guidance row")

# the Q4 prints' full-year actuals (the release's twelve-month columns), until the 10-K
for pr in PRINTS:
    if not pr["quarter"].startswith("Q4"):
        continue
    p = PREL[pr["quarter"]]
    ps, rv, cos = row(p, "Product sales", 1), row(p, "Total revenues", 1), row(p, "Cost of sales", 1)
    pre = row(p, "Income before income taxes", 1)
    tax = row(p, "Provision for income taxes", 1)
    eps = row(p, "Diluted (", 2)
    sh = row(p, "Diluted (", 3)
    lines = text(p).split("\n")
    d0 = lines.index([l2 for l2 in lines if l2.startswith("Diluted earnings per share |")][0])
    i = next(j for j, l in enumerate(lines) if l.startswith("Total product sales |") and j > d0)
    us = nums(quote(p, next(l for l in lines[i:i + 4] if l.startswith("U.S. |"))))
    it = nums(quote(p, next(l for l in lines[i:i + 4] if l.startswith("International |"))))
    y = pr["fy"]
    pr["fy_actual"] = {
        "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": eps[0], "revenue_usd_b": round(rv[0] / 1000, 3),
        "revenue_label": "total revenues", "diluted_shares_m": sh[0],
        "normalization_note": f"FY{y % 100:02d} ${eps[0]:.2f} GAAP diluted EPS from the {pr['quarter']} release (the company's "
                              f"adjusted ${eps[1]:.2f} also removes recurring amortization and stock option expense: shown only)",
        "pretax_margin": round(pre[0] / rv[0] * 100, 2),
        "pretax_margin_note": f"FY{y % 100:02d} income before income taxes ${pre[0]:,.0f}M / total revenues ${rv[0]:,.0f}M "
                              f"({pr['quarter']} release)",
        "gross_margin": round((ps[0] - cos[0]) / ps[0] * 100, 2), "sales_growth": pct(rv[0], rv[2]),
        "us_pct": pct(us[2], us[3]), "intl_pct": pct(it[2], it[3]),
        "tax_rate": round(tax[0] / pre[0], 4),
        "tax_note": f"FY{y % 100:02d} provision ${tax[0]:,.0f}M / pre-tax ${pre[0]:,.0f}M"}
    # the 10-K that follows must report the same year
    nxt = {2007: 2007, 2008: 2008}[y]
    st = S5[nxt]
    assert (st["revenues"][0], st["pretax"][0], st["shares"][0]) == (rv[0], pre[0], sh[0]), (y, "Q4 release vs 10-K")
    assert FIVE[nxt][1]["eps"][0] == eps[0]

# each print's supports line
for pr in PRINTS:
    r = pr["raw"]
    SOURCES[pr["source"]]["supports"] = (
        f"{pr['quarter']}: statement of operations (total revenues ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M, product "
        f"sales ${r['ps_m']:,.0f}M, cost of sales ${r['cos_m']:,.0f}M, income before income taxes ${r['pretax_m']:,.0f}M, GAAP "
        f"diluted EPS ${pr['eps_q']:.2f}), product sales by U.S. and international, product sales growth excluding foreign "
        f"exchange as stated")
for g in GUIDES:
    s = SOURCES[g["source"]]
    s["supports"] = ((s["supports"] + "; ") if s["supports"] else "") + (
        f"FY{g['fy']} guide: GAAP EPS ${g['eps_guide'][0]:.2f}-{g['eps_guide'][1]:.2f}, adjusted EPS "
        f"${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f}" +
        (f", total revenue ${g['rev_guide_usd_b'][0]}-{g['rev_guide_usd_b'][1]}B" if "rev_guide_usd_b" in g else "") +
        ("; revenue guidance withdrawn ('up for review')" if "rev_withdrawn" in g else ""))
for fy in TENK_ID:
    pass

FACTS = {
    "_doc": ("Point-in-time fact sheet for AMGN retrospectives (retro/build_amgn.py), generated by "
             "retro/generators/amgn/gen_amgn.py from the filings. Every value is tied to a source and becomes visible only on or "
             "after that source's 'published' date. A filing accepted after the 16:00 ET close is dated the next trading day "
             "('filed' keeps the acceptance time, US Eastern; EDGAR gives only the filing date before 2003); every earnings 8-K "
             "of 2007-2009 was accepted after the close. The builder uses the latest history vintage published by AS_OF, the "
             "prints published by AS_OF that report a fiscal year after that history (a Q4 print reports the year just ended "
             "and extends the history until the 10-K), the guides for the current fiscal year (each field from the latest guide "
             "that states it) and the latest declared dividend (none: Amgen paid no dividend). Amgen's fiscal year is the "
             "calendar year. EPS is GAAP diluted EPS: the company's 'adjusted' figures also remove stock option expense and the "
             "amortization of acquired intangible assets, which recur, so they are shown and never used. 2002 is a loss and is "
             "excluded with the years before it, so the history and the P/E window start with 2003. Guides: GAAP EPS ranges "
             "(each release's reconciliation table; the current-FY EPS), adjusted ranges (shown only) and total revenue ranges "
             "in dollars, read as growth on the last full year's total revenues; the Q1 2007 release puts the FY2007 revenue "
             "range 'up for review' ('rev_withdrawn': no revenue guide from then). A print's growth and margins are derived "
             "from the raw figures of its release ('raw', $ millions; the builder re-derives and checks them), each against the "
             "year-ago quarter as the same release shows it; U.S. and international product sales are the release's product "
             "sales table. Rule T's raw figures are in 'rule_t'. No later fact enters through this file: every source's "
             "published date bounds its use."),
    "ticker": "AMGN",
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))),
    "history_vintages": VINTAGES,
    "prints": PRINTS,
    "guides": GUIDES,
    "dividends": [],
    "events": [],
    "company_names": [],
    "splits": [],
    "distributions": [],
    "rule_t": RULE_T,
    "price_basis": ("Yahoo's AMGN series is adjusted for the 2-for-1 splits of 1999-03-01 and 1999-11-22 and books no event "
                    "after them; every P/E window here starts on 2003-01-01, so Yahoo's close is the price as traded, and every "
                    "per-share fact in this file comes from a filing after the 1999 splits."),
}

out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("AMGN.json reproduced byte for byte" if same else "AMGN.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(SOURCES)} sources, {len(VINTAGES)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides; "
      f"{sum(len(v) for v in CHECKLIST.values())} quoted strings -> {os.path.join(D, 'checklist.json')}")
