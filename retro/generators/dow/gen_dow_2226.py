#!/usr/bin/env python3
"""Extend retro/facts/DOW.json with 2022-2026 (retro/README.md, "DOW 2022-2026"), from Dow Inc.'s own filings.

Reads the sheet gen_dow.py wrote (2008-2021) and asserts every earlier fact unchanged (the FANG, TRGP, PYPL and MRNA pattern), then
appends, from the filings accepted from 2022-01-01 to 2026-11-27:
  - the FY2021-FY2025 10-K vintages (no Item 6 in any of them: three years from each statement of income, the earlier years carried
    from the latest earlier vintage), with the model fields: the history from FY2018 (unchanged), GAAP diluted EPS, a loss year or a
    year whose listed significant items exceed its income (the AAPL FY2002 test on the Q4 release's twelve-month table) excluded,
    net sales and diluted shares, the segment split, and each 10-K's own words for durability and the live themes (text only);
  - the 20 earnings releases (Q4 2021 to Q3 2026) as prints, each figure read from its own statement of income by label, the Q4 ones
    with their full year until the 10-K (`fy_actual`, the one-off test on the release's own significant-items table);
  - the one numeric guide of the range (the 8-K of 2024-09-12: third quarter 2024 revenue of approximately $10.6 billion, a level
    against the year-ago quarter: the NVDA level rule) and the outlook words of every release (no figure);
  - the dividend of $0.35 a quarter from the first filing that states it (the Q2 2025 10-Q).

    python3 -I retro/generators/dow/gen_dow_2226.py --filings <dir> [--checklist <dir>/checklist_dow_2226.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dow_2226.json

<dir> is the edgar.py folder of gen_dow.py with the 2022-2026 filings added:
    edgar.py fetch 1751788 <dir> --from 2022-03-01 --to 2026-11-30 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--sheet", default=os.path.join(REPO, "retro", "facts", "DOW.json"))
_ap.add_argument("--out", help="fact sheet to write (default: --sheet)")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2026-11-27"
CIK = 1751788
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "tenq", "eightk", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def absent(p, word):
    assert word.lower() not in " ".join(lines(p)).lower(), (p, word)
    return word


def split_cells(x):
    return [c.strip() for c in re.sub(r"\(([\d.,]+) \| \)%", r"(\1)%", x).split("|")]


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "")
    if c in ("--", "—", "-", ""):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()"))
    return -v if neg else v


def pair(p, a, b, nth=0):
    return [i for i in range(len(lines(p)) - 1) if lines(p)[i] == a and lines(p)[i + 1] == b][nth]


def start_at(p, exact, nth=0):
    return [i for i, x in enumerate(lines(p)) if x == exact][nth]


def row(p, labels, start=0, cols=None):
    labels = [labels] if isinstance(labels, str) else labels
    for x in lines(p)[start:]:
        cells = split_cells(x)
        if cells[0] in labels:
            vals = [num(c) for c in cells[1:] if c.strip()]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels))


def published(acc):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert "2022-01-01" <= r[0] <= CUT
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


def url(acc, p):
    return (f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/"
            f"{os.path.basename(p).split('__', 1)[1].replace('.rows.txt', '.htm')}")


# ── the earlier sheet, asserted unchanged at the end ───────────────────────────────────────────────────────────────────────────────
with open(A.sheet, encoding="utf-8") as fh:
    facts = json.load(fh)
EARLIER = {k: json.dumps(v, sort_keys=True) for k, v in facts.items()}
SOURCES = facts["sources"]
assert max(SOURCES[s]["published"] for s in SOURCES) <= "2021-12-31" and len(SOURCES) == 17, "the sheet already holds a later batch"


def source(sid, acc, p, title, supports):
    assert sid not in SOURCES, sid
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return day


ISSUER = "Dow Inc."
r2 = lambda x: round(x, 2)
pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
SEGS = ["Packaging & Specialty Plastics", "Industrial Intermediates & Infrastructure", "Performance Materials & Coatings", "Corporate"]

# ── the prints: the earnings releases (8-K, Item 2.02, exhibit 99.1) ─────────────────────────────────────────────────────────────
P_SPECS = [  # sid, accession, file, fy, q, period end text
    ("DW18", "0001751788-22-000004", "EX-99.1__exhibit991enrschedules4q21.rows.txt", 2021, 4, "Dec 31, 2021"),
    ("DW20", "0001751788-22-000101", "EX-99.1__exhibit991enrschedules1q22.rows.txt", 2022, 1, "Mar 31, 2022"),
    ("DW21", "0001751788-22-000120", "EX-99.1__exhibit991enrschedules2q22.rows.txt", 2022, 2, "Jun 30, 2022"),
    ("DW22", "0001751788-22-000128", "EX-99.1__exhibit991enrschedules3q22.rows.txt", 2022, 3, "Sep 30, 2022"),
    ("DW23", "0001751788-23-000004", "EX-99.1__exhibit991enrschedules4q22.rows.txt", 2022, 4, "Dec 31, 2022"),
    ("DW25", "0001751788-23-000113", "EX-99.1__exhibit991enrschedules1q23.rows.txt", 2023, 1, "Mar 31, 2023"),
    ("DW26", "0001751788-23-000125", "EX-99.1__exhibit991enrschedules2q23.rows.txt", 2023, 2, "Jun 30, 2023"),
    ("DW27", "0001751788-23-000137", "EX-99.1__exhibit991enrschedules3q23.rows.txt", 2023, 3, "Sep 30, 2023"),
    ("DW28", "0001751788-24-000003", "EX-99.1__exhibit991enrschedules4q23.rows.txt", 2023, 4, "Dec 31, 2023"),
    ("DW30", "0001751788-24-000126", "EX-99.1__exhibit991enrschedules1q24.rows.txt", 2024, 1, "Mar 31, 2024"),
    ("DW31", "0001751788-24-000135", "EX-99.1__exhibit991enrschedules2q24.rows.txt", 2024, 2, "Jun 30, 2024"),
    ("DW33", "0001751788-24-000147", "EX-99.1__exhibit991enrschedules3q24.rows.txt", 2024, 3, "Sep 30, 2024"),
    ("DW34", "0001751788-25-000005", "EX-99.1__exhibit991enrschedules4q24.rows.txt", 2024, 4, "Dec 31, 2024"),
    ("DW36", "0001751788-25-000125", "EX-99.1__exhibit991enrschedules1q25.rows.txt", 2025, 1, "Mar 31, 2025"),
    ("DW37", "0001751788-25-000142", "EX-99.1__exhibit991enrschedules2q25.rows.txt", 2025, 2, "Jun 30, 2025"),
    ("DW39", "0001751788-25-000153", "EX-99.1__exhibit991enrschedules3q25.rows.txt", 2025, 3, "Sep 30, 2025"),
    ("DW40", "0001751788-26-000011", "EX-99.1__exhibit991enrschedules4q25.rows.txt", 2025, 4, "Dec 31, 2025"),
    ("DW42", "0001751788-26-000131", "EX-99.1__exhibit991enrschedules1q26.rows.txt", 2026, 1, "Mar 31, 2026"),
    ("DW43", "0001751788-26-000144", "EX-99.1__exhibit991enrschedules2q26.rows.txt", 2026, 2, "Jun 30, 2026"),
    ("DW44", "0001751788-26-000155", "EX-99.1__exhibit991enrschedules3q26.rows.txt", 2026, 3, "Sep 30, 2026"),
]
EPS_ROWS = ["Earnings per common share from continuing operations - diluted", "Earnings (loss) per common share from continuing operations - diluted",
            "Earnings per common share - diluted", "Earnings (loss) per common share - diluted", "Loss per common share - diluted"]
PTI_ROWS = ["Income from continuing operations before income taxes", "Income (loss) from continuing operations before income taxes",
            "Income before income taxes", "Income (loss) before income taxes", "Loss before income taxes"]
NI_ROWS = ["Net income available for Dow Inc. common stockholders", "Net income (loss) available for Dow Inc. common stockholders",
           "Net loss available for Dow Inc. common stockholders"]
NT_ROWS = ["Income (loss) from continuing operations, net of tax", "Income from continuing operations, net of tax", "Net income",
           "Net income (loss)", "Net loss"]


def variance(p, end):
    """The year-on-year 'Net Sales Variance' Total row for the quarter (price, volume); every table of the range is as reported."""
    key = "Net Sales Variance by Segment and Geographic Region | Three Months Ended "
    d = lambda x: x.replace("March", "Mar").replace(" ", "")
    heads = [i for i, x in enumerate(lines(p)) if x.startswith(key) and d(x[len(key):]).startswith(d(end))
             and any(y.startswith("Percent change from prior year") for y in lines(p)[i + 1:i + 3])]
    assert len(heads) == 1, (p, heads)                # the year-on-year table (the other, where printed, is sequential)
    i = heads[0]
    head, hdr = lines(p)[i], [c.strip() for c in lines(p)[i + 1].split("|")]
    assert "pro forma" not in " ".join(lines(p)[i:i + 25]), (p, "a pro forma comparison needs its encoding")
    CHECK.setdefault(p, []).extend([head, lines(p)[i + 1]])
    tot = next(x for x in lines(p)[i:i + 12] if x.startswith("Total |"))
    CHECK.setdefault(p, []).append(tot)
    cells = [c.strip() for c in tot.split("|")[1:]]
    a = hdr.index("Local Price & Product Mix")
    assert hdr[a + 2] == "Volume", (p, hdr)
    return num(cells[0]), num(cells[2])


def sig_items(p, period):
    """The release's significant-items table for a period: (label, reported row, after-tax lines, total row)."""
    i = start_at(p, f"Significant Items Impacting Results for the {period}")
    j = next(k for k in range(i, i + 6) if lines(p)[k].startswith("Reported results |"))
    rep = row(p, "Reported results", j)
    items = []
    for x in lines(p)[j + 2:j + 20]:
        if x.startswith("Total significant items"):
            tot = row(p, "Total significant items", lines(p).index(x, j))
            break
        cells = [c.strip() for c in x.split("|")]
        items.append((re.sub(r" \d+$", "", cells[0]), num(cells[2])))
        CHECK.setdefault(p, []).append(x)
    assert abs(sum(v for _, v in items) - tot[1]) < 0.5, (p, items, tot)
    return "Reported results", rep, items, tot


def one_off_test(p, fy, sid):
    """The AAPL FY2002 test and its mirror on the Q4 release's twelve-month significant items, summed after tax as listed."""
    label, rep, items, tot = sig_items(p, f"Twelve Months Ended Dec 31, {fy}")
    ch = -sum(v for _, v in items if v < 0)
    be = sum(v for _, v in items if v > 0)
    net, inc = be - ch, rep[1]
    loss = rep[2] <= 0
    dist = (-net > inc) if net < 0 else (net > inc - net)
    return {"fy": fy, "basis": label, "income_m": inc, "listed_charges_after_tax_m": round(ch, 1),
            "listed_benefits_after_tax_m": round(be, 1), "net_after_tax_m": round(net, 1), "lines": [n for n, _ in items],
            "eps_gaap": rep[2], "loss": loss, "distorted": (not loss) and dist, "kept": (not loss) and not dist, "source": sid}


prints, tests_by_year = [], {}
for k, (sid, acc, fname, fy, q, end) in enumerate(P_SPECS):
    p = path(acc, fname)
    quarter = f"Q{q} {fy}"
    day, filed = published(acc)
    assert "(before the open)" in filed, (quarter, filed)
    source(sid, acc, p, f"Dow {['first', 'second', 'third', 'fourth'][q - 1]} quarter {fy} results (8-K, Item 2.02, exhibit 99.1)",
           f"{quarter} net sales, cost of sales, R&D, SG&A, income before income taxes, EPS and shares (Consolidated Statements of "
           "Income, the year-ago quarter as reported), the net sales variance, cash and cash equivalents"
           + ("; the year's significant items (the one-off test)" if q == 4 else ""))
    st = pair(p, "Dow Inc. and Subsidiaries", "Consolidated Statements of Income")
    g = lambda labs: row(p, labs, st)
    rev, cogs, rd, sga, pti = g("Net sales"), g("Cost of sales"), g("Research and development expenses"), \
        g("Selling, general and administrative expenses"), g(PTI_ROWS)
    eps, sh, ni = g(EPS_ROWS), g("Weighted-average common shares outstanding - diluted"), g(NI_ROWS)
    bs = pair(p, "Dow Inc. and Subsidiaries", "Consolidated Balance Sheets")
    cash = row(p, [x.split("|")[0].strip() for x in lines(p)[bs:bs + 12] if x.startswith("Cash and cash equivalents ") and "|" in x][:1], bs)
    price_v, vol_v = variance(p, end)
    hl = next(x for x in lines(p)[:20] if re.match(r"^•\s*\|?\s*GAAP (earnings|loss|net)", x))
    eps_note = quote(p, hl.split("|", 1)[-1].strip() if "|" in hl else hl.lstrip("•").strip())
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "cogs_m": cogs[0], "cogs_prior_m": cogs[1], "rd_m": rd[0], "rd_prior_m": rd[1],
           "sga_m": sga[0], "sga_prior_m": sga[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1],
           "dil_sh_m": sh[0], "cash_m": cash[0]}
    gmq = lambda s, c: (s - c) / s * 100
    nxt = (f"the Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} release")
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day, "release_time": filed, "raw": raw,
          "sales_b": round(rev[0] / 1000, 4), "sales_pct": pct(rev[1], rev[0]), "price_pct": price_v, "volume_pct": vol_v,
          "variance_basis": "as reported", "variance_note": None,
          "gross_margin": r2(gmq(rev[0], cogs[0])), "gross_margin_bp": round((gmq(rev[0], cogs[0]) - gmq(rev[1], cogs[1])) * 100, 1),
          "pretax_margin": r2(pti[0] / rev[0] * 100),
          "pretax_margin_bp": round((pti[0] / rev[0] - pti[1] / rev[1]) * 1e4, 1), "eps_note": eps_note, "next_print": nxt}
    if q == 4:      # the Q4 release's full year (the twelve-month columns) until the 10-K
        t = one_off_test(p, fy, sid)
        assert t["eps_gaap"] == eps[2] and t["income_m"] == ni[2], (quarter, t, eps, ni)
        tests_by_year[fy] = t
        pr["fy_actual"] = {"fy": fy, "eps_gaap": eps[2], "revenue_m": rev[2], "pretax_m": pti[2], "net_income_m": ni[2],
                           "diluted_shares_m": sh[2], "cogs_m": cogs[2], "tax_m": round(pti[2] - g(NT_ROWS)[2], 1),
                           "revenue_usd_b": round(rev[2] / 1000, 3), "pretax_margin": r2(pti[2] / rev[2] * 100), "one_off_test": t}
    # the outlook: each release's words (no revenue, EPS or margin figure for a coming period; asserted below by reading)
    i = next(k for k, x in enumerate(lines(p)) if x in ("OUTLOOK", "Outlook"))
    j = next(k for k in range(i, len(lines(p))) if lines(p)[k] in ("Conference Call", "About Dow") or lines(p)[k].startswith("Dow will host"))
    para = " ".join(lines(p)[i + 1:j])
    pr["outlook_words"] = quote(p, lines(p)[i + 1][:160])
    pr["outlook_figures"] = re.findall(r"\$[\d.,]+ (?:billion|million)|\d+%", para)
    prints.append(pr)

# Every outlook figure is a cost, cash, capital or long-term earnings-growth target, never a revenue, EPS or margin guide for a coming
# period (read; the figures the generator finds are listed here so that a new one fails until it is read).
#   $3 billion: the underlying earnings growth of the Decarbonize and Grow (and Transform the Waste) investments by 2030;
#   $1 billion: the 2023 and 2025-2026 cost savings and, in Q3 2026, the self-help actions' EBITDA uplift; $6 billion: near-term
#   cash support (Q1 2025), with up to $3 billion of infrastructure sale proceeds, more than $1 billion from the NOVA judgment and a
#   $1 billion capital spending reduction.
OUTLOOK_READ = {"Q1 2022": ["$3 billion"], "Q3 2022": ["$1 billion"], "Q4 2022": ["$1 billion"], "Q1 2023": ["$3 billion"],
                "Q2 2023": ["$1 billion"], "Q3 2023": ["$3 billion"], "Q4 2023": ["$3 billion"], "Q1 2024": ["$3 billion"],
                "Q3 2024": ["$3 billion"], "Q4 2024": ["$1 billion"], "Q1 2025": ["$6 billion", "$3 billion", "$1 billion"],
                "Q3 2026": ["$1 billion"]}
for pr in prints:
    got = pr["outlook_figures"]
    want = OUTLOOK_READ.get(pr["quarter"], [])
    assert sorted(set(got)) == sorted(set(want)), (pr["quarter"], got)

# ── the history vintages: the FY2021-FY2025 10-Ks (no Item 6: three statement years, the earlier years carried) ─────────────────────
FEED_A = ("The Company's primary source of these raw materials are natural gas liquids (\"NGLs\"), which are derived from natural gas and "
          "crude oil production, and naphtha, which is produced during the processing and refining of crude oil.")
FEED_B = ("The Company's primary source of these raw materials are natural gas liquids, which are derived from natural gas and crude oil "
          "production, and naphtha, which is produced during the processing and refining of crude oil.")
CLIM_B = ("Climate change matters for the Company are likely to be driven by several categories of risks related to the transition to a "
          "lower-carbon economy (“Transition Risks”) and risks related to the physical impacts of climate change (“Physical Risks”).")
CLIM_C = ("Climate Change: Climate change-related risks and uncertainties, legal or regulatory responses to climate change and failure to "
          "meet the Company’s climate change commitments could negatively impact the Company’s results of operations, financial "
          "condition and/or reputation.")
ECOM = "further enhancing the e-commerce buying and fulfillment experience for Dow's customers"
CYC = "The Company's business operations are subject to the cyclical nature of the supply-demand balance in the chemical industry."
V_SPECS = [  # sid, accession, file, fy, climate, feedstock, extra theme words (theme -> quotation), absent words
    ("DW19", "0001751788-22-000011", "10-K__dow-20211231.rows.txt", 2021, CLIM_B, FEED_A,
     {"ECOMMERCE": ECOM,
      "EV": "Silicone elastomers and thermally conductive materials meeting growing demand for vehicles, including autonomous and "
            "electric vehicles, hybrids and internal combustion engines, that are lighter, safer and have a lower-carbon footprint"},
     ["cyclical", "crypto", "streaming", "generative", "artificial intelligence", "GLP-1", "obesity"]),
    ("DW24", "0001751788-23-000014", "10-K__dow-20221231.rows.txt", 2022, CLIM_C, FEED_A,
     {"ECOMMERCE": ECOM,
      "CLOUD": "Additionally, in September 2022, Dow introduced DOWSIL™ Immersion Cooling Technology, a next-generation solution for "
               "cooling hyperscale cloud enterprise data centers with optimized efficiency and sustainability.",
      "GENAI": "Dow received the 2022 Artificial Intelligence Excellence Award for its Predictive Intelligence capability."},
     ["cyclical", "crypto", "streaming", "generative", "GLP-1", "obesity"]),
    ("DW29", "0001751788-24-000010", "10-K__dow-20231231.rows.txt", 2023, CLIM_C, FEED_A,
     {"GENAI": "Additionally, the Company’s use of artificial intelligence software may create additional risks related to the "
               "unintentional disclosure of proprietary, confidential, personal or otherwise sensitive information."},
     ["cyclical", "crypto", "streaming", "electric vehicle", "GLP-1", "obesity", "e-commerce", "cloud"]),
    ("DW35", "0001751788-25-000012", "10-K__dow-20241231.rows.txt", 2024, CLIM_C, FEED_A,
     {"EV": "The Company also announced its intent to invest in a new world-scale carbonate solvents facility in the United States to "
            "support domestic electric vehicle and energy storage markets",
      "GENAI": "The Company relies on various information systems, including information systems operated by third-parties which may "
               "also include embedded artificial intelligence (\"AI\"), to support safe, efficient and reliable business and operating "
               "processes and activities and to safeguard its proprietary information assets"},
     ["cyclical", "crypto", "streaming", "generative", "GLP-1", "obesity", "e-commerce", "cloud"]),
    ("DW41", "0001751788-26-000018", "10-K__dow-20251231.rows.txt", 2025, CLIM_C, FEED_B,
     {"EV": "This includes applications for appliances; furniture; bedding; footwear; refrigerated transport; building insulation "
            "panels; electric vehicle battery assembly; automotive seat cushions and acoustics; and aircraft deicing fluids.",
      "GENAI": "While demand in consumer and electronics is expected to benefit from continued investments in artificial intelligence, "
               "data centers, and advanced devices, other sectors face a more challenging environment."},
     ["crypto", "streaming", "generative", "GLP-1", "obesity", "e-commerce", "cloud"]),
]
HISTORY_START = 2018
prev = facts["history_vintages"][-1]
assert prev["source"] == "DW13"
vintages = []
for sid, acc, fname, fy, clim, feed, theme_q, absent_words in V_SPECS:
    p = path(acc, fname)
    day = source(sid, acc, p, f"Dow Inc. and The Dow Chemical Company Form 10-K for the year ended December 31, {fy}",
                 f"the statements of income {fy - 2}-{fy} (no selected financial data: Item 6 is not in the 10-K), the segment net "
                 "sales, the risk factors and business description (durability and the live themes)")
    assert not any(re.match(r"(?i)^item 6\b", x) for x in lines(p)) and "selected financial data" not in " ".join(lines(p)).lower(), p
    st = pair(p, "Dow Inc. and Subsidiaries", "Consolidated Statements of Income")
    hdr = f"(In millions, except per share amounts) For the years ended Dec 31, | {fy} | {fy - 1} | {fy - 2}"
    assert lines(p)[st + 2] == hdr, (p, lines(p)[st + 2])
    CHECK.setdefault(p, []).append(hdr)
    st_rows = {k: row(p, labs, st, 3) for k, labs in (
        ("sales", "Net sales"), ("cogs", "Cost of sales"), ("rd", "Research and development expenses"),
        ("sga", "Selling, general and administrative expenses"), ("pti", PTI_ROWS),
        ("tax", ["Provision (credit) for income taxes", "Provision for income taxes", "Provision for income taxes on continuing operations"]),
        ("eps", EPS_ROWS), ("sh", "Weighted-average common shares outstanding - diluted"), ("ni", NI_ROWS),
        ("restr", ["Restructuring, goodwill impairment and asset related charges - net", "Restructuring and asset related charges - net"]))}
    periods = {y: dict(q) for y, q in prev["periods"].items()}         # the earlier years, carried from the latest earlier vintage
    carried_from = {y: prev.get("carried_from", {}).get(y, prev["source"]) for y in periods}
    for k, y in enumerate((fy, fy - 1, fy - 2)):
        s = {n: v[k] for n, v in st_rows.items()}
        q = {"issuer": ISSUER, "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "net_sales_m": s["sales"],
             "eps_diluted": s["eps"], "pretax_margin_pct": r2(s["pti"] / s["sales"] * 100), "cogs_m": s["cogs"], "rd_m": s["rd"],
             "sga_m": s["sga"], "pretax_m": s["pti"], "tax_m": s["tax"], "diluted_shares_m": s["sh"], "net_income_m": s["ni"],
             "restructuring_m": s["restr"]}
        if str(y) in periods:     # a year the earlier vintage also holds: the same figures (asserted; no restatement in the range)
            o = periods[str(y)]
            for f_ in ("net_sales_m", "eps_diluted", "cogs_m", "pretax_m", "diluted_shares_m", "net_income_m"):
                assert o[f_] == q[f_], (sid, y, f_, o[f_], q[f_])
        periods[str(y)] = q
        carried_from.pop(str(y), None)
    years = sorted(int(y) for y in periods)
    hist_years = [y for y in years if y >= HISTORY_START]
    # the one-off test: 2018-2020 as the earlier vintages read them (the statement lines), from 2021 the Q4 release's significant items
    tests, kept, excl = {}, {}, {}
    for y in hist_years:
        e = periods[str(y)]["eps_diluted"]
        src = sid if str(y) not in carried_from else carried_from[str(y)]
        if y <= 2020:
            if str(y) in prev["eps_excluded"]:
                excl[str(y)] = (f"a GAAP loss, $({-e:.2f}) diluted from continuing operations ({src if y >= fy - 2 else 'DW13'}, its "
                                "statement of income); the company's figure excluding significant items is published only pro forma "
                                "(not used), and the reported EPS is a loss")
            else:
                kept[str(y)] = e
                tests[str(y)] = prev["one_off_tests"][str(y)]
            continue
        t = tests_by_year[y]
        assert t["eps_gaap"] == e, (sid, y)
        tests[str(y)] = t
        if t["kept"]:
            kept[str(y)] = e
        elif t["loss"]:
            excl[str(y)] = (f"a GAAP loss, $({-e:.2f}) diluted ({src}, its statement of income; {t['source']}, the Q4 release's "
                            "significant items); the company's Operating EPS also removes recurring restructuring and asset related "
                            "charges (not used), and the reported EPS is a loss")
        else:
            excl[str(y)] = (f"distorted by the AAPL FY2002 test: the Q4 release's listed significant items ({t['source']}) net "
                            f"${-t['net_after_tax_m']:,.0f}M after tax against ${t['income_m']:,.0f}M of net income available for Dow "
                            f"Inc. common stockholders (GAAP ${e:.2f}, {src}), and no figure excluding only them on the reported basis "
                            "(Operating EPS also removes recurring restructuring charges)")
    last_kept = max(int(y) for y in kept)
    pk, pl = periods[str(last_kept)], periods[str(fy)]
    segs = {}
    for name in SEGS:
        i = next(i for i, x in enumerate(lines(p)) if x == name and any(y.startswith("Net sales | ") for y in lines(p)[i + 1:i + 4]))
        j = next(k for k in range(i + 1, i + 4) if lines(p)[k].startswith("Net sales | "))
        segs[name] = row(p, "Net sales", j)
        assert len(segs[name]) in (2, 3), (p, name)
    assert abs(sum(v[0] for v in segs.values()) - pl["net_sales_m"]) < 0.5, (sid, "segment sales do not add up")
    for w in absent_words:
        absent(p, w)
    is_cyc = "cyclical" not in absent_words
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100:02d}", "periods": periods,
         "carried_from": carried_from,
         "eps_basis": "GAAP diluted earnings (loss) per common share, Dow Inc.'s shares (from continuing operations where reported)",
         "history_start": HISTORY_START,
         "history_start_note": ("the history starts with FY2018, as in every earlier vintage: FY2017 is a loss, $(1.88) diluted from "
                                "continuing operations (DW13), with no figure excluding only its one-offs on the reported basis, so it "
                                "takes the years before it (the MU FY2003, NEM and AMD rule)"),
         "eps_normalized": kept, "eps_excluded": excl, "one_off_tests": tests,
         "revenue_usd_b": {str(y): round(periods[str(y)]["net_sales_m"] / 1000, 3) for y in hist_years},
         "diluted_shares_m": {str(y): periods[str(y)]["diluted_shares_m"] for y in hist_years},
         "prev_fy_pretax_margin": r2(pl["pretax_m"] / pl["net_sales_m"] * 100),
         "check_year": last_kept, "check_pretax_margin": r2(pk["pretax_m"] / pk["net_sales_m"] * 100),
         "tax_rate": round(pk["tax_m"] / pk["pretax_m"], 4),
         "groups": [[n, r2(x[0] / 1000), round((x[0] / x[1] - 1) * 100, 1)] for n, x in segs.items()],
         "groups_basis": f"FY{fy} net sales by segment (the MD&A's segment results, Corporate included)",
         "normalization": ("GAAP diluted EPS (from continuing operations where reported; Dow's Operating EPS also removes restructuring "
                           "and asset related charges, which recur); from FY2021 each year faces the AAPL FY2002 test and its mirror "
                           "on the Q4 release's twelve-month significant items, summed after tax"),
         "revenue_note": f"net sales from FY{HISTORY_START} ({sid}'s statements of income for {fy - 2}-{fy}; earlier years carried)",
         "shares_note": f"diluted weighted-average shares, Dow Inc. ({sid}'s statements of income for {fy - 2}-{fy}; earlier years carried)",
         "climate_quote": quote(p, clim), "feedstock_quote": quote(p, feed),
         "ecommerce_quote": None, "cycle_quote": None,
         "theme_quotes": {k: quote(p, s) for k, s in theme_q.items()},
         "theme_absent": [w for w in absent_words if w != "cyclical"],
         "durability": "CYCLICAL" if is_cyc else "DURABLE",
         "cyclical_quote": quote(p, CYC) if is_cyc else None,
         "no_cyclical": (f"the FY{fy} 10-K says the business is cyclical in its own words" if is_cyc
                         else f"the FY{fy} 10-K does not use the word 'cyclical'")}
    vintages.append(v)
    prev = v

# ── the guide record: one next-quarter revenue level (the 8-K of 2024-09-12); every other outlook is words ─────────────────────────
pg = path("0001751788-24-000144", "EX-99.1__exhibit991.rows.txt")
source("DW32", "0001751788-24-000144", pg, "Dow provides update on third quarter 2024 earnings guidance (8-K of 2024-09-12, Item 7.01, exhibit 99.1)",
       "third quarter 2024 revenue of approximately $10.6 billion (a next-quarter revenue level; Operating EBITDA display only)")
q3_23 = [p for p in facts["prints"] + prints if p["quarter"] == "Q3 2023"][0]
q3_24 = [p for p in prints if p["quarter"] == "Q3 2024"][0]
assert q3_24["raw"]["rev_prior_m"] == q3_23["raw"]["rev_m"], "the year-ago quarter differs between its own release and the next year's"
new_guides = [{"published": SOURCES["DW32"]["published"], "source": "DW32", "fy": 2024, "field": True, "kind": "q_revenue_level",
               "quarter": "Q3 2024", "level_b": 10.6, "year_ago_quarter": "Q3 2023", "year_ago_m": q3_23["raw"]["rev_m"],
               "year_ago_source": q3_23["source"],
               "quote": quote(pg, "The Company expects third quarter revenue to be approximately $10.6 billion"),
               "why": ("a next-quarter revenue level, read against the year-ago quarter from its own release (the NVDA level rule): "
                       f"{(10.6e3 / q3_23['raw']['rev_m'] - 1) * 100:+.1f}%; its Operating EBITDA figure is display only")}]

# ── the dividend: $0.35 a quarter from the first filing that states it (the Q2 2025 release says only 'adjusting our dividend') ────
pq = path("0001751788-25-000145", "10-Q__dow-20250630.rows.txt")
source("DW38", "0001751788-25-000145", pq, "Dow Inc. and The Dow Chemical Company Form 10-Q for the quarter ended June 30, 2025",
       "the quarterly dividend of $0.35 a share declared on July 24, 2025 (the first filing that states the rate)")
p37 = path("0001751788-25-000142", "EX-99.1__exhibit991enrschedules2q25.rows.txt")
quote(p37, "We are also adjusting our dividend to ensure we maintain a balanced capital allocation framework.")
new_divs = [{"published": SOURCES["DW38"]["published"], "source": "DW38", "per_share_q": 0.35,
             "quote": quote(pq, "On July 24, 2025, the Company’s Board declared a quarterly dividend of $0.35 per share, adjusting the "
                                "dividend by 50 percent in response to the prolonged industry downturn.")}]

# ── append, then assert every earlier fact unchanged ─────────────────────────────────────────────────────────────────────────────
facts["history_vintages"] = facts["history_vintages"] + vintages
facts["prints"] = facts["prints"] + prints
facts["guides"] = facts["guides"] + new_guides
facts["dividends"] = facts["dividends"] + new_divs
facts["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
for k, s in EARLIER.items():
    if k in ("sources", "history_vintages", "prints", "guides", "dividends"):
        continue
    assert json.dumps(facts[k], sort_keys=True) == s, k
e = json.loads(EARLIER["sources"])
assert all(facts["sources"][x] == e[x] for x in e)
for k in ("history_vintages", "prints", "guides", "dividends"):
    old = json.loads(EARLIER[k])
    assert facts[k][:len(old)] == old, k
for k in ("history_vintages", "prints", "guides", "dividends"):
    ds = [x["published"] for x in facts[k]]
    assert ds == sorted(ds), (k, "not in date order")

out = A.out or A.sheet
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_dow_2226.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(facts['sources'])} sources, {len(facts['history_vintages'])} vintages, {len(facts['prints'])} prints; checklist "
      f"{cl}: {sum(len(v) for v in CHECK.values())} strings")
for v in vintages:
    print(v["fy_label"], v["published"], v["eps_normalized"], list(v["eps_excluded"]), v["durability"], v["groups"])
for pr in prints:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["price_pct"], pr["volume_pct"], pr["gross_margin_bp"], pr["pretax_margin_bp"],
          pr["raw"]["eps_q"], pr["raw"]["eps_q_prior"], pr["outlook_figures"],
          {k: pr["fy_actual"]["one_off_test"][k] for k in ("net_after_tax_m", "income_m", "kept")} if "fy_actual" in pr else "")
print(new_guides[0]["why"])
