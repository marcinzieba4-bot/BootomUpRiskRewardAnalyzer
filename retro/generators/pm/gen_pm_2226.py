#!/usr/bin/env python3
"""Extend retro/facts/PM.json (Philip Morris International Inc., CIK 1413329, NYSE: PM) with 2022-2026 from the company's own filings.

The 2008-2021 sheet (gen_pm.py, gen_pm_1013.py, gen_pm_1417.py, gen_pm_1821.py) is the base: every earlier source, vintage, print,
guide, dividend, program, theme reading and the rule-T block are asserted unchanged, and this script only appends (retro/README.md,
"PM 2022-2026"). As in the earlier generators, every figure is read from its own labelled row under an anchored heading (the row string
goes on the verbatim checklist), every rate, margin and one-off test is computed here, never typed, every identity a statement carries
is asserted, and every quoted sentence is asserted word for word in its own filing. Only filings accepted on or before 2026-11-27 are
read. Read: the twenty earnings releases from Q4 2021 to Q3 2026 (exhibit 99.1, and from Q1 2023 the schedules of exhibit 99.2: each
statement of earnings, the net revenues currency schedule, the shipment volume table, the EPS schedule's share counts, the Q4 releases'
adjusted-EPS reconciliation of the year and the full-year forecast with its assumptions), the FY2021-FY2025 10-Ks (Item 6 reserved:
the statements of earnings and cash flows, the EPS note; the business words, risk factor headings and the words the live themes name),
and every other 8-K of the range by its item text and exhibits (EPS forecast revisions, reaffirmations, the dividend declarations, the
repurchase program's suspension, the rest add nothing).

The layouts of the range, each read by its own anchors:
  - Q4 2021 to Q4 2022: the 2018-2021 layout (exhibit 99.1; revenues including excise taxes and net revenues; the cigarettes' 'Total
    PMI' row of 'PMI Shipment Volume by Region');
  - Q1 2023 to Q4 2024: the schedules move to exhibit 99.2 (Q1 2023 still with revenues including excise taxes; from Q2 2023 the
    statement opens with 'Net Revenues', net of excise taxes, and no excise row: the raw excise figure is 0 and the note says so); the
    cigarettes' row of the 'Consolidated Shipment Volume' table;
  - Q1 2025 on: the 'HTU & Cigarettes Shipments' table of the operating review prints the quarter's cigarettes with its change only,
    so the year-ago quarter is the year-ago release's own figure, asserted against the stated change (the LYB Q3 2026 encoding).

    python3 retro/tools/edgar.py index 1413329 DIR
    python3 retro/tools/edgar.py fetch 1413329 DIR --from 2022-01-01 --to 2026-12-03 --forms 8-K 8-K/A 10-K
    python3 -I retro/generators/pm/gen_pm_2226.py --filings DIR                         # appends to retro/facts/PM.json
    python3 -I retro/generators/pm/gen_pm_2226.py --filings DIR --check                 # compares with the committed sheet instead
    python3 -I retro/tools/verbatim.py DIR/checklist_pm_2226.json

This is PM's last range.
"""
import argparse
import copy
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
_ap.add_argument("--check", action="store_true", help="compare with the committed sheet instead of writing it")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

OUT = os.path.join(REPO, "retro", "facts", "PM.json")
START, CUT = "2022-01-01", "2026-11-27"
ET = ZoneInfo("America/New_York")
CIK = 1413329
with open(OUT, encoding="utf-8") as fh:
    COMMITTED = json.load(fh)
LISTS = ("history_vintages", "restatements", "prints", "guide_words", "dividends", "no_dividend", "adds_nothing", "guides",
         "buyback_programs", "theme_reads")


def base_of(f):
    """The 2008-2021 part of a sheet: every fact published before 2022."""
    b = copy.deepcopy(f)
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] < START}
    for k in LISTS:
        b[k] = [x for x in b[k] if x["published"] < START]
    b["_doc"] = b["_doc"].split(" Extended to 2026")[0]
    return b


BASE = base_of(COMMITTED)
if not A.check:
    assert BASE == COMMITTED, "the committed sheet already holds 2022-2026: run with --check"
BASE0 = copy.deepcopy(BASE)
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "eightk", "tenq", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


ALL = {}


def alltext(p):
    if p not in ALL:
        ALL[p] = norm(" ".join(lines(p)))
    return ALL[p]


def quote(p, s):
    assert norm(s) in alltext(p), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace(" ", "")
    if c in ("--", "—", "-", "―", "–"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    return -float(c.strip("()")) if neg else float(c.strip("()"))


def cells(x):
    """The numeric cells of a row (the label left out); percentages and the ')%' tails of split negative percentages are skipped."""
    out = []
    parts = x.split("|")[1:]
    for k, c in enumerate(parts):
        c = c.strip()
        nxt = parts[k + 1].strip() if k + 1 < len(parts) else ""
        if not c or c.endswith("%") or c.startswith(")") or nxt.startswith(")"):
            continue
        try:
            out.append(num(c))
        except ValueError:
            continue
    return out


FOOT = re.compile(r"\s*(?:\((?:\d|Notes? [\d, &]+)\)|\d(?: & \d)?(?: \(Notes? [\d, &]+\))?)$")   # '(1)', '(Note 11)', '1 & 2 (Notes 6 & 13)'


def row(p, labels, start=0, n=None, stop=None):
    """The first row from line `start` whose first cell is one of `labels` (case aside), as numbers; the row goes on the checklist."""
    labels = (labels,) if isinstance(labels, str) else labels
    low = {x.lower() for x in labels}
    ls = lines(p)
    for i in range(start, stop or len(ls)):
        x = ls[i]
        lab = x.split("|")[0].strip()
        if FOOT.sub("", lab).lower() in low or FOOT.sub("", FOOT.sub("", lab)).lower() in low:
            v = cells(x)
            assert n is None or len(v) >= n, (p, labels, v)
            CHECK.setdefault(p, []).append(x)
            return v
    raise AssertionError((p, labels, start))


def mrow(p, labels, start=0, stop=None):
    """The first row from line `start` with a cell equal to one of `labels` (case aside); the numeric cells left of the label (the
    quarter, in the Q2-Q4 releases) and right of it (the year or year to date; the quarter in a Q1 release)."""
    labels = (labels,) if isinstance(labels, str) else labels
    low = {x.lower() for x in labels}
    ls = lines(p)
    for i in range(start, stop or len(ls)):
        parts = [c.strip() for c in ls[i].split("|")]
        for k, c in enumerate(parts):
            if FOOT.sub("", c).lower() in low:
                CHECK.setdefault(p, []).append(ls[i])
                return cells("x|" + "|".join(parts[:k])), cells("x|" + "|".join(parts[k + 1:])), parts[k + 1:], i
    raise AssertionError((p, labels, start))


def has_row(p, label, start=0, stop=None):
    ls = lines(p)
    return any(label.lower() in [FOOT.sub("", c.strip()).lower() for c in ls[i].split("|")] for i in range(start, stop or len(ls)))


def pcts(parts):
    """The percentage cells of a row's parts, a negative split as '(0.8 | )%' read whole, '(3.5)%' too."""
    out = []
    for k, c in enumerate(parts):
        nxt = parts[k + 1] if k + 1 < len(parts) else ""
        try:
            if c.startswith("(") and nxt.startswith(")") and nxt.endswith("%"):
                out.append(-float(c.strip("(")))
            elif c.endswith("%") and not c.startswith(")"):
                out.append(-float(c.strip("()%")) if c.startswith("(") else float(c.rstrip("%")))
        except ValueError:
            out.append(None)
    return out


def find(p, pred, start=0):
    ls = lines(p)
    return next(i for i in range(start, len(ls)) if pred(ls[i]))


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert START <= r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
SOURCES = {}
_sid = [max(int(k[2:]) for k in BASE["sources"]) + 1]
assert _sid[0] == 135, _sid


def source(acc, doc, title):
    sid = f"PM{_sid[0]}"
    _sid[0] += 1
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(doc).split('__', 1)[1].replace('.rows.txt', '.htm')}"}
    return sid, day


# the adjusted-EPS reconciliation's lines read as recurring, not one-offs: the amortization of intangibles, which the company's
# adjusted EPS removes from 2022 (it recurs every year: the AVGO, PFE and V reading); every other listed line is a one-off item
RECURRING = {"amortization of intangibles"}


def one_off(fy, ni_m, eps, items, src):
    """The AAPL FY2002 test and its mirror on the items the release lists (after tax, net earnings attributable to PMI), the
    amortization of intangibles left out as recurring."""
    used = {k: v for k, v in items.items() if k not in RECURRING}
    charges = round(sum(v for v in used.values() if v > 0), 1)
    benefits = round(-sum(v for v in used.values() if v < 0), 1)
    loss = eps <= 0
    distorted = (not loss) and (charges > ni_m if charges >= benefits else benefits > ni_m - benefits)
    t = {"fy": fy, "net_income_m": ni_m, "listed_charges_m": charges, "listed_benefits_m": benefits, "items_m": used,
         "eps_gaap": eps, "loss": loss, "distorted": distorted, "kept": not loss and not distorted, "source": src}
    rec = {k: v for k, v in items.items() if k in RECURRING}
    if rec:
        t["recurring_m"] = rec
    return t


# ── the earnings releases ───────────────────────────────────────────────────────────────────────────────────────────────────────
RELEASES = [("Q4 2021", "0001413329-22-000007"), ("Q1 2022", "0001413329-22-000031"), ("Q2 2022", "0001413329-22-000070"),
            ("Q3 2022", "0001413329-22-000109"), ("Q4 2022", "0001413329-23-000020"), ("Q1 2023", "0001413329-23-000114"),
            ("Q2 2023", "0001413329-23-000173"), ("Q3 2023", "0001413329-23-000196"), ("Q4 2023", "0001413329-24-000012"),
            ("Q1 2024", "0001413329-24-000083"), ("Q2 2024", "0001413329-24-000140"), ("Q3 2024", "0001413329-24-000167"),
            ("Q4 2024", "0001413329-25-000011"), ("Q1 2025", "0001413329-25-000091"), ("Q2 2025", "0001413329-25-000145"),
            ("Q3 2025", "0001628280-25-045579"), ("Q4 2025", "0001628280-26-005932"), ("Q1 2026", "0001628280-26-026385"),
            ("Q2 2026", "0001628280-26-049107"), ("Q3 2026", "0001628280-26-066596")]
TENK = {2021: "0001413329-22-000011", 2022: "0001413329-23-000025", 2023: "0001413329-24-000013", 2024: "0001413329-25-000013",
        2025: "0001628280-26-005939"}
SH_LABELS = ("Weighted-average shares for diluted EPS", "Weighted average shares for diluted EPS")
REGIONS = ("European Union", "Eastern Europe", "Middle East & Africa", "South & Southeast Asia", "East Asia & Australia", "Americas",
           "Europe", "SSEA, CIS & MEA", "EA, AU & PMI DF", "EA, AU & PMI GTR", "Swedish Match", "Wellness and Healthcare", "Other")


def derive(st, vol, fx_m):
    x = lambda k, i: st[k][i]
    nrx_c, nrx_p = x("nr", 0) - x("ex", 0), x("nr", 1) - x("ex", 1)
    gm = lambda i: (x("nr", i) - x("ex", i) - x("cos", i)) / (x("nr", i) - x("ex", i)) * 100
    om = lambda i: x("oi", i) / (x("nr", i) - x("ex", i)) * 100
    return {"sales_b": round(nrx_c / 1000, 4), "sales_pct": pct(nrx_p, nrx_c), "sales_xc_pct": pct(nrx_p, nrx_c - fx_m),
            "vol_pct": pct(vol[1], vol[0]), "gross_margin": round(gm(0), 2), "gross_margin_bp": round((gm(0) - gm(1)) * 100, 1),
            "opex_gap_pp": round(round((x("opex", 0) / x("opex", 1) - 1) * 100, 2) - round((nrx_c / nrx_p - 1) * 100, 2), 1),
            "op_margin": round(om(0), 2), "op_margin_bp": round((om(0) - om(1)) * 100, 1)}


def rawd(st, vol, fx_m, sh):
    return {"nr_m": st["nr"][0], "nr_prior_m": st["nr"][1], "ex_m": st["ex"][0], "ex_prior_m": st["ex"][1],
            "cos_m": st["cos"][0], "cos_prior_m": st["cos"][1], "opex_m": st["opex"][0], "opex_prior_m": st["opex"][1],
            "oi_m": st["oi"][0], "oi_prior_m": st["oi"][1], "pti_m": st["pti"][0], "pti_prior_m": st["pti"][1],
            "ni_m": st["ni"][0], "eps_q": st["eps"][0], "eps_q_prior": st["eps"][1], "dil_sh_m": sh,
            "vol_m": vol[0], "vol_prior_m": vol[1], "fx_m": fx_m}


def statement(p, q):
    """The statement of earnings schedule: (quarter, prior quarter) and, in Q2-Q4, (year to date, prior). Where the statement shows
    no excise row (from Q2 2023), net revenues are net of excise taxes and the excise figures are 0."""
    i = find(p, lambda x: x == "Condensed Statements of Earnings")
    stop = find(p, lambda x: x.startswith("Per share data"), i)
    incl = has_row(p, "Revenues including Excise Taxes", i, stop)
    out_q, out_y = {}, {}
    keys = [("nrx", "Net Revenues"), ("cos", "Cost of sales"), ("gp", "Gross profit"),
            ("opex", "Marketing, administration and research costs"), ("oi", "Operating Income"),
            ("pti", "Earnings before income taxes"), ("tax", "Provision for income taxes"), ("ni", "Net Earnings attributable to PMI"),
            ("eps", "Diluted Earnings Per Share")]
    if incl:
        keys = [("nr", "Revenues including Excise Taxes"), ("ex", "Excise Taxes on products")] + keys
    for key, labs in keys:
        left, right, _, _ = mrow(p, labs, i)
        if q == 1:
            assert not left, (p, labs)
            out_q[key] = right[:2]
        else:
            out_q[key], out_y[key] = left[:2], right[:2]
    for st in (out_q, out_y) if q > 1 else (out_q,):
        if not incl:
            st["nr"], st["ex"] = list(st["nrx"]), [0.0, 0.0]
        for k in range(2):
            assert abs(st["nr"][k] - st["ex"][k] - st["nrx"][k]) < 0.5 and abs(st["nrx"][k] - st["cos"][k] - st["gp"][k]) < 0.5, (p, k)
    return out_q, out_y, incl


FXH = re.compile(r"^NetRevenues(?: \(\d\))? \| Currency")


def fx_schedule(p, period):
    """The 'Total PMI' row of the net revenues currency schedule for the period ('Quarters Ended' or 'Years Ended')."""
    h = find(p, lambda x: FXH.match(x) and period in x)
    CHECK.setdefault(p, []).append(lines(p)[h])
    left, right, rparts, k = mrow(p, "Total PMI", h)
    return h, k, left, right, rparts


def year_groups(p, nrx_y):
    """The year's net revenues by segment: the region (and segment) rows of the year schedule before its 'Total PMI'."""
    h, k, left, right, _ = fx_schedule(p, "Years Ended")
    assert left[0] == nrx_y, (p, left, nrx_y)
    segs = []
    for j in range(h + 1, k):
        parts = [c.strip() for c in lines(p)[j].split("|")]
        lab = next((c for c in parts if c in REGIONS), None)
        if lab and len(cells("x|" + lines(p)[j])) >= 5:
            l_, r_, _, _ = mrow(p, lab, j, j + 1)
            segs.append([lab, l_[0], pct(r_[0], l_[0]) if r_[0] else None])
    segs = segs[-len({s_[0] for s_ in segs}):]   # the last block (all products) before 'Total PMI'
    assert len({s[0] for s in segs}) == len(segs) >= 4 and abs(sum(s[1] for s in segs) - nrx_y) <= 3, (p, segs)
    return segs


def year_first(p, i):
    """Whether the table headed at line i puts the full year before the fourth quarter (its column header says which)."""
    h = next(x for x in lines(p)[i:i + 4] if "Full-Year" in x and "Fourth-Quarter" in x)
    CHECK.setdefault(p, []).append(h)
    return h.index("Full-Year") < h.index("Fourth-Quarter")


def volume(p, q, quarter, prints):
    """The cigarettes' total PMI shipment volume (the frozen volume signal) and the cigarettes and heated tobacco units together
    (display), as (quarter, year-ago quarter); in a Q4 release also the year's cigarettes. Returns (vol, vol_all, vol_y, note)."""
    ls = lines(p)
    if any(x.startswith("PMI Shipment Volume by Region") for x in ls):          # Q4 2021 - Q4 2022
        iv = find(p, lambda x: x.startswith("PMI Shipment Volume by Region"))
        ic = find(p, lambda x: x == "Cigarettes", iv)
        ih = find(p, lambda x: x == "Heated Tobacco Units", ic)
        ib = find(p, lambda x: x == "Cigarettes and Heated Tobacco Units", ih)
        assert ic <= iv + 3 and find(p, lambda x: x.startswith("Total PMI"), ic) < ih, p
        vol, vol_all, vol_y = row(p, "Total PMI", ic, 2), row(p, "Total PMI", ib, 2), None
        if q == 4:
            yf = year_first(p, iv)
            vol_y, vol = (vol[:2], vol[2:4]) if yf else (vol[2:4], vol[:2])
            vol_all = vol_all[2:4] if yf else vol_all[:2]
        return vol[:2], vol_all[:2], vol_y, None
    if any(x == "Consolidated Shipment Volume" for x in ls):                     # Q1 2023 - Q4 2024
        iv = find(p, lambda x: x == "Consolidated Shipment Volume")
        hdr = lines(p)[iv + 1]
        assert re.match(r"^PMI Cigarettes? and HTUs?", hdr), (p, hdr)
        CHECK.setdefault(p, []).append(hdr)
        vol = row(p, "Cigarettes", iv, 2, iv + 6)
        vol_all = row(p, "Total Cigarettes and HTUs", iv, 2, iv + 8)
        vol_y = None
        if q == 4:
            assert "Fourth-Quarter | Full-Year" in hdr, hdr
            vol_y, vol, vol_all = vol[2:4], vol[:2], vol_all[:2]
        return vol[:2], vol_all[:2], vol_y, None
    ya = next(x for x in prints if x["quarter"] == f"Q{q} {int(quarter[-4:]) - 1}")
    if any(x.startswith("Shipment Volume(billion equivalent units) | PMI") for x in ls):   # from Q1 2026: billions, to 0.1
        iv = find(p, lambda x: x.startswith("Shipment Volume(billion equivalent units) | PMI"))
        CHECK.setdefault(p, []).append(lines(p)[iv])
        ic, ih = find(p, lambda x: x.startswith("Cigarettes |"), iv), find(p, lambda x: x.startswith("HTU |"), iv)
        assert ic < iv + 5 and ih < iv + 7, p
        out = []
        for j in (ic, ih):
            parts = [c.strip() for c in lines(p)[j].split("|")]
            CHECK[p].append(lines(p)[j])
            sv = pcts(parts[1:])[0]
            if sv is None:   # '—%': a change that rounds to zero, as the release prints it
                assert parts[2] == "—%", parts
                sv = 0.0
            out.append((num(parts[1]) * 1000, sv))
        (cig, s_c), (htu, s_h) = out
        prior, prior_h = ya["raw"]["vol_m"], ya["raw"]["vol_cig_htu_m"] - ya["raw"]["vol_m"]
        for a, b, s_ in ((prior, cig, s_c), (prior_h, htu, s_h)):
            assert abs((b / a - 1) * 100 - s_) <= 50 / a * 100 + 0.05, (quarter, a, b, s_)   # 0.05 billion of print rounding
        note = (f"the quarter's cigarettes as printed to 0.1 billion units ({cig / 1000:.1f}, 'vs. PY' {s_c:+.1f}%) against the year-ago "
                f"quarter's {prior:,.0f} million units from the {ya['quarter']} release ({ya['source']}); cigarettes and HTUs the same way "
                "(each derived change checked against the stated one within the print's rounding)")
        return [cig, prior], [cig + htu, prior + prior_h], None, note
    # from Q1 2025: the operating review's quarter table prints the quarter's cigarettes and its change only
    iv = find(p, lambda x: re.match(r"^HTU & Cigarettes? Shipments\(m units\) \| Total PMI", x) is not None)
    CHECK.setdefault(p, []).append(lines(p)[iv])
    ic = find(p, lambda x: x.startswith("Cigarettes |"), iv)
    it = find(p, lambda x: x.startswith("Total |"), ic)
    assert ic < iv + 4 and it < ic + 4, p
    cur, tot = row(p, "Cigarettes", ic, 1, ic + 1)[0], row(p, "Total", it, 1, it + 1)[0]
    label = f"vs. Q{q} {int(quarter[-4:]) - 1}"
    st_c = pcts([c.strip() for c in lines(p)[ic + 1].split("|")[1:]])[0]
    st_t = pcts([c.strip() for c in lines(p)[it + 1].split("|")[1:]])[0]
    assert lines(p)[ic + 1].startswith(label) and lines(p)[it + 1].startswith(label), (p, label)
    CHECK[p] += [lines(p)[ic + 1], lines(p)[it + 1]]
    prior, prior_t = ya["raw"]["vol_m"], ya["raw"]["vol_cig_htu_m"]
    for a, b, s in ((prior, cur, st_c), (prior_t, tot, st_t)):
        assert abs((b / a - 1) * 100 - s) <= 0.0501, (quarter, a, b, s)
    note = (f"the year-ago quarter's cigarettes ({prior:,.0f} million units) and cigarettes and HTUs from the {ya['quarter']} release "
            f"({ya['source']}): this release prints the quarter and its change only ('{label}' {st_c:+.1f}%, checked)")
    return [cur, prior], [tot, prior_t], None, note


EPS_RX = re.compile(r"(?:reported diluted (?:earnings per share|EPS) (?:is )?(?:forecast|guidance))[^$]{0,60}?"
                    r"(?:(?:in a |to a |a )range of \$([\d.]+) to \$([\d.]+)|(at least) \$([\d.]+)|(approximately|around) \$([\d.]+))",
                    re.I)
REV_RX = re.compile(r"net revenue (?:growth|decline)[^%;]*? of (approximately |around |at least |over |more than )?([\d.]+)%(?: to ([\d.]+)%)?",
                    re.I)
BULLET = lambda x: re.sub(r"^[•◦]\s*\|?\s*", "", x)
MARGIN_RX = [(re.compile(r"increase in adjusted operating income margin of (\d+) to (\d+) basis points", re.I), lambda a, b: [a, b]),
             (re.compile(r"adjusted operating income margin decline of (\d+) to (\d+) basis points", re.I), lambda a, b: [-b, -a]),
             (re.compile(r"adjusted operating income margin change of flat to \+(\d+) basis points", re.I), lambda a: [0, a]),
             (re.compile(r"adjusted operating income margin change of -(\d+) basis points to flat", re.I), lambda a: [-a, 0])]


def eps_fields(text, m):
    """A forecast's EPS figures: a range, a point ('approximately', 'around') or a one-sided bound ('at least': no field)."""
    if m.group(1):
        return {"eps": [float(m.group(1)), float(m.group(2))]}
    if m.group(5):
        v = float(m.group(6))
        return {"eps": [v, v], "eps_point": True}
    return {"eps": None, "eps_bound": text}


def rev_fields(s):
    """A forecast's net revenue assumption: a range or a point is a field (method r2's BASE input); a bound or words is text."""
    m = REV_RX.search(s)
    if m and (m.group(1) or "").strip() in ("approximately", "around", ""):
        lo = float(m.group(2))
        hi = float(m.group(3)) if m.group(3) else lo
        return {"rev_growth": [lo, hi], "rev_quote": s}
    return {"revenue_words": s}


def margin_fields(s):
    """(PM 2022-2026) A forecast's adjusted operating income margin assumption: a stated change in basis points (a range) is method
    r2's guided margin step; words stay with it (the 'upper end' of 2023)."""
    for rx, f in MARGIN_RX:
        m = rx.search(s)
        if m:
            lo, hi = f(*[int(g) for g in m.groups()])
            return {"margin_step_bp": [lo, hi], "margin_quote": s}
    raise AssertionError(("a margin assumption with no encoding", s))


def guide(p, quarter, fy):
    """The release's fiscal-year reported diluted EPS forecast, its net revenue assumption and its adjusted operating income margin
    assumption (the first bullet of the forecast's assumptions that names each, up to the forecast's exclusions)."""
    ls = lines(p)
    g = {"fy": fy, "basis": "reported", "quotes": []}
    j = next(k for k in range(12, len(ls)) if EPS_RX.search(ls[k]) and not ls[k].isupper())
    x = BULLET(ls[j])
    m = EPS_RX.search(x)
    head = x[:m.end()]
    yrs = re.findall(r"\b(20\d\d) full-year", head) + re.findall(r"full-year (20\d\d)", head)
    assert all(int(y) == fy for y in yrs), (quarter, yrs, fy)
    g.update(eps_fields(quote(p, head), m))
    g["quotes"].append(head)
    i0 = find(p, lambda y: y.startswith("This forecast assumes") or y.endswith("Full-Year Forecast Assumptions"), j)
    stop = find(p, lambda y: BULLET(y).startswith(("This forecast excludes", "Factors described in the Forward-Looking")), i0)
    rev = mar = False
    for k in range(i0 + 1, stop):
        y = BULLET(ls[k])
        if y.startswith(("\"", "“")):
            continue
        if not rev and re.match(r"^(?:Pro forma )?(?:adjusted )?net revenue (?:growth|decline)", y, re.I):
            s = re.sub(r";? and$", "", y.rstrip(".").rstrip(";").rstrip())
            s = s.split("; with ")[0] if "; with " in s else s
            quote(p, s)
            g.update(rev_fields(s))
            rev = True
        if not mar and "operating income margin" in y:
            s = re.split(r"[;:]|, mainly| primarily reflecting| notably due", y)[0].rstrip(",").rstrip()
            quote(p, s)
            g.update(margin_fields(s))
            mar = True
    assert rev, (quarter, "no net revenue assumption")
    return g


def reconciliation(p, shy):
    """The year's items from the adjusted-EPS reconciliation (per share, charges positive), at each year's diluted shares."""
    i2 = find(p, lambda x: x.startswith("Schedule 2"))
    ja = find(p, lambda x: "Adjusted Diluted EPS" in [c.strip() for c in x.split("|")], i2)
    jr = max(k_ for k_ in range(i2, ja) if "Reported Diluted EPS" in [c.strip() for c in lines(p)[k_].split("|")])
    cur, pri = {}, {}
    for j in range(jr + 1, ja):
        parts = [c.strip() for c in lines(p)[j].split("|")]
        lab = next(c for c in parts if c and re.match(r"^[A-Za-z]", c))
        l1, r1, _, _ = mrow(p, lab, j, j + 1)
        if r1[0]:
            cur[lab.lower()] = round(r1[0] * shy[0], 1)
        if len(r1) > 1 and r1[1]:
            pri[lab.lower()] = round(r1[1] * shy[1], 1)
    l0, r0, _, _ = mrow(p, "Reported Diluted EPS", jr, jr + 1)
    la, ra, _, _ = mrow(p, "Adjusted Diluted EPS", ja, ja + 1)
    return cur, pri, r0[:2], ra[:2]


prints = []
for quarter, acc in RELEASES:
    p1 = path(acc, "EX-99.1__*.rows.txt")
    p2s = glob.glob(os.path.join(SP, "eightk", acc, "EX-99.2__*.rows.txt"))
    p2 = p2s[0] if p2s and any(x == "Condensed Statements of Earnings" for x in lines(p2s[0])) else p1
    sid, day = source(acc, p1, f"Philip Morris International Inc. {quarter} earnings release (8-K, exhibit 99.1"
                      + (", schedules in exhibit 99.2)" if p2 != p1 else ")"))
    fy, q = int(quarter[-4:]), int(quarter[1])
    vol, vol_all, vol_y, vol_note = volume(p1, q, quarter, prints)
    st, sty, incl = statement(p2, q)
    h, kq, left, right, rparts = fx_schedule(p2, "Quarters Ended")
    assert left[0] == st["nrx"][0] and right[0] == st["nrx"][1], (quarter, left, right)
    fx = left[1]
    stated = [v for v in pcts(rparts) if v is not None][1]
    i1 = find(p2, lambda x: x.startswith("Schedule 1"))
    l_, r_, _, _ = mrow(p2, SH_LABELS, i1)
    sh = r_[0] if q == 1 else l_[0]
    if q == 4:
        shy = r_[:2]
        nrxy = sty["nrx"]
        cur, pri, rep, adj = reconciliation(p2, shy)
        assert rep == sty["eps"], (quarter, rep, sty["eps"])
        segs = year_groups(p2, nrxy[0])
    d = derive(st, vol, fx)
    _u = ((st["nr"][0] - st["ex"][0] - fx) / (st["nr"][1] - st["ex"][1]) - 1) * 100
    assert abs(d["sales_xc_pct"] - stated) < 0.051 or abs(_u - stated) <= 0.0501, (quarter, d["sales_xc_pct"], stated)
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day, "release_time": None,
          "raw": {**rawd(st, vol, fx, sh), "vol_cig_htu_m": vol_all[0], "vol_cig_htu_prior_m": vol_all[1]},
          **d,
          "xc_note": f"excluding currency as the release's currency schedule states it ({d['sales_xc_pct']:+.1f}%)",
          "next_print": f"Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} results (the release date was not yet public)",
          "guide": guide(p1, quarter, fy + (1 if q == 4 else 0))}
    if vol_note:
        pr["vol_note"] = vol_note
    if not incl:
        pr["excise_note"] = ("the statement of earnings opens with net revenues, net of excise taxes, and shows no excise row (excise "
                             "taxes 0 in the raw figures)")
    call = re.search(r"webcast at (\d+:\d\d [ap])\.m\.,? (?:Eastern Time|ET)", alltext(p1))
    assert "before the open" in SOURCES[sid]["filed"], (quarter, SOURCES[sid]["filed"])
    pr["release_time"] = SOURCES[sid]["filed"] + (f"; the conference call at {call.group(1)}.m. Eastern Time" if call else "")
    if q == 4:
        tt = one_off(fy, sty["ni"][0], sty["eps"][0], cur, sid)
        pr["fy_actual"] = {"fy": fy, "eps_gaap": sty["eps"][0], "eps_adjusted": adj[0], "revenue_m": nrxy[0], "revenue_prior_m": nrxy[1],
                           "diluted_shares_m": shy[0], "pretax_m": sty["pti"][0], "net_income_m": sty["ni"][0], "op_m": sty["oi"][0],
                           "revenue_usd_b": round(nrxy[0] / 1000, 4), "pretax_margin": round(sty["pti"][0] / nrxy[0] * 100, 2),
                           "op_margin": round(sty["oi"][0] / nrxy[0] * 100, 2), "sales_growth": pct(nrxy[1], nrxy[0]),
                           "tax_rate": round(sty["tax"][0] / sty["pti"][0], 4), "fcf_note": "the release prints no cash flow statement",
                           "groups": segs, "vol_year_m": vol_y,
                           "items_basis": ("the adjusted diluted EPS reconciliation's per-share items (Schedule 2) times the year's diluted "
                                           "shares (millions, after tax); the amortization of intangibles left out as recurring"),
                           "one_off_test": tt,
                           "prior_year": {"fy": fy - 1, "eps_gaap": sty["eps"][1], "eps_adjusted": adj[1], "revenue_m": nrxy[1],
                                          "net_income_m": sty["ni"][1], "diluted_shares_m": shy[1],
                                          "one_off_test": one_off(fy - 1, sty["ni"][1], sty["eps"][1], pri, sid)}}
        assert pr["fy_actual"]["one_off_test"]["kept"] and pr["fy_actual"]["prior_year"]["one_off_test"]["kept"], quarter
    prints.append(pr)

# ── fiscal-year guides published outside the releases: revisions (a field) and words ───────────────────────────────────────────
guides, guide_words = [], []
G8 = [
    ("0001413329-23-000014", "words_adjusted", "8-K of 2023-01-11 (Items 5.02, 7.01), the preliminary 2022 results",
     "PMI expects to deliver full-year 2022 results broadly in line with its forecast provided on October 20, 2022 for organic pro forma net revenue growth, pro forma heated tobacco unit shipment volumes and pro forma currency-neutral growth in adjusted diluted EPS"),
    ("0001413329-23-000089", "words", "8-K of 2023-02-22 (Item 7.01, CAGNY), exhibit 99.1",
     "PMI reaffirms its 2023 full-year reported diluted EPS forecast, announced on February 9th, of $6.09 to $6.21"),
    ("0001413329-23-000158", "words", "8-K of 2023-06-06 (Item 7.01, the Deutsche Bank conference), exhibit 99.1",
     "PMI reaffirms its 2023 full-year reported diluted EPS forecast, announced on April 20, 2023, of $5.88 to $6.00"),
    ("0001413329-23-000191", "revision", "8-K of 2023-09-28 (Item 7.01, the 2023 Investor Day), exhibit 99.1",
     "PMI revises its 2023 full-year reported diluted EPS forecast – for currency only – to a range of $5.19 to $5.28"),
    ("0001413329-24-000039", "words", "8-K of 2024-02-21 (Item 7.01, CAGNY), exhibit 99.1",
     "PMI reaffirms its 2024 full-year reported diluted EPS forecast, announced on February 8th, of $5.90 to $6.02"),
    ("0001413329-24-000126", "revision", "8-K of 2024-06-04 (Item 7.01, the Deutsche Bank conference), exhibit 99.1",
     "PMI revises its 2024 full-year reported diluted EPS forecast - for currency only - to a range of $5.77 to $5.89"),
    ("0001413329-24-000155", "words", "8-K of 2024-09-03 (Item 7.01, the Barclays conference), exhibit 99.1",
     "PMI reaffirms its 2024 full-year reported diluted EPS forecast, announced on July 23, 2024, of $5.89 to $6.01"),
    ("0001413329-25-000045", "words", "8-K of 2025-02-19 (Item 7.01, CAGNY), exhibit 99.1",
     "PMI reaffirms its 2025 full-year reported diluted EPS forecast, announced on February 6th, of $6.55 to $6.68"),
    ("0001413329-25-000130", "words", "8-K of 2025-06-03 (Item 7.01, the dbAccess conference), exhibit 99.1",
     "PMI reaffirms its 2025 full-year reported diluted EPS forecast, announced on April 23, 2025, of $7.01 to $7.14"),
    ("0001413329-25-000154", "words", "8-K of 2025-09-02 (Item 7.01, the Barclays conference), exhibit 99.1",
     "PMI reaffirms its 2025 full-year reported diluted EPS forecast, announced on July 22, 2025, to be in a range of $7.24 to $7.37"),
    ("0001628280-25-054598", "words", "8-K of 2025-12-02 (Item 7.01, the Morgan Stanley conference), exhibit 99.1",
     "PMI reaffirms its 2025 full-year reported diluted EPS forecast, announced on October 21, 2025, of $7.39 to $7.49"),
    ("0001628280-26-008790", "words", "8-K of 2026-02-18 (Item 7.01, CAGNY), exhibit 99.1",
     "PMI reaffirms its 2026 full-year reported diluted EPS forecast, announced on February 6th, of $7.87 to $8.02"),
    ("0001628280-26-039666", "revision", "8-K of 2026-06-02 (Item 7.01, the Deutsche Bank conference), exhibit 99.1",
     "PMI updates its 2026 full-year reported diluted EPS forecast to a range of $7.18 to $7.33"),
    ("0001628280-26-060806", "revision", "8-K of 2026-09-08 (Item 7.01, the Barclays conference), exhibit 99.1",
     "PMI raises its 2026 full-year reported diluted EPS forecast to a range of $7.28 to $7.43")]
for acc, kind, title, text in G8:
    docs = sorted(glob.glob(os.path.join(SP, "eightk", acc, "*.rows.txt")))
    hits = [dd for dd in docs if norm(text) in alltext(dd)]
    assert hits, (acc, text[:60])
    p = next((dd for dd in hits if "/EX-99" in dd), hits[0])
    sid, day = source(acc, p, "Philip Morris International Inc. " + title)
    fy = int(day[:4]) - (1 if kind == "words_adjusted" else 0)
    yrs = re.findall(r"\b(20\d\d) full-year", text)
    assert all(int(y) == fy for y in yrs), (acc, yrs)
    if kind == "revision":
        m = EPS_RX.search(text)
        guides.append({"published": day, "source": sid, "fy": fy, "basis": "reported", "quotes": [quote(p, text)], **eps_fields(text, m)})
    else:
        w = {"published": day, "source": sid, "fy": fy, "quote": quote(p, text)}
        if kind == "words_adjusted":
            w["note"] = ("the company's preliminary words on the year just ended, on its pro forma and adjusted measures (the reported "
                         "range in force stands)")
        guide_words.append(w)


def in_force(day, fy):
    """The latest print's or 8-K revision's EPS guide public before a date."""
    cand = [(x["published"], x["guide"]) for x in prints if x["published"] < day and x["guide"]["fy"] == fy]
    cand += [(x["published"], x) for x in guides if x["published"] < day and x["fy"] == fy]
    return max(cand, key=lambda c: c[0])[1]


for w in guide_words:
    if w.get("note"):
        continue
    g = in_force(w["published"], w["fy"])
    want = f"${g['eps'][0]:.2f} to ${g['eps'][1]:.2f}"
    assert want in w["quote"], (w["published"], want)

# ── dividends: each rate from the first filing that states it as declared (from 2022 the Board's September 8-Ks) ────────────────
dividends = []
DIV8 = [("0001413329-22-000086", 1.27, "2022-09-14", r"The new quarterly dividend of \$1\.27 per share, up from \$1\.25 per share"),
        ("0001413329-23-000182", 1.30, "2023-09-13", r"The new quarterly dividend of \$1\.30 per share, up from \$1\.27 per share"),
        ("0001413329-24-000157", 1.35, "2024-09-12", r"The new quarterly dividend of \$1\.35 per share, up from \$1\.30 per share"),
        ("0001628280-25-042043", 1.47, "2025-09-19", r"The new quarterly dividend of \$1\.47 per share, up from \$1\.35 per share"),
        ("0001628280-26-062621", 1.60, "2026-09-18", r"The new quarterly dividend of \$1\.60 per share, up from \$1\.47 per share")]
DIV_SAME = {}   # the declarations at the rate in force: no new rate (adds nothing)
for acc, rate, when, pat in DIV8:
    p = path(acc, "EX-99.1__*.rows.txt")
    m = re.search(pat, alltext(p))
    assert m, acc
    sid, day = source(acc, p, f"Philip Morris International Inc. 8-K of {when} (Item 7.01, the dividend increase), exhibit 99.1")
    dividends.append({"published": day, "source": sid, "quarterly": rate, "annual": round(rate * 4, 2),
                      "quote": quote(p, m.group(0)), "note": f"an annualized rate of ${rate * 4:.2f}"})

# ── share repurchases: text in the model (the BASE buyback term is the diluted share counts) ─────────────────────────────────────
buyback_programs = []
_acc = "0001413329-22-000047"
_p = path(_acc, "EX-99.2__*.rows.txt")
_s = "3-year share repurchase program suspended"
_bsid, _day = source(_acc, _p, "Philip Morris International Inc. 8-K of 2022-05-11 (Items 1.01, 2.03, 7.01, 8.01, the offer for Swedish "
                              "Match AB), exhibit 99.2 (slides)")
buyback_programs.append({"published": _day, "source": _bsid, "quote": quote(_p, _s),
                         "text": "the three-year share repurchase program suspended with the offer for Swedish Match"})
for quarter, pat, text in [
        ("Q4 2022", r"No share repurchases in 2023", "no share repurchases in the 2023 forecast"),
        ("Q4 2023", r"No share repurchases in 2024", "no share repurchases in the 2024 forecast"),
        ("Q4 2024", r"No share repurchases in 2025", "no share repurchases in the 2025 forecast"),
        ("Q4 2025", r"No share repurchases; and", "no share repurchases in the 2026 forecast")]:
    pr = next(x for x in prints if x["quarter"] == quarter)
    p = path(dict(RELEASES)[quarter], "EX-99.1__*.rows.txt")
    m = re.search(pat, alltext(p))
    assert m, quarter
    buyback_programs.append({"published": pr["published"], "source": pr["source"], "text": text, "quote": quote(p, m.group(0))})
buyback_programs.sort(key=lambda x: x["published"])

# ── the history vintages: the FY2021-FY2025 10-Ks (Item 6 reserved: three statement years, earlier years carried) ─────────────────
BUSINESS = r"We are a leading international (?:tobacco|consumer goods) company[^.]*\."
CHALLENGE = r"We may be unable to anticipate changes in (?:adult )?consumer preferences[^.]*\."
COMPETITION = r"We face intense competition,? and our failure to compete effectively could have a material adverse effect on our profitability and results of operations\."
REG = re.compile(r"Our business faces significant governmental actions? aimed at increasing regulatory requirements with the goal of "
                 r"(?:reducing or )?preventing the use of tobacco (?:or nicotine-containing )?products\.")
vintages = []
prev = BASE["history_vintages"][-1]


def eps_note_shares(p, n):
    i = find(p, lambda x: x.split("|")[0].strip() in SH_LABELS)
    return row(p, SH_LABELS, i, n)


def vintage(fy, prev):
    acc = TENK[fy]
    p = path(acc, "10-K__*.rows.txt")
    sid, day = source(acc, p, f"Philip Morris International Inc. Form 10-K for fiscal {fy} (Item 6 reserved; Item 8)")
    assert any(re.match(r"^Item 6\. \[Reserved\]\.?$", x) for x in lines(p)), fy
    ist = find(p, lambda x: x == "Consolidated Statements of Earnings")
    hdr = lines(p)[ist + 2]
    ys = [int(c.strip()) for c in hdr.split("|")[1:]]
    assert ys == [fy, fy - 1, fy - 2], (fy, hdr)
    CHECK.setdefault(p, []).append(hdr)
    def g(lab):
        """A statement row whose label is `lab` with its footnote and note references ('(includes ...) (Note 18)', '1 & 2 (Notes
        6 & 13)')."""
        rx = re.compile(r"^" + re.escape(lab) + r"(?:\s*\(.*\)|\s+\d.*)?$", re.I)
        j = find(p, lambda x: rx.match(x.split("|")[0].strip()) is not None, ist)
        assert j < ist + 30, (fy, lab)
        CHECK.setdefault(p, []).append(lines(p)[j])
        v = cells(lines(p)[j])
        assert len(v) == 3, (fy, lab, v)
        return dict(zip(ys, v))
    nrx = g("Net revenues")
    if fy <= 2022:
        gross, ex = g("Revenues including excise taxes"), g("Excise taxes on products")
        assert all(abs(gross[y] - ex[y] - nrx[y]) < 0.5 for y in ys), fy
    oi, pti, tax = g("Operating income"), g("Earnings before income taxes"), g("Provision for income taxes")
    ni, eps = g("Net earnings attributable to PMI"), g("Diluted earnings per share")
    ic = find(p, lambda x: x.lower() == "consolidated statements of cash flows", ist)
    ocf = row(p, ("Net cash provided by operating activities", "Net cash provided by (used in) operating activities",
                  "Net cash provided (used in) by operating activities"), ic, 3)[0]   # the FY2024 10-K's statement words it so
    capex = abs(row(p, "Capital expenditures", ic, 3)[0])
    shs = dict(zip(ys, eps_note_shares(p, 3)))
    rel = next(x for x in prints if x["quarter"] == f"Q4 {fy}")
    a = rel["fy_actual"]
    assert eps[fy] == a["eps_gaap"] and ni[fy] == a["net_income_m"] and nrx[fy] == a["revenue_m"], fy
    assert eps[fy - 1] == a["prior_year"]["eps_gaap"] and shs[fy] == a["diluted_shares_m"], fy
    keep = {y: v for y, v in prev["periods"].items() if int(y) < min(ys)}
    periods = {**keep, **{str(y): {"issuer": "Philip Morris International Inc.", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12,
                                   "revenue_m": nrx[y], "net_income_m": ni[y], "eps_diluted": eps[y],
                                   "eps_basis": "GAAP diluted EPS (two-class method from 2009; before 2008 on the shares distributed by Altria)",
                                   "eps_pro_forma": None} for y in ys}}
    tenth = fy - 9
    periods = {k: v for k, v in periods.items() if int(k) >= tenth}
    for y in ys:   # every year the 10-K republishes is as the earlier vintages had it (EPS and net revenues: no restatement)
        if str(y) in prev["periods"]:
            assert prev["periods"][str(y)]["eps_diluted"] == eps[y] and prev["periods"][str(y)]["revenue_m"] == nrx[y], (fy, y)
    tests = {}
    for y in sorted(periods, key=int):
        yi = int(y)
        if yi == fy:
            tests[y] = a["one_off_test"]
        elif yi == fy - 1:
            tests[y] = a["prior_year"]["one_off_test"]
        else:
            tests[y] = {**prev["one_off_tests"][y], "eps_gaap": periods[y]["eps_diluted"], "net_income_m": periods[y]["net_income_m"]}
        assert tests[y]["kept"], (fy, y)
    shares = {**{k: v for k, v in prev["diluted_shares_m"].items() if int(k) >= tenth}, **{str(y): s for y, s in shs.items()}}
    for y, s in shs.items():
        assert str(y) not in prev["diluted_shares_m"] or prev["diluted_shares_m"][str(y)] == s, (fy, y)
    txt = alltext(p)
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100:02d}", "periods": periods,
         "eps_basis": prev["eps_basis"],
         "carried_from": {k: prev.get("carried_from", {}).get(k, prev["source"]) for k in keep if int(k) >= tenth},
         "statement_years": [str(y) for y in sorted(ys)],
         "eps_normalized": {k: p_["eps_diluted"] for k, p_ in periods.items()}, "eps_excluded": {},
         "one_off_tests": tests,
         "revenue_usd_b": {k: round(p_["revenue_m"] / 1000, 4) for k, p_ in periods.items()},
         "diluted_shares_m": shares, "distributed_shares_m": {},
         "op_margin": {**{k: prev["op_margin"][k] for k in keep if int(k) >= tenth}, **{str(y): round(oi[y] / nrx[y] * 100, 2) for y in ys}},
         "prev_fy_op_margin": round(oi[fy] / nrx[fy] * 100, 2),
         "check_pretax_margin": round(pti[fy] / nrx[fy] * 100, 2), "check_year": fy,
         "tax_rate": round(tax[fy] / pti[fy], 4), "prev_fy_sales_growth": pct(nrx[fy - 1], nrx[fy]),
         "fcf_b": round((ocf - capex) / 1000, 3), "fcf_label": f"FY{fy % 100:02d}",
         "groups": a["groups"], "groups_basis": f"{fy} net revenues by segment (the Q4 {fy} release's currency schedule)",
         "normalization": ("GAAP diluted EPS, each year from the latest filing that reports it (two-class method from 2009; "
                           + ", ".join(sorted(k for k in keep if int(k) >= tenth)) + " carried from the earlier vintages, the 10-K "
                           "reserving Item 6); every year kept by the one-off tests on the items the filings list (the amortization of "
                           "intangibles read as recurring from 2021)"),
         "revenue_note": (f"net revenues (net of excise taxes), the FY{fy} 10-K's statements for {min(ys)}-{fy}, earlier years carried; "
                          "the ten fiscal years to the latest one"),
         "shares_note": "diluted weighted shares (each filing's EPS note; the shares Altria distributed before 2008 are not a count)",
         "business_quote": quote(p, re.search(BUSINESS, txt).group(0)),
         "competition_quote": quote(p, re.search(COMPETITION, txt).group(0)),
         "challenge_quote": quote(p, re.search(CHALLENGE, txt).group(0)),
         "regulation_quote": quote(p, REG.search(txt).group(0))}
    assert "cyclical" not in txt.lower(), fy
    return v


for fy in (2021, 2022, 2023, 2024, 2025):
    v = vintage(fy, prev)
    vintages.append(v)
    prev = v

# ── non-earnings 8-Ks that add nothing (read by item text and exhibits) ─────────────────────────────────────────────────────────
adds_nothing = []
READ = {a for _, a in RELEASES} | {x for x in FILINGS if x.replace("-", "") in {s["url"].split("/")[-2] for s in SOURCES.values()}}
DIVSAME = "a regular quarterly dividend declared at the rate in force (Item 7.01): no new rate"
WHY = {
    "0001413329-22-000003": "a credit agreement (Items 1.01, 2.03)",
    "0001413329-22-000014": ("the CAGNY presentation (Item 7.01): the 2021-2023 compound growth targets ('more than 5%', 'more than 9%'), "
                             "multi-year bounds, no fiscal-year figure"),
    "0001413329-22-000017": "the temporary suspension of operations in Ukraine (Item 7.01)",
    "0001413329-22-000019": "the suspension of planned investments in Russia (Item 7.01)",
    "0001413329-22-000022": DIVSAME + " ($1.25)",
    "0001413329-22-000024": "steps to scale down operations in Russia and the intention to exit the market (Item 7.01): text",
    "0001413329-22-000038": "the annual meeting's votes and the performance incentive plan (Items 5.02, 5.07)",
    "0001413329-22-000043": "discussions with Swedish Match AB confirmed (Item 7.01): a possible deal is text",
    "0001413329-22-000058": ("the Deutsche Bank conference (Item 7.01): words on the second quarter's core business, no fiscal-year "
                             "figure"),
    "0001413329-22-000060": DIVSAME + " ($1.25)",
    "0001413329-22-000062": "the offer document for Swedish Match AB published (Item 7.01): a pending deal is text",
    "0001413329-22-000065": "a term loan credit agreement for the Swedish Match offer (Item 1.01)",
    "0001413329-22-000075": "the acceptance period of the offer for Swedish Match AB extended (Item 7.01): a pending deal is text",
    "0001413329-22-000081": "agreements (Item 1.01)",
    "0001413329-22-000084": "the Barclays conference (Item 7.01): slides with no fiscal-year figure beyond the forecast in force",
    "0001413329-22-000090": "a by-law amendment (Item 5.03)",
    "0001413329-22-000095": "a credit facility extended (Items 1.01, 2.03)",
    "0001413329-22-000099": "the acceptance period of the offer for Swedish Match AB further extended (Item 7.01): a pending deal is text",
    "0001413329-22-000105": ("an agreement with Altria to end the companies' commercial relationship covering IQOS in the U.S. and the revised offer price for Swedish "
                             "Match AB (Items 1.01, 7.01): pending, text"),
    "0001413329-22-000111": "regulatory clearance of the offer for Swedish Match AB (Item 7.01): a pending deal is text",
    "0001413329-22-000117": "a supplement to the offer document for Swedish Match AB (Item 7.01)",
    "0001413329-22-000119": ("the offer for Swedish Match AB completed (82.59% of the shares) and bridge borrowings (Items 2.03, 7.01): "
                             "Swedish Match is in the figures as each later release publishes them"),
    "0001413329-22-000123": "further Swedish Match AB shares acquired outside the offer (Item 7.01)",
    "0001413329-22-000125": "a bridge facility borrowing (Item 8.01)",
    "0001193125-22-287701": "a notes offering (Item 8.01)",
    "0001413329-22-000129": "a new regional structure and senior management changes (Items 5.02, 8.01)",
    "0001413329-22-000132": "93.11% of Swedish Match AB owned; compulsory redemption and delisting (Item 7.01)",
    "0001413329-22-000135": DIVSAME + " ($1.27)",
    "0001413329-22-000137": "an officer's arrangement (Item 5.02)",
    "0001413329-23-000016": "a credit facility amendment and the KT&G collaboration agreement (Items 1.01, 7.01)",
    "0001193125-23-041987": "a notes offering and a terminated bridge facility (Items 1.02, 8.01)",
    "0001413329-23-000098": "an officer's separation agreement (Item 5.02)",
    "0001413329-23-000103": DIVSAME + " ($1.27)",
    "0001413329-23-000106": ("the recast 2021-2022 schedules for the new segments and the unaudited pro forma 2022 combined with Swedish "
                             "Match (Item 7.01): 'no impact on the Company's previously reported consolidated financial position or "
                             "results of operations'; pro forma figures unused"),
    "0001104659-23-054345": "a notes offering (Item 8.01)",
    "0001413329-23-000124": "the annual shareholders' meeting remarks (Item 7.01): no fiscal-year figure",
    "0001413329-23-000151": "the annual meeting's votes (Item 5.07)",
    "0001413329-23-000153": "a press release on the FDA's authorizations (Item 7.01)",
    "0001413329-23-000160": DIVSAME + " ($1.27)",
    "0001413329-23-000178": "a guarantee of Swedish Match AB's notes (Item 8.01)",
    "0001104659-23-098933": "a notes offering (Item 8.01)",
    "0001413329-23-000186": "a director's appointment (Items 5.02, 7.01)",
    "0001104659-23-102292": "a credit agreement (Items 1.01, 2.03)",
    "0001413329-23-000207": DIVSAME + " ($1.30)",
    "0001413329-23-000209": "executive officers' arrangements (Item 5.02)",
    "0001104659-24-006244": "a credit agreement (Items 1.01, 2.03)",
    "0001413329-24-000007": "a global patent settlement with BAT (Items 1.01, 7.01)",
    "0001104659-24-019869": "a notes offering (Item 8.01)",
    "0001413329-24-000071": ("the recast 2022-2023 schedules for the new segments (Item 7.01): unaudited supplemental information, no "
                             "change to the reported consolidated results"),
    "0001413329-24-000073": DIVSAME + " ($1.30)",
    "0001413329-24-000094": "the annual shareholders' meeting remarks (Item 7.01): no fiscal-year figure",
    "0001413329-24-000100": "the annual meeting's votes (Item 5.07)",
    "0001104659-24-069077": "a notes offering (Item 8.01)",
    "0001413329-24-000128": DIVSAME + " ($1.30)",
    "0001413329-24-000131": "a subpoena to Swedish Match North America and the suspension of online ZYN sales (Item 8.01): text",
    "0001413329-24-000160": "an agreement to sell Vectura Group (Item 8.01): a pending sale is text",
    "0001413329-24-000163": ("the proposed CCAA plan for RBH (Item 8.01): words on a possible impairment, no figure; RBH stays "
                             "deconsolidated as each filing publishes it"),
    "0001104659-24-113481": "a notes offering (Item 8.01)",
    "0001104659-24-121514": "a term loan prepayment (Item 8.01)",
    "0001413329-24-000185": DIVSAME + " ($1.35)",
    "0001104659-24-129362": "a credit agreement (Items 1.01, 2.03)",
    "0001413329-25-000002": "the sale of Vectura Group completed (Item 8.01): in the figures as published",
    "0001413329-25-000006": "the FDA's authorization of ZYN (Item 8.01)",
    "0001413329-25-000047": "the CAGNY slides (Item 7.01): the forecast in force restated, no new figure",
    "0001413329-25-000078": DIVSAME + " ($1.35)",
    "0001413329-25-000081": "the court's sanction of the CCAA plan for RBH (Item 7.01): text",
    "0001413329-25-000087": ("the recast 2023-2024 schedules after the Vectura sale (Item 7.01): unaudited supplemental information, no "
                             "change to the reported consolidated results"),
    "0001104659-25-042567": "a notes offering (Item 8.01)",
    "0001413329-25-000099": "the annual shareholders' meeting remarks (Item 7.01): no fiscal-year figure",
    "0001413329-25-000104": "the annual meeting's votes (Item 5.07)",
    "0001104659-25-057314": "a notes offering (Item 8.01)",
    "0001413329-25-000137": DIVSAME + " ($1.35)",
    "0001413329-25-000141": "a Europe investor focus event (Item 7.01): slides with no fiscal-year figure",
    "0001104659-25-103715": "a notes offering (Item 8.01)",
    "0001628280-25-048526": "an officer's appointment (Items 5.02, 7.01)",
    "0001104659-25-113182": "a notes redemption (Item 8.01)",
    "0001104659-25-120310": "a credit agreement (Items 1.01, 1.02, 2.03)",
    "0001628280-25-056649": DIVSAME + " ($1.47)",
    "0001628280-26-002116": "a press release on U.S. investments (Item 7.01)",
    "0001628280-26-008831": "the CAGNY slides (Item 7.01): the 2026-2028 growth targets (multi-year averages), no fiscal-year figure",
    "0001628280-26-014994": DIVSAME + " ($1.47)",
    "0001628280-26-017497": ("the recast 2024-2025 schedules for the new segments (Item 7.01): unaudited supplemental information, no "
                             "change to the reported consolidated results"),
    "0001104659-26-051491": "a notes offering (Item 8.01)",
    "0001628280-26-030959": "the annual shareholders' meeting remarks (Item 7.01): no fiscal-year figure",
    "0001628280-26-032644": "the annual meeting's votes (Item 5.07)",
    "0001628280-26-036721": "the chief financial officer's succession (Items 5.02, 7.01)",
    "0001628280-26-042357": DIVSAME + " ($1.47)",
    "0001628280-26-043531": "an officer's employment contract (Item 5.02, an 8-K/A)",
    "0001104659-26-078814": "a term loan prepayment (Item 8.01)",
    "0001628280-26-047782": "an officer's separation agreement (Item 5.02)",
    "0001628280-26-058513": "a contract manufacturing arrangement with Philip Morris USA (Item 7.01): text",
    "0001628280-26-060822": "the Barclays slides (Item 7.01): the revised forecast of the same day's press release, no other figure"}
for r in sorted(FILINGS.values(), key=lambda r: (r[1], r[3])):
    if not (START <= r[0] <= CUT and r[2].startswith("8-K")) or r[3] in READ:
        continue
    assert r[3] in WHY, (r[3], r[0], "an 8-K not yet read")
    day, filed = published(r[3])
    adds_nothing.append({"accession": r[3], "published": day, "filed": filed, "why": WHY[r[3]]})
assert set(WHY) == {x["accession"] for x in adds_nothing}, set(WHY) ^ {x["accession"] for x in adds_nothing}
adds_nothing.sort(key=lambda x: x["published"])

# ── the live themes read on the filings: CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION, EV, CRYPTO, GENAI (live 2022-11-30) and
#    GLP1 (live 2023-08-08), each on every 10-K of the range (the reading of the latest 10-K public on a date stands) ──────────────
CLIMATE = r"Government mandated prices[^.]*the impact of climate change may increase the cost or reduce the quality of the tobacco and other agricultural products used to manufacture our products\."
CLIMATE2 = r"These business practices are intended to mitigate the risk that climate change could influence weather patterns in ways that negatively impact the quality or cost of the agricultural products used to manufacture our products\."
ECOM_DIST = r"Our own e-commerce infrastructure[^;.]*"
theme_reads = []


SENT = {}


def first(rx, txt, keys):
    """The first match of `rx` within one sentence of `txt` (the text cut after each period: every pattern stops at a period) that
    holds one of `keys` (a literal prefilter, case aside)."""
    if txt not in SENT:
        SENT[txt] = re.split(r"(?<=\.) ", txt)
    for x in SENT[txt]:
        if not any(k in x.lower() for k in keys):
            continue
        m = re.search(rx, x)
        if m:
            return m.group(0).strip()
    return None


for v, fy in zip(vintages, sorted(TENK)):
    K = path(TENK[fy], "10-K__*.rows.txt")
    raw = alltext(K)
    txt = raw.lower()
    tenk = f"the FY{fy} 10-K"
    assert "streaming" not in txt and "electric vehicle" not in txt and not re.search(r"crypto|blockchain|bitcoin|digital currenc", txt), fy
    assert not re.search(r"glp-1|glp1|semaglutide|obesity", txt), fy
    clim = first(CLIMATE, raw, ["climate change may"]) or first(CLIMATE2, raw, ["climate change could"])
    clim_kind = "its own leaf costs"
    if not clim:   # the FY2025 10-K names climate once, in an incentive metric
        clim = first(r"Operational Sustainability \(10% weight\):[^;]*;[^;]*tackling climate change", raw, ["operational sustainability"])
        clim_kind = "an incentive compensation metric"
    assert clim, fy
    quote(K, clim)
    ecom = first(ECOM_DIST, raw, ["e-commerce infrastructure"])
    cloud = first(r"[^.]*\bcloud\b[^.]*\.", raw, ["cloud"])
    ai = first(r"[^.]*(?:artificial intelligence|generative AI|\bAI\b)[^.]*\.", raw, ["artificial intelligence", "generative", " ai"])
    reads = [
        ("CLOUD", f"out of scope: an international tobacco company; {tenk} names the cloud only as: '{quote(K, cloud)}'" if cloud else
                  f"out of scope: an international tobacco company, and {tenk} does not contain the word 'cloud' (asserted)"),
        ("ECOMMERCE", f"out of scope: a tobacco manufacturer, not a retailer or distributor, and {tenk} names e-commerce as its own channel: "
                      f"'{quote(K, ecom)}'" if ecom else
                      f"out of scope: a tobacco manufacturer, not a retailer or distributor; {tenk} names no e-commerce infrastructure"),
        ("STREAMING", f"out of scope: no pay-TV or media business, and {tenk} does not contain the word 'streaming' (asserted)"),
        ("ENERGY_TRANSITION", f"out of scope: PMI holds no oil, gas or coal reserves and no refining; {tenk}'s climate words are "
                              f"{clim_kind}: '{clim}'"),
        ("EV", f"out of scope: no powertrain, auto parts or fuel retail business, and {tenk} does not contain 'electric vehicle' (asserted; "
               "its 'electronic devices' are its own heated tobacco and e-vapor products)"),
        ("CRYPTO", f"out of scope: no payments network, bank, exchange or remittance business, and {tenk} contains no 'crypto', "
                   "'blockchain', 'bitcoin' or 'digital currency' (asserted)"),
        ("GENAI", f"out of scope: no software seats, IT services, BPO, professional information, search or education content; {tenk} names "
                  f"AI only as: '{quote(K, ai)}'" if ai else
                  f"out of scope: no software seats, IT services, BPO, professional information, search or education content, and {tenk} "
                  "does not contain 'artificial intelligence' or 'AI' (asserted)"),
        ("GLP1", f"out of scope: no snacks, beverages or medical devices whose demand GLP-1 drugs reduce, and {tenk} contains no 'GLP-1', "
                 "'semaglutide' or 'obesity' (asserted)")]
    for theme, reading in reads:
        theme_reads.append({"theme": theme, "published": v["published"], "source": v["source"], "reading": reading})
theme_reads.sort(key=lambda x: x["published"])

# ── assemble: append, every earlier fact unchanged ────────────────────────────────────────────────────────────────────────────
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + (" Extended to 2026 by retro/generators/pm/gen_pm_2226.py (retro/README.md, \"PM 2022-2026\"): the Q4 2021 to "
                            "Q3 2026 releases (each Q4 release's year until its 10-K), the FY2021-FY2025 10-Ks (three statement years "
                            "each), the 8-K forecast revisions and reaffirmations, the net revenue and operating margin assumptions, the "
                            "dividend increases, the repurchase texts and the theme readings, appended; every 2008-2021 fact unchanged.")
F["sources"] = dict(sorted({**BASE["sources"], **SOURCES}.items(), key=lambda kv: (kv[1]["published"], kv[0])))
F["history_vintages"] = BASE["history_vintages"] + vintages
F["prints"] = BASE["prints"] + prints
F["guide_words"] = BASE["guide_words"] + sorted(guide_words, key=lambda x: x["published"])
F["dividends"] = BASE["dividends"] + dividends
F["adds_nothing"] = BASE["adds_nothing"] + adds_nothing
F["guides"] = BASE["guides"] + guides
F["buyback_programs"] = BASE["buyback_programs"] + buyback_programs
F["theme_reads"] = BASE["theme_reads"] + theme_reads
for k in ("history_vintages", "prints", "guide_words", "dividends", "guides", "buyback_programs", "theme_reads"):
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), k
assert base_of(F) == BASE0, "an earlier fact changed"
out = json.dumps(F, indent=1, ensure_ascii=False) + "\n"
if A.check:
    assert out == json.dumps(COMMITTED, indent=1, ensure_ascii=False) + "\n", "the committed sheet differs from the regenerated one"
    print("--check: the committed sheet is reproduced byte for byte")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
ck = os.path.join(SP, "checklist_pm_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{len(prints)} prints, {len(vintages)} vintages, {len(guides)} guides, {len(guide_words)} guide words, {len(dividends)} dividends, "
      f"{len(SOURCES)} sources; {ck}: {sum(len(v) for v in CHECK.values())} strings")
for pr in prints:
    g = pr["guide"]
    print(pr["quarter"], pr["published"], {k: pr[k] for k in ("sales_pct", "sales_xc_pct", "vol_pct", "gross_margin_bp", "opex_gap_pp",
                                                              "op_margin_bp")}, pr["raw"]["dil_sh_m"], g["fy"], g["eps"],
          g.get("rev_growth"), g.get("margin_step_bp"), (pr["fy_actual"]["eps_gaap"], pr["fy_actual"]["one_off_test"]["listed_charges_m"],
                                                          pr["fy_actual"]["one_off_test"]["listed_benefits_m"]) if "fy_actual" in pr else "")
for x in guides:
    print("8-K", x["published"], x["fy"], x["eps"])
for v in vintages:
    print(v["source"], v["published"], v["kind"], v["eps_normalized"], v["diluted_shares_m"], v["fcf_b"], v["op_margin"])
for t in theme_reads:
    print(t["published"], t["theme"], t["reading"][:160])
