#!/usr/bin/env python3
"""
Extend retro/facts/PGR.json with 2010-2013 (retro/README.md, "PGR 2010-2013"), from The Progressive Corporation's own SEC filings
(CIK 80661).

Reads the sheet gen_pgr.py wrote (2008-2009) and asserts every earlier fact unchanged (the FANG, TRGP, AWK and DOW pattern), then
appends, from the filings accepted from 2010-01-01 to 2013-12-31:
  - the FY2009-FY2012 10-K vintages: each annual report's Ten Year Summary (premiums, total revenues, the underwriting margin, net income,
    diluted EPS and book value per share for ten years), its statement of income (investment income, total revenues, income before income
    taxes, the provision and the diluted shares for three years; a year the statement no longer prints carries its diluted shares from the
    latest earlier vintage that does, the same 'latest statement that reports it' rule), its segment table and Items 1 and 1A's words;
  - the 16 quarter-end releases (Q4 2009 to Q3 2013: the release of each quarter's last month, Item 2.02) as prints, read exactly as the
    2008-2009 ones (the quarter's premiums, combined ratio, EPS and shares from the opening table; its total revenues, investment income
    and income before income taxes from the year-to-date statement less the previous quarter-end release's), each Q4 with its full year
    until the 10-K ('fy_actual');
  - the annual variable dividends, each amount from the Q4 release that first states it, and the special dividends of 2010, 2012 and 2013
    (text only: not a rate);
  - the other months' releases (read: no quarter, no print) and the other 8-Ks, each with the reason it adds nothing.

    python3 -I retro/generators/pgr/gen_pgr_1013.py --filings <dir> [--sheet retro/facts/PGR.json] [--out ...]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pgr_1013.json

<dir> is the edgar.py folder of gen_pgr.py, with the 2010-2013 filings added:
    python3 retro/tools/edgar.py fetch 80661 <dir> --from 2010-01-01 --to 2014-03-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
Extending it (2014 on): a gen_pgr_1417.py that reads this sheet, asserts every earlier fact unchanged and appends the later filings; the
Q4 2013 release (2014-01-22) and the FY2013 10-K (2014-02-26) come first; the 2013 special dividend's payment and the 2013 annual amount
are stated in the Q4 2013 release.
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
sys.path.insert(0, HERE)
import gen_pgr as G  # noqa: E402  (Filing, num, cells, record, CHECK: the 2008-2009 readers, unchanged)

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--filings", required=True)
ap.add_argument("--sheet", default=os.path.join(HERE, "..", "..", "facts", "PGR.json"))
ap.add_argument("--out")
A = ap.parse_args()
R = A.filings
ET = ZoneInfo("America/New_York")
FIL = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json")))}
F = lambda acc, pat="*", raw=False: G.Filing(R, acc, pat, raw)
norm = G.norm
num, cells = G.num, G.cells

with open(A.sheet, encoding="utf-8") as fh:
    facts = json.load(fh)
EARLIER = {k: json.dumps(v, sort_keys=True) for k, v in facts.items()}
assert max(p["published"] for p in facts["prints"]) <= "2009-12-31", "the sheet already holds later prints"
sources = facts["sources"]
by_acc = {s["url"].split("/")[-1][:-4]: k for k, s in sources.items()}
sid = {}


def accepted(acc):
    """EDGAR's acceptance time in ET."""
    return dt.datetime.fromisoformat(FIL[acc][1].replace("Z", "+00:00")).astimezone(ET)


def timing(acc, what="8-K"):
    """The 'filed' words and the date a fact gets: every filing of the range was accepted before the 16:00 ET close (asserted)."""
    t = accepted(acc)
    hm = t.hour * 60 + t.minute
    assert hm < 16 * 60, (acc, t, "accepted after the close: needs the next-trading-day date")
    when = "before the open" if hm < 9 * 60 + 30 else "during the session"
    return t.date().isoformat(), f"{what} accepted {t:%Y-%m-%d %H:%M} ET, {when}: public before that day's close"


def add_source(key, acc, title, supports, what="8-K"):
    if acc in by_acc:                                      # a filing the 2008-2009 sheet already cites keeps its id
        sid[key] = by_acc[acc]
        return by_acc[acc]
    pub, filed = timing(acc, what)
    n = f"PG{len(sources) + 1}"
    sources[n] = {"published": pub, "filed": filed.replace(f"{what} ", "") if what == "8-K" else filed.replace(f"{what} ", "").split(": public")[0],
                  "title": title, "url": G.URL.format(nodash=acc.replace("-", ""), acc=acc), "supports": supports}
    by_acc[acc] = n
    sid[key] = n
    return n


# ── the 10-Ks (fiscal year: accession) ──
TENK = {2009: "0001193125-10-044296", 2010: "0001193125-11-051378", 2011: "0001193125-12-083846", 2012: "0001193125-13-075784"}
OLD10K = {2008: "0001193125-09-037067"}
K = {fy: F(acc, "10-K*") for fy, acc in TENK.items()}
K13 = {fy: F(acc, "EX-13*") for fy, acc in TENK.items()}
for fy, acc in TENK.items():
    add_source(("10-K", fy), acc, f"Progressive FY{fy} 10-K (the annual report, Exhibit 13)",
               "the statements of income, the Ten Year Summary and Items 1 and 1A; history vintage", what="10-K")


def ten_year(fy):
    """{year: {npe, rev, uw, bvps, eps, ni}} and the rows, from the FY annual report's Ten Year Summary (two five-year blocks)."""
    f = K13[fy]
    i = f.index("Ten Year Summary")

    def consecutive(ln):
        m = re.search(r"(\d{4}) \| (\d{4}) \| (\d{4}) \| (\d{4}) \| (\d{4})$", ln)
        return bool(m) and [int(x) for x in m.groups()] == list(range(int(m.group(1)), int(m.group(1)) - 5, -1))
    heads = [j for j in range(i, len(f.lines)) if consecutive(f.lines[j])]
    out, rows = {}, []
    for h in heads[:2]:
        hl = f.lines[h]
        G.record(f.files, hl)
        years = [int(y) for y in re.findall(r"\d{4}", hl)[-5:]]
        nxt = next((j for j in heads if j > h), len(f.lines))
        seg = {"npe": r"^Net premiums earned \|", "rev": r"^Total revenues\d? \|", "uw": r"^Total underwriting operations\d? \|",
               "bvps": r"^Book value per (C|c)ommon (S|s)hare\d? \|", "eps": r"^Per share\d? \|", "ni": r"^Net income( \(loss\))? \|"}
        vals = {}
        for k, rx in seg.items():
            hits = [ln for ln in f.lines[h:nxt] if re.match(rx, ln)]
            assert hits, (fy, k, hl)
            ln = hits[0]
            G.record(f.files, ln)
            if k == "uw":
                v = [num(c.replace("%", "")) for c in re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]]
            else:
                v = [x for x in cells(ln) if x is not None]
            assert len(v) == 5 and None not in v, (fy, k, ln, v)
            vals[k] = v
            rows.append(ln)
        for n_, y in enumerate(years):
            out[y] = {k: vals[k][n_] for k in vals}
    assert sorted(out) == list(range(fy - 9, fy + 1)), (fy, sorted(out))
    return out, rows


TY = {fy: ten_year(fy) for fy in TENK}
SPLIT_NOTE = {fy: K13[fy].find(r"All (\| )?share and per share amounts were adjusted for the [^.]*stock split\.") for fy in TENK}
for fy in TENK:
    assert "4-for-1" in SPLIT_NOTE[fy] and ("3-for-1" in SPLIT_NOTE[fy]) == (fy <= 2010), (fy, SPLIT_NOTE[fy])


def stmt(fy):
    """The statement of income's three years (latest first): investment income, total revenues, income before income taxes, the
    provision, net premiums earned and the diluted shares."""
    f = K13[fy]
    out, rows = {}, []
    for k, rx in {"nii": r"^Investment income \| [\d,]+\.\d \| [\d,]+\.\d \| [\d,]+\.\d$",
                  "rev": r"^Total revenues \| [\d,]+\.\d \| [\d,]+\.\d \| [\d,]+\.\d$",
                  "pti": r"^Income (\(loss\) )?before income taxes \| \(?[\d,]+\.\d\)? \| \(?[\d,]+\.\d\)? \| \(?[\d,]+\.\d\)?$",
                  "tax": r"^Provision (\(benefit\) )?for income taxes \|",
                  "npe": r"^Net premiums earned \| \$?[\d,]+\.\d \| \$?[\d,]+\.\d \| \$?[\d,]+\.\d$",
                  "sh": r"^Total equivalent shares( — Diluted)? \| [\d,]+\.\d \| [\d,]+\.\d \| [\d,]+\.\d$",
                  "eps": r"^(Per share\d?|Diluted: Net income per share) \| \(?\.?\d*\.\d\d\)? \| \(?\.?\d*\.\d\d\)? \| \(?\.?\d*\.\d\d\)?$"}.items():
        hits = [ln for ln in f.lines if re.match(rx, ln)]
        if k == "eps":
            hits = hits[-1:]           # the diluted line: the statement's last per-share row (FY2009-FY2010 'Per share1')
        assert hits, (fy, k)
        ln = hits[0]
        G.record(f.files, ln)
        v = [x for x in cells(ln) if x is not None]
        assert len(v) == 3, (fy, k, ln, v)
        out[k] = v
        rows.append(ln)
    return out, rows


ST = {fy: stmt(fy) for fy in TENK}
for fy in TENK:                              # the statement's diluted EPS is the Ten Year Summary's (one basis), asserted
    for i in range(3):
        assert ST[fy][0]["eps"][i] == TY[fy][0][fy - i]["eps"], (fy, i, ST[fy][0]["eps"], TY[fy][0][fy - i])


def why_for(fy):
    f = K[fy]
    biz = f.find(r"(These insurance subsidiaries and affiliate|Our insurance subsidiaries and mutual insurance company affiliate) provide personal and commercial automobile insurance and other specialty "
                 r"property-casualty insurance and related services\.")
    noest = f.find(r"We also do not provide earnings estimates to the market and do not comment on earnings estimates by analysts\.")
    cyc = f.find(r"Historically, the auto insurance industry has been known as a cyclical industry, (which has been defined by|with) periods "
                 r"of relatively strong profitability being followed by increased pricing competition among insurers\.")
    cyc2 = f.find(r"We cannot determine whether such cyclicality is currently impacting the auto insurance market, nor can we predict "
                  r"whether it will do so in the future\.")
    return ("CYCLICAL", f"'{biz}' '{cyc}' '{cyc2}' (FY{fy} 10-K, Items 1 and 1A): the company's own industry, called cyclical in its own "
            "words (the CB, XOM and CAT reading, as from the FY2008 10-K), so CYCLICAL (label only); "
            f"'{noest}'")


def cloud_words(fy):
    """CLOUD (live 2012-10-30) read on the 10-K's own words: the FY2011 and FY2012 10-Ks name 'cloud computing' as a service Progressive
    buys from its vendors; the FY2009 and FY2010 10-Ks do not contain the word (asserted)."""
    f = K[fy]
    has = "cloud" in f.flat.lower() or "cloud" in K13[fy].flat.lower()
    if fy <= 2010:
        assert not has, fy
        return None
    q = f.find(r"We also conduct significant business functions and computer operations using the systems of third-party vendors, which "
               r"may provide software, data storage, and other computer services to us \(some of which may be referred to as “cloud "
               r"computing”\)\.")
    return q


prev = facts["history_vintages"][-1]
assert prev["published"] == "2009-02-25" and prev["fy_label"] == "FY08"
vintages = []
for fy in sorted(TENK):
    t, trows = TY[fy]
    s, srows = ST[fy]
    eps, esrc, rev, rsrc, npe_h, sh, ssrc, spub, srow = {}, {}, {}, {}, {}, {}, {}, {}, {}
    excluded = {}
    for y in range(fy - 9, fy + 1):
        e = t[y]["eps"]
        if e < 0:      # FY2008: a loss, excluded (method r2), a gap once later years are in
            assert y == 2008, (fy, y)
            ni8 = t[y]["ni"]
            excluded[str(y)] = (f"a loss (GAAP $(0.10) a share, net loss ${-ni8:,.1f}M, the FY{fy} 10-K's Ten Year Summary, whose figure "
                                "for the year is basic, diluted being antidilutive): no filing publishes the year excluding its realized "
                                "losses and impairments (realized gains and losses recur, the CB rule), so it is excluded as in the FY2008 "
                                "vintage, a gap once later years are in (the MU and NEM gap reading): its own days stay out of the P/E "
                                "window and growth is measured only between years in the history")
        else:
            eps[str(y)] = e
        esrc[str(y)] = sid[("10-K", fy)]
        rev[str(y)] = round(t[y]["rev"] / 1000, 4)
        rsrc[str(y)] = sid[("10-K", fy)]
        npe_h[str(y)] = round(t[y]["npe"] / 1000, 4)
        if fy - y <= 2:                               # the vintage's own statement of income reports the year
            sh[str(y)], ssrc[str(y)] = s["sh"][fy - y], sid[("10-K", fy)]
            spub[str(y)] = sources[sid[("10-K", fy)]]["published"]
            srow[str(y)] = [ln for ln in srows if "equivalent shares" in ln][0]
        else:                                         # else the latest earlier vintage's (the latest statement that reports it)
            sh[str(y)], ssrc[str(y)] = prev["diluted_shares_m"][str(y)], prev["shares_sources"][str(y)]
            spub[str(y)], srow[str(y)] = prev["shares_published"][str(y)], prev["shares_rows"][str(y)]
    pti, rv, tax = s["pti"][0], s["rev"][0], s["tax"][0]
    assert abs(rv - t[fy]["rev"]) < 0.05 and abs(s["npe"][0] - t[fy]["npe"]) < 0.05, (fy, rv, t[fy])
    kind, why = why_for(fy)
    f = K13[fy]
    j = f.index("Following are the operating results for the years ended December 31")
    groups, grows = [], []
    for nm, rx in (("Personal Lines – Agency", r"^Agency \| [\d,]+\.\d \|"), ("Personal Lines – Direct", r"^Direct \| [\d,]+\.\d \|"),
                   ("Commercial Auto", r"^Commercial Auto \| [\d,]+\.\d \|"), ("Other indemnity", r"^Other indemnity \| [\d,]*\.\d \|")):
        ln, v = f.row(rx, j)
        v = [x for x in v if x is not None]
        groups.append([nm, round(v[0] / 1000, 4), G.g1(v[2], v[0])])
        grows.append(ln)
    rev_note = ""
    if fy == 2012:
        rv_q = f.find(r"Revenues for 2011 and prior have been revised to conform to the 2012 presentation\.")
        rev_q = f.find(r"We revised the presentation of our Statements of Comprehensive Income for the years ended December 31, 2011 and "
                       r"2010, to correctly classify \$266\.5 million and \$252\.2 million, respectively, of fees and other revenues as a "
                       r"component of total revenues and to conform to our current-year presentation\.")
        rev_note = (f"; total revenues as this 10-K revises every year of its Ten Year Summary ('{rv_q}' '{rev_q}'; net income and EPS "
                    "unchanged), each year from the latest filing that reports it")
    norm_txt = (f"GAAP diluted EPS (net income per diluted share), each year from the latest filing that reports it: the FY{fy} 10-K's "
                f"Ten Year Summary for {fy - 9}-{fy} ('{SPLIT_NOTE[fy]}'), every figure after the splits; the company publishes no EPS "
                "excluding one-offs (its releases list realized gains and losses and impairments as lines only), and no kept year "
                f"of {fy - 9}-{fy} meets the AAPL FY2002 test or its mirror on the items the filings list"
                + ("; 2000's $0.05 (an underwriting loss year, a combined ratio of 104.4, with a $4.2M non-recurring item) is kept"
                   if fy - 9 <= 2000 else "")
                + "; FY2008 is a loss, excluded (a gap)" + rev_note)
    vint = {
        "published": sources[sid[("10-K", fy)]]["published"], "sources": [sid[("10-K", fy)]], "company": "The Progressive Corporation",
        "exchange": "NYSE",
        "business_line": "personal and commercial auto insurance and other specialty property-casualty insurance (Personal Lines "
                         "through independent agents and direct, Commercial Auto)",
        "fy_label": f"FY{fy % 100:02d}", "kind": kind, "why": why,
        "eps_normalized": eps, "eps_sources": esrc, "eps_excluded": excluded, "eps_first_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": rsrc, "npe_usd_b": npe_h, "diluted_shares_m": sh, "shares_sources": ssrc,
        "shares_published": spub, "shares_rows": srow,
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_op_margin": round(pti / rv * 100, 2),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} income before income taxes ${pti:,.1f}M / total revenues ${rv:,.1f}M (FY{fy} 10-K)",
        "prev_fy_pretax_margin": round(pti / rv * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${pti:,.1f}M / total revenues ${rv:,.1f}M (FY{fy} 10-K)",
        "prev_fy_combined_ratio": round(100 - t[fy]["uw"], 1),
        "prev_fy_sales_growth": G.g1(t[fy - 1]["rev"], t[fy]["rev"]), "prev_fy_npe_growth": G.g1(t[fy - 1]["npe"], t[fy]["npe"]),
        "tax_rate": round(tax / pti, 4), "tax_note": f"FY{fy % 100:02d} provision for income taxes ${tax:,.1f}M on pre-tax ${pti:,.1f}M",
        "book_value_ps": t[fy]["bvps"],
        "groups": groups, "groups_basis": f"FY{fy % 100:02d} segment revenues (net premiums earned) by segment (FY{fy % 100:02d} growth)",
        "group_rows": grows, "pe_window_start": None, "fiscal_year": "years ended December 31",
        "normalization": norm_txt, "rows": trows + srows,
    }
    cq = cloud_words(fy)
    if cq:
        vint["cloud_quote"], vint["cloud_doc"] = cq, f"FY{fy} 10-K, Item 1A"
    vintages.append(vint)
    prev = vint

# ── the quarter-end releases (8-K Item 2.02, Exhibit 99) ──
REL = [  # key, quarter, fy, q, acc, next print
    ("Dec08", None, 2008, 4, "0001193125-09-008736", None),
    ("Mar09", None, 2009, 1, "0001193125-09-079270", None),
    ("Jun09", None, 2009, 2, "0001193125-09-147016", None),
    ("Sep09", None, 2009, 3, "0001193125-09-207465", None),
    ("Dec09", "Q4 2009", 2009, 4, "0001193125-10-008555", "Q1 print (March results, mid-April)"),
    ("Mar10", "Q1 2010", 2010, 1, "0001193125-10-082999", "Q2 print (June results, mid-July)"),
    ("Jun10", "Q2 2010", 2010, 2, "0001193125-10-158485", "Q3 print (September results, mid-October)"),
    ("Sep10", "Q3 2010", 2010, 3, "0001193125-10-229186", "Q4 print (December results, mid-January)"),
    ("Dec10", "Q4 2010", 2010, 4, "0001193125-11-010669", "Q1 print (March results, mid-April)"),
    ("Mar11", "Q1 2011", 2011, 1, "0001193125-11-097253", "Q2 print (June results, mid-July)"),
    ("Jun11", "Q2 2011", 2011, 2, "0001193125-11-188095", "Q3 print (September results, mid-October)"),
    ("Sep11", "Q3 2011", 2011, 3, "0001193125-11-268982", "Q4 print (December results, mid-January)"),
    ("Dec11", "Q4 2011", 2011, 4, "0001193125-12-016448", "Q1 print (March results, mid-April)"),
    ("Mar12", "Q1 2012", 2012, 1, "0001193125-12-158091", "Q2 print (June results, mid-July)"),
    ("Jun12", "Q2 2012", 2012, 2, "0001193125-12-300369", "Q3 print (September results, mid-October)"),
    ("Sep12", "Q3 2012", 2012, 3, "0001193125-12-419240", "Q4 print (December results, mid-January)"),
    ("Dec12", "Q4 2012", 2012, 4, "0001193125-13-016777", "Q1 print (March results, mid-April)"),
    ("Mar13", "Q1 2013", 2013, 1, "0001193125-13-148475", "Q2 print (June results, mid-July)"),
    ("Jun13", "Q2 2013", 2013, 2, "0001193125-13-287784", "Q3 print (September results, mid-October)"),
    ("Sep13", "Q3 2013", 2013, 3, "0000080661-13-000084", "Q4 print (December results, mid-January)"),
]
MON = {1: "March", 2: "June", 3: "September", 4: "December"}
QW = {1: "first", 2: "second", 3: "third", 4: "fourth"}
D = {}
for key, quarter, fy, q, acc, nxt in REL:
    f = F(acc, "EX-99*")
    head = f.find(rf"today reported the following results for {MON[q]} and the {QW[q]} quarter {fy}") if quarter else None
    if quarter:
        add_source(("rel", key), acc, f"Progressive {MON[q]} {fy} results (8-K Item 2.02, Exhibit 99)",
                   f"{quarter}: the month and quarter table, the year-to-date statement of income, book value per share"
                   + ("; the full year" if q == 4 else ""))
    else:
        assert acc in by_acc, (key, "an earlier release the 2008-2009 sheet cites")
        sid[("rel", key)] = by_acc[acc]
    d = {"file": f, "acc": acc, "head": head}
    top = {}
    for k, rx in {"npw": r"^Net premiums written\d? \|", "npe": r"^Net premiums earned \|", "ni": r"^Net income( \(loss\))? \|",
                  "eps": r"^Per share\d? \|", "cr": r"^Combined ratio \|", "shq": r"^Average (diluted )?equivalent shares\d? \|"}.items():
        ln, v = f.row(rx)
        if k == "cr":     # the change cells ('| .9 pts.', '| (2.0) pts.', '| 1.3 | pts.', '| (1.0) | pts.') dropped, the four ratios left
            ln2 = re.sub(r"\|\s*\(?[\d.]*\d\s*(\|\s*)?\)?\s*(\|\s*)?pts\.", "", ln)
            v = [num(c) for c in ln2.split("|")[1:]]
        else:
            c = re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]
            v = [num(c[0]), num(c[1]), num(c[3]), num(c[4])]
        assert None not in v and len(v) == 4, (key, k, ln, v)
        top[k] = (ln, v)
    d["top"] = top
    ytd = {}
    for k, rx in {"nii": r"^Investment income \| [\d,]+\.\d \| [\d,]+\.\d \|", "rev": r"^Total revenues \| [\d,]+\.\d \| [\d,]+\.\d \|",
                  "pti": r"^Income (\(loss\) )?before income taxes \| \(?[\d,]+\.\d\)? \| \(?[\d,]+\.\d\)? \|",
                  "tax": r"^Provision (\(benefit\) )?for income taxes \| \(?[\d,]+\.\d\)? \| \(?[\d,]+\.\d\)? \|",
                  "npe": r"^Net premiums earned \| [\d,]+\.\d \| [\d,]+\.\d \| \(?\d+\)?$",
                  "ni": r"^Net income( \(loss\))? \| \(?[\d,]+\.\d\)? \| \(?[\d,]+\.\d\)? \| \(?\d+\)?$|^Net income( \(loss\))? \| \(?[\d,]+\.\d\)? \| \(?[\d,]+\.\d\)? \| NM$"}.items():
        hits = [ln for ln in f.lines if re.match(rx, ln)]
        assert hits, (key, k)
        ln = hits[0]
        G.record(f.files, ln)
        c = re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]
        ytd[k] = (ln, [num(c[0]), num(c[1])])
    d["ytd"] = ytd
    ln, v = f.row(r"^Book value per share\d? \| \$?[\d.]+$")
    d["bvps"] = (ln, v[0])
    pif = [ln for ln in f.lines if re.match(r"^Total Personal Auto \| [\d,]+\.\d \| [\d,]+\.\d \|", ln, re.I)]
    d["pif"] = None
    if pif:
        G.record(f.files, pif[0])
        c = re.sub(r"\s*\|\s*\)", ")", pif[0]).split("|")[1:]
        d["pif"] = (pif[0], num(c[0]), num(c[1]))
    if q == 4 and quarter:
        # the year's diluted EPS and shares: the year-to-date computation of net income per share (its layout changes with the
        # December 2012 release: month, year, prior year in one row); asserted equal to the 10-K that follows (a check: later)
        lab = f.index("Diluted:" if fy <= 2011 else "Total equivalent shares - Diluted")
        if fy <= 2011:
            yl = [ln for ln in f.lines if re.match(r"^Total equivalent shares \| [\d,]+\.\d \| [\d,]+\.\d \| \(?\d+\)?$", ln)]
            el = [ln for ln in f.lines if re.match(r"^Per share\d? \| \(?\.?\d*\.\d\d\)? \| \(?\.?\d*\.\d\d\)? \| (\(?\d+\)?|NM)$", ln)]
            assert len(yl) == 1 and len(el) == 2, (key, yl, el)          # the basic and the diluted year rows; diluted is the second
            sh_y, eps_y = num(yl[0].split("|")[1]), num(el[1].split("|")[1])
            erow, srow_ = el[1], yl[0]
        else:
            srow_ = f.lines[lab]
            el = [ln for ln in f.lines if re.match(r"^Diluted \| \.\d\d \| \d+\.\d\d \| \d+\.\d\d$", ln)]
            erow = el[0]
            sh_y, eps_y = num(srow_.split("|")[2]), num(erow.split("|")[2])
        G.record(f.files, erow)
        G.record(f.files, srow_)
        d["year_eps"] = (erow, eps_y)
        d["year_sh"] = (srow_, sh_y)
        yl = [ln for ln in f.lines if re.match(r"^Combined ratio \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+ \| NM \| [\d.]+$", ln)]
        assert len(yl) >= 2, (key, "the supplemental combined ratio rows")
        G.record(f.files, yl[1])
        d["year_cr"] = (yl[1], float(yl[1].split("|")[-1]))
    D[key] = d

order = [r[0] for r in REL]
prints = []
for n_, (key, quarter, fy, q, acc, nxt) in enumerate(REL):
    if quarter is None:
        continue
    d = D[key]
    pk = order[n_ - 1]
    prv = D[pk] if q > 1 else None
    assert prv is None or REL[n_ - 1][3] == q - 1, key
    qv = {}
    for k in ("nii", "rev", "pti"):
        cur, pri = d["ytd"][k][1]
        if prv:
            pc, pp = prv["ytd"][k][1]
            cur, pri = cur - pc, pri - pp
        qv[k] = (round(cur, 1), round(pri, 1))
    pd = D[pk]
    pprev = D[order[n_ - 2]] if REL[n_ - 1][3] > 1 else None
    prev_q_rev = pd["ytd"]["rev"][1][0] - (pprev["ytd"]["rev"][1][0] if pprev else 0)
    yk = f"{MON[q][:3]}{(fy - 1) % 100:02d}"
    bl, bp, bsrc = D[yk]["bvps"][0], D[yk]["bvps"][1], sid[("rel", yk)]
    top = d["top"]
    raw = {"revenue_m": qv["rev"][0], "revenue_prior_m": qv["rev"][1], "revenue_prev_q_m": round(prev_q_rev, 1),
           "npe_m": top["npe"][1][2], "npe_prior_m": top["npe"][1][3], "npw_m": top["npw"][1][2], "npw_prior_m": top["npw"][1][3],
           "cr": top["cr"][1][2], "cr_prior": top["cr"][1][3], "nii_m": qv["nii"][0], "nii_prior_m": qv["nii"][1],
           "pretax_m": qv["pti"][0], "pretax_prior_m": qv["pti"][1], "bvps": d["bvps"][1], "bvps_prior": bp}
    pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
    r1 = lambda x: round(x + 0.0, 1)
    pu = lambda a, b: (b / a - 1) * 100
    pub, tm = timing(acc)
    p = {"quarter": quarter, "fy": fy, "q": q, "published": pub, "source": sid[("rel", key)], "release": pub, "release_time": tm,
         "raw": raw,
         "sales_b": round(raw["revenue_m"] / 1000, 3), "sales_pct": r1(pu(raw["revenue_prior_m"], raw["revenue_m"])),
         "seq_pct": r1(pu(raw["revenue_prev_q_m"], raw["revenue_m"])), "npe_pct": r1(pu(raw["npe_prior_m"], raw["npe_m"])),
         "cr": raw["cr"], "cr_bp": r1((raw["cr"] - raw["cr_prior"]) * 100), "nii_pct": r1(pu(raw["nii_prior_m"], raw["nii_m"])),
         "bvps_pct": r1(pu(raw["bvps_prior"], raw["bvps"])), "pretax_margin": round(pm + 0.0, 2), "pretax_margin_bp": r1((pm - pm0) * 100),
         "npw_pct": r1(pu(raw["npw_prior_m"], raw["npw_m"])), "bvps_now": raw["bvps"],
         "eps_q": top["eps"][1][2], "eps_q_prior": top["eps"][1][3], "op_eps_q": None, "op_eps_q_prior": None,
         "diluted_shares_m": top["shq"][1][2], "next_print": nxt, "bvps_prior_source": bsrc}
    basis = "the quarter's year-to-date statement" if q == 1 else f"the year-to-date statement less the {MON[q - 1]} release's"
    p["sales_note"] = (f"total revenues ${raw['revenue_m']:,.1f}M vs ${raw['revenue_prior_m']:,.1f}M a year earlier ({p['sales_pct']:+.1f}%; "
                       f"{basis}, both years' columns, net realized gains and losses in)")
    pif_txt = ""
    if d["pif"]:
        pif_txt = f"; Personal Auto policies in force {d['pif'][1]:,.1f}K vs {d['pif'][2]:,.1f}K ({G.g1(d['pif'][2], d['pif'][1]):+.1f}%)"
    p["npe_note"] = (f"net premiums earned ${raw['npe_m']:,.1f}M ({p['npe_pct']:+.1f}%), written ${raw['npw_m']:,.1f}M ({p['npw_pct']:+.1f}%), "
                     f"combined ratio {raw['cr']:.1f} vs {raw['cr_prior']:.1f}{pif_txt}")
    e_lab = ("basic (a net loss: the release discloses basic EPS, diluted being antidilutive)"
             if top["eps"][1][2] < 0 or top["eps"][1][3] < 0 else "diluted")
    fm = lambda x: "$(%.2f)" % -x if x < 0 else "$%.2f" % x
    p["eps_note"] = (f"quarter EPS {fm(p['eps_q'])} vs {fm(p['eps_q_prior'])} ({e_lab}); income before income taxes ${raw['pretax_m']:,.1f}M vs "
                     f"${raw['pretax_prior_m']:,.1f}M, investment income ${raw['nii_m']:,.1f}M ({p['nii_pct']:+.1f}%)")
    p["shares_note"] = (f"{p['diluted_shares_m']:,.1f}M average equivalent shares in the quarter; book value per share ${raw['bvps']:.2f} vs "
                        f"${raw['bvps_prior']:.2f} a year earlier")
    p["rows"] = {"top": [v[0] for v in top.values()], "ytd": [v[0] for v in d["ytd"].values()], "bvps": d["bvps"][0],
                 "ytd_prev": [v[0] for v in prv["ytd"].values()] if prv else [], "bvps_prior": bl, "head": d["head"]}
    if key == "Dec09":
        w = d["file"].find(r"Operating results include 5 weeks of activity for December 2009 and 14 weeks for the Fourth Quarter 2009\.")
        p["note"] = (f"'{w}' (the year 53 weeks against 52 in 2008); the quarter and its growth rates as published")
    if key == "Mar13":
        fo = d["file"].row(r"^Fees and other revenues \| [\d,]+\.\d \| [\d,]+\.\d \|")[0]
        p["note"] = (f"from this release total revenues include fees and other revenues, the year-ago quarter's too ('{fo}': the FY2012 10-K's "
                     "revision); the previous quarter's total revenues (the sequential change) are on the earlier presentation, as published")
    if q == 4:
        ytd = d["ytd"]
        eps_y, sh_y = d["year_eps"][1], d["year_sh"][1]
        rv, pt_, tx_ = ytd["rev"][1][0], ytd["pti"][1][0], ytd["tax"][1][0]
        # a check against the 10-K that follows the release (not read by any model before the 10-K's own date)
        s10 = ST[fy][0]
        assert (eps_y, sh_y) == (s10["eps"][0], s10["sh"][0]), (key, eps_y, sh_y, s10["eps"][0], s10["sh"][0])
        assert eps_y > 0
        a_ = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps_y,
              "revenue_usd_b": round(rv / 1000, 4), "npe_usd_b": round(ytd["npe"][1][0] / 1000, 4), "diluted_shares_m": sh_y,
              "normalization_note": f"FY{fy % 100:02d} ${eps_y:.2f} diluted from the {quarter} release ({pub}) until the 10-K"
                                    + (" (a 53-week year)" if fy == 2009 else ""),
              "op_margin": round(pt_ / rv * 100, 2),
              "op_margin_note": f"FY{fy % 100:02d} income before income taxes ${pt_:,.1f}M / total revenues ${rv:,.1f}M ({quarter} release)",
              "pretax_margin": round(pt_ / rv * 100, 2),
              "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${pt_:,.1f}M / total revenues ${rv:,.1f}M ({quarter} release)",
              "sales_growth": G.g1(ytd["rev"][1][1], rv), "npe_growth": G.g1(ytd["npe"][1][1], ytd["npe"][1][0]),
              "book_value_ps": raw["bvps"], "tax_rate": round(tx_ / pt_, 4),
              "tax_note": f"FY{fy % 100:02d} provision for income taxes ${tx_:,.1f}M on pre-tax ${pt_:,.1f}M",
              "combined_ratio": d["year_cr"][1], "cr_row": d["year_cr"][0], "eps_row": d["year_eps"][0], "shares_row": d["year_sh"][0]}
        p["fy_actual"] = a_
    prints.append(p)

# ── identity check: each Q1-Q3 print's derived quarter equals the three-month columns of the 10-Q that follows it (not read by any
# model: the 10-Q is published weeks after the print) ──
TENQ = {"Q1 2010": "0001193125-10-113950", "Q2 2010": "0001193125-10-178552", "Q3 2010": "0001193125-10-251450",
        "Q1 2011": "0001193125-11-131795", "Q2 2011": "0001193125-11-215767", "Q3 2011": "0001193125-11-298911",
        "Q1 2012": "0001193125-12-213884", "Q2 2012": "0001193125-12-330549", "Q3 2012": "0001193125-12-445379",
        "Q1 2013": "0001193125-13-194648", "Q2 2013": "0001193125-13-320754", "Q3 2013": "0000080661-13-000090"}
nq = 0
for p in prints:
    if p["quarter"] not in TENQ:
        continue
    f = F(TENQ[p["quarter"]], "10-Q*")
    for k, rx in {"revenue": r"^Total revenues \|", "nii": r"^Investment income \|", "pretax": r"^Income( \(loss\))? before income taxes \|"}.items():
        c = [num(x) for x in re.sub(r"\s*\|\s*\)", ")", f.row(rx)[0]).split("|")[1:]]
        assert (round(c[0], 1), round(c[1], 1)) == (p["raw"][f"{k}_m"], p["raw"][f"{k}_prior_m"]), (p["quarter"], k, c, p["raw"])
        nq += 1

# ── dividends: the latest declared annual amount, from the Q4 release that first states it ──
dividends = []
for key, yr in (("Dec09", 2009), ("Dec10", 2010), ("Dec11", 2011), ("Dec12", 2012)):
    f = D[key]["file"]
    qd = f.find(r"The amount of the dividend is \$\.\d{4} per common share, or an estimated \$[\d.]+ million in the aggregate, and is "
                r"reflected in our \d{4} financial statements\.")
    amt = float(re.search(r"\$(\.\d{4})", qd).group(1))
    dividends.append({"published": timing(D[key]["acc"])[0], "annual": amt, "source": sid[("rel", key)],
                      "note": f"${amt:.4f} a year, the annual variable dividend for {yr} ('{qd}')"})
assert [d_["annual"] for d_ in dividends] == [0.1613, 0.3987, 0.4072, 0.2845]

specials = []
SPEC = [("0001193125-10-234215", "8-K: the extraordinary cash dividend (Item 7.01, Exhibit 99)",
         r"The Progressive Corporation today announced that its Board of Directors has declared an extraordinary cash dividend of \$1\.00 "
         r"per Common Share[^.]*\."),
        ("0001193125-12-421559", "8-K: the special cash dividend and a director's election (Items 5.02 and 7.01, Exhibit 99)",
         r"The Progressive Corporation today announced that its Board of Directors has declared a special cash dividend of \$1\.00 per "
         r"Common Share[^.]*\."),
        ("0000080661-13-000099", "November 2013 results and the dividends (8-K Item 7.01, Exhibit 99)",
         r"The amount of the special dividend will be \$1\.00 per Common Share and the amount of the annual dividend will be determined "
         r"based on the Company’s 2013 financial results[^.]*\.")]
for acc, title, rx in SPEC:
    n = add_source(("special", acc), acc, f"Progressive {title}", "a special dividend of $1.00 (text only: not a rate)")
    qq = F(acc, "EX-99*").find(rx)
    specials.append({"published": sources[n]["published"], "amount": 1.0, "source": n, "quote": qq,
                     "note": "a special cash dividend of $1.00 a share (Yahoo's series books it as a dividend, no price factor): a one-time "
                             "return of capital, not a rate (the 2007 encoding, the LYB and NEM rule); text only"})
nest = F("0000080661-13-000099", "EX-99*").find(r"Consistent with our policy of not providing projections of our financial results, we are "
                                                 r"not providing an estimate of the 2013 annual dividend at this time\.")
specials[-1]["note"] += f"; the 2013 annual amount is not yet stated ('{nest}'), so the 2012 amount stays the latest declared"

# ── the other months' releases (8-K Item 7.01): read, no print; and every other 8-K of the range, each with its reason ──
monthly, other = [], []
quarter_accs = {r[4] for r in REL}
for acc, r in sorted(FIL.items(), key=lambda kv: kv[1][1]):
    if r[2] not in ("8-K", "8-K/A") or not ("2010-01-01" <= r[0] <= "2013-12-31") or acc in quarter_accs:
        continue
    fs = glob.glob(os.path.join(R, "eightk", acc, "EX-99*.rows.txt"))
    t = open(fs[0], encoding="utf-8", errors="replace").read() if fs else ""
    m = re.search(r"today reported the following results for ([A-Za-z]+ \d{4})", norm(t))
    if m and "quarter" not in norm(t)[m.start():m.end() + 30]:
        h = F(acc, "EX-99*").find(r"today reported the following results for [A-Za-z]+ \d{4}")
        monthly.append({"month": m.group(1), "acc": acc, "published": timing(acc)[0], "headline": h})
        continue
    items = r[5]
    if acc in {a for a, _, _ in SPEC}:
        why_ = "a special dividend of $1.00 (text only: 'special_dividends')"
    elif "2.02" in items:
        why_ = ("the annual meeting remarks on the first quarter (Items 2.02 and 7.01): words on a quarter already printed, no figure for a "
                "year; the 96 combined ratio named there is the company's standing goal, not a guide for a fiscal year (no field)")
    elif "1.01" in items:
        why_ = "a credit line or a share repurchase from the late chairman's trust (Item 1.01): no guided number, no print"
    elif "Loss Reserving" in t or "Loss Reserving Practices" in norm(open(glob.glob(os.path.join(R, "eightk", acc, "8-K*.rows.txt"))[0],
                                                                         encoding="utf-8").read()):
        why_ = "the Report on Loss Reserving Practices (Item 7.01): a description of reserving methods, no guided number"
    elif re.search(r"Debentures|Senior Notes|Indenture", norm(open(glob.glob(os.path.join(R, "eightk", acc, "8-K*.rows.txt"))[0],
                                                                    encoding="utf-8").read())) and "5.0" not in items:
        why_ = "a debt transaction (the 6.70% Debentures tender offer and covenant, the 3.75% Senior Notes, an indenture): no guided number"
    else:
        why_ = "officers, directors, votes or compensation plans (Items 5.02, 5.03, 5.07, 7.01, 8.01): no guided number"
    other.append({"acc": acc, "accepted": f"{accepted(acc):%Y-%m-%d %H:%M} ET", "items": items, "why": why_})
assert len(monthly) == 32, len(monthly)          # 4 years x 8 months that end no quarter

facts["sources"] = sources
facts["history_vintages"] = facts["history_vintages"] + vintages
facts["prints"] = facts["prints"] + prints
facts["dividends"] = facts["dividends"] + dividends
facts["special_dividends"] = facts["special_dividends"] + specials
facts["monthly_releases"] = facts["monthly_releases"] + [{k: v for k, v in m.items() if k != "published"} for m in monthly]
facts["other_8k_1013"] = other
facts["_doc"] = facts["_doc"].replace("(2008-2009) from", "(2008-2009) and gen_pgr_1013.py (2010-2013) from")
for k, v in EARLIER.items():                     # every earlier fact unchanged
    if k in ("sources", "history_vintages", "prints", "dividends", "special_dividends", "monthly_releases", "_doc"):
        old = json.loads(v)
        new = facts[k]
        if isinstance(old, dict):
            assert all(json.dumps(new[x], sort_keys=True) == json.dumps(old[x], sort_keys=True) for x in old), k
        elif isinstance(old, list):
            assert [json.dumps(x, sort_keys=True) for x in new[:len(old)]] == [json.dumps(x, sort_keys=True) for x in old], k
    else:
        assert json.dumps(facts[k], sort_keys=True) == v, k
out = A.out or A.sheet
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(R, "checklist_pgr_1013.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(prints)} prints, +{len(vintages)} vintages, +{len(dividends)} dividends, +{len(specials)} specials, "
      f"{len(monthly)} monthly, {len(other)} other 8-Ks; 10-Q identity {nq} of {nq}; {sum(map(len, G.CHECK.values()))} strings for verbatim.py")
for v in vintages:
    print(v["published"], v["fy_label"], v["kind"], v["eps_normalized"], list(v["eps_excluded"]), v["revenue_usd_b"], v["diluted_shares_m"])
for p in prints:
    print(p["quarter"], p["published"], {k: p[k] for k in ("sales_pct", "seq_pct", "npe_pct", "cr_bp", "nii_pct", "bvps_pct",
                                                           "pretax_margin_bp", "eps_q", "eps_q_prior", "diluted_shares_m")},
          p.get("fy_actual", {}).get("eps_normalized"))
for d_ in dividends:
    print(d_["published"], d_["annual"])
for o in other:
    print(o["accepted"], o["items"], o["why"][:70])
