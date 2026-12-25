#!/usr/bin/env python3
"""
Extend retro/facts/AIG.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is unchanged.

    git show 0bdb87dcea:retro/facts/AIG.json > <sheet0809>             # or gen_aig.py --out <sheet0809>
    python3 -I retro/generators/aig/gen_aig_2010.py --filings <dir> --facts-in <sheet0809> [--out retro/facts/AIG.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 5272 <dir>
    python3 retro/tools/edgar.py fetch 5272 <dir> --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-K/A 10-Q 10-Q/A 8-K 8-K/A "DEF 14A"

Same discipline as gen_aig.py, whose Filing reader it uses: every figure from its own labelled row (kept in the fact), every rate computed
here and again by the builder, every quotation asserted in its own filing and written to <dir>/checklist_aig_2010.json for
retro/tools/verbatim.py. No filing accepted after 2013-12-31 is opened.

Rules (retro/README.md, "AIG 2010-2013"; decided before any 2010-2013 model was built or scored):
  - EPS: diluted EPS from continuing operations before cumulative effects, GAAP, each year from the latest filing that reports it (the
    section's rule; with businesses in discontinued operations its line is the continuing one, on the same scope as the revenues);
  - three 8-Ks recast the 10-K in force (ALICO 2010-08-06; ALICO, AGF, AIG Star and AIG Edison 2010-11-05; the acquisition cost standard
    2012-05-04) and are vintages from their own days;
  - FY2008 and FY2009 are losses on every company figure; FY2010 (the AIA gain) and FY2011 (the deferred tax valuation allowance release)
    have one-off benefits above the year's income without them: excluded (the mirror of the AAPL FY2002 test); FY2012 stays at GAAP;
  - the fourth quarter's revenues and pre-tax income come from the 10-K's quarterly table; its premiums and investment income are the year
    less the nine months, but in Q4 2009, whose nine months still hold Nan Shan, the sum of the release's three insurance lines;
  - Q4 2009's year-ago revenues are negative: the full year's growth stands in ('ytd_sales_pct', the RCL rule).
"""
import argparse
import importlib.util
import json
import os
import re

_s = importlib.util.spec_from_file_location("gen_aig", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_aig.py"))
g = importlib.util.module_from_spec(_s)
_s.loader.exec_module(g)
norm, num, pct, r1, derived, CHECK = g.norm, g.num, g.pct, g.r1, g.derived, g.CHECK

# id: (accession, folder, main-document glob, published, filed, title, what it supports)
SRC = {
    "AG43": ("0001047469-10-001465", "tenk", "10-K__*", "2010-02-26", "accepted 2010-02-26 07:20 ET, before the open", "AIG FY2009 10-K", "2005-2009 EPS and revenue, the 2007-2009 diluted share counts, the business and the quarterly table"),
    "AG44": ("0000950123-10-017499", "eightk", "EX-99.1__*", "2010-02-26", "accepted 2010-02-26 07:39 ET, before the open", "AIG Q4 2009 results release (8-K, exhibit 99.1)", "the Q4 2009 print"),
    "AG45": ("0000950123-10-021501", "eightk", "8-K__*", "2010-03-05", "accepted 2010-03-05 15:05 ET, during the session", "AIG 8-K of 2010-03-05 (Item 1.01)", "the agreement to sell AIA to Prudential plc"),
    "AG46": ("0000950123-10-023679", "eightk", "8-K__*", "2010-03-12", "accepted 2010-03-11 17:25 ET, after the close: the next trading day", "AIG 8-K of 2010-03-11 (Item 1.01)", "the agreement to sell ALICO to MetLife"),
    "AG47": ("0001047469-10-004918", "tenq", "10-Q__*", "2010-05-07", "accepted 2010-05-07 07:14 ET, before the open", "AIG Q1 2010 10-Q", "the Q1 2010 statement of income"),
    "AG48": ("0000950123-10-045988", "eightk", "EX-99.1__*", "2010-05-07", "accepted 2010-05-07 07:31 ET, before the open", "AIG Q1 2010 results release (8-K, exhibit 99.1)", "the Q1 2010 print"),
    "AG49": ("0000950123-10-055283", "eightk", "8-K__*", "2010-06-03", "accepted 2010-06-02 19:13 ET, after the close: the next trading day", "AIG 8-K of 2010-06-02 (Item 1.02)", "the end of the AIA sale agreement"),
    "AG50": ("0001047469-10-007097", "tenq", "10-Q__*", "2010-08-06", "accepted 2010-08-06 07:10 ET, before the open", "AIG Q2 2010 10-Q", "the Q2 2010 statement of income"),
    "AG51": ("0000950123-10-073778", "eightk", "EX-99.1__*", "2010-08-06", "accepted 2010-08-06 07:36 ET, before the open", "AIG Q2 2010 results release (8-K, exhibit 99.1)", "the Q2 2010 print"),
    "AG52": ("0001047469-10-007100", "eightk", "EX-99.1__*", "2010-08-06", "accepted 2010-08-06 08:01 ET, before the open", "AIG 8-K of 2010-08-06 (Item 8.01): the FY2009 10-K recast for ALICO", "2005-2009 EPS and revenue with ALICO in discontinued operations"),
    "AG53": ("0000950123-10-090261", "eightk", "8-K__*", "2010-09-30", "accepted 2010-09-30 07:11 ET, before the open", "AIG 8-K of 2010-09-30 (Item 1.01)", "the agreement in principle to recapitalize AIG"),
    "AG54": ("0000950123-10-101056", "eightk", "8-K__*", "2010-11-05", "accepted 2010-11-04 17:29 ET, after the close: the next trading day", "AIG 8-K of 2010-11-04 (Item 2.01)", "the AIA public offering and the ALICO sale"),
    "AG55": ("0001047469-10-009269", "tenq", "10-Q__*", "2010-11-05", "accepted 2010-11-05 07:10 ET, before the open", "AIG Q3 2010 10-Q", "the Q3 2010 statement of income"),
    "AG56": ("0000950123-10-101323", "eightk", "EX-99.1__*", "2010-11-05", "accepted 2010-11-05 07:34 ET, before the open", "AIG Q3 2010 results release (8-K, exhibit 99.1)", "the Q3 2010 print"),
    "AG57": ("0001047469-10-009326", "eightk", "EX-99.1__*", "2010-11-08", "accepted 2010-11-05 16:25 ET, after the close: the next trading day", "AIG 8-K of 2010-11-05 (Item 8.01): the FY2009 10-K recast for ALICO, AGF, AIG Star and AIG Edison", "2005-2009 EPS and revenue with those businesses in discontinued operations"),
    "AG58": ("0000950123-10-111979", "eightk", "8-K__*", "2010-12-08", "accepted 2010-12-08 15:46 ET, during the session", "AIG 8-K of 2010-12-08 (Item 1.01)", "the Master Transaction Agreement of the recapitalization"),
    "AG59": ("0000950123-11-001181", "eightk", "8-K__*", "2011-01-07", "accepted 2011-01-06 21:14 ET, after the close: the next trading day", "AIG 8-K of 2011-01-06 (Items 1.01, 8.01)", "the warrants declared as a dividend"),
    "AG60": ("0000950123-11-003061", "eightk", "8-K__*", "2011-01-18", "accepted 2011-01-14 17:10 ET, after the close: the next trading day", "AIG 8-K of 2011-01-14 (Items 1.01, 3.02, 5.01)", "the closing of the recapitalization"),
    "AG61": ("0001047469-11-001283", "tenk", "10-K__*", "2011-02-25", "accepted 2011-02-24 16:36 ET, after the close: the next trading day", "AIG FY2010 10-K", "2006-2010 EPS and revenue, the 2008-2010 diluted share counts, the business and the quarterly table"),
    "AG62": ("0000950123-11-017929", "eightk", "EX-99.1__*", "2011-02-25", "accepted 2011-02-24 17:04 ET, after the close: the next trading day", "AIG Q4 2010 results release (8-K, exhibit 99.1)", "the Q4 2010 print"),
    "AG63": ("0001047469-11-004647", "tenq", "10-Q__*", "2011-05-06", "accepted 2011-05-05 17:07 ET, after the close: the next trading day", "AIG Q1 2011 10-Q", "the Q1 2011 statement of income; the long-term aspirational goals"),
    "AG64": ("0000950123-11-045827", "eightk", "EX-99.1__*", "2011-05-06", "accepted 2011-05-05 17:56 ET, after the close: the next trading day", "AIG Q1 2011 results release (8-K, exhibit 99.1)", "the Q1 2011 print"),
    "AG65": ("0000950123-11-054813", "eightk", "8-K__*", "2011-05-27", "accepted 2011-05-27 12:35 ET, during the session", "AIG 8-K of 2011-05-27 (Item 8.01)", "the May 2011 common stock offering"),
    "AG66": ("0001047469-11-006953", "tenq", "10-Q__*", "2011-08-05", "accepted 2011-08-04 16:14 ET, after the close: the next trading day", "AIG Q2 2011 10-Q", "the Q2 2011 statement of operations"),
    "AG67": ("0000950123-11-072938", "eightk", "EX-99.1__*", "2011-08-05", "accepted 2011-08-04 16:26 ET, after the close: the next trading day", "AIG Q2 2011 results release (8-K, exhibit 99.1)", "the Q2 2011 print"),
    "AG68": ("0001047469-11-009000", "tenq", "10-Q__*", "2011-11-04", "accepted 2011-11-03 16:24 ET, after the close: the next trading day", "AIG Q3 2011 10-Q", "the Q3 2011 statement of operations"),
    "AG69": ("0000950123-11-094976", "eightk", "EX-99.1__*", "2011-11-04", "accepted 2011-11-03 19:22 ET, after the close: the next trading day", "AIG Q3 2011 results release (8-K, exhibit 99.1)", "the Q3 2011 print"),
    "AG70": ("0001047469-12-001369", "tenk", "10-K__*", "2012-02-24", "accepted 2012-02-23 16:07 ET, after the close: the next trading day", "AIG FY2011 10-K", "2007-2011 EPS and revenue, the 2009-2011 diluted share counts, the business and the quarterly table"),
    "AG71": ("0001193125-12-075458", "eightk", "EX-99.1__*", "2012-02-24", "accepted 2012-02-23 16:46 ET, after the close: the next trading day", "AIG Q4 2011 results release (8-K, exhibit 99.1)", "the Q4 2011 print"),
    "AG72": ("0001193125-12-111718", "eightk", "8-K__*", "2012-03-13", "accepted 2012-03-13 14:15 ET, during the session", "AIG 8-K of 2012-03-13 (Item 8.01)", "the Treasury Department's sale of March 2012"),
    "AG73": ("0001047469-12-005310", "tenq", "10-Q__*", "2012-05-04", "accepted 2012-05-03 16:02 ET, after the close: the next trading day", "AIG Q1 2012 10-Q", "the Q1 2012 statement of operations"),
    "AG74": ("0001193125-12-208391", "eightk", "EX-99.1__*", "2012-05-04", "accepted 2012-05-03 16:03 ET, after the close: the next trading day", "AIG Q1 2012 results release (8-K, exhibit 99.1)", "the Q1 2012 print"),
    "AG75": ("0001047469-12-005364", "eightk", "EX-99.1__*", "2012-05-04", "accepted 2012-05-04 12:04 ET, during the session", "AIG 8-K of 2012-05-04 (Item 8.01): the FY2011 10-K recast for the acquisition cost standard", "2007-2011 EPS and revenue under the new standard"),
    "AG76": ("0001193125-12-225240", "eightk", "8-K__*", "2012-05-10", "accepted 2012-05-10 15:25 ET, during the session", "AIG 8-K of 2012-05-10 (Item 8.01)", "the Treasury Department's sale of May 2012"),
    "AG77": ("0001047469-12-007690", "tenq", "10-Q__*", "2012-08-03", "accepted 2012-08-02 16:02 ET, after the close: the next trading day", "AIG Q2 2012 10-Q", "the Q2 2012 statement of operations"),
    "AG78": ("0001193125-12-331803", "eightk", "EX-99.1__*", "2012-08-03", "accepted 2012-08-02 16:03 ET, after the close: the next trading day", "AIG Q2 2012 results release (8-K, exhibit 99.1)", "the Q2 2012 print"),
    "AG79": ("0001193125-12-344306", "eightk", "8-K__*", "2012-08-09", "accepted 2012-08-08 17:07 ET, after the close: the next trading day", "AIG 8-K of 2012-08-08 (Item 8.01)", "the Treasury Department's sale of August 2012"),
    "AG80": ("0001193125-12-392620", "eightk", "8-K__*", "2012-09-17", "accepted 2012-09-14 16:32 ET, after the close: the next trading day", "AIG 8-K of 2012-09-14 (Item 8.01)", "the Treasury Department's sale of September 2012"),
    "AG81": ("0001047469-12-009952", "tenq", "10-Q__*", "2012-11-02", "accepted 2012-11-01 16:04 ET, after the close: the next trading day", "AIG Q3 2012 10-Q", "the Q3 2012 statement of operations"),
    "AG82": ("0001193125-12-446488", "eightk", "EX-99.1__*", "2012-11-02", "accepted 2012-11-01 16:03 ET, after the close: the next trading day", "AIG Q3 2012 results release (8-K, exhibit 99.1)", "the Q3 2012 print"),
    "AG83": ("0001193125-12-496126", "eightk", "8-K__*", "2012-12-10", "accepted 2012-12-10 08:03 ET, before the open", "AIG 8-K of 2012-12-10 (Items 1.01, 8.01)", "the agreement to sell 80.1% of ILFC"),
    "AG84": ("0001193125-12-502847", "eightk", "8-K__*", "2012-12-14", "accepted 2012-12-14 11:55 ET, during the session", "AIG 8-K of 2012-12-14 (Item 8.01)", "the Treasury Department's sale of December 2012"),
    "AG85": ("0001047469-13-001390", "tenk", "10-K__*", "2013-02-22", "accepted 2013-02-21 16:08 ET, after the close: the next trading day", "AIG FY2012 10-K", "2008-2012 EPS and revenue, the 2010-2012 diluted share counts, the business and the quarterly table"),
    "AG86": ("0001193125-13-069290", "eightk", "EX-99.1__*", "2013-02-22", "accepted 2013-02-21 16:06 ET, after the close: the next trading day", "AIG Q4 2012 results release (8-K, exhibit 99.1)", "the Q4 2012 print"),
    "AG87": ("0001193125-13-196027", "eightk", "EX-99.1__*", "2013-05-03", "accepted 2013-05-02 16:06 ET, after the close: the next trading day", "AIG Q1 2013 results release (8-K, exhibit 99.1)", "the Q1 2013 print"),
    "AG88": ("0001047469-13-005458", "tenq", "10-Q__*", "2013-05-03", "accepted 2013-05-02 16:12 ET, after the close: the next trading day", "AIG Q1 2013 10-Q", "the Q1 2013 statement of income"),
    "AG89": ("0001193125-13-315119", "eightk", "EX-99.1__*", "2013-08-02", "accepted 2013-08-01 16:22 ET, after the close: the next trading day", "AIG press release of 2013-08-01 (8-K, exhibit 99.1)", "the $0.10 dividend and the repurchase authorization"),
    "AG90": ("0001193125-13-315318", "eightk", "EX-99.1__*", "2013-08-02", "accepted 2013-08-01 17:24 ET, after the close: the next trading day", "AIG Q2 2013 results release (8-K, exhibit 99.1)", "the Q2 2013 print"),
    "AG91": ("0001047469-13-008075", "tenq", "10-Q__*", "2013-08-06", "accepted 2013-08-05 16:15 ET, after the close: the next trading day", "AIG Q2 2013 10-Q", "the Q2 2013 statement of income"),
    "AG92": ("0001047469-13-010141", "tenq", "10-Q__*", "2013-11-01", "accepted 2013-10-31 16:05 ET, after the close: the next trading day", "AIG Q3 2013 10-Q", "the Q3 2013 statement of income"),
    "AG93": ("0001193125-13-420837", "eightk", "EX-99.1__*", "2013-11-01", "accepted 2013-10-31 16:06 ET, after the close: the next trading day", "AIG Q3 2013 results release (8-K, exhibit 99.1)", "the Q3 2013 print"),
    "AG94": ("0001193125-13-473821", "eightk", "8-K__*", "2013-12-16", "accepted 2013-12-16 06:32 ET, before the open", "AIG 8-K of 2013-12-16 (Items 1.01, 8.01)", "the agreement to sell ILFC to AerCap"),
}
OLD_SRC = dict(g.SRC)
g.SRC = SRC            # gen_aig's Filing reader looks its files up here


class Filing(g.Filing):
    def __init__(self, root, sid, pat=None):
        old = SRC[sid]
        if pat:
            g.SRC = {sid: (*old[:2], pat, *old[3:])}
        super().__init__(root, sid)
        g.SRC = SRC

    def sent(self, start):
        """The one sentence of the filing that starts with `start` (to the next period before a space and a capital)."""
        i = self.flat.index(norm(start))
        m = re.compile(r"\.(?= [A-Z•(\d]| *$)").search(self.flat, i + len(start))
        return self.quote(self.flat[i:m.end()])

    def begins(self, start, n=2, after=0):
        """The first row at or after `after` that starts with `start` (any case) and has at least n numbers: (row, numbers)."""
        for ln in self.lines[after:]:
            if ln.lower().startswith(start.lower()) and "|" in ln:
                v = [x for x in (num(c) for c in re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]) if x is not None]
                if len(v) >= n:
                    return self.quote(ln), v
        raise AssertionError((self.sid, "row not found", start))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--facts-in", required=True, help="the 2008-2009 fact sheet")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "AIG.json"))
    a = ap.parse_args()
    base = json.load(open(a.facts_in, encoding="utf-8"))
    assert list(base["sources"]) == list(OLD_SRC) and len(base["prints"]) == 10 and len(base["history_vintages"]) == 3
    F = {sid: Filing(a.filings, sid) for sid in SRC}
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC), "source ids follow publication order"
    assert all("2010-01-01" <= pub(s) <= "2013-12-31" for s in SRC)
    sources = {sid: {"published": s[3], "filed": s[4], "title": s[5], "url": g.URL.format(nodash=s[0].replace("-", ""), acc=s[0]),
                     "supports": s[6]} for sid, s in SRC.items()}

    # ── the five-year tables of the four 10-Ks and the three recasts ──
    TABLES = {"AG43": 2009, "AG52": 2009, "AG57": 2009, "AG61": 2010, "AG70": 2011, "AG75": 2011, "AG85": 2012}
    T, ROWS, GROUPS = {}, {}, {}
    n5 = lambda ln: [0.0 if x is None else x for x in (num(c) for c in re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:])]
    for sid, y in TABLES.items():
        f, span, rows = F[sid], list(range(y, y - 5, -1)), []
        end = next(i for i, x in enumerate(f.lines) if x.startswith("Total revenues |") and len(n5(x)) == 5)
        s0 = max(i for i in range(end) if f.lines[i].startswith("Revenues"))
        assert any(re.search(rf"\| {y}(\(\w\))? \| {y - 1}", x) for x in f.lines[s0 - 3:s0]), (sid, "the table's years")
        t = {}

        def put(key, got):
            rows.append(f.quote(got[0]) if isinstance(got[0], str) else got[0])
            assert len(got[1]) == 5, (sid, key, got)
            t[key] = dict(zip(span, got[1]))

        comp = [(ln, n5(ln)) for ln in f.lines[s0 + 1:end]]
        assert all(len(v) == 5 for _, v in comp)
        tot = n5(f.lines[end])
        assert all(abs(sum(v[k] for _, v in comp) - tot[k]) <= 2 for k in range(5)), (sid, "revenue components")
        put("rev", (f.lines[end], tot))
        prem = [(ln, v) for ln, v in comp if ln.startswith(("Premiums and other considerations", "Premiums |", "Policy fees"))]
        assert len(prem) in (1, 2)
        for ln, _ in prem:
            rows.append(f.quote(ln))
        t["prem"] = {yy: sum(v[k] for _, v in prem) for k, yy in enumerate(span)}
        put("nii", next((ln, v) for ln, v in comp if ln.startswith("Net investment income")))
        ln = next(x for x in f.lines[end:] if re.match(r"Income \(loss\) from continuing operations before income tax", x))
        put("pre", (ln, n5(ln)))
        ln = next(x for x in f.lines[end:] if re.match(r"Income tax(es)? expense \(benefit\)", x))
        put("tax", (ln, n5(ln)))
        d0 = next(i for i in range(end, end + 60) if re.match(r"(Diluted:?|Basic and diluted)\s*$", f.lines[i]))
        ln = f.lines[d0 + 1]
        assert re.match(r"Income \(loss\) (from continuing operations|before cumulative effect of change in accounting principles) \|", ln), ln
        put("eps", (ln, n5(ln)))
        T[sid], ROWS[sid] = t, rows
        gl = []
        for ln, v in comp:
            f.quote(ln)
            name = re.sub(r" \((losses|loss)\)", "", ln.split("|")[0].strip()).replace("Premiums and other considerations", "Premiums")
            name = re.sub(r"Unrealized market valuation gains on (AIGFP|Capital Markets) super senior credit default swap portfolio", r"\1 super senior CDS marks", name)
            gl.append([name, round(v[0] / 1000, 3), r1(pct(v[1], v[0])) if min(v[:2]) > 0 else None])
        assert abs(sum(x[1] for x in gl) - tot[0] / 1000) < 0.004
        GROUPS[sid] = {"groups": gl, "group_rows": [ln for ln, _ in comp], "groups_basis": f"FY{y % 100:02d} total revenues by line (FY{y % 100:02d} growth)"}

    # ── full-year diluted shares, three years from each 10-K's statement (the recasts' from their exhibit 99.3) ──
    SH = {}
    for sid, y in TABLES.items():
        f = Filing(a.filings, sid, "EX-99.3__*") if sid in ("AG52", "AG57", "AG75") else F[sid]
        i = next(i for i, x in enumerate(f.lines) if x.startswith("Weighted average shares outstanding:"))
        row, v = f.begins("Diluted |", 3, i)
        assert len(v) == 3
        SH[sid] = {yy: (round(x / 1e6, 6), row) for yy, x in zip((y, y - 1, y - 2), v)}
    CR = {}           # the segment's full-year combined ratio, from the filing's own table
    for sid, y in TABLES.items():
        f = Filing(a.filings, sid, "EX-99.2__*") if sid in ("AG52", "AG57", "AG75") else F[sid]
        want = {"AG43": "108.0 | 101.9", "AG52": "108.0 | 102.2", "AG57": "108.0 | 102.2", "AG61": "116.8 | 108.0", "AG70": "109.0 | 116.8",
                "AG75": "108.8 | 116.8", "AG85": "108.6 | 108.8"}[sid]
        row, v = f.begins("Combined ratio | " + want)
        CR[sid] = v[0]

    b8 = base["history_vintages"][-1]          # the FY2008 10-K's vintage: 1999-2007 on the pre-split basis, by their own filings
    ORDER = list(TABLES)

    def vintage(sid, years, why, normalization, excluded, bvps, gi, extra=None):
        order = ORDER[:ORDER.index(sid) + 1]
        y = TABLES[sid]
        assert years == list(range(y - 9, y + 1))
        eps, es, rev, rs, sh, ss, sr = {}, {}, {}, {}, {}, {}, {}
        for yy in years:
            k = str(yy)
            s = next((s for s in reversed(order) if yy in T[s]["eps"]), None)
            if s:
                eps[k], es[k], rev[k], rs[k] = T[s]["eps"][yy], s, round(T[s]["rev"][yy] / 1000, 3), s
            else:
                eps[k], es[k], rev[k], rs[k] = b8["eps_normalized"][k], b8["eps_sources"][k], b8["revenue_usd_b"][k], b8["revenue_sources"][k]
            s = next((s for s in reversed(order) if yy in SH[s]), None)
            if s:
                sh[k], ss[k], sr[k] = SH[s][yy][0], s, SH[s][yy][1]
            else:
                sh[k], ss[k], sr[k] = b8["diluted_shares_m"][k], b8["shares_sources"][k], b8["shares_rows"][k]
        allpub = lambda s: pub(s) if s in SRC else OLD_SRC[s][3]
        assert set(excluded) == {k for k in eps if int(k) >= 2008 and k != "2012"}
        t, lbl = T[sid], f"FY{y % 100:02d}"
        v = {"published": pub(sid), "sources": [sid], "company": "American International Group, Inc.", "exchange": "NYSE", "fy_label": lbl,
             "eps_normalized": {k: e for k, e in eps.items() if k not in excluded}, "eps_sources": es, "eps_published": {k: allpub(s) for k, s in es.items()},
             "eps_excluded": excluded, "eps_first_excluded": {}, "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh,
             "shares_sources": ss, "shares_published": {k: allpub(s) for k, s in ss.items()}, "shares_rows": sr,
             "margin_signal_name": "Pre-tax margin change", "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2),
             "prev_fy_op_margin_note": f"{lbl} income (loss) from continuing operations before income taxes ${t['pre'][y]:,.0f}M / total revenues ${t['rev'][y]:,.0f}M ({SRC[sid][5]})",
             "prev_fy_combined_ratio": CR[sid], "gi_name": gi,
             "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])) if t["rev"][y - 1] > 0 else None,     # no rate over a negative base
             "prev_fy_npe_growth": r1(pct(t["prem"][y - 1], t["prem"][y])),
             "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": f"{lbl} income taxes ${t['tax'][y]:,.0f}M on pre-tax ${t['pre'][y]:,.0f}M, as published",
             "pe_window_start": None, "fiscal_year": "years ended December 31", "dividend_annual": 0.0, "rows": ROWS[sid],
             "business_line": BL[sid], "kind": "DURABLE", "why": why, "normalization": normalization, "book_value_ps": bvps, **GROUPS[sid]}
        v["prev_fy_pretax_margin"], v["prev_fy_pretax_margin_note"] = v["prev_fy_op_margin"], v["prev_fy_op_margin_note"]
        v.update(extra or {})
        return v

    # ── the 10-Ks' words ──
    q9, q10, q11, q12 = F["AG43"], F["AG61"], F["AG70"], F["AG85"]
    for q in (q9, q10, q11, q12):                 # CLOUD (live from 2012-10-30): no 10-K of the range contains the word
        assert not re.search(r"\bcloud", q.flat, re.I), q.sid
    air = "The airline industry is sensitive to changes in economic conditions and is cyclical and highly competitive."
    for q in (q9, q10, q11):
        q.quote(air)
    assert "The airline industry is sensitive" not in q12.flat
    cyc = lambda fy: f"the FY{fy} 10-K calls the airline industry of its aircraft lessor cyclical ('{air}'), never AIG or its insurance business, so DURABLE (label only)"
    act9 = q9.quote("is a holding company which, through its subsidiaries, is engaged primarily in a broad range of insurance and insurance-related activities in the United States and abroad.")
    rk9 = q9.quote("AIG has been significantly and adversely affected by the market turmoil in late 2008 and early 2009, and, despite the recovery in the markets in mid and late 2009, is subject to significant risks, as discussed below.")
    go9 = q9.sent("After consideration, management believes that it will have adequate liquidity to finance")
    why9 = f"AIG '{act9}' (FY2009 10-K, Item 1); '{rk9}' (Item 1A); '{go9}' (Item 7); {cyc(2009)}"
    lead = "leading international insurance organization serving customers in more than 130 countries."
    rk10 = q10.quote("We were significantly and adversely affected by the market turmoil in late 2008 and early 2009 and, despite the recovery in the markets in mid-2009 through 2010 and our recapitalization activities, are subject to significant risks, as discussed below.")
    why10 = f"AIG is 'a {q10.quote(lead)}' (FY2010 10-K, Item 1); '{rk10}' (Item 1A); {cyc(2010)}"
    rk11 = q11.sent("In addition, we continued to experience a challenging business environment, as well as volatile market conditions, throughout 2011.")
    why11 = f"AIG is 'a {q11.quote(lead)}' (FY2011 10-K, Item 1); '{rk11}' (Item 1A); {cyc(2011)}"
    ws12 = q12.sent("Prior to the fourth quarter of 2012, we also presented Aircraft Leasing as a reportable")
    why12 = (f"AIG is 'a {q12.quote(lead)}' (FY2012 10-K, Note 1); '{ws12}' (Note 3); the 10-K never calls AIG or its insurance business cyclical, so DURABLE "
             "(label only)")
    BL9 = "insurance and financial services: General Insurance, Domestic and Foreign Life Insurance & Retirement Services, and Financial Services"
    BLR = "insurance and financial services: Chartis (property and casualty), SunAmerica (life and retirement) and Financial Services"
    BL = {"AG43": BL9, "AG52": BL9, "AG57": BL9, "AG61": BLR,
          "AG70": "insurance: Chartis (property and casualty), SunAmerica Financial Group (life and retirement) and Aircraft Leasing",
          "AG75": "insurance: Chartis (property and casualty), SunAmerica Financial Group (life and retirement) and Aircraft Leasing",
          "AG85": "insurance: AIG Property Casualty and AIG Life and Retirement"}
    q9.quote("General Insurance, Domestic Life Insurance & Retirement Services, Foreign Life Insurance & Retirement Services, and Financial Services.")
    for sid in ("AG52", "AG57"):                  # both recasts keep the 10-K's four segments
        assert "four reportable segments: General Insurance," in Filing(a.filings, sid, "EX-99.3__*").flat
    cloud = lambda fy: f"the FY{fy} 10-K does not contain the word cloud"

    # ── EPS: the readings ──
    m2 = lambda x: f"${x:,.2f}" if x >= 0 else f"$({-x:,.2f})"
    base_n = lambda sid, scope: ("diluted EPS from continuing operations before the cumulative effect of accounting changes, GAAP, each year from the latest filing "
                                 f"that reports it ({scope}; the years before 2005 as earlier 10-Ks report them, before any of these businesses was discontinued)")
    keep7 = lambda sid: (f"FY07 is kept at {m2(T[sid]['eps'][2007])}: the $11.5 billion unrealized market valuation loss on the super senior credit default swap "
                         "portfolio is a mark on positions held, reported in both the third and the fourth quarter and inside the company's own adjusted net income of that year")
    adjn = "the company's 'adjusted net income' also removes realized capital gains and losses and hedging effects, which recur, so it is not used"
    opn = "the company's 'after-tax operating income' also removes realized capital gains and losses and hedging effects, which recur, so it is not used"
    loss = lambda sid, yy: f"a loss, {m2(T[sid]['eps'][yy])} a share from continuing operations, and a loss on the company's adjusted figure too"
    F["AG44"].quote("Adjusted net loss | (4,983) | (51,664) | (46.40) | (395.28)")
    F["AG62"].quote("After-tax operating income (loss) attributable to AIG | (898) | (781) | (6.57) | (15.30)")
    # FY2010: income from continuing operations attributable to AIG, and the gain on sales after tax (the Q4 2010 release)
    f = F["AG62"]
    f.quote("Net gain (loss) on sale of divested businesses (2) | 13,527 | (1,263)")
    f.quote("Net Income (Loss) from Continuing Operations | 9,673 | (8,086) | — | 12,077 | (12,818) | —")
    f.quote("Total Income (Loss) from Continuing Operations Attributable to Noncontrolling Interests: | 515 | (165) | — | 2,173 | (1,436) | —")
    f.quote("(2) Primarily represents gain from shares sold in the initial public offering of AIA.")
    c10 = 12077 - 2173
    assert 13527 > c10 - 13527 and 13527 - 1517 + 332 - 2255 > c10 - (13527 - 1517 + 332 - 2255), "FY2010 meets the mirror test, alone and net of the listed charges"
    q10.quote("Net (gain) loss on sale of divested businesses and properties(a) | (17,767) | 1,271 | - | - | -")
    ex10 = lambda sid: (f"{m2(T[sid]['eps'][2010])} a share from continuing operations with the $13.5 billion after-tax gain on sales of businesses, mostly the AIA "
                        "public offering, in it, more than the year's income without it (a loss): a year distorted by a one-off benefit")
    # FY2011: the deferred tax valuation allowance release in continuing operations (the 10-K's and the recasts' tables)
    rel11 = {"AG70": 16561, "AG75": 18307, "AG85": 18307}
    F["AG70"].quote("Adjustment to federal and foreign deferred tax valuation allowance | (16,561) | 1,486 | 3,137 | 20,121 | 212")
    F["AG75"].quote("Adjustment to federal and foreign deferred tax valuation allowance | (18,307) | 1,361 | 2,986 | 22,172 | 212")
    F["AG85"].quote("Adjustment to federal and foreign deferred tax valuation allowance | (1,907) | (18,307) | 1,361 | 2,986 | 22,172")
    c11 = {}
    for sid, (rx, nci) in {"AG70": ("Income (loss) from continuing operations | 16,971", 689), "AG75": ("Income (loss) from continuing operations | 18,863", 688),
                           "AG85": ("Income (loss) from continuing operations | 7,752 | 19,540", 688)}.items():
        row, v = F[sid].begins(rx, 5)
        c11[sid] = (v[1] if sid == "AG85" else v[0]) - nci
        assert rel11[sid] > c11[sid] - rel11[sid], (sid, "FY2011 meets the mirror test")
        # ... and net of the year's largest listed charge, the $2,908 million pre-tax loss on extinguishment of debt
        assert rel11[sid] - 2908 > c11[sid] - (rel11[sid] - 2908), (sid, "net of the debt charge too")
    F["AG71"].quote("Total Net Income from Continuing Operations Attributable to Noncontrolling interests | 123 | 515 | (76.1) | 689 | 2,173 | (68.3)")
    F["AG86"].quote("Total net income from continuing operations attributable to noncontrolling interests | 9 | 122 | (92.6) | 262 | 688 | (61.9)")
    ex11 = lambda sid: (f"{m2(T[sid]['eps'][2011])} a share from continuing operations with the ${rel11[sid] / 1000:.1f} billion deferred tax valuation allowance release in it, "
                        + ("more than all of the year's income: a year distorted by a one-off benefit" if c11[sid] < rel11[sid] else "nearly all of the year's income: a year distorted by a one-off benefit"))
    # FY2012: the release is $1,911 million of $7,490 million of income from continuing operations attributable to AIG: kept
    F["AG86"].quote("Deferred income tax valuation allowance release | (116) | (19,252) | 99.4 | (1,911) | (18,307) | (89.6)")
    F["AG86"].quote("Income from continuing operations | 383 | 21,508 | (98.2) | 7,752 | 19,540 | (60.3)")
    assert 1911 < (7752 - 262) - 1911 and T["AG85"]["eps"][2012] == 4.44
    keep12 = "FY12 is kept at $4.44: its $1.9 billion valuation allowance release is about a quarter of its $7.5 billion of income from continuing operations"

    rng = lambda y: list(range(y - 9, y + 1))
    sc = {"AG43": "2005-2009 with Nan Shan in discontinued operations, the FY2009 10-K", "AG52": "2005-2009 with ALICO and Nan Shan in discontinued operations, the 8-K of 2010-08-06",
          "AG57": "2005-2009 with ALICO, AGF, AIG Star, AIG Edison and Nan Shan in discontinued operations, the 8-K of 2010-11-05",
          "AG61": "2006-2010 from the FY2010 10-K and 2005 from the 8-K of 2010-11-05", "AG70": "2007-2011 from the FY2011 10-K, 2006 from the FY2010 10-K and 2005 from the 8-K of 2010-11-05",
          "AG75": "2007-2011 under the acquisition cost standard adopted on January 1, 2012, the 8-K of 2012-05-04; 2006 from the FY2010 10-K and 2005 from the 8-K of 2010-11-05, under the old one",
          "AG85": "2008-2012 with International Lease Finance Corporation in discontinued operations, the FY2012 10-K; 2007 from the 8-K of 2012-05-04, 2006 from the FY2010 10-K and 2005 from the 8-K of 2010-11-05"}
    N = lambda sid, *x: "; ".join([base_n(sid, sc[sid]), *x])
    vs = [vintage("AG43", rng(2009), why9, N("AG43", adjn, keep7("AG43")), {"2008": loss("AG43", 2008), "2009": loss("AG43", 2009)}, 516.94, "General Insurance"),
          vintage("AG52", rng(2009), why9, N("AG52", adjn, keep7("AG52")), {"2008": loss("AG52", 2008), "2009": loss("AG52", 2009)}, 516.94, "General Insurance"),
          vintage("AG57", rng(2009), why9, N("AG57", adjn, keep7("AG57")), {"2008": loss("AG57", 2008), "2009": loss("AG57", 2009)}, 516.94, "General Insurance"),
          vintage("AG61", rng(2010), why10, N("AG61", opn, keep7("AG61")), {"2008": loss("AG61", 2008), "2009": loss("AG61", 2009), "2010": ex10("AG61")}, 607.41, "Chartis"),
          vintage("AG70", rng(2011), why11, N("AG70", opn, keep7("AG70")),
                  {"2008": loss("AG70", 2008), "2009": loss("AG70", 2009), "2010": ex10("AG70"), "2011": ex11("AG70")}, 55.33, "Chartis", {"cloud_note": cloud(2011)}),
          vintage("AG75", rng(2011), why11, N("AG75", opn, keep7("AG75")),
                  {"2008": loss("AG75", 2008), "2009": loss("AG75", 2009), "2010": ex10("AG75"), "2011": ex11("AG75")}, 55.33, "Chartis", {"cloud_note": cloud(2011)}),
          vintage("AG85", rng(2012), why12, N("AG85", opn, keep7("AG75"), keep12),
                  {"2008": loss("AG85", 2008), "2009": loss("AG85", 2009), "2010": ex10("AG85"), "2011": ex11("AG85")}, 66.38, "AIG Property Casualty", {"cloud_note": cloud(2012)})]

    # ── the prints ──
    prints, ST = [], {}
    MARKS = "realized capital gains and losses and the fair value marks"
    sg = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    pc = lambda x: "no value over a negative base" if x is None else f"{x:+.1f}%"

    def statement(sid, n):
        """The quarter's (and the year to date's) consolidated lines of a 10-Q: premiums with policy fees, investment income, revenues,
        pre-tax income, diluted EPS from continuing operations and diluted shares: key -> (rows, numbers)."""
        f = F[sid]
        e = next(i for i, x in enumerate(f.lines) if x.startswith("Total revenues |") and len(n5(x)) == n)
        s0 = max(i for i in range(e) if f.lines[i].startswith("Revenues"))
        assert e - s0 < 16
        rn = lambda ln: (f.quote(ln), n5(ln))
        pr = [rn(ln) for ln in f.lines[s0:e] if ln.startswith(("Premiums and other considerations |", "Premiums |", "Policy fees |"))]
        nii = rn(next(ln for ln in f.lines[s0:e] if ln.startswith("Net investment income |")))
        j = next(i for i in range(e, e + 30) if re.match(r"(Income|Loss)( \(loss\))? from continuing operations before income tax", f.lines[i]))
        pre = rn(f.lines[j] if "|" in f.lines[j] else f.lines[j + 1])
        d = next(i for i in range(j, j + 40) if re.match(r"(Diluted|Basic and diluted):", f.lines[i]))
        eps = rn(f.lines[d + 1])
        assert "from continuing operations" in eps[0]
        w = next(i for i in range(d, d + 8) if f.lines[i].startswith("Weighted average shares outstanding"))
        shs = rn(f.lines[w + 2])
        assert shs[0].startswith("Diluted")
        out = {"npe": ([x[0] for x in pr], [sum(x[1][k] for x in pr) for k in range(n)]), "nii": ([nii[0]], nii[1]), "rev": rn(f.lines[e]),
               "pre": pre, "eps": eps, "shs": shs}
        assert all(len(v[1]) == n for v in out.values()), (sid, out)
        out["rev"] = ([out["rev"][0]], out["rev"][1])
        return out

    def add(q, y, rel, fil, adj, gi, next_print, note="", proforma=False, published=None, filed=None, lines=None):
        fr = F[rel]
        h = {k: fr.begins(lab) for k, lab in (("npw", "Net premiums written |"), ("npe", "Net premiums earned |"), ("cr", "Combined ratio |"))}
        bv = fr.begins("Book value per")
        ar = fr.begins(adj)
        op = ar[1][2:4] if len(ar[1]) >= 4 and abs(ar[1][0]) > 100 else ar[1][:2]
        rows = {"release": [h[k][0] for k in ("npw", "npe", "cr")] + [bv[0], ar[0]]}
        ytd = None
        if q < 4:
            st = statement(fil, 2 if q == 1 else 4)
            ST[(y, q)] = st
            v = {k: st[k][1][:2] for k in ("npe", "nii", "rev", "pre", "eps", "shs")}
            rows["statement"] = [x for k in ("npe", "nii", "rev") for x in st[k][0]] + [st[k][0] for k in ("pre", "eps", "shs")]
            basis = "the 10-Q's statement of income"
        else:
            f, t = F[fil], T[fil]
            j = next(i for i, x in enumerate(f.lines) if re.match(r"\d+\. quarterly financial information \(unaudited\)", x, re.I) and
                     any(z.startswith("Total revenues |") for z in f.lines[i:i + 12]))
            rr, pr_ = f.begins("Total revenues |", 8, j), f.begins("Income (loss) from continuing operations before income tax", 8, j)
            d = next(i for i in range(j, j + 40) if re.match(r"(Diluted|Basic and diluted):?\s*$", f.lines[i]))
            er = f.begins("Income (loss) from continuing operations |", 8, d)
            sr = f.begins("Diluted |", 8, d + 2)
            v = {"rev": rr[1][6:], "pre": pr_[1][6:], "eps": er[1][6:], "shs": sr[1][6:]}
            assert all(len(x) == 2 for x in v.values())
            rows["statement"] = [rr[0], pr_[0], er[0], sr[0]]
            if lines:                              # the release's insurance lines (the year less nine months would mix two scopes)
                got = {k: [fr.quote(x) for x in ls] for k, ls in lines.items()}
                for k, ls in got.items():
                    z = [[num(c) for c in x.split("|")[1:3]] for x in ls]
                    v[k] = [sum(p[0] for p in z), sum(p[1] for p in z)]
                rows["statement"] += [x for ls in got.values() for x in ls]
                basis = ("the 10-K's quarterly table; premiums and investment income are the sum of the release's General Insurance, Domestic Life and Foreign "
                         "Life lines, because the nine months reported before still hold Nan Shan")
            else:
                st = ST[(y, 3)]
                for k, tk in (("npe", "prem"), ("nii", "nii")):
                    v[k] = [t[tk][y] - st[k][1][2], t[tk][y - 1] - st[k][1][3]]
                rows["statement"] += [x for k in ("npe", "nii") for x in st[k][0]]
                basis = "the 10-K: revenues and pre-tax income from its quarterly table, premiums and investment income the year less the nine months"
        raw = {"revenue_m": v["rev"][0], "revenue_prior_m": v["rev"][1], "revenue_prev_q_m": (prints or base["prints"])[-1]["raw"]["revenue_m"],
               "npe_m": v["npe"][0], "npe_prior_m": v["npe"][1], "nii_m": v["nii"][0], "nii_prior_m": v["nii"][1], "pretax_m": v["pre"][0],
               "pretax_prior_m": v["pre"][1], "gi_npw_m": h["npw"][1][0], "gi_npw_prior_m": h["npw"][1][1], "gi_npe_m": h["npe"][1][0],
               "gi_npe_prior_m": h["npe"][1][1], "cr": h["cr"][1][0], "cr_prior": h["cr"][1][1], "bvps": bv[1][0], "bvps_prior": bv[1][1]}
        if raw["revenue_prior_m"] <= 0:
            raw["ytd_revenue_m"], raw["ytd_revenue_prior_m"] = T[fil]["rev"][y], T[fil]["rev"][y - 1]
            ytd = r1(pct(raw["ytd_revenue_prior_m"], raw["ytd_revenue_m"]))
        d = derived(raw)
        shares = round(v["shs"][0] / 1e6, 3)
        pf = ""
        if proforma:
            p_ = fr.begins("Pro forma book value per")
            rows["release"].append(p_[0])
            pf = f"; pro forma for the government's equity investments {m2(p_[1][0])} vs {m2(p_[1][1])}" if y < 2011 else f"; pro forma for the January 2011 recapitalization {m2(p_[1][0])} vs {m2(p_[1][1])}"
        p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": published or pub(rel), "source": rel, "extra_sources": [fil], "release": SRC[rel][3],
             "release_time": filed or SRC[rel][4], "raw": raw, **d, **({"ytd_sales_pct": ytd} if ytd is not None else {}), "bvps_now": raw["bvps"],
             "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "op_eps_q": op[0], "op_eps_q_prior": op[1], "diluted_shares_m": shares,
             "next_print": next_print,
             "sales_note": f"total revenues {sg(raw['revenue_m'])} vs {sg(raw['revenue_prior_m'])} a year earlier ({pc(d['sales_pct'])}; {basis}), {MARKS} in"
                           + (f"; the year's {sg(raw['ytd_revenue_m'])} vs {sg(raw['ytd_revenue_prior_m'])} ({ytd:+.1f}%) stands in for the growth rate" if ytd is not None else ""),
             "npe_note": f"premiums and policy fees {sg(raw['npe_m'])} ({pc(d['npe_pct'])}), net investment income {sg(raw['nii_m'])} ({pc(d['nii_pct'])}); {gi} net premiums written {sg(raw['gi_npw_m'])} ({pc(d['npw_pct'])}), combined ratio {raw['cr']:.1f} vs {raw['cr_prior']:.1f}",
             "eps_note": f"quarter EPS from continuing operations {m2(v['eps'][0])} vs {m2(v['eps'][1])} (diluted); the company's {'adjusted' if (y, q) < (2010, 4) else 'after-tax operating'} figure {m2(op[0])} vs {m2(op[1])}; pre-tax income (loss) from continuing operations {sg(raw['pretax_m'])} vs {sg(raw['pretax_prior_m'])}",
             "shares_note": f"{shares:,.1f}M average diluted shares in the quarter; book value per share {m2(raw['bvps'])} vs {m2(raw['bvps_prior'])} a year earlier{pf}",
             "gi_name": gi, "rows": rows, "note": "each year-ago figure is this report's own column, with the same businesses in discontinued operations; the quarter before is as its own report printed it"
                                                  + (f"; {note}" if note else "")}
        prints.append(p)

    GI, CH, PC = "General Insurance", "Chartis", "AIG Property Casualty"
    R = lambda s: s                                                       # the row's start, any case
    add(4, 2009, "AG44", "AG43", R("Adjusted net loss | (7,211) | (38,498) | (53.23)"), GI, "Q1 2010 earnings (May)", proforma=True,
        lines={"npe": ["Net Premiums Earned | 8,030 | 8,663 | (7.3 | )% | 32,274 | 36,499 | (11.6)", "Premiums and Other Considerations | 1,279 | 1,673 | (23.6 | )% | 5,327 | 7,644 | (30.3 | )%",
                       "Premiums and Other Considerations | 6,201 | 6,332 | (2.1) | 22,774 | 24,710 | (7.8)"],
               "nii": ["Net Investment Income | 856 | 117 | — | 3,295 | 2,606 | 26.4", "Net Investment Income | 2,663 | 1,490 | 78.7 | 9,553 | 9,134 | 4.6",
                       "Net Investment Income | 2,659 | (3,553) | — | 11,502 | 157 | —"]},
        note="the year-ago quarter's total revenues and insurance investment income were negative, so a growth rate and a margin over them have no value (a ratio needs a positive base) and score BASE")
    add(1, 2010, "AG48", "AG47", "Adjusted net income (loss) attributable to AIG | 809 | (2,086) | 1.21", CH, "Q2 2010 earnings (August)", proforma=True)
    add(2, 2010, "AG51", "AG50", "Adjusted net income attributable to AIG | 1,337 | 1,143 | 1.99", CH, "Q3 2010 earnings (November)", proforma=True)
    add(3, 2010, "AG56", "AG55", "Adjusted net income (loss) attributable to AIG | (200) | 1,623 | (1.47)", CH, "Q4 2010 earnings (late February)", proforma=True)
    add(4, 2010, "AG62", "AG61", "Adjusted Net Loss Attributable to AIG Common Shareholders", CH, "Q1 2011 earnings (May)", proforma=True)
    OPC = "After-Tax Operating Income Attributable to AIG Common Shareholders |"
    OPL = "After-Tax Operating Income (Loss) Attributable to AIG Common Shareholders |"
    conv = "the year-ago book value per share counts the preferred stock exchanged for common stock in January 2011 over the shares outstanding before the exchange"
    add(1, 2011, "AG64", "AG63", OPC, CH, "Q2 2011 earnings (August)", proforma=True, note=conv)
    add(2, 2011, "AG67", "AG66", OPC, CH, "Q3 2011 earnings (November)", proforma=True, note=conv)
    add(3, 2011, "AG69", "AG68", OPL, CH, "Q4 2011 earnings (late February)", note=conv)
    F["AG71"].quote("Book Value Per Common Share on AIG Shareholders’ Equity (b) | 55.33 | 46.80 | 18.2%")
    assert T["AG61"]["eps"][2010] == 14.75 and prints[4]["bvps_now"] == 607.41
    add(4, 2011, "AG71", "AG70", OPL, CH, "Q1 2012 earnings (May)",
        note="the release's year-ago book value per share, $46.80, is the figure pro forma for the January 2011 recapitalization")
    add(1, 2012, "AG74", "AG73", OPC, CH, "Q2 2012 earnings (August)")
    add(2, 2012, "AG78", "AG77", OPC, CH, "Q3 2012 earnings (November)")
    add(3, 2012, "AG82", "AG81", OPL, PC, "Q4 2012 earnings (late February)")
    add(4, 2012, "AG86", "AG85", "After-tax operating income attributable to AIG | 0.20", PC, "Q1 2013 earnings (May)")
    add(1, 2013, "AG87", "AG88", "After - tax operating income attributable to AIG | 1.34", PC, "Q2 2013 earnings (August)")
    add(2, 2013, "AG90", "AG91", "After - tax operating income attributable to AIG | 1.12", PC, "Q3 2013 earnings (around the start of November)", published=pub("AG91"),
        filed="release " + SRC["AG90"][4] + "; its 10-Q, the first filing with the quarter's consolidated revenues, " + SRC["AG91"][4],
        note="the release of 2013-08-01 prints no consolidated revenues, so the quarter counts from its 10-Q")
    add(3, 2013, "AG93", "AG92", "After-tax operating income attributable to AIG per diluted share", PC, "Q4 2013 earnings (February)")
    assert not re.search(r"\nTotal revenues \|[^\n]*17,315", "\n".join(F["AG90"].lines)), "the Q2 2013 release has no consolidated revenues"

    # ── dividend and capital ──
    x = F["AG89"]
    x.quote("The dividend is payable on Thursday, September 26, 2013, to stockholders of record at the close of business on Thursday, September 12, 2013.")
    dividends = [{"published": pub("AG89"), "quarterly": 0.10, "source": "AG89",
                  "note": "$0.40 a year, $0.10 a quarter ('" + x.quote("Declared a quarterly dividend of $0.10 per share on AIG common stock, par value $2.50 per share") + "')"}]
    F["AG92"], F["AG93"]
    C = lambda sid, text, *qs: {"published": pub(sid), "source": sid, "text": text.format(*["'" + F[sid].quote(q) + "'" for q in qs])}
    capital = [
        C("AG45", "an agreement of March 1, 2010 to sell AIA to Prudential plc {0}", "for $35.5 billion, including $25 billion in cash"),
        C("AG46", "an agreement of March 7, 2010 to sell ALICO to MetLife {0}", "for approximately $15.5 billion, including $6.8 billion in cash and the remainder in equity securities of MetLife"),
        C("AG49", "the agreement to sell AIA to Prudential plc ended on June 2, 2010 ({0}); the ALICO sale to MetLife is pending", "to terminate the agreement entered into by those parties on March 1, 2010"),
        C("AG53", "an agreement in principle with the Treasury Department, the Federal Reserve Bank of New York and the AIG Credit Facility Trust {0}", "for a series of integrated transactions (the “Recapitalization”) to recapitalize AIG, including the repayment of all amounts owed under the Credit Agreement"),
        C("AG54", "on October 29, 2010 AIG {0}; the ALICO sale closed on November 1, 2010", "completed an initial public offering of 8.08 billion ordinary shares of AIA Group Limited (AIA) for aggregate gross proceeds of approximately $20.51 billion"),
        C("AG58", "the Master Transaction Agreement of December 8, 2010 {0}", "regarding a series of integrated transactions (the “Recapitalization”) to recapitalize AIG, including the repayment of all amounts owing under the Credit Agreement"),
        C("AG59", "warrants declared as a dividend, conditional on the recapitalization: each holder of record on January 13, 2011 is to receive {0} warrants, each {1}",
          "a number of Warrants equal to the number of shares held of record multiplied by 0.533933", "the right to purchase one share of AIG Common Stock at an initial exercise price of $45.00 per share"),
        C("AG60", "the recapitalization closed on January 14, 2011: {0}; {1}", "AIG issued 1,655,037,962 shares of AIG Common Stock", "the Treasury Department now holds approximately 92 percent of the outstanding shares of AIG Common Stock"),
        C("AG65", "on May 27, 2011 AIG and the Treasury Department {0}: 100,000,000 shares sold by AIG and 200,000,000 by the Treasury Department",
          "closed the sale of 300,000,000 shares of AIG common stock, par value $2.50 per share (“AIG Common Stock”), at an initial public offering price of $29.00 per share"),
        C("AG72", "on March 13, 2012 the Treasury Department sold {0} at $29.00; {1}", "206,896,552 shares of common stock", "AIG purchased 103,448,276 shares of AIG Common Stock in the Offering"),
        C("AG76", "on May 10, 2012 the Treasury Department sold {0} at $30.50; {1}", "188,524,589 shares of common stock", "AIG purchased 65,573,770 shares of AIG Common Stock in the Offering"),
        C("AG79", "on August 8, 2012 the Treasury Department sold {0} at $30.50; {1}", "188,524,590 shares of common stock", "AIG purchased 98,360,656 shares of AIG Common Stock in the Offering"),
        C("AG80", "on September 14, 2012 the Treasury Department sold {0} at $32.50; {1}", "636,923,075 shares of common stock", "AIG purchased 153,846,153 shares of AIG Common Stock in the Offering"),
        C("AG83", "an agreement of December 9, 2012 {0} by a buyer group's company", "for the sale of 80.1% of the common stock of International Lease Finance Corporation (“ILFC”)").copy(),
        C("AG84", "on December 14, 2012 the Treasury Department sold {0} at $32.50", "234,169,156 shares of common stock"),
        C("AG86", "the Treasury Department's December 2012 offering of its remaining shares, {0}", "marking the full repayment of America’s financial support of AIG"),
        C("AG89", "the Board on August 1, 2013 {0}", "Authorized the repurchase of shares of AIG Common Stock with an aggregate purchase price of up to $1.0 billion"),
        C("AG94", "an agreement of December 16, 2013 with AerCap {0}", "for the sale of 100% of the common stock of International Lease Finance Corporation (“ILFC”) by Seller to Purchaser for $3.0 billion in cash"),
    ]
    capital[13]["text"] = capital[13]["text"].replace(" by a buyer group's company", " to Jumbo Acquisition Limited")
    F["AG83"].quote("Jumbo Acquisition Limited")

    # ── recorded, not encoded ──
    f = F["AG59"]
    warrants = {"source": "AG59", "published": pub("AG59"), "ratio": 0.533933, "exercise_price": 45.0,
                "quote": f.quote("each holder of record of AIG Common Stock as of the Record Date will receive a number of Warrants equal to the number of shares held of record multiplied by 0.533933 (expected to be approximately 75 million Warrants in the aggregate)."),
                "ex_date": f.quote("the ex-dividend date (expected to be January 20, 2011)"),
                "use": "a distribution of warrants, not a dividend rate: 'capital' text only; the price series stays as traded, the fall of that day in it"}
    f = F["AG63"]
    goals = {"source": "AG63", "published": pub("AG63"),
             "quotes": [f.quote("to increase its ROE to 10 percent or more by the year ended December 31, 2015, from its 6.2 percent normalized ROE as of and for the year ended December 31, 2010; and"),
                        f.quote("to achieve average annual percentage growth of its EPS in the mid-teens through the year ended December 31, 2015, from normalized EPS of $2.62 for the year ended December 31, 2010.")],
             "use": "goals to 2015 on a non-GAAP basis, no guide of the next year: not encoded"}
    for r_ in ("Prior year loss reserve development | (2,364)", "Real estate impairments | (393)", "Net realized capital gains (losses), net of SunAmerica DAC offset | (915)",
               "Outstanding shares of AIG common stock as of January 14, 2011 | 1,795,501,842", "Normalized EPS | 2.62"):
        f.quote(r_)
    goals["normalized_2010"] = ("the $2.62 also removes reserve development, realized gains and losses and real estate impairments, which recur, and divides by the shares outstanding after "
                                "the recapitalization: display only, like every adjusted figure here")

    out = json.loads(json.dumps(base))
    out["sources"].update(sources)
    out["history_vintages"] += vs
    out["prints"] += prints
    out["dividends"] += dividends
    out["capital"] += capital
    out["warrant_dividend"], out["long_term_goals"] = warrants, goals
    # every earlier fact is unchanged
    for k, v in base.items():
        if isinstance(v, list):
            assert out[k][:len(v)] == v, k
        elif k == "sources":
            assert list(out[k].items())[:len(v)] == list(v.items())
        else:
            assert out[k] == v, k
    for k in ("history_vintages", "prints", "dividends", "capital"):
        d = [x["published"] for x in out[k]]
        assert d == sorted(d), (k, d)
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(CHECK, open(os.path.join(a.filings, "checklist_aig_2010.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: +{len(vs)} vintages, +{len(prints)} prints, +{len(capital)} capital notes, +{len(sources)} sources; {sum(map(len, CHECK.values()))} strings to verify")


if __name__ == "__main__":
    main()
