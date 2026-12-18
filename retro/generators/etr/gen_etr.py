#!/usr/bin/env python3
"""Generate retro/facts/ETR.json (2008-2009) from Entergy Corporation's own filings (edgar.py's converted rows and the raw text of the
pre-2003 filings).

Every raw figure is read from its own row by label (the row is kept and checked), every quoted sentence is asserted present in its own
filing, every growth rate, margin, tax rate and rule-T value is computed here, and a verbatim checklist is written for
retro/tools/verbatim.py. Only filings accepted on or before 2009-12-31 are read (the last one is the 8-K of 2009-11-02). Run (the
downloads, CIK 65984):

    edgar.py index 65984 <dir>
    edgar.py fetch 65984 <dir> --from 1998-01-01 --to 2009-12-31 --forms 10-K 10-K405
    edgar.py fetch 65984 <dir> --from 2006-10-01 --to 2009-12-31 --forms 8-K
    edgar.py fetch 65984 <dir> --from <Y>-01-25 --to <Y>-02-06 --forms 8-K      # Y = 2001 .. 2006: the Q4 releases of 2000-2005
    python3 -I retro/generators/etr/gen_etr.py --filings <dir> [--out retro/facts/ETR.json] [--checklist <dir>/checklist_etr.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_etr.json

What the sheet holds (retro/README.md, "ETR"): three history vintages (the FY2006, FY2007 and FY2008 10-Ks), each the ten fiscal years to
the latest one, each year's EPS from the latest filing that reports it (the company's operational EPS from the latest Q4 release that
prints it where every special item of the year is a one-off; GAAP diluted EPS before the cumulative effect of accounting changes, from
continuing operations where reported, otherwise; 1997 excluded by the AAPL FY2002 test); the ten earnings releases from Q2 2007 to Q3
2009 (each a print, the Q4 ones with their full year until the 10-K); the EPS guides (their basis decided per guide); the dividends; the
listing; and rule T over 1997-2006 as the FY2000-FY2006 10-Ks tabulate it. Extending it (2010 on): a gen_etr_1013.py that reads this
sheet, asserts every earlier fact unchanged and appends the later vintages and prints (the FANG, TRGP, PYPL and MRNA pattern).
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/etr -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/, other/); keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/ETR.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_etr.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 65984
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")            # the trading calendar
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}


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
    """Assert a sentence is in its own filing and add it to the checklist."""
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def absent(p, word):
    """Assert a word is nowhere in a filing (a durability reading that rests on its absence)."""
    assert word.lower() not in " ".join(lines(p)).lower(), (p, word)
    return word


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "").strip()
    if c in ("--", "—", "-", "", "- -"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()").strip())
    return -v if neg else v


def find(p, exact, start=0, nth=0):
    """The index of the nth line from `start` equal to `exact`."""
    return [i for i, x in enumerate(lines(p)) if i >= start and x == exact][nth]


def row(p, labels, start=0, cols=None, stop=None):
    """The first row from line `start` whose first cell is one of `labels` (exact), as numbers; the row goes on the checklist."""
    labels = [labels] if isinstance(labels, str) else labels
    for x in lines(p)[start:stop]:
        cells = [c.strip() for c in x.split("|")]
        if cells[0] in labels and len(cells) > 1:
            vals = [num(c) for c in cells[1:] if c.strip() and not re.fullmatch(r"\([a-z0-9]\)", c.strip())]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels))


TNUM = re.compile(r"\(?\$?\s?[\d,]*\.?\d+\)?")


def trow(p, label, start=0, cols=None, stop=None):
    """A row of a plain-text table (the pre-2003 filings): the first line from `start` that begins with `label` followed by numbers.
    The line, whitespace collapsed, goes on the checklist."""
    for x in lines(p)[start:stop]:
        if x.startswith(label + " ") and TNUM.search(x[len(label):]):
            vals = [num(v) for v in TNUM.findall(x[len(label):].replace("$ ", "$")) if re.search(r"\d", v)]
            assert cols is None or len(vals) == cols, (p, label, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, label))


def published(acc):
    """The acceptance-time rule (edgar.py 'when'): accepted at or after 16:00 ET, the next trading day; otherwise that day. EDGAR
    records no time before 2003 (a date at 00:00 ET is treated as that day)."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    if t.hour == 0 and t.minute == 0 or r[1].endswith("T05:00:00.000Z") or r[1].endswith("T04:00:00.000Z"):
        day = r[0]
        assert day in TDAYS, acc
        return day, f"{day} (time not recorded by EDGAR)"
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


def url(acc, p):
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", "")
    if "." not in doc:          # a pre-2001 submission with no document name: the full submission's text
        return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc}.txt"
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc}"


def source(sid, acc, p, title, supports):
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return day


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
pct2 = lambda a, b: round((b / a - 1) * 100, 2)
COMPANY = "Entergy Corporation"


# ── the 10-Ks: Item 6's five-year comparison and the three-year consolidated statements of income ─────────────────────────────────────
# (fiscal year, accession, document, plain text?)
TENK = {1997: ("0000065984-98-000014", "10-K__1", True), 1998: ("0000065984-99-000060", "10-K__1", True),
        1999: ("0000065984-00-000048", "10-K__1", True), 2000: ("0000065984-01-000070", "10-K__0001.txt", True),
        2001: ("0000065984-02-000077", "10-K405__a08702.txt", True), 2002: ("0000065984-03-000199", "10-K__a10-k.rows.txt", False),
        2003: ("0000065984-04-000135", "10-K__a10-kn.rows.txt", False), 2004: ("0000065984-05-000147", "10-K__a10-k.rows.txt", False),
        2005: ("0000065984-06-000119", "10-K__a10k.rows.txt", False), 2006: ("0000065984-07-000057", "10-K__a10-k.rows.txt", False),
        2007: ("0000065984-08-000052", "10-K__a10k.rows.txt", False), 2008: ("0000065984-09-000062", "10-K__a10k.rows.txt", False)}
TENK_ID = {fy: f"ET{i + 1}" for i, fy in enumerate(sorted(TENK))}        # ET1 (FY1997 10-K) .. ET12 (FY2008 10-K)
TK = {}
for fy, (acc, doc, text) in TENK.items():
    p = path(acc, doc)
    form = FILINGS[acc][2]
    source(TENK_ID[fy], acc, p, f"Entergy Corporation FY{fy} Form {form}",
           f"FY{fy} annual report (combined filing with the System's utility operating companies): Entergy Corporation's selected "
           f"financial data, consolidated statements of income and cash flows, segment information and Item 1")
    TK[fy] = p


def selected(fy):
    """Entergy Corporation's five-year comparison: {year: {rev_k, eps, gwh}} (operating revenues in thousands, diluted EPS before the
    cumulative effect of accounting changes (from continuing operations where reported), utility billed retail GWh)."""
    p, text = TK[fy], TENK[fy][2]
    if text:
        s = next(i for i in range(len(lines(p)) - 3) if lines(p)[i] == "ENTERGY CORPORATION AND SUBSIDIARIES"
                 and "SELECTED FINANCIAL DATA - FIVE-YEAR COMPARISON" in lines(p)[i + 1:i + 3])
        yrs = [y for y in range(fy, fy - 5, -1)]
        hdr = next(i for i in range(s, s + 8) if re.match(r"^%d %d %d" % tuple(yrs[:3]), lines(p)[i]))
        CHECK.setdefault(p, []).append(lines(p)[hdr])
        rev = trow(p, "Operating revenues", s, 5)
        dil = trow(p, "Diluted", s, 5)
        rt = [i for i in range(s, s + 120) if lines(p)[i].startswith("Total retail ")]
        gwh = trow(p, "Total retail", rt[1], 5)          # the first 'Total retail' row is dollars, the second GWh
    else:
        s = next(i for i in range(len(lines(p)) - 2) if lines(p)[i] == "ENTERGY CORPORATION AND SUBSIDIARIES"
                 and lines(p)[i + 1] == "SELECTED FINANCIAL DATA - FIVE-YEAR COMPARISON")
        yrs = [int(re.match(r"\d{4}", c.strip()).group()) for c in lines(p)[s + 2].split("|")]
        assert yrs == list(range(fy, fy - 5, -1)), (p, yrs)
        CHECK.setdefault(p, []).append(lines(p)[s + 2])
        rev = row(p, "Operating revenues", s, 5)
        e = [x for x in lines(p)[s:s + 12] if x.startswith("Earnings per share before cumulative effect of accounting change Basic Diluted")]
        if e:                                              # FY2002-FY2003: 'Basic Diluted | $ 2.69 $ 2.64 | ...'
            CHECK.setdefault(p, []).append(e[0])
            dil = [num(c.split()[-1]) for c in e[0].split("|")[1:]]
        else:
            dil = row(p, "Diluted", s, 5)
        end = next(i for i in range(s, len(lines(p))) if "AUDITORS' REPORT" in lines(p)[i] or "PUBLIC ACCOUNTING FIRM" in lines(p)[i])
        rt = [i for i in range(s, end) if lines(p)[i].startswith("Total retail |")]
        # the FY2002 10-K's five-year comparison has no billed energy sales table (the earlier and later ones do): no GWh from it
        gwh = row(p, "Total retail", rt[1], 5) if len(rt) == 2 else [None] * 5
        if fy == 2002:
            assert not rt, "the FY2002 10-K was read as having no sales table"
    assert len(dil) == 5 and len(rev) == 5 and len(gwh) == 5, (fy, dil, rev, gwh)
    return {y: {"rev_k": rev[k], "eps": dil[k], "gwh": gwh[k]} for k, y in enumerate(yrs)}


def pretext(p):
    """The FY2002 10-K's financial statements are preformatted text inside the HTML (<PRE>), which the row conversion runs together: a
    plain-text copy of the HTML (tags removed, entities decoded, line breaks kept) is written beside it and read like the pre-2003 text
    filings. The copy is derived mechanically from the filing; the verbatim checklist checks its rows."""
    import html as _html
    htm = p.replace(".rows.txt", ".htm")
    out = p.replace(".rows.txt", ".pretext.txt")
    with open(htm, encoding="utf-8", errors="replace") as fh:
        t = _html.unescape(re.sub(r"<[^>]+>", "", fh.read())).replace("\xa0", " ")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(t)
    return out


def statements(fy):
    """Entergy Corporation's consolidated statements of income: {year: {rev_k, opinc_k, pretax_k, tax_k, shares_dil}}."""
    p, text = TK[fy], TENK[fy][2]
    yrs = [fy, fy - 1, fy - 2]
    if fy in (2002, 2003):            # the statements are preformatted text inside the HTML
        p, text = pretext(p), True
    if text:
        s = next(i for i in range(len(lines(p)) - 2) if lines(p)[i] == "ENTERGY CORPORATION AND SUBSIDIARIES"
                 and lines(p)[i + 1].startswith("CONSOLIDATED STATEMENTS OF INCOME"))
        hdr = next(i for i in range(s, s + 10) if lines(p)[i] == f"{fy} {fy - 1} {fy - 2}")
        CHECK.setdefault(p, []).append(lines(p)[hdr])
        tot = next(i for i in range(s, s + 40) if re.match(r"^(TOTAL|Total) [\d,]+ ", lines(p)[i]))
        rev = trow(p, lines(p)[tot].split()[0], tot, 3)
        opi = trow(p, "OPERATING INCOME" if fy > 1998 else "Operating Income", s, 3)
        pti_lab = {1998: "Income Before Income Taxes", 1999: "INCOME BEFORE INCOME TAXES", 2000: "INCOME BEFORE INCOME TAXES"}.get(fy)
        if pti_lab:
            pti = trow(p, pti_lab, s, 3)
        else:                                               # FY2001: the label runs over two lines
            k = next(i for i in range(s, s + 80) if lines(p)[i] == "INCOME BEFORE INCOME TAXES AND")
            pti = trow(p, "CUMULATIVE EFFECT OF ACCOUNTING CHANGE" + ("S" if fy == 2003 else ""), k, 3)
        tax = trow(p, "Income taxes" if fy > 1998 else "Income Taxes", s, 3)
        k = next(i for i in range(s, s + 120) if lines(p)[i].startswith("Average number of common shares"))
        sh = trow(p, "Diluted", k, 3)
    else:
        s = next(i for i in range(len(lines(p)) - 3) if lines(p)[i] == "ENTERGY CORPORATION AND SUBSIDIARIES"
                 and lines(p)[i + 1].upper().startswith("CONSOLIDATED STATEMENTS OF INCOME"))
        hdr = next(i for i in range(s, s + 6) if lines(p)[i].replace(" ", "") == f"{fy}|{fy - 1}|{fy - 2}")
        CHECK.setdefault(p, []).append(lines(p)[hdr])
        tot = next(i for i in range(s, s + 20) if lines(p)[i].startswith(("TOTAL |", "Total |")))
        rev = row(p, lines(p)[tot].split("|")[0].strip(), tot, 3)
        opi = row(p, ["OPERATING INCOME", "Operating Income"], s, 3)
        k = next(i for i in range(s, s + 60) if lines(p)[i].startswith(("INCOME FROM CONTINUING OPERATIONS BEFORE INCOME TAXES",
                                                                         "INCOME BEFORE INCOME TAXES")))
        if "|" in lines(p)[k]:
            pti = row(p, lines(p)[k].split("|")[0].strip(), k, 3)
        else:
            pti = [num(c) for c in lines(p)[k + 1].split("|")[1:] if c.strip()]
            CHECK.setdefault(p, []).append(lines(p)[k + 1])
        tax = row(p, ["Income taxes", "Income Taxes"], k, 3)
        if any(x.startswith("Diluted average number of common shares outstanding |") for x in lines(p)[s:s + 80]):
            sh = row(p, "Diluted average number of common shares outstanding", s, 3)
        else:                                               # FY2004: 'Average number of common shares outstanding:' then 'Diluted | ...'
            k = next(i for i in range(s, s + 80) if lines(p)[i] == "Average number of common shares outstanding:")
            sh = row(p, "Diluted", k, 3)
    return {y: {"rev_k": rev[k], "opinc_k": opi[k], "pretax_k": pti[k], "tax_k": tax[k], "shares_dil": sh[k]} for k, y in enumerate(yrs)}


SEL = {fy: selected(fy) for fy in range(2000, 2009)}
STM = {fy: statements(fy) for fy in range(1998, 2009)}
if __name__ == "__main__" and os.environ.get("ETR_DEBUG"):
    for fy in sorted(SEL):
        print("SEL", fy, SEL[fy])
    for fy in sorted(STM):
        print("STM", fy, STM[fy])


# ── the earnings releases: the consolidating income statements, Table 2, Tables 4-5 and Appendix B-3 ──────────────────────────────────
def last(vals):
    return vals[-1]


def stmt(p, period):
    """The consolidated column of the release's (not pro forma) 'Consolidating Income Statement' for `period` ('Three Months Ended June
    30, 2007'): revenue, operating income, pre-tax income, income taxes (thousands), diluted EPS from continuing operations, diluted
    shares."""
    L = lines(p)
    i = next(k for k in range(len(L) - 1) if L[k] == "Consolidating Income Statement" and L[k + 1] == period)
    CHECK.setdefault(p, []).append(period)
    j = next(k for k in range(i + 2, len(L)) if L[k].startswith(("Consolidating Income Statement", "Pro Forma Consolidating",
                                                                   "Entergy Corporation", "*Totals may not foot")))
    blk = L[i:j]
    rev = last(row(p, "Total", i, stop=j))
    opi = last(row(p, "OPERATING INCOME", i, stop=j))
    pti = last(row(p, ["BEFORE INCOME TAXES", "INCOME BEFORE INCOME TAXES"], i, stop=j))
    tax = last(row(p, "Income taxes", i, stop=j))
    dil = [x for x in blk if x.startswith("DILUTED |")]
    eps = num(dil[0].split("|")[-1])
    sh = [num(x.split("|")[1]) for x in dil if len(x.split("|")) == 2]
    assert len(sh) == 1, (p, period, dil)
    CHECK.setdefault(p, []).extend([dil[0], [x for x in dil if len(x.split("|")) == 2][0]])
    return {"rev_k": rev, "opinc_k": opi, "pretax_k": pti, "tax_k": tax, "eps_cont": eps, "shares": sh[0]}


def special_items(p):
    """Appendix B-3's per-share special items: [(name, quarter, year-ago quarter[, year to date, year-ago year to date])]."""
    L = lines(p)
    hits = [k for k, x in enumerate(L) if x.startswith(("Appendix B-3: Special Items", "Appendix A-3: Special Items", "Appendix B-2: Special Items",
                                                                   "Table 10: Entergy Special Items"))]
    if not hits:                       # no appendix: Table 2 must show no special item in either quarter (Q1 2008)
        assert row(p, "Consolidated Special Items", 0)[:2] == [0.0, 0.0], p
        return []
    i = hits[0]
    j = next(k for k in range(i + 1, len(L)) if L[k].startswith(("(U.S. $ in millions)", "Table 11")))
    out = []
    for x in L[i:j]:
        c = [y.strip() for y in x.split("|")]
        if len(c) >= 4 and not c[0].startswith(("Total", "20", "(Per share", "Consolidated Special", "Subtotal")) and c[0] not in ("Fourth Quarter", "Third Quarter", "Second Quarter",
                                                                                  "First Quarter"):
            v = [num(y) for y in c[1:]]
            if any(v):
                out.append((re.sub(r"\s*\([a-z]\)$", "", c[0]), v))       # a footnote letter after the name ('ENOI results (p)') dropped
                CHECK.setdefault(p, []).append(x)
    return out


# items the company lists as special that are a business's own recurring results or costs, not one-offs: the operational figure that
# removes them is not the company's figure 'excluding only one-offs', so the as-reported (GAAP) figure stands (the WM 2014 'Further
# Adjusted' rule and the PEP 2008 core rule; retro/README.md, "ETR")
RECURRING = {"ENOI results": "the results of Entergy New Orleans, a utility subsidiary, during its bankruptcy (its own recurring results)",
             "Non-utility nuclear spin-off dis-synergies": "the spin-off dis-synergies, operating expenses incurred at Entergy Nuclear in "
                                                         "every quarter and projected for the whole year in the as-reported guidance, "
                                                         "unlike the outside-services expenses of pursuing the transaction",
             "Non-Utility Nuclear spin-off dis-synergies": "the spin-off dis-synergies, operating expenses incurred at Entergy Nuclear in "
                                                         "every quarter and projected for the whole year in the as-reported guidance, "
                                                         "unlike the outside-services expenses of pursuing the transaction",
             "Entergy-Koch Trading earnings": "the trading business's own earnings in the year of its sale",
             "Gulf South Pipeline earnings": "the pipeline's own earnings in the year of its sale"}


def prefixed(p, prefix, start=0):
    """The first row whose first cell starts with `prefix` (labels that carry footnote letters), as numbers."""
    for x in lines(p)[start:]:
        c = [y.strip() for y in x.split("|")]
        if c[0].startswith(prefix) and len(c) > 2:
            CHECK.setdefault(p, []).append(x)
            return [num(y) for y in c[1:] if y.strip()]
    raise AssertionError((p, prefix))


Q_END = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
Q_WORD = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
# (quarter, accession, exhibit, release date text, next print)
RELEASES = [((2007, 2), "0000065984-07-000147", "EX-99__a02907991.rows.txt", "Q3 2007 print (late October)"),
            ((2007, 3), "0000065984-07-000190", "EX-99__a04007991.rows.txt", "Q4 2007 print (late January)"),
            ((2007, 4), "0000065984-08-000026", "EX-99__a00408991.rows.txt", "Q1 2008 print (late April)"),
            ((2008, 1), "0000065984-08-000088", "EX-99__a01208991.rows.txt", "Q2 2008 print (late July)"),
            ((2008, 2), "0000065984-08-000129", "EX-99__a02508991.rows.txt", "Q3 2008 print (late October)"),
            ((2008, 3), "0000065984-08-000163", "EX-99__a04608991.rows.txt", "Q4 2008 print (late January or early February)"),
            ((2008, 4), "0000065984-09-000056", "EX-99__a01209991.rows.txt", "Q1 2009 print (late April or early May)"),
            ((2009, 1), "0000065984-09-000092", "EX-99__a02009991.rows.txt", "Q2 2009 print (late July or early August)"),
            ((2009, 2), "0000065984-09-000143", "EX-99.1__a04209991.rows.txt", "Q3 2009 print (late October)"),
            ((2009, 3), "0000065984-09-000207", "EX-99.1__a05809991.rows.txt", "Q4 2009 print (late January or early February)")]
REL_ID = {acc: f"ET{20 + i}" for i, (_, acc, _, _) in enumerate(RELEASES)}       # ET20 (Q2 2007) .. ET29 (Q3 2009)
PRINTS = []
for (fy, q), acc, ex, nxt in RELEASES:
    p = path(acc, ex)
    label = f"Q{q} {fy}"
    day = source(REL_ID[acc], acc, p, f"Entergy {label} earnings release (8-K, Items 2.02 and 7.01, exhibit 99.1)",
                 f"{label}: the consolidating income statements, Table 2's as-reported and operational earnings, the special items "
                 f"(Appendix B-3), the Utility's GWh billed (Table 4) and Entergy Nuclear's average realized price (Table 5)")
    cur = stmt(p, f"Three Months Ended {Q_END[q]}, {fy}")
    ago = stmt(p, f"Three Months Ended {Q_END[q]}, {fy - 1}")
    ar = row(p, "Consolidated As-Reported Earnings", 0)
    op = row(p, "Consolidated Operational Earnings", 0)
    t2 = find(p, "As-Reported") if "As-Reported" in lines(p) else 0
    up = row(p, "Utility, Parent & Other", t2)
    en = row(p, "Entergy Nuclear", t2)
    gwh = row(p, "Total Retail Sales", 0)
    prc = prefixed(p, "Average realized price per MWh", 0)
    sp = special_items(p)
    rec = sorted({n for n, v in sp if n in RECURRING and (v[0] or v[1])})
    one = sorted({n for n, v in sp if n not in RECURRING and (v[0] or v[1])})
    operational = not rec
    eps_q, eps_p = (op[0], op[1]) if operational else (cur["eps_cont"], ago["eps_cont"])
    # Table 2's as-reported total equals the statement's diluted EPS from continuing operations where no discontinued operations
    assert ar[0] == cur["eps_cont"], (label, ar, cur)
    rel_time = published(acc)[1]
    m, m0 = cur["opinc_k"] / cur["rev_k"] * 100, ago["opinc_k"] / ago["rev_k"] * 100
    pr = {"quarter": label, "fy": fy, "q": q, "published": day, "filed": published(acc)[1],
          "release_time": "before the open" if "before the open" in rel_time else rel_time.split("(")[1].rstrip(")"),
          "release": day, "source": REL_ID[acc],
          "raw": {"rev_m": round(cur["rev_k"] / 1000, 3), "rev_prior_m": round(ago["rev_k"] / 1000, 3),
                  "opinc_m": round(cur["opinc_k"] / 1000, 3), "opinc_prior_m": round(ago["opinc_k"] / 1000, 3),
                  "gwh": gwh[0], "gwh_prior": gwh[1], "price": prc[0], "price_prior": prc[1],
                  "up_eps": up[0], "up_eps_prior": up[1], "en_eps": en[0], "en_eps_prior": en[1]},
          "sales_b": round(cur["rev_k"] / 1e6, 3), "sales_pct": pct(ago["rev_k"], cur["rev_k"]),
          "kwh_pct": pct(gwh[1], gwh[0]), "seg_pct": pct(prc[1], prc[0]),
          "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
          "eps_q": eps_q, "eps_q_prior": eps_p, "eps_pct": pct(eps_p, eps_q),
          "eps_basis": "operational" if operational else "as-reported",
          "eps_gaap": cur["eps_cont"], "eps_gaap_prior": ago["eps_cont"], "eps_op": op[0], "eps_op_prior": op[1],
          "special_items": [[n, v[0], v[1]] for n, v in sp if v[0] or v[1]],
          "diluted_shares_m": round(cur["shares"] / 1e6, 1), "next_print": nxt}
    if operational:
        pr["eps_note"] = (f"operational EPS ${op[0]:.2f} vs ${op[1]:.2f}, the company's figure excluding only its special items "
                          + (f"({'; '.join(one)}: one-offs)" if one else "(none in either quarter)")
                          + f"; diluted EPS as reported ${cur['eps_cont']:.2f} vs ${ago['eps_cont']:.2f}")
    else:
        pr["eps_note"] = (f"diluted EPS from continuing operations as reported ${cur['eps_cont']:.2f} vs ${ago['eps_cont']:.2f}; the "
                          f"release's operational ${op[0]:.2f} vs ${op[1]:.2f} also removes {', '.join(rec)} ("
                          + "; ".join(RECURRING[n] for n in rec) + "), so the as-reported figure stands")
    PRINTS.append(pr)
    if os.environ.get("ETR_DEBUG"):
        print(label, day, pr["release_time"], pr["raw"], pr["eps_basis"], eps_q, eps_p, pr["special_items"])


# ── the company's operational EPS by year, from the latest Q4 release that prints it, with that year's special items ────────────────
# (the year the release reports, accession, exhibit, plain text?). Each Q4 release prints the year and the year before; a year's figure
# comes from the latest release that prints it, public by the vintage's date
Q4REL = {2000: ("0000065984-01-000051", "EX-99__0002.txt", True), 2001: ("0000065984-02-000047", "EX-99__a04302991.txt", True),
         2002: ("0000065984-03-000102", "EX-99__a06903991.txt", True), 2003: ("0000065984-04-000083", "EX-99__a06804ir.rows.txt", False),
         2004: ("0000065984-05-000085", "EX-99__a06105991.rows.txt", False), 2005: ("0000065984-06-000078", "EX-99__a01706991.rows.txt", False),
         2006: ("0000065984-07-000052", "EX-99__a00307991.rows.txt", False)}
Q4_ID = {y: f"ET{13 + i}" for i, y in enumerate(sorted(Q4REL))}                 # ET13 (Q4 2000 release) .. ET19 (Q4 2006 release)
for y, (acc, ex, _) in Q4REL.items():
    p = path(acc, ex)
    source(Q4_ID[y], acc, p, f"Entergy Q4 {y} earnings release (8-K, exhibit 99)",
           f"{y} and {y - 1}: as-reported and operational earnings per share and the special items of each year")
# the plain-text releases' special items (year-to-date columns), each line asserted present in its own release: the names as printed
TEXT_ITEMS = {2000: {1999: ["Change in unbilled revenue estimate", "Depreciation adjustment", "SERI refund adjustments",
                            "Regulatory and reserve adjustments(k)", "Divested Businesses - London reserve adjustments",
                            "Divested Businesses - Security sale true-up", "Divested Businesses - Foreign tax benefits",
                            "Divested Businesses - Gain on sale of Hyperion", "Divested Businesses - CitiPower purchase price",
                            "EPG - write-off of start up costs per new acctg."],
                     2000: ["Regulatory and reserve adjustments(k)", "Write-down of EWO's Latin American assets", "EPG Freestone Project Sale"]},
              2001: {2001: ["Merger expenses", "Write-down of MyHomeKey", "Severance costs - EWO", "Gain (loss) on disposition",
                            "Damhead Creek mark to"],
                     2000: ["Regulatory and reserve adjustments", "Write-down of Latin American", "Freestone project sale"]},
              2002: {2002: ["Gain (loss) on", "Asset and contract", "Turbine commitment", "Development costs", "Restructuring"],
                     2001: ["Merger expenses", "Write-down of MyHomeKey", "Gain (loss) on", "Restructuring", "Damhead Creek mark to"]}}
OPER = {}          # year -> list of (release year, value, items, recurring, source) for every release that prints it
for y, (acc, ex, text) in sorted(Q4REL.items()) + [(2007, (RELEASES[2][1], RELEASES[2][2], False)),
                                                    (2008, (RELEASES[6][1], RELEASES[6][2], False))]:
    p = path(acc, ex)
    sid = Q4_ID.get(y) or REL_ID[acc]
    if text:
        k = max(i for i, x in enumerate(lines(p)[:200]) if x == "Operational")
        v = trow(p, "Consolidated Earnings", k, 6)
        items = {}
        for yy, names in TEXT_ITEMS[y].items():
            for n in names:
                assert any(x.startswith(n) for x in lines(p)), (p, n)
                CHECK.setdefault(p, []).append(n)
            items[yy] = [n for n in names]
    else:
        v = row(p, ["Operational Earnings", "Consolidated Operational Earnings"], 0)
        sp = special_items(p)
        items = {y: [n for n, s in sp if s[3]], y - 1: [n for n, s in sp if s[4]]}
    for yy, val in ((y, v[3]), (y - 1, v[4])):
        its = items.get(yy)
        if its is None:
            continue                       # a text release's earlier-year items are read from the release before it
        OPER.setdefault(yy, []).append({"release_fy": y, "value": val, "items": its,
                                        "recurring": sorted({n for n in its if n in RECURRING}), "source": sid,
                                        "published": SOURCES[sid]["published"]})
if os.environ.get("ETR_DEBUG"):
    for yy in sorted(OPER):
        print("OPER", yy, OPER[yy])


# ── FY1997: the AAPL FY2002 test on the items the FY1997 10-K lists (after tax) against earnings applicable to common stock ──────────
P97, P98, P99 = TK[1997], TK[1998], TK[1999]
Q97 = [quote(P97, "London Electricity's windfall profits tax liability is approximately BPS140 million (approximately $234 million), "
                  "which will not be deductible for UK corporation tax purposes."),
       quote(P97, "this reduction resulted in a one-time reduction in income tax expense of approximately BPS38 million (approximately "
                  "$65 million)."),
       quote(P97, "These reserves of approximately $381 million (or $227 million net of taxes) were recorded in the fourth quarter of 1997."),
       quote(P97, "Net income increased in 1997 due to (i) the $146 million net of tax receipt of funds and property resulting from the "
                  "settlement of the Cajun litigation"),
       quote(P97, "(ii) the 1997 net of tax write-off of $7.4 million of previously deferred radioactive waste facility costs"),
       quote(P97, "During the fourth quarter of 1997, Entergy Arkansas, Entergy Louisiana, and Entergy Gulf States expensed $17.4 million, "
                  "$12.3 million, and $13.8 million, respectively, related to previously deferred radioactive waste facility costs")]
EAC99 = trow(P99, "COMMON STOCK", find(P99, "EARNINGS APPLICABLE TO"), 3)     # the FY1999 statement's 'EARNINGS APPLICABLE TO / COMMON STOCK'
eac97 = EAC99[2]                     # the FY1999 10-K, the latest statement of income that reports 1997
items97 = {"UK windfall profits tax": 234.0, "UK corporation tax rate reduction": -65.0, "Entergy Gulf States reserve for regulatory "
           "adjustments": 227.0, "Cajun litigation settlement": -146.0, "Entergy Gulf States radioactive waste write-off": 7.4}
net97 = round(sum(items97.values()), 1)
assert net97 > eac97 / 1000, (net97, eac97)        # the listed charges net of benefits exceed the earnings applicable to common stock
EXCL97 = (f"FY1997 excluded as distorted (the AAPL FY2002 test): the FY1997 10-K's listed one-offs after tax, the UK windfall profits tax "
          f"$234M, the UK corporation tax rate reduction $(65)M, the Entergy Gulf States reserve for regulatory adjustments $227M, the Cajun "
          f"litigation settlement $(146)M and Entergy Gulf States' radioactive waste write-off $7.4M, net ${net97:.1f}M, exceed the year's "
          f"${eac97 / 1000:,.1f}M of earnings applicable to common stock (the FY1999 10-K), so reported EPS ($1.03) is under half the EPS "
          f"without them; no figure excluding only them is published, and the Entergy Arkansas and Entergy Louisiana waste write-offs, "
          f"stated before tax only ($17.4M and $12.3M), are left out, which only widens the margin; the first year, so the history and the "
          f"P/E window start with FY1998 ({TENK_ID[1997]}, {TENK_ID[1999]})")
# FY1998 kept: its listed benefits (the gains on the sales of London Electricity and CitiPower) do not exceed its income without them
Q98 = [quote(P98, "the gains recorded on the sales of Entergy London of $327.3 million ($246.8 million net of tax) and CitiPower of $29.8 "
                  "million ($19.3 million net of tax)"),
       quote(P98, "the $68.6 million ($35.9 million net of tax) loss on the sale of Efficient Solutions, Inc. in September 1998"),
       quote(P98, "$32.8 million ($21.3 million net of tax) of write-downs of Entergy's investments in two Asian projects")]
eac98 = EAC99[1]
ben98 = round(246.8 + 19.3 - 35.9 - 21.3, 1)
assert ben98 < eac98 / 1000 - ben98, (ben98, eac98)
KEEP98 = (f"FY1998 kept at GAAP $3.00: its listed gains on the sales of London Electricity ($246.8M) and CitiPower ($19.3M) less the "
          f"Efficient Solutions loss ($35.9M) and the Asian write-downs ($21.3M), net ${ben98:.1f}M after tax, are under the year's "
          f"${eac98 / 1000 - ben98:,.1f}M of earnings applicable to common stock without them (the mirror of the AAPL FY2002 test is not met; "
          f"{TENK_ID[1998]})")


# ── the history vintages: the FY2006, FY2007 and FY2008 10-Ks ────────────────────────────────────────────────────────────────────────
def latest_sel(y, by):
    """The latest 10-K public by `by` whose five-year comparison reports year y (and has the field)."""
    for fy in sorted(SEL, reverse=True):
        if SOURCES[TENK_ID[fy]]["published"] <= by and y in SEL[fy]:
            return fy
    raise AssertionError(y)


def latest_stm(y, by):
    for fy in sorted(STM, reverse=True):
        if SOURCES[TENK_ID[fy]]["published"] <= by and y in STM[fy]:
            return fy
    raise AssertionError(y)


def en_price(fy):
    """Non-Utility Nuclear's average realized price per MWh, as the fiscal-year 10-K's MD&A tables print it: {year: $}."""
    p = TK[fy]
    out = {}
    for i, x in enumerate(lines(p)):
        if x.startswith("Average realized price per MWh |"):
            hdr = [int(c) for c in lines(p)[i - 2].split("|") if c.strip().isdigit()] or \
                  [int(c) for c in lines(p)[i - 3].split("|") if c.strip().isdigit()]
            vals = row(p, "Average realized price per MWh", i, len(hdr))
            for y, v in zip(hdr, vals):
                assert out.get(y, v) == v, (fy, y)
                out.setdefault(y, v)
    return out


PRICE = {fy: en_price(fy) for fy in (2004, 2005, 2006, 2007, 2008)}


def cashflow(fy):
    p = TK[fy]
    s = next(i for i in range(len(lines(p)) - 2) if lines(p)[i] == "ENTERGY CORPORATION AND SUBSIDIARIES"
             and lines(p)[i + 1].upper().startswith("CONSOLIDATED STATEMENTS OF CASH FLOWS"))
    ocf = row(p, "Net cash flow provided by operating activities", s, 3)[0]
    capex = row(p, "Construction/capital expenditures", s, 3)[0]
    afudc = row(p, "Allowance for equity funds used during construction", s + 20, 3)[0]
    fuel = row(p, "Nuclear fuel purchases", s, 3)[0]
    buy = row(p, "Repurchase of common stock", s, 3)[0]
    k = next(i for i in range(s, s + 120) if lines(p)[i] == "Dividends paid:")
    div = row(p, "Common stock", k, 3)[0]
    cash = row(p, "Cash and cash equivalents at end of period", s, 3)[0]
    return {"ocf": ocf, "capex": capex, "afudc": afudc, "fuel": fuel, "buy": buy, "div": div, "cash": cash}


def segments(fy):
    """Operating revenues of Utility and Non-Utility Nuclear and the consolidated total, from Item 1's segment table: {year: (u, n, c)}."""
    p = TK[fy]
    i = next(k for k, x in enumerate(lines(p)) if x.startswith("Utility") and "| Non-Utility Nuclear | Entergy Consolidated" in x)
    out = {}
    for y in (fy, fy - 1):
        k = find(p, str(y), i)
        out[y] = row(p, "Operating revenues", k, 3)
    return out


WHY_ALTS = {"weather": ["The effects of weather and the related impact on electricity and gas usage may adversely affect the Utility "
                        "operating companies' results of operations.",
                        "The effects of weather and economic conditions and the related impact on electricity and gas usage, may "
                        "materially adversely affect the Utility operating companies' results of operations."],
            "price": ["The nuclear power generation plants owned by Entergy's Non-Utility Nuclear business will be exposed to price risk "
                      "to the extent they must compete for the sale of energy and capacity.",
                      "The nuclear power plants owned by Entergy's Non-Utility Nuclear business will be exposed to price risk to the extent "
                      "they must compete for the advance sale of energy and capacity or accept spot prices in the day-ahead markets."],
            "rggi": ["changes in federal and state energy and environmental laws and regulations including but not limited to the price "
                     "impacts of proposed emission controls such as the Regional Greenhouse Gas Initiative (RGGI);",
                     "changes in Federal and state energy and environmental laws and regulations including but not limited to the price "
                     "impacts of proposed emission controls such as the Regional Greenhouse Gas Initiative (RGGI);",
                     "changes in Federal and state energy and environmental laws and regulations and other initiatives, including but not "
                     "limited to, the price impacts of proposed emission controls such as the Regional Greenhouse Gas Initiative (RGGI);"]}


def alt(p, key):
    hits = [s for s in WHY_ALTS[key] if norm(s) in norm(" ".join(lines(p)))]
    assert hits, (p, key)
    return quote(p, hits[0])


def eps_year(y, by):
    """A year's EPS on the vintage's date: the company's operational EPS from the latest Q4 release public by then that prints it, where
    every special item of the year is a one-off; GAAP diluted EPS (before the cumulative effect, from continuing operations where
    reported) from the latest 10-K reporting it otherwise. Returns (value, source, note)."""
    ops = [o for o in OPER.get(y, []) if o["published"] <= by]
    g_fy = latest_sel(y, by)
    gaap = SEL[g_fy][y]["eps"]
    if ops:
        o = max(ops, key=lambda o: o["release_fy"])
        if not o["recurring"]:
            return o["value"], o["source"], (f"{y} ${o['value']:.2f} operational ({o['source']}: its special items "
                                             f"{', '.join(dict.fromkeys(o['items']))} are one-offs; GAAP ${gaap:.2f}, {TENK_ID[g_fy]})")
        return gaap, TENK_ID[g_fy], (f"{y} ${gaap:.2f} GAAP ({TENK_ID[g_fy]}): the operational ${o['value']:.2f} ({o['source']}) also "
                                     f"removes {', '.join(o['recurring'])} (" + "; ".join(RECURRING[n] for n in o["recurring"]) + ")")
    return gaap, TENK_ID[g_fy], f"{y} ${gaap:.2f} GAAP ({TENK_ID[g_fy]}; no filing prints an operational figure for it)"


VINTAGES = []
for V in (2006, 2007, 2008):
    sid, p = TENK_ID[V], TK[V]
    by = SOURCES[sid]["published"]
    yrs = list(range(V - 9, V + 1))
    eps, eps_src, notes, excluded = {}, {}, [], {}
    for y in yrs:
        if y == 1997:
            excluded["1997"] = EXCL97
            continue
        v, s_, n_ = eps_year(y, by)
        eps[str(y)], eps_src[str(y)] = v, s_
        notes.append(n_)
    rev = {str(y): round(SEL[latest_sel(y, by)][y]["rev_k"] / 1e6, 3) for y in yrs}
    rev_src = {str(y): TENK_ID[latest_sel(y, by)] for y in yrs}
    first, lastv = min(int(k) for k in eps), V
    sh_first = STM[latest_stm(first, by)][first]["shares_dil"]
    sh_last = STM[V][V]["shares_dil"]
    st, st0 = STM[V][V], STM[V][V - 1]
    cf = cashflow(V)
    seg = segments(V)
    u, n, c = seg[V]
    u0, n0, c0 = seg[V - 1]
    sel_v = SEL[V]
    price = PRICE[V]
    div_q = {2006: 0.54, 2007: 0.75, 2008: 0.75}[V]
    div_sent = {2006: "Quarterly dividends of $0.54 per share were paid in 2006 and 2005.",
                2007: "In 2007, dividends of $0.54 per share were paid in the first and second quarters, and dividends of $0.75 per share "
                      "were paid in the third and fourth quarters.",
                2008: "Quarterly dividends of $0.75 per share were paid in 2008."}[V]
    absent(p, "cyclical")
    why = (f"{COMPANY}: '{quote(p, 'Entergy operates primarily through two business segments: Utility and Non-Utility Nuclear.')}'; "
           f"among its risk factors, '{alt(p, 'weather')}' and '{alt(p, 'price')}', and among the factors in its markets "
           f"'{alt(p, 'rggi')}' (its own FY{V} 10-K, which does not call the business cyclical)")
    if V >= 2007:
        why += ("; '" + quote(p, "In November 2007, the Board approved a plan to pursue a separation of the Non-Utility Nuclear business "
                                 "from Entergy through a tax-free spin-off of " + ("Non-Utility Nuclear" if V == 2007 else
                                                                                    "the Non-Utility Nuclear business")
                                 + " to Entergy shareholders.") + "' (a pending transaction: text only)")
    fcf = (cf["ocf"] + cf["capex"] + cf["afudc"] + cf["fuel"]) / 1e6
    VINTAGES.append({
        "published": by, "sources": sorted({sid, *eps_src.values(), *rev_src.values(), *(TENK_ID[latest_stm(y, by)] for y in yrs),
                                            *((TENK_ID[1997], TENK_ID[1999]) if excluded else ())},
                                           key=lambda x: int(x[2:])),
        "company": COMPANY, "exchange": "NYSE",
        "business_line": "the Utility (six regulated electric utilities in Arkansas, Louisiana, Mississippi and Texas, New Orleans "
                         "included) and Non-Utility Nuclear (the merchant nuclear plants of the Northeast and Michigan)",
        "fy_label": f"FY{V % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in yrs},
        "eps_normalized": eps, "eps_sources": eps_src, "eps_excluded": excluded,
        "normalization": ("EPS: the company's operational EPS where every special item of the year is a one-off, GAAP diluted EPS "
                          "before the cumulative effect of accounting changes (from continuing operations where reported) otherwise, "
                          "each year from the latest filing public by the vintage that reports it: " + "; ".join(notes)),
        "revenue_usd_b": rev, "revenue_sources": rev_src,
        "diluted_shares_m": {str(y): round(STM[latest_stm(y, by)][y]["shares_dil"] / 1e6, 1) for y in yrs},
        "shares_sources": {str(y): TENK_ID[latest_stm(y, by)] for y in yrs},
        "shares_note": (f"diluted average shares, each year from the latest statement of income that reports it ({first}: "
                        f"{sh_first / 1e6:.1f}M, {TENK_ID[latest_stm(first, by)]}; {V}: {sh_last / 1e6:.1f}M, {sid})"),
        "pe_window_start": "1998-01-01" if "1997" in excluded else None,
        "prev_fy_margin": round(st["opinc_k"] / st["rev_k"] * 100, 2),
        "prev_fy_margin_note": (f"FY{V % 100:02d} operating margin {st['opinc_k'] / st['rev_k'] * 100:.2f}%: operating income "
                                f"${st['opinc_k'] / 1000:,.0f}M on operating revenues ${st['rev_k'] / 1000:,.0f}M ({sid})"),
        "check_pretax_margin": round(st["pretax_k"] / st["rev_k"] * 100, 2),
        "check_pretax_note": (f"FY{V % 100:02d} income from continuing operations before income taxes ${st['pretax_k'] / 1000:,.0f}M on "
                              f"${st['rev_k'] / 1000:,.0f}M ({sid}; display only)"),
        "tax_rate": round(st["tax_k"] / st["pretax_k"], 3),
        "tax_note": f"FY{V % 100:02d} income taxes ${st['tax_k'] / 1000:,.0f}M on pre-tax ${st['pretax_k'] / 1000:,.0f}M ({sid}; display only)",
        "prev_fy_sales_growth": pct(sel_v[V - 1]["rev_k"], sel_v[V]["rev_k"]),
        "prev_fy_kwh_pct": pct(sel_v[V - 1]["gwh"], sel_v[V]["gwh"]),
        "prev_fy_seg_pct": pct(price[V - 1], price[V]),
        "prev_fy_price": price[V], "prev_fy_gwh": sel_v[V]["gwh"],
        "dividend_annual": round(div_q * 4, 2),
        "dividend_note": f"'{quote(p, div_sent)}' ({sid}): ${div_q:.2f} a quarter",
        "cash_b": round(cf["cash"] / 1e6, 3), "fcf_b": round(fcf, 3), "fcf_label": f"FY{V % 100:02d}",
        "fcf_note": (f"net cash flow provided by operating activities ${cf['ocf'] / 1000:,.0f}M less construction/capital expenditures "
                     f"${-cf['capex'] / 1000:,.0f}M (net of the allowance for equity funds used during construction, "
                     f"${cf['afudc'] / 1000:,.0f}M) and nuclear fuel purchases ${-cf['fuel'] / 1000:,.0f}M ({sid})"),
        "cash_return_text": (f"repurchases of common stock ${-cf['buy'] / 1000:,.0f}M and common dividends ${-cf['div'] / 1000:,.0f}M in "
                             f"{V} ({sid} cash flows)"),
        "groups": [["Utility", round(u / 1e6, 3), pct(u0, u)], ["Non-Utility Nuclear", round(n / 1e6, 3), pct(n0, n)],
                   ["Parent & Other", round((c - u - n) / 1e6, 3), pct(c0 - u0 - n0, c - u - n)]],
        "groups_basis": f"FY{V % 100:02d} operating revenues by segment ({sid}, Item 1; Parent & Other the consolidated total less the two segments)",
        "margin_signal_name": "Operating margin change",
        "why": why,
        "raw": {"opinc_k": st["opinc_k"], "rev_k": st["rev_k"], "pretax_k": st["pretax_k"], "tax_k": st["tax_k"],
                "rev_prior_k": sel_v[V - 1]["rev_k"], "gwh": [sel_v[V - 1]["gwh"], sel_v[V]["gwh"]], "price": [price[V - 1], price[V]],
                "cashflow": cf, "segments": {str(k): v for k, v in seg.items()}}})
    if os.environ.get("ETR_DEBUG"):
        print("VINTAGE", V, by, eps, rev, VINTAGES[-1]["diluted_shares_m"], VINTAGES[-1]["prev_fy_margin"], VINTAGES[-1]["groups"],
              VINTAGES[-1]["prev_fy_kwh_pct"], VINTAGES[-1]["prev_fy_seg_pct"], VINTAGES[-1]["fcf_b"])


# ── a Q4 print's full year (until its 10-K): the release's twelve-month statement, Table 2's year, Tables 4-5's year-to-date columns ──
for pr in PRINTS:
    if pr["q"] != 4:
        continue
    acc = next(a for (fy, q), a, _, _ in RELEASES if (fy, q) == (pr["fy"], 4))
    p = path(acc, next(e for _, a, e, _ in RELEASES if a == acc))
    y = pr["fy"]
    ytd = lambda yy: next(x for x in (f"Year to Date December 31, {yy}", f"Twelve Months Ended December 31, {yy}")
                          if any(lines(p)[k] == "Consolidating Income Statement" and lines(p)[k + 1] == x for k in range(len(lines(p)) - 1)))
    t, t0 = stmt(p, ytd(y)), stmt(p, ytd(y - 1))
    op = row(p, "Operational Earnings", 0)
    gwh = row(p, "Total Retail Sales", 0)
    prc = prefixed(p, "Average realized price per MWh", 0)
    o = [x for x in OPER[y] if x["release_fy"] == y][0]
    assert not o["recurring"] and o["value"] == op[3], (y, o)
    assert t["eps_cont"] == row(p, "As-Reported Earnings", 0)[3], y
    pr["fy_actual"] = {
        "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": op[3], "revenue_usd_b": round(t["rev_k"] / 1e6, 3),
        "diluted_shares_m": round(t["shares"] / 1e6, 1),
        "normalization_note": (f"FY{y % 100:02d} ${op[3]:.2f} operational from the Q4 {y} release ({pr['source']}): its special items "
                               f"({', '.join(dict.fromkeys(o['items']))}) are one-offs; as reported ${t['eps_cont']:.2f}; the 10-K replaces it"),
        "margin": round(t["opinc_k"] / t["rev_k"] * 100, 2),
        "margin_note": (f"FY{y % 100:02d} operating margin {t['opinc_k'] / t['rev_k'] * 100:.2f}%: operating income "
                        f"${t['opinc_k'] / 1000:,.0f}M on ${t['rev_k'] / 1000:,.0f}M ({pr['source']})"),
        "check_pretax_margin": round(t["pretax_k"] / t["rev_k"] * 100, 2),
        "check_pretax_note": (f"FY{y % 100:02d} income before income taxes ${t['pretax_k'] / 1000:,.0f}M on ${t['rev_k'] / 1000:,.0f}M "
                              f"({pr['source']}; display only)"),
        "tax_rate": round(t["tax_k"] / t["pretax_k"], 3),
        "tax_note": f"FY{y % 100:02d} income taxes ${t['tax_k'] / 1000:,.0f}M on pre-tax ${t['pretax_k'] / 1000:,.0f}M (display only)",
        "sales_growth": pct(t0["rev_k"], t["rev_k"]), "kwh_pct": pct(gwh[5], gwh[4]), "seg_pct": pct(prc[4], prc[3]),
        "price": prc[3], "gwh": gwh[4],
        "raw": {"rev_k": t["rev_k"], "rev_prior_k": t0["rev_k"], "opinc_k": t["opinc_k"], "pretax_k": t["pretax_k"], "tax_k": t["tax_k"],
                "gwh": [gwh[5], gwh[4]], "price": [prc[4], prc[3]], "eps_as_reported": t["eps_cont"]}}


# ── guides: every EPS guide of the range, its basis decided (the ACN rule: a figure excluding only an announced one-off is used; the
#    PEP 2008 core and WM rules: a figure that also removes a recurring item is not) ──────────────────────────────────────────────────
EXTRA = {"0000065984-09-000138": ("ET30", "EX-99__a04009991.rows.txt", "Entergy preliminary second quarter 2009 earnings guidance (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-09-000201": ("ET31", "EX-99.1__a05409991.rows.txt", "Entergy preliminary third quarter 2009 earnings guidance (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-09-000213": ("ET32", "EX-99__a06209992.rows.txt", "Entergy 2010 earnings guidance and post-spin outlooks (8-K, Item 7.01, exhibit 99.2)")}
for acc, (sid, ex, title) in EXTRA.items():
    source(sid, acc, path(acc, ex), title, "an EPS guidance range for the current or next fiscal year")
EXTRA_P = {acc: path(acc, ex) for acc, (_, ex, _) in EXTRA.items()}
REL_P = {acc: path(acc, ex) for _, acc, ex, _ in RELEASES}
G07 = "Entergy is reaffirming as-reported and operational earnings guidance for 2007 in the range of $5.40 to $5.70 per share."
G08a = ("Entergy is initiating 2008 earnings guidance in the range of $6.50 to $6.90 per share on both as-reported and operational bases "
        "on a business as usual basis.")
G08 = ("Entergy is reaffirming 2008 earnings guidance in the range of $6.50 to $6.90 per share on both as-reported and operational bases "
       "on a business as usual basis.")
G08x = ("Guidance for 2008 does not include a special item for expenses anticipated in connection with the plan to pursue separation of "
        "Entergy's non-utility nuclear business and to enter into a nuclear services joint venture")
G09 = ("As-reported guidance ranges from $6.56 to $7.16 and reflects $(0.14) per share of projected dis-synergies associated with the "
       "spin-off of Entergy's non-utility nuclear business and plans to enter into a nuclear services joint venture")
G09op = "earnings guidance in the range of $6.70 to $7.30 per share on an operational basis"
G09w = ("Entergy has indicated that should the current economic climate and power prices on Entergy Nuclear's open position persist for "
        "the balance of 2009, earnings could approach the lower end of the guidance ranges.")
G09r = "Entergy revised its 2009 as-reported earnings guidance to a range of $6.00 to $6.60 per share."
G09r_x = ("The revised as-reported estimate incorporates $0.06 per share year-to-date spin-off expenses for outside services in addition to "
          "the special item previously reflected for spin-off dis-synergies in the amount of $0.14 per share.")
G09a = "Entergy affirmed its previously issued earnings guidance ranges, with 2009 as-reported earnings guidance to be in the range of $6.00 to $6.60 per share"
G09q3 = ("As-reported guidance ranges from $6.00 to $6.60 per share and incorporates spin-off expenses for outside services through June "
         "30, 2009, in addition to projected dis-synergies associated with the spin-off of Entergy’s non-utility nuclear business")
G10 = ("As-reported earnings per share guidance ranges from $6.15 to $6.95 and reflects $(0.25) per share of projected dis-synergies "
       "associated with the spin-off of Entergy's non-utility nuclear business")
B07 = ("the range is stated for both bases; ENOI's results, a special item when the range was set, returned to operational earnings in "
       "2007, and the company keeps the range: used as published")
B08 = ("stated for both bases and excluding only the announced spin-off expenses, a one-off (the ACN rule): used")
B09 = ("the as-reported range includes the projected spin-off dis-synergies, which recur, and excludes only the outside-services "
       "spin-off expenses, a one-off: the company's figure excluding only one-offs (the ACN rule), used; the operational range ($6.70 to "
       "$7.30) also removes the dis-synergies, so it is not used (the PEP 2008 core rule)")
B09r = ("the revised as-reported range includes the year-to-date outside-services spin-off expenses ($0.06, a one-off) with the "
        "dis-synergies, and no figure excluding only the one-off is published (the operational range, $6.20 to $6.80, also removes the "
        "dis-synergies): a one-off without a company figure excluding it stays in, so the range is used as published")
GUIDES = []


def guide(fy, acc, quotes, lo, hi, basis, p=None, words=None):
    p = p or REL_P.get(acc) or EXTRA_P[acc]
    sid = REL_ID.get(acc) or EXTRA[acc][0]
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": SOURCES[sid]["title"].split(" (")[0],
         "eps_lo": lo, "eps_hi": hi, "display": " ".join(f"'{quote(p, q)}'" for q in quotes), "basis": basis}
    if words:
        g["words"] = f"'{quote(p, words)}' (words: the last numeric range stands)"
    GUIDES.append(g)


Q2_07, Q3_07, Q4_07, Q1_08, Q2_08, Q3_08, Q4_08, Q1_09, Q2_09, Q3_09 = [a for _, a, _, _ in RELEASES]
guide(2007, Q2_07, [G07], 5.40, 5.70, B07)
guide(2007, Q3_07, [G07], 5.40, 5.70, B07)
guide(2008, Q3_07, [G08a, G08x], 6.50, 6.90, B08)
for a in (Q4_07, Q1_08, Q2_08, Q3_08):
    guide(2008, a, [G08], 6.50, 6.90, B08)
guide(2009, Q4_08, [G09], 6.56, 7.16, B09)
guide(2009, Q1_09, [G09], 6.56, 7.16, B09, words=G09w)
guide(2009, "0000065984-09-000138", [G09r, G09r_x], 6.00, 6.60, B09r)
guide(2009, Q2_09, [G09r], 6.00, 6.60, B09r)
guide(2009, "0000065984-09-000201", [G09a], 6.00, 6.60, B09r)
guide(2009, Q3_09, [G09q3], 6.00, 6.60, B09r)
guide(2010, "0000065984-09-000213", [G10], 6.15, 6.95, "the as-reported range includes the projected dis-synergies and excludes "
      "only the outside-services spin-off expenses, a one-off (the ACN rule): used once FY2010 is the current year")
assert quote(REL_P[Q4_08], G09op) and quote(REL_P[Q1_09], G09op)

# ── the dividend: the first filing that states each regular quarterly rate ───────────────────────────────────────────────────────────
pdiv = path(Q2_07, "EX-99__a02907992.rows.txt")
source("ET33", Q2_07, pdiv, "Entergy Q2 2007 earnings release 8-K, exhibit 99.2 (the dividend news release)",
       "the regular quarterly dividend raised to 75 cents a share")
DIVIDENDS = [{"published": SOURCES["ET33"]["published"], "source": "ET33", "quarterly": 0.75,
              "note": "'" + quote(pdiv, "Entergy Corporation's Board of Directors yesterday evening declared a quarterly dividend of 75 "
                                        "cents per common share payable Sept.1 to stockholders of record on Aug. 10.") + "' (ET33)"}]

# ── the listing: NYSE: ETR (each 10-K's Item 5; the releases' 'Entergy Corporation (NYSE: ETR)') ──────────────────────────────────────
LISTINGS = [{"symbol": "ETR", "exchange": "NYSE", "published": SOURCES[TENK_ID[2006]]["published"], "effective": "1990-01-01",
             "source": TENK_ID[2006],
             "note": "'" + quote(TK[2006], "The shares of Entergy Corporation's common stock are listed on the New York Stock and Chicago "
                                           "Stock Exchanges under the ticker symbol ETR.") + "' (the FY2006 10-K, Item 5)"}]
for fy in (2007, 2008):
    quote(TK[fy], "The shares of Entergy Corporation's common stock are listed on the New York Stock and Chicago Stock Exchanges under "
                  "the ticker symbol ETR.")


# ── rule T over 1997-2006 (the FY2006 10-K, the vintage public on 2008-01-04): each change from the latest 10-K published by then that
#    tabulates both years ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
RT_BY = SOURCES[TENK_ID[2006]]["published"]


def rt_from(field, y):
    for fy in sorted(SEL, reverse=True):
        if SOURCES[TENK_ID[fy]]["published"] <= RT_BY and y in SEL[fy] and y - 1 in SEL[fy] and SEL[fy][y][field] is not None \
                and SEL[fy][y - 1][field] is not None:
            return fy
    raise AssertionError((field, y))


def thresholds(values, unit, lower=False):
    import math
    v = sorted(values.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}


RULE_T = {}
for key, field in (("kwh", "gwh"), ("revenue", "rev_k")):
    raw, vals, srcs = {}, {}, {}
    for y in range(1997, 2007):
        fy = rt_from(field, y)
        a, b = SEL[fy][y - 1][field], SEL[fy][y][field]
        raw[str(y)], vals[str(y)], srcs[str(y)] = [a, b], pct2(a, b), TENK_ID[fy]
    RULE_T[key] = {"unit": 1, "lower_is_better": False, "values": vals, "value_sources": srcs, "raw": raw,
                   "thresholds": thresholds(vals, 1)}
raw, vals, srcs = {}, {}, {}
for y in range(2003, 2007):                    # Non-Utility Nuclear's realized price: the years the 10-Ks of FY2004-FY2006 tabulate
    fy = max(f for f in PRICE if SOURCES[TENK_ID[f]]["published"] <= RT_BY and y in PRICE[f] and y - 1 in PRICE[f])
    a, b = PRICE[fy][y - 1], PRICE[fy][y]
    raw[str(y)], vals[str(y)], srcs[str(y)] = [a, b], pct2(a, b), TENK_ID[fy]
RULE_T["segment"] = {"unit": 1, "lower_is_better": False, "values": vals, "value_sources": srcs, "raw": raw,
                     "thresholds": thresholds(vals, 1)}
h06 = VINTAGES[0]["eps_normalized"]
vals = {y: pct2(h06[str(int(y) - 1)], h06[y]) for y in sorted(h06) if str(int(y) - 1) in h06}
RULE_T["eps"] = {"unit": 1, "lower_is_better": False, "values": vals, "value_sources": {y: "the FY2006 history" for y in vals},
                 "raw": {y: [h06[str(int(y) - 1)], h06[y]] for y in vals}, "thresholds": thresholds(vals, 1)}
raw, vals, srcs = {}, {}, {}
for y in range(1997, 2007):
    fy = max(f for f in STM if SOURCES[TENK_ID[f]]["published"] <= RT_BY and y in STM[f] and y - 1 in STM[f])
    a, b = STM[fy][y - 1], STM[fy][y]
    raw[str(y)] = [[a["opinc_k"], a["rev_k"]], [b["opinc_k"], b["rev_k"]]]
    vals[str(y)] = round((b["opinc_k"] / b["rev_k"] - a["opinc_k"] / a["rev_k"]) * 10000, 1)
    srcs[str(y)] = TENK_ID[fy]
RULE_T["margin"] = {"unit": 10, "lower_is_better": False, "values": vals, "value_sources": srcs, "raw": raw,
                    "thresholds": thresholds(vals, 10)}
if os.environ.get("ETR_DEBUG"):
    for k, v in RULE_T.items():
        print("RULE_T", k, v["values"], v["thresholds"])

# ── write ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
facts = {
    "_doc": ("Point-in-time fact sheet for ETR retrospectives (retro/build_etr.py): Entergy Corporation (NYSE: ETR), an electric "
             "utility holding company (the Utility) with a merchant nuclear business (Non-Utility Nuclear). Every value is tied to a source "
             "and becomes visible only on or after that source's 'published' date: a filing accepted after the 16:00 ET close is dated "
             "the next trading day ('filed' keeps the acceptance time, US Eastern; EDGAR records no time before 2003). EPS is the "
             "company's operational EPS (as-reported less 'special items') where every special item of the year or quarter is a one-off, "
             "and GAAP diluted EPS (before the cumulative effect of accounting changes, from continuing operations where reported) "
             "where the operational figure also removes a business's recurring results or costs (ENOI's results in 2006, Entergy-Koch "
             "Trading's and Gulf South's earnings in 2004, the spin-off dis-synergies from 2009); FY1997 is excluded by the AAPL FY2002 "
             "test. The EPS guides carry their basis. No filing guides revenue or a margin in numbers. Generated by "
             "retro/generators/etr/gen_etr.py from the filings' converted rows (each checked with retro/tools/verbatim.py); every growth "
             "rate, margin and rule-T value is computed, not typed (retro/README.md, 'ETR')."),
    "ticker": "ETR", "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))),
    "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES, "dividends": DIVIDENDS, "events": [], "company_names": [],
    "splits": [], "listings": LISTINGS, "distributions": [], "rule_t": RULE_T,
    "fy1997_test": {"items_after_tax_m": items97, "net_m": net97, "earnings_applicable_m": round(eac97 / 1000, 3), "quotes": Q97,
                    "note": EXCL97},
    "fy1998_test": {"net_benefits_m": ben98, "earnings_applicable_m": round(eac98 / 1000, 3), "quotes": Q98, "note": KEEP98},
    "price_basis": ("Yahoo ETR, split-adjusted, times the splits after AS_OF (the 2-for-1 split of 2024-12-13): the NYSE close as "
                    "traded"),
}
out = A.out or os.path.join(REPO, "retro", "facts", "ETR.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_etr.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: {len(VINTAGES)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides, {len(SOURCES)} sources; "
      f"checklist {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
