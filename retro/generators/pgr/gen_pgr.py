#!/usr/bin/env python3
"""
Generate retro/facts/PGR.json (2008-2009) from The Progressive Corporation's own SEC filings (CIK 80661).

    python3 -I retro/generators/pgr/gen_pgr.py --filings <dir> [--out retro/facts/PGR.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 80661 <dir>
    python3 retro/tools/edgar.py fetch 80661 <dir> --from 1997-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 80661 <dir> --from 2006-07-01 --to 2006-07-31 --forms 8-K
    python3 retro/tools/edgar.py fetch 80661 <dir> --from 2006-10-01 --to 2010-01-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

Every figure is read from its own labelled row (the row text is kept in the fact), or, in the plain-text annual reports of
1999-2002, from the statement line that holds it (asserted present in that filing, whitespace collapsed); every rate, ratio, margin
and rule-T value is computed here and again by the builder; every quotation is asserted verbatim and written to
<dir>/checklist_pgr.json for retro/tools/verbatim.py.

Rules (retro/README.md, "PGR"; decided before any PGR model was built or scored):
  - a print is a quarter's results: the release of a quarter's last month (8-K Item 2.02), whose 'Quarter' columns report the
    quarter; the releases of the other months report a month and the year to date, no quarter, so they are no print (each was read;
    none states a guide, a dividend declaration or a changed figure the models read);
  - the quarter's total revenues, investment income and income before income taxes are the release's year-to-date statement less
    the previous quarter-end release's (Q1: the year to date itself), both years' columns, both public by the print (the year less
    the nine months, the EIX and NEM encoding); premiums, the combined ratio, EPS and shares are the release's own quarter columns;
  - EPS: GAAP diluted EPS (the company publishes no EPS excluding one-offs: 'We also do not provide earnings estimates to the
    market', and its releases give the realized gains and losses and the impairments as lines, never an EPS without them), each
    year from the latest filing that reports it (the 10-Ks' Ten Year Summary, every figure after both splits); FY2008, a loss, is
    excluded as the latest year (method r2);
  - no filing guides revenue, EPS or a margin, so the last full year's EPS stands and BASE is the latest quarter's revenue growth;
  - rule T over 1997-2006 on the ACE signal set (net premiums earned, the combined ratio, investment income, book value per share,
    the pre-tax margin), each change from the latest 10-K published by 2008-01-04 that reports both years.
"""
import argparse
import glob
import json
import math
import os
import re

URL = "https://www.sec.gov/Archives/edgar/data/80661/{nodash}/{acc}.txt"
CHECK = {}          # file -> the strings verbatim.py must find in it
norm = lambda x: re.sub(r"\s+", " ", x)


def record(files, text):
    """Record a quoted string or row against the one file that holds it (whitespace collapsed, as verbatim.py compares)."""
    for f in files:
        if norm(text) in norm(open(f, encoding="utf-8", errors="replace").read()):
            CHECK.setdefault(f, [])
            if text not in CHECK[f]:
                CHECK[f].append(text)
            return
    raise AssertionError(("not in any file", text[:120]))


class Filing:
    """A filing's converted rows (*.rows.txt), or its raw text where the document is plain text (raw=True)."""

    def __init__(self, root, acc, pattern, raw=False):
        fs = []
        for sub in ("tenk", "tenq", "eightk", "other"):
            fs += sorted(f for f in glob.glob(os.path.join(root, sub, acc, pattern)) if not re.search(r"\.(htm|gif|jpg|pdf)$", f))
        if raw:
            fs = [f for f in fs if not f.endswith(".rows.txt")]
        else:
            fs = [f for f in fs if f.endswith(".rows.txt") or not os.path.exists(f + ".rows.txt")]
        assert fs, (acc, pattern, "no file")
        self.files, self.acc = fs, acc
        self.text = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in fs)
        self.lines = self.text.split("\n")
        self.flat = norm(self.text)

    def quote(self, s):
        assert norm(s) in self.flat, (self.acc, "quotation not found", s[:120])
        record(self.files, s)
        return s

    def find(self, regex):
        m = re.search(regex, self.flat)
        assert m, (self.acc, "not found", regex)
        return self.quote(m.group(0))

    def row(self, regex, start=0, nth=0):
        hits = [ln for ln in self.lines[start:] if re.match(regex, ln)]
        assert len(hits) > nth, (self.acc, "row not found", regex)
        ln = hits[nth]
        record(self.files, ln)
        return ln, cells(ln)

    def index(self, s, start=0):
        for i, ln in enumerate(self.lines[start:], start):
            if s in ln:
                return i
        raise AssertionError((self.acc, "marker not found", s))


def num(c):
    """A cell's number: '$(1,234.5)' -> -1234.5, '.75' -> 0.75; 'NM', '—', a percent or a label -> None."""
    c = c.replace("$", "").strip()
    if c.endswith("%") or "pts" in c:
        return None
    m = re.fullmatch(r"(\()?\s*([\d,]*\.?\d+)\s*(\))?", c)
    if not m:
        return None
    v = float(m.group(2).replace(",", ""))
    return -v if m.group(1) else v


def cells(ln):
    """The cells of a converted row, a parenthesis split across cells ('(1 | )%') joined again; numbers or None."""
    ln = re.sub(r"\s*\|\s*\)", ")", ln)
    return [num(c) for c in ln.split("|")[1:]]


def textrow(f, label, n, start=0):
    """A plain-text statement line: its label, then n numbers (parentheses negative); the line is recorded as quoted."""
    for ln in f.lines[start:]:
        m = re.match(rf"^\s*{label}\s+((?:\$?\s*\(?[\d,]*\.?\d+\)?\s*){{{n}}})\s*$", ln)
        if m:
            vals = [num(x) for x in re.findall(r"\(?[\d,]*\.?\d+\)?", m.group(1))]
            assert len(vals) == n and None not in vals, (f.acc, label, ln)
            record(f.files, norm(ln).strip())
            return norm(ln).strip(), vals
    raise AssertionError((f.acc, "text row not found", label))


def pct(a, b):
    return round((b / a - 1) * 100 + 0.0, 2)


def g1(a, b):
    return round((b / a - 1) * 100 + 0.0, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "..", "facts", "PGR.json"))
    a = ap.parse_args()
    R = a.filings
    F = lambda acc, pat="*", raw=False: Filing(R, acc, pat, raw)
    sources, sid = {}, {}

    def add_source(key, published, filed, title, acc, supports):
        n = f"PG{len(sources) + 1}"
        sources[n] = {"published": published, "filed": filed, "title": title,
                      "url": URL.format(nodash=acc.replace("-", ""), acc=acc), "supports": supports}
        sid[key] = n
        return n

    # ── the 10-Ks (fiscal year: accession, the date a fact gets, EDGAR's acceptance) ──
    TENK = {
        1998: ("0000950152-99-002467", "1999-03-26", "filed 1999-03-26 (EDGAR gives the date only)"),
        1999: ("0000950152-00-002514", "2000-03-30", "filed 2000-03-30 (EDGAR gives the date only)"),
        2000: ("0000950152-01-001830", "2001-03-29", "filed 2001-03-29 (EDGAR gives the date only)"),
        2001: ("0000950152-02-002479", "2002-03-28", "the 10-K405 filed 2002-03-28 (EDGAR gives the date only)"),
        2002: ("0000950152-03-002937", "2003-03-14", "accepted 2003-03-14 12:47 ET, during the session"),
        2003: ("0000950152-04-001600", "2004-03-05", "accepted 2004-03-04 17:05 ET, after the close: counts from 2004-03-05"),
        2004: ("0000950152-05-001650", "2005-03-01", "accepted 2005-03-01 14:53 ET, during the session"),
        2005: ("0000950152-06-001512", "2006-03-01", "accepted 2006-02-28 16:01 ET, after the close: counts from 2006-03-01"),
        2006: ("0000950152-07-001579", "2007-02-28", "accepted 2007-02-28 11:28 ET, during the session"),
        2007: ("0000950152-08-001442", "2008-02-27", "accepted 2008-02-27 10:46 ET, during the session"),
        2008: ("0001193125-09-037067", "2009-02-25", "accepted 2009-02-25 11:48 ET, during the session"),
    }
    TEXT13 = {1998: "EX-13__11", 1999: "EX-13__13", 2000: "EX-13__l87143aex13.txt", 2001: "EX-13__l93089aex13.txt"}
    K = {fy: F(v[0], "10-K*") for fy, v in TENK.items()}
    K13 = {fy: (F(v[0], TEXT13[fy], raw=True) if fy in TEXT13 else F(v[0], "EX-13*")) for fy, v in TENK.items()}
    for fy in sorted(TENK):
        acc, pub, filed = TENK[fy]
        add_source(("10-K", fy), pub, filed, f"Progressive FY{fy} 10-K{'405' if fy == 2001 else ''} (the annual report, Exhibit 13)", acc,
                   "the statements of income" + ("; the Ten Year Summary and Items 1 and 1A; history vintage" if fy >= 2006 else
                                                 "; rule T" + (" and the Ten Year Summary for 1996" if fy == 2005 else "")
                                                 + " and the diluted shares of the history's earlier years"))

    # ── the Ten Year Summary (FY2005 for 1996-2005, pre-2006-split; FY2006-FY2008 for the history) ──
    def ten_year(fy):
        """{year: {npe, rev, uw_margin, bvps, eps, ni}} and the rows, from the FY10-K annual report's Ten Year Summary."""
        f = K13[fy]
        i = f.index("Ten Year Summary")
        def consecutive(ln):
            m = re.search(r"(\d{4}) \| (\d{4}) \| (\d{4}) \| (\d{4}) \| (\d{4})$", ln)
            return bool(m) and [int(x) for x in m.groups()] == list(range(int(m.group(1)), int(m.group(1)) - 5, -1))
        heads = [j for j in range(i, len(f.lines)) if consecutive(f.lines[j])]
        out, rows = {}, []
        for h in heads[:2]:
            hl = f.lines[h]
            record(f.files, hl)
            years = [int(y) for y in re.findall(r"\d{4}", hl)[-5:]]
            nxt = next((j for j in heads if j > h), len(f.lines))
            seg = {"npe": r"^Net premiums earned \|", "rev": r"^Total revenues \|", "uw": r"^Total underwriting operations\d? \|",
                   "bvps": r"^Book value per (C|c)ommon (S|s)hare\d? \|", "eps": r"^Per share( \(diluted basis\))?\d? \|",
                   "ni": r"^Net income( \(loss\))? \|"}
            vals = {}
            for k, rx in seg.items():
                hits = [ln for ln in f.lines[h:nxt] if re.match(rx, ln)]
                assert hits, (fy, k, hl)
                ln = hits[0]
                record(f.files, ln)
                v = cells(ln)
                v = [x for x in v if x is not None] if k != "uw" else [num(c.replace("%", "")) for c in re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]]
                assert len(v) == 5, (fy, k, ln, v)
                vals[k] = v
                rows.append(ln)
            for n_, y in enumerate(years):
                out[y] = {k: vals[k][n_] for k in vals}
        return out, rows

    TY = {fy: ten_year(fy) for fy in (2005, 2006, 2007, 2008)}
    splits_note = {fy: K13[fy].find(r"All share and per share amounts were adjusted for the [^.]*stock split\.") for fy in (2005, 2006, 2007, 2008)}

    # ── each statement of income: (investment income, total revenues, income before income taxes, total equivalent shares) ──
    def stmt(fy):
        f = K13[fy]
        if fy in TEXT13:
            out, rows = {}, []
            st0 = next(i for i, ln in enumerate(f.lines) if re.match(r"^\s*Premiums earned\s+\$", ln))   # the statement of income
            for k, lab in {"nii": "Investment income", "rev": r"Total revenues", "pti": r"Income before income taxes",
                           "sh": r"Total equivalent shares", "npe": r"Premiums earned\s+\$"}.items():
                ln, v = textrow(f, r"Premiums earned" if k == "npe" else lab, 3, st0)
                out[k] = v
                rows.append(ln)
            return out, rows
        out, rows = {}, []
        for k, rx in {"nii": r"^Investment income \| [\d,]+\.\d \| [\d,]+\.\d \| [\d,]+\.\d$",
                      "rev": r"^Total revenues \| [\d,]+\.\d \| [\d,]+\.\d \| [\d,]+\.\d$",
                      "pti": r"^Income (\(loss\) )?before income taxes \| \(?[\d,]+\.\d\)? \| [\d,]+\.\d \| [\d,]+\.\d$",
                      "sh": r"^Total equivalent shares \| [\d,]+\.\d \| [\d,]+\.\d \| [\d,]+\.\d$",
                      "npe": r"^Net premiums earned \| [\d,]+\.\d \| [\d,]+\.\d \| [\d,]+\.\d$",
                      "tax": r"^Provision \(benefit\) for income taxes \||^Provision for income taxes \|"}.items():
            if k == "npe" and fy < 2003:
                continue
            if k == "tax" and fy < 2006:
                continue
            ln, v = f.row(rx)
            out[k] = [x for x in v if x is not None]
            rows.append(ln)
        return out, rows

    ST = {fy: stmt(fy) for fy in TENK}
    for fy, (s, _) in ST.items():
        for k, v in s.items():
            assert len(v) == 3, (fy, k, v)

    # ── rule T, 1997-2006 ──
    # premiums, the combined ratio (100 less the 'Total underwriting operations' GAAP underwriting margin) and book value per share:
    # the Ten Year Summary, each change from the latest 10-K published by 2008-01-04 that reports both years (the FY2005 10-K for
    # 1996-1997, the FY2006 10-K for 1997-2006); investment income and the pre-tax margin: each change from the latest 10-K whose
    # statement of income tabulates both years (FY Y+1 for 1997-2004, FY2006 for 2005-2006)
    keys = {"npe": ("Net premiums earned growth", 1, False), "cr": ("Combined ratio change", 10, True),
            "nii": ("Investment income growth", 1, False), "bvps": ("Book value per share growth", 1, False),
            "pretax_margin": ("Pre-tax margin change", 10, False)}
    rule_t = {}
    for k, (name, unit, lower) in keys.items():
        vals, raw = {}, {}
        for y in range(1997, 2007):
            if k in ("npe", "cr", "bvps"):
                fy = 2005 if y == 1997 else 2006
                t, trows = TY[fy]
                p0, p1 = t[y - 1], t[y]
                if k == "npe":
                    r = {"npe_m": [p0["npe"], p1["npe"]]}
                elif k == "cr":
                    r = {"cr": [round(100 - p0["uw"], 1), round(100 - p1["uw"], 1)], "uw_margin": [p0["uw"], p1["uw"]]}
                else:
                    r = {"bvps": [p0["bvps"], p1["bvps"]]}
                r.update(source=sid[("10-K", fy)], rows=[ln for ln in trows if ln.split(" |")[0].startswith(
                    {"npe": "Net premiums earned", "cr": "Total underwriting operations", "bvps": "Book value per"}[k])])
            else:
                fy = y + 1 if y <= 2004 else 2006
                s, srows = ST[fy]
                i0, i1 = fy - (y - 1), fy - y           # column of the prior and the current year (latest first)
                if k == "nii":
                    r = {"nii_m": [s["nii"][i0], s["nii"][i1]]}
                else:
                    r = {"pre_m": [s["pti"][i0], s["pti"][i1]], "rev_m": [s["rev"][i0], s["rev"][i1]]}
                r.update(source=sid[("10-K", fy)], rows=[ln for ln in srows if re.match(
                    r"^\s*(Investment income|Total revenues|Income before income taxes)", ln) or ln.startswith(("Investment income",
                    "Total revenues", "Income"))])
            if k in ("npe", "nii"):
                v = pct(*r[f"{k}_m"])
            elif k == "bvps":
                v = pct(*r["bvps"])
            elif k == "cr":
                v = round((r["cr"][1] - r["cr"][0]) * 100 + 0.0, 1)
            else:
                (q0, q1), (a0, a1) = r["pre_m"], r["rev_m"]
                v = round((q1 / a1 - q0 / a0) * 10000 + 0.0, 1)
            vals[str(y)], raw[str(y)] = v, r
        srt = sorted(vals.values())
        n = len(srt)
        med = srt[n // 2] if n % 2 else (srt[n // 2 - 1] + srt[n // 2]) / 2
        worst, best = (srt[-1], srt[0]) if lower else (srt[0], srt[-1])
        rnd = lambda x: math.floor(x / unit + 0.5) * unit
        thr = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rnd(worst + (worst - med)), rnd(worst), rnd(med), rnd(best))))
        rule_t[k] = {"name": name, "unit": unit, "lower_is_better": lower, "values": vals, "raw": raw, "thresholds": thr,
                     "years": ("1997-2006: the Ten Year Summary, each change from the latest 10-K published by 2008-01-04 that reports both "
                               "years (the FY2005 10-K for 1996-1997, the FY2006 10-K for the rest)" if k in ("npe", "cr", "bvps") else
                               "1997-2006: each change from the latest 10-K published by 2008-01-04 whose statement of income tabulates "
                               "both years (the FY1998-FY2005 10-Ks for 1997-2004, the FY2006 10-K for 2005-2006)")}

    # ── diluted shares: each year from the latest statement of income that reports it, as published (the builder restates the
    # counts published before a split: 'shares_published'); the FY1998-FY2001 statements are before both splits, FY2002-FY2005 before
    # the 2006 split ──
    def shares_for(fy_v, y):
        k = max(k for k in ST if k <= fy_v and fy_v - 0 >= k and 0 <= k - y <= 2)
        s, srows = ST[k]
        return s["sh"][k - y], sid[("10-K", k)], TENK[k][1], [ln for ln in srows if "equivalent shares" in ln][0]

    # ── the history vintages: the FY2006, FY2007 and FY2008 10-Ks ──
    def why_for(fy):
        f = K[fy]
        biz = f.find(r"Progressive’s insurance subsidiaries and affiliate provide personal and commercial automobile insurance and other "
                     r"specialty property-casualty insurance and related services throughout the United States\.")
        noest = f.find(r"We also do not provide earnings estimates to the market and do not comment on earnings estimates by analysts\.")
        if fy == 2008:
            cyc = f.find(r"Historically, the auto insurance industry has been known as a cyclical industry, which has been defined by "
                         r"periods of relatively strong profitability being followed by increased pricing competition among insurers\.")
            cyc2 = f.find(r"We cannot determine whether such cyclicality is currently impacting the auto insurance market, nor can we "
                          r"predict whether it will do so in the future\.")
            return ("CYCLICAL", f"'{biz}' '{cyc}' '{cyc2}' (FY2008 10-K, Items 1 and 1A): the company's own industry, called cyclical in "
                    "its own words (the CB, XOM and CAT reading), so CYCLICAL from this vintage (label only); "
                    f"'{noest}'")
        return ("DURABLE", f"'{biz}' (FY{fy} 10-K, Item 1): no FY{fy} 10-K sentence calls the business cyclical (the word appears in no "
                f"Item 1, 1A or annual report passage), so DURABLE (the CHTR and SPGI reading; label only); '{noest}'")

    vintages = []
    for fy in (2006, 2007, 2008):
        t, trows = TY[fy]
        s, srows = ST[fy]
        eps, rev, esrc, sh, ssrc, spub, srow, npe_h = {}, {}, {}, {}, {}, {}, {}, {}
        excluded = {}
        for y in range(fy - 9, fy + 1):
            e = t[y]["eps"]
            if e < 0:           # FY2008: a loss, excluded as the latest year (method r2)
                excluded[str(y)] = None
            else:
                eps[str(y)] = e
            esrc[str(y)] = sid[("10-K", fy)]
            rev[str(y)] = round(t[y]["rev"] / 1000, 4)
            npe_h[str(y)] = round(t[y]["npe"] / 1000, 4)
            n_, sd, pb, ln = shares_for(fy, y)
            sh[str(y)], ssrc[str(y)], spub[str(y)], srow[str(y)] = n_, sd, pb, ln
        cur, prv = 0, 1
        pti, rv, tax = s["pti"][cur], s["rev"][cur], s["tax"][cur]
        kind, why = why_for(fy)
        f = K13[fy]
        j = f.index("Following are the operating results for the years ended December 31")
        groups, grows = [], []
        for nm, rx in (("Personal Lines – Agency", r"^Agency \| [\d,]+\.\d \|"), ("Personal Lines – Direct", r"^Direct \| [\d,]+\.\d \|"),
                       ("Commercial Auto", r"^Commercial Auto \| [\d,]+\.\d \|"), ("Other indemnity", r"^Other indemnity \| [\d,]+\.\d \|")):
            ln, v = f.row(rx, j)
            v = [x for x in v if x is not None]
            groups.append([nm, round(v[0] / 1000, 4), g1(v[2], v[0])])
            grows.append(ln)
        if fy == 2008:
            ni = t[2008]["ni"]
            rl = K13[2008].row(r"^Net realized gains \(losses\) on securities \| \(")[0]
            rlv = [x for x in cells(rl) if x is not None]
            excluded["2008"] = (f"a loss (GAAP diluted EPS $({-t[2008]['eps']:.2f}), net loss ${-ni:,.1f}M; the FY2008 10-K's statement of "
                                f"income: '{rl}'): no filing publishes the year's EPS excluding its realized losses and other-than-"
                                "temporary impairments (the company gives no such figure; realized gains and losses recur, the CB rule), so "
                                "it is excluded as the latest year (method r2): its own days leave the P/E window and FY07's EPS stands")
        norm_txt = (f"GAAP diluted EPS (net income per diluted share), each year from the latest filing that reports it: the FY{fy} 10-K's "
                    f"Ten Year Summary for {fy - 9}-{fy} ('{splits_note[fy]}'), every figure after both splits; the company publishes no "
                    "EPS excluding one-offs (its releases list realized gains and losses and impairments as lines only), and no year of "
                    f"{fy - 9}-{min(fy, 2007)} meets the AAPL FY2002 test or its mirror on the items the filings list (2000's $0.05 is an "
                    "underwriting loss year, a combined ratio of 104.4, with a $4.2M non-recurring item; it is kept)")
        if fy == 2008:
            norm_txt += "; FY2008 is a loss, excluded as the latest year (method r2)"
        vint = {
            "published": TENK[fy][1], "sources": [sid[("10-K", fy)]], "company": "The Progressive Corporation", "exchange": "NYSE",
            "business_line": "personal and commercial auto insurance and other specialty property-casualty insurance (Personal Lines "
                             "through independent agents and direct, Commercial Auto)",
            "fy_label": f"FY{fy % 100:02d}", "kind": kind, "why": why,
            "eps_normalized": eps, "eps_sources": esrc, "eps_excluded": excluded if fy == 2008 else {}, "eps_first_excluded": {},
            "revenue_usd_b": rev, "revenue_sources": dict(esrc), "npe_usd_b": npe_h, "diluted_shares_m": sh, "shares_sources": ssrc, "shares_published": spub,
            "shares_rows": srow,
            "margin_signal_name": "Pre-tax margin change",
            "prev_fy_op_margin": round(pti / rv * 100, 2),
            "prev_fy_op_margin_note": f"FY{fy % 100:02d} income before income taxes ${pti:,.1f}M / total revenues ${rv:,.1f}M (FY{fy} 10-K)",
            "prev_fy_pretax_margin": round(pti / rv * 100, 2),
            "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${pti:,.1f}M / total revenues ${rv:,.1f}M (FY{fy} 10-K)",
            "prev_fy_combined_ratio": round(100 - t[fy]["uw"], 1),
            "prev_fy_sales_growth": g1(t[fy - 1]["rev"], t[fy]["rev"]), "prev_fy_npe_growth": g1(t[fy - 1]["npe"], t[fy]["npe"]),
            "tax_rate": round(tax / pti, 4) if pti > 0 else 0.0,
            "tax_note": (f"FY{fy % 100:02d} provision for income taxes ${tax:,.1f}M on pre-tax ${pti:,.1f}M" if pti > 0 else
                         f"FY{fy % 100:02d} a pre-tax loss (${pti:,.1f}M; tax benefit ${-tax:,.1f}M): no rate, 0 in the EPS check"),
            "book_value_ps": t[fy]["bvps"],
            "groups": groups, "groups_basis": f"FY{fy % 100:02d} segment revenues (net premiums earned) by segment (FY{fy % 100:02d} growth)",
            "group_rows": grows, "pe_window_start": None, "fiscal_year": "years ended December 31",
            "normalization": norm_txt, "rows": trows + srows,
        }
        vintages.append(vint)

    # ── the quarter-end releases (8-K Item 2.02, Exhibit 99): the prints, and the earlier ones their figures need ──
    REL = [  # key, quarter, fy, q, acc, published, acceptance (ET), next print
        ("Jun06", None, 2006, 2, "0000950152-06-005810", "2006-07-13", "2006-07-13 09:30", None),
        ("Sep06", None, 2006, 3, "0000950152-06-008084", "2006-10-11", "2006-10-11 10:10", None),
        ("Dec06", None, 2006, 4, "0000950152-07-000326", "2007-01-17", "2007-01-17 10:35", None),
        ("Mar07", None, 2007, 1, "0000950152-07-003138", "2007-04-11", "2007-04-11 09:55", None),
        ("Jun07", "Q2 2007", 2007, 2, "0000950152-07-005757", "2007-07-12", "2007-07-12 09:46", "Q3 print (September results, mid-October)"),
        ("Sep07", "Q3 2007", 2007, 3, "0000950152-07-007959", "2007-10-10", "2007-10-10 10:27", "Q4 print (December results, mid-January)"),
        ("Dec07", "Q4 2007", 2007, 4, "0000950152-08-000286", "2008-01-16", "2008-01-16 10:09", "Q1 print (March results, mid-April)"),
        ("Mar08", "Q1 2008", 2008, 1, "0000950152-08-002665", "2008-04-09", "2008-04-09 10:24", "Q2 print (June results, mid-July)"),
        ("Jun08", "Q2 2008", 2008, 2, "0000950152-08-005311", "2008-07-10", "2008-07-10 10:05", "Q3 print (September results, mid-October)"),
        ("Sep08", "Q3 2008", 2008, 3, "0001193125-08-208901", "2008-10-10", "2008-10-10 11:27", "Q4 print (December results, mid-January)"),
        ("Dec08", "Q4 2008", 2008, 4, "0001193125-09-008736", "2009-01-21", "2009-01-21 09:13", "Q1 print (March results, mid-April)"),
        ("Mar09", "Q1 2009", 2009, 1, "0001193125-09-079270", "2009-04-15", "2009-04-15 09:53", "Q2 print (June results, mid-July)"),
        ("Jun09", "Q2 2009", 2009, 2, "0001193125-09-147016", "2009-07-10", "2009-07-10 08:46", "Q3 print (September results, mid-October)"),
        ("Sep09", "Q3 2009", 2009, 3, "0001193125-09-207465", "2009-10-14", "2009-10-14 08:49", "Q4 print (December results, mid-January)"),
    ]
    MON = {1: "March", 2: "June", 3: "September", 4: "December"}
    D = {}
    for key, quarter, fy, q, acc, pub, acc_t, nxt in REL:
        f = F(acc, "EX-99*")
        hm = int(acc_t[11:13]) * 60 + int(acc_t[14:16])
        timing = (f"8-K accepted {acc_t} ET, " + ("before the open" if hm < 9 * 60 + 30 else "during the session")
                  + ": public before that day's close")
        add_source(("rel", key), pub, timing.replace("8-K ", ""),
                   f"Progressive {MON[q]} {fy} results (8-K Item 2.02, Exhibit 99)", acc,
                   (f"{quarter}: " if quarter else f"{MON[q]} {fy}: ") + "the month and quarter table, the year-to-date statement of "
                   "income, book value per share" + ("; the full year" if q == 4 else ""))
        d = {"file": f, "pub": pub, "timing": timing}
        # the opening table: month (current, prior), quarter (current, prior); a year-end release before 2008 has no quarter shares row
        top = {}
        for k, rx in {"npw": r"^Net premiums written\d? \|", "npe": r"^Net premiums earned \|", "ni": r"^Net income( \(loss\))? \|",
                      "eps": r"^Per share\d? \|", "cr": r"^Combined ratio \|", "shq": r"^Average (diluted )?equivalent shares\d? \|"}.items():
            ln, v = f.row(rx)
            v = [x for x in v if x is not None]
            if k == "cr":     # the change cells ('| .1 | pts.', '| (2.0 | ) pts.', '| 7.9 pts.') dropped, the four ratios left
                ln2 = re.sub(r"\|\s*\(?[\d.]*\d\s*(\|\s*)?\)?\s*(\|\s*)?pts\.", "", ln)
                v = [num(c) for c in ln2.split("|")[1:]]
            elif k in ("ni", "eps", "shq", "npw", "npe"):
                c = re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]
                v = [num(c[0]), num(c[1]), num(c[3]), num(c[4])]
            assert None not in v and len(v) == 4, (key, k, ln, v)
            top[k] = (ln, v)
        d["top"] = top
        # the year-to-date statement of income: the first rows with a current and a prior column
        ytd = {}
        for k, rx in {"nii": r"^Investment income \| [\d,]+\.\d \| [\d,]+\.\d \|", "rev": r"^Total revenues \| [\d,]+\.\d \| [\d,]+\.\d \|",
                      "pti": r"^Income (\(loss\) )?before income taxes \| \(?[\d,]+\.\d\)? \| \(?[\d,]+\.\d\)? \|",
                      "tax": r"^Provision (\(benefit\) )?for income taxes \| \(?[\d,]+\.\d\)? \| \(?[\d,]+\.\d\)? \|",
                      "npe": r"^Net premiums earned \| [\d,]+\.\d \| [\d,]+\.\d \| \(?\d+\)?$",
                      "sh": r"^Total equivalent shares \| [\d,]+\.\d \| [\d,]+\.\d \|",
                      "ni": r"^Net income( \(loss\))? \| \(?[\d,]+\.\d\)? \| \(?[\d,]+\.\d\)? \|",
                      "eps": r"^Per share\d? \| \(?\.?\d*\.\d\d\)? \| \(?\d*\.\d\d\)? \|"}.items():
            hits = [ln for ln in f.lines if re.match(rx, ln)]
            if k == "eps":
                hits = hits[-1:]          # the diluted line is the year-to-date statement's last 'Per share' row
            assert hits, (key, k)
            ln = hits[0]
            record(f.files, ln)
            c = re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]
            ytd[k] = (ln, [num(c[0]), num(c[1])])
        d["ytd"] = ytd
        ln, v = f.row(r"^Book value per share\d? \| \$?[\d.]+$")
        d["bvps"] = (ln, v[0])
        pif = [ln for ln in f.lines if re.match(r"^Total Personal Auto \| [\d,]+\.\d \| [\d,]+\.\d \|", ln)]
        d["pif"] = None
        if pif:
            record(f.files, pif[0])
            c = re.sub(r"\s*\|\s*\)", ")", pif[0]).split("|")[1:]
            d["pif"] = (pif[0], num(c[0]), num(c[1]))
        D[key] = d
    # the July 2007 correction of the June 2007 balance sheet (the $2.00 extraordinary dividend accrued): the year-ago book value of
    # the Q2 2008 print is this figure, the latest filing that reports June 2007
    fc = F("0000950152-07-006083", "EX-99*")
    corr_q = fc.quote("The Progressive Corporation corrected its June 30, 2007 consolidated balance sheet, which was originally issued on "
                      "July 12, 2007.")
    cl, cv = fc.row(r"^Book value per share\d? \| [\d.]+$")
    add_source(("rel", "Jun07c"), "2007-07-26", "accepted 2007-07-26 10:20 ET, during the session",
               "Progressive 8-K: the June 2007 balance sheet corrected for the declared $2.00 extraordinary dividend (Item 2.02, Exhibit 99)",
               "0000950152-07-006083", "book value per share at June 30, 2007, corrected")
    bv_latest = {("Jun07"): (cl, cv[0], sid[("rel", "Jun07c")])}

    order = [r[0] for r in REL]
    prints = []
    for n_, (key, quarter, fy, q, acc, pub, acc_t, nxt) in enumerate(REL):
        if quarter is None:
            continue
        d = D[key]
        prev = D[order[n_ - 1]] if q > 1 else None          # the same year's previous quarter-end release
        assert prev is None or (REL[n_ - 1][3] == q - 1), key
        qv = {}
        for k in ("nii", "rev", "pti"):
            cur, pri = d["ytd"][k][1]
            if prev:
                pc, pp = prev["ytd"][k][1]
                cur, pri = cur - pc, pri - pp
            qv[k] = (round(cur, 1), round(pri, 1))
        # the previous quarter's total revenues (for the sequential change): the previous quarter-end release's quarter
        pk = order[n_ - 1]
        pd = D[pk]
        pprev = D[order[n_ - 2]] if REL[n_ - 1][3] > 1 else None
        prev_q_rev = pd["ytd"]["rev"][1][0] - (pprev["ytd"]["rev"][1][0] if pprev else 0)
        # year-ago book value: the year-ago quarter-end release (or its correction), the latest filing that reports it
        yk = f"{MON[q][:3]}{(fy - 1) % 100:02d}"
        if yk in bv_latest:
            bl, bp, bsrc = bv_latest[yk]
        else:
            bl, bp, bsrc = D[yk]["bvps"][0], D[yk]["bvps"][1], sid[("rel", yk)]
        top = d["top"]
        raw = {"revenue_m": qv["rev"][0], "revenue_prior_m": qv["rev"][1], "revenue_prev_q_m": round(prev_q_rev, 1),
               "npe_m": top["npe"][1][2], "npe_prior_m": top["npe"][1][3], "npw_m": top["npw"][1][2], "npw_prior_m": top["npw"][1][3],
               "cr": top["cr"][1][2], "cr_prior": top["cr"][1][3], "nii_m": qv["nii"][0], "nii_prior_m": qv["nii"][1],
               "pretax_m": qv["pti"][0], "pretax_prior_m": qv["pti"][1], "bvps": d["bvps"][1], "bvps_prior": bp}
        pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
        r1 = lambda x: round(x + 0.0, 1)
        pu = lambda a, b: (b / a - 1) * 100             # unrounded here: the builder re-derives each rate the same way
        p = {"quarter": quarter, "fy": fy, "q": q, "published": pub, "source": sid[("rel", key)], "release": pub, "release_time": d["timing"],
             "raw": raw,
             "sales_b": round(raw["revenue_m"] / 1000, 3), "sales_pct": r1(pu(raw["revenue_prior_m"], raw["revenue_m"])),
             "seq_pct": r1(pu(raw["revenue_prev_q_m"], raw["revenue_m"])), "npe_pct": r1(pu(raw["npe_prior_m"], raw["npe_m"])),
             "cr": raw["cr"], "cr_bp": r1((raw["cr"] - raw["cr_prior"]) * 100), "nii_pct": r1(pu(raw["nii_prior_m"], raw["nii_m"])),
             "bvps_pct": r1(pu(raw["bvps_prior"], raw["bvps"])), "pretax_margin": round(pm + 0.0, 2), "pretax_margin_bp": r1((pm - pm0) * 100),
             "npw_pct": r1(pu(raw["npw_prior_m"], raw["npw_m"])), "bvps_now": raw["bvps"],
             "eps_q": top["eps"][1][2], "eps_q_prior": top["eps"][1][3], "op_eps_q": None, "op_eps_q_prior": None,
             "diluted_shares_m": top["shq"][1][2], "next_print": nxt,
             "bvps_prior_source": bsrc}
        basis = ("the quarter's year-to-date statement" if q == 1 else
                 f"the year-to-date statement less the {MON[q - 1]} release's")
        p["sales_note"] = (f"total revenues ${raw['revenue_m']:,.1f}M vs ${raw['revenue_prior_m']:,.1f}M a year earlier ({p['sales_pct']:+.1f}%; "
                           f"{basis}, both years' columns, net realized gains and losses in)")
        pif_txt = ""
        if d["pif"]:
            pif_txt = f"; Personal Auto policies in force {d['pif'][1]:,.1f}K vs {d['pif'][2]:,.1f}K ({g1(d['pif'][2], d['pif'][1]):+.1f}%)"
        p["npe_note"] = (f"net premiums earned ${raw['npe_m']:,.1f}M ({p['npe_pct']:+.1f}%), written ${raw['npw_m']:,.1f}M ({p['npw_pct']:+.1f}%), "
                         f"combined ratio {raw['cr']:.1f} vs {raw['cr_prior']:.1f}{pif_txt}")
        e_lab = "basic (a net loss: the release discloses basic EPS, diluted being antidilutive)" if top["eps"][1][2] < 0 or top["eps"][1][3] < 0 else "diluted"
        p["eps_note"] = (f"quarter EPS {'$(%.2f)' % -p['eps_q'] if p['eps_q'] < 0 else '$%.2f' % p['eps_q']} vs "
                         f"{'$(%.2f)' % -p['eps_q_prior'] if p['eps_q_prior'] < 0 else '$%.2f' % p['eps_q_prior']} ({e_lab}); income before "
                         f"income taxes ${raw['pretax_m']:,.1f}M vs ${raw['pretax_prior_m']:,.1f}M, investment income ${raw['nii_m']:,.1f}M "
                         f"({p['nii_pct']:+.1f}%)")
        p["shares_note"] = (f"{p['diluted_shares_m']:,.1f}M average equivalent shares in the quarter; book value per share ${raw['bvps']:.2f} vs "
                            f"${raw['bvps_prior']:.2f} a year earlier")
        p["rows"] = {"top": [v[0] for v in top.values()], "ytd": [v[0] for v in d["ytd"].values()], "bvps": d["bvps"][0],
                     "ytd_prev": [v[0] for v in prev["ytd"].values()] if prev else [], "bvps_prior": bl}
        if q == 4:
            ytd = d["ytd"]
            eps_y = ytd["eps"][1][0]
            rv, pt_, tx_ = ytd["rev"][1][0], ytd["pti"][1][0], ytd["tax"][1][0]
            a_ = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps_y if eps_y > 0 else None,
                  "revenue_usd_b": round(rv / 1000, 4), "npe_usd_b": round(ytd["npe"][1][0] / 1000, 4), "diluted_shares_m": ytd["sh"][1][0],
                  "normalization_note": (f"FY{fy % 100:02d} ${eps_y:.2f} diluted from the {quarter} release ({pub}) until the 10-K" if eps_y > 0 else
                                         f"FY{fy % 100:02d} a loss ($({-eps_y:.2f}) a share, the {quarter} release, {pub}), excluded as the latest year"),
                  "op_margin": round(pt_ / rv * 100, 2), "op_margin_note": f"FY{fy % 100:02d} income before income taxes ${pt_:,.1f}M / total revenues ${rv:,.1f}M ({quarter} release)",
                  "pretax_margin": round(pt_ / rv * 100, 2), "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${pt_:,.1f}M / total revenues ${rv:,.1f}M ({quarter} release)",
                  "sales_growth": g1(ytd["rev"][1][1], rv), "npe_growth": g1(ytd["npe"][1][1], ytd["npe"][1][0]),
                  "book_value_ps": raw["bvps"],
                  "tax_rate": round(tx_ / pt_, 4) if pt_ > 0 else 0.0,
                  "tax_note": (f"FY{fy % 100:02d} provision for income taxes ${tx_:,.1f}M on pre-tax ${pt_:,.1f}M" if pt_ > 0 else
                               f"FY{fy % 100:02d} a pre-tax loss (${pt_:,.1f}M): no rate, 0 in the EPS check")}
            # the full-year combined ratio: the year-to-date supplemental table's companywide figure
            i = d["file"].index("Year-to-Date", 100) if "Year-to-Date" in d["file"].text[d["file"].text.find("SUPPLEMENTAL"):] else 0
            yl = [ln for ln in d["file"].lines if re.match(r"^Combined ratio \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+ \| NM \| [\d.]+$", ln)]
            assert len(yl) >= 2, (key, "the supplemental combined ratio rows")
            record(d["file"].files, yl[1])
            a_["combined_ratio"] = float(yl[1].split("|")[-1])
            a_["cr_row"] = yl[1]
            if eps_y < 0:
                a_["excluded_note"] = (f"a loss ($({-eps_y:.2f}) a diluted share, net loss ${-ytd['ni'][1][0]:,.1f}M, the {quarter} release; "
                                       f"'{ytd['ni'][0]}'), with no figure excluding only one-offs (realized losses and impairments recur, "
                                       "the CB rule), so excluded as the latest year (method r2)")
            p["fy_actual"] = a_
        prints.append(p)

    # ── identity check: each Q1-Q3 print's derived quarter equals the three-month columns of the 10-Q that follows it (not read
    # by any model: the 10-Q is published weeks after the print) ──
    TENQ = {"Q2 2007": "0000950152-07-006304", "Q3 2007": "0000950152-07-008434", "Q1 2008": "0000950152-08-003479",
            "Q2 2008": "0000950152-08-006138", "Q3 2008": "0001193125-08-231152", "Q1 2009": "0001193125-09-106380",
            "Q2 2009": "0001193125-09-170002", "Q3 2009": "0001193125-09-228751"}
    for p in prints:
        if p["quarter"] not in TENQ:
            continue
        f = F(TENQ[p["quarter"]], "10-Q*")
        for k, rx in {"revenue": r"^Total revenues \|", "nii": r"^Investment income \|", "pretax": r"^Income( \(loss\))? before income taxes \|"}.items():
            c = [num(x) for x in re.sub(r"\s*\|\s*\)", ")", f.row(rx)[0]).split("|")[1:]]
            assert (round(c[0], 1), round(c[1], 1)) == (p["raw"][f"{k}_m"], p["raw"][f"{k}_prior_m"]), (p["quarter"], k, c, p["raw"])

    # ── dividends: the latest declared annual amount, from the first filing that states it ──
    k06 = K[2006]
    t1 = K13[2006].find(r"As a result, our Board of Directors has approved a plan to replace our previous dividend policy with an annual "
                        r"variable dividend, payable shortly after the close of each year, beginning with the 2007 dividend\.")
    t2 = K13[2006].find(r"Actual dividends paid in 2006 were \$25\.0 million, or \$\.0325 per share\.")
    t3 = D["Dec07"]["file"].find(r"The amount of the dividend is \$\.1450 per Common Share, or \$98\.6 million in the aggregate, and is "
                                 r"reflected in our 2007 financial statements\.")
    t4 = D["Dec08"]["file"].find(r"On December 12, 2008, our Board of Directors confirmed that there would not be a shareholder dividend paid "
                                 r"for 2008 under our variable dividend policy since our year-to-date comprehensive net income was less than "
                                 r"after-tax underwriting income\.")
    t5 = F("0000950152-07-005106", "EX-99*").find(r"The Board has declared an extraordinary cash dividend of \$2\.00 per Common Share[^.]*\.")
    add_source(("8-K", "2007-06-14"), "2007-06-14", "accepted 2007-06-14 10:43 ET, during the session",
               "Progressive 8-K: the recapitalization plan (Item 7.01, Exhibit 99)", "0000950152-07-005106",
               "the $2.00 extraordinary dividend (text only: not a rate)")
    dividends = [
        {"published": TENK[2006][1], "annual": 0.0325, "source": sid[("10-K", 2006)],
         "note": f"$0.0325 a year, the dividends paid in 2006 ('{t2}'), the latest stated: '{t1}' The 2007 amount is not yet declared"},
        {"published": "2008-01-16", "annual": 0.145, "source": sid[("rel", "Dec07")],
         "note": f"$0.145 a year, the annual variable dividend for 2007 declared on December 14, 2007 ('{t3}'; payable on January 31, 2008)"},
        {"published": "2009-01-21", "annual": 0.0, "source": sid[("rel", "Dec08")],
         "note": f"none for 2008: '{t4}'"},
    ]
    specials = [{"published": "2007-06-14", "amount": 2.0, "source": sid[("8-K", "2007-06-14")], "quote": t5,
                 "note": "the $2.00 extraordinary cash dividend of the 2007 recapitalization (paid 2007-09-14; Yahoo ex-date 2007-08-29, booked "
                         "as a dividend, no price factor): a one-time return of capital, not a rate (the LYB and NEM rule); text only"}]

    # ── splits: Yahoo's 3:1 of 2002-04-23 and 4:1 of 2006-05-19, both inside the 10-year P/E window ──
    sp1 = K13[2002].find(r"[^.]*3-for-1 stock split[^.]*\.")
    sp2 = K13[2006].find(r"Progressive effected a 4-for-1 stock split in the form of a stock dividend to shareholders on May 18, 2006\.")
    splits = [{"effective": "2002-04-23", "ratio": 3.0, "label": "three-for-one", "source": sid[("10-K", 2002)], "quote": sp1,
               "note": "Yahoo's 3:1 of 2002-04-23 (the first trading day on the new basis)"},
              {"effective": "2006-05-19", "ratio": 4.0, "label": "four-for-one", "source": sid[("10-K", 2006)], "quote": sp2,
               "note": "Yahoo's 4:1 of 2006-05-19 (the first trading day on the new basis)"}]

    # ── the monthly releases (8-K Item 7.01, the other months): read, no print ──
    MONTHLY = {
        "0000950152-07-009107": "October 2007", "0000950152-07-009564": "November 2007",
        "0000950152-08-001058": "January 2008", "0000950152-08-003941": "April 2008", "0001193125-08-131723": "May 2008",
        "0001193125-08-175857": "July 2008", "0001193125-08-194325": "August 2008", "0001193125-08-233081": "October 2008",
        "0001193125-08-250986": "November 2008", "0001193125-09-024766": "January 2009", "0001193125-09-050481": "February 2009",
        "0001193125-09-109249": "April 2009", "0001193125-09-128329": "May 2009", "0001193125-09-171862": "July 2009",
        "0001193125-09-189690": "August 2009", "0001193125-09-230719": "October 2009", "0001193125-09-249689": "November 2009",
    }
    monthly = []
    for acc, mon in MONTHLY.items():
        f = F(acc, "EX-99*")
        h = f.find(r"today reported the following results for [A-Za-z]+ \d{4}")
        assert h.endswith(mon), (acc, h, mon)
        monthly.append({"month": mon, "acc": acc, "headline": h})

    facts = {
        "_doc": "Point-in-time fact sheet for PGR retrospectives (retro/build_pgr.py): The Progressive Corporation (NYSE: PGR, CIK 80661). "
                "Generated by retro/generators/pgr/gen_pgr.py (2008-2009) from the company's own filings; do not edit by hand.",
        "ticker": "PGR", "sources": sources, "history_vintages": vintages, "prints": prints, "guides": [],
        "dividends": dividends, "special_dividends": specials, "events": [], "company_names": [], "listings": [],
        "splits": splits, "distributions": [], "monthly_releases": monthly, "rule_t": rule_t,
        "price_basis": "Yahoo PGR, split-adjusted (3:1 2002-04-23, 4:1 2006-05-19, both before every built date; no factor after): Yahoo's "
                       "close is the close as traded on every built date; the builder refuses any new factor until it is encoded",
    }
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(R, "checklist_pgr.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(prints)} prints, {len(vintages)} vintages; {sum(map(len, CHECK.values()))} strings for verbatim.py")
    for k, v in rule_t.items():
        print(k, v["values"], v["thresholds"])
    for v in vintages:
        print(v["published"], v["eps_normalized"], v["eps_excluded"], v["diluted_shares_m"], v["revenue_usd_b"])
    for p in prints:
        print(p["quarter"], p["published"], {k: p[k] for k in ("sales_pct", "seq_pct", "npe_pct", "cr_bp", "nii_pct", "bvps_pct",
                                                               "pretax_margin_bp", "eps_q", "eps_q_prior", "diluted_shares_m")})


if __name__ == "__main__":
    main()
