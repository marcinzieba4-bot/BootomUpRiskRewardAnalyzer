#!/usr/bin/env python3
"""
Extend retro/facts/PRU.json to 2022-2026 from Prudential Financial, Inc.'s own SEC filings (CIK 1137774).

    python3 -I retro/generators/pru/gen_pru_2022.py --filings <dir> [--out retro/facts/PRU.json]

It first runs gen_pru_2018.py (2008-2021), requires that sheet byte for byte (SHA-256 below), and only appends to its lists. Downloads: those of
the docstrings of the four earlier generators, then

    python3 retro/tools/edgar.py fetch 1137774 <dir> --from 2022-01-01 --to 2026-12-31 --forms 10-K 10-K/A 10-Q 10-Q/A 8-K 8-K/A

Every figure is read from its own labelled row; rates and ratios are computed here and again by the builder; every row and quotation is
asserted in its filing and written to <dir>/checklist_pru.json (all ranges). No filing accepted after 2026-12-18 is used.

What the range adds to the rules of the earlier generators (retro/README.md, "PRU 2022-2026"; decided before any model of the range was built or
scored):
  - FY2021 stays at GAAP $19.51: its goodwill charge ($837M after tax) and a gain on a joint venture are far below the year's income;
  - FY2022 is a loss, $(3.93) a share, and out from its 10-K. It stays a loss without the goodwill charge of $713M, and two sales added gains. The
    company's adjusted figure is a profit, but it leaves out realized losses and market marks, which recur (the FY2008, FY2013 and FY2020 reading);
  - the new accounting for long-duration contracts, adopted on 2023-01-01, restates 2021 and 2022 only. The supplement of 2023-04-13 gives both
    years on it, so it is a vintage of its own (the reading of the supplement of 2012-04-26): FY2021 becomes $22.40, FY2022 $(4.49);
  - from 2023 the statement has two rows more. The change in value of market risk benefits is counted with realized gains and losses, and the
    change in estimates of the liability for future policy benefits with policyholders' benefits: both were inside those lines before;
  - the 10-Ks from FY2021 on have no five-year table and no quarterly table: revenue comes from the three-year statement, and a fourth quarter is checked
    against the supplement's reconciliation to GAAP;
  - no filing of the range gives an outlook in numbers for a year's earnings per share.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_pru as G  # noqa: E402
import gen_pru_2014 as L  # noqa: E402
import gen_pru_2018 as N  # noqa: E402
from gen_pru import M, US, derived, num, pct, r1  # noqa: E402

BASE_SHA = "1927f233fb85ea6ab2d6db42e7174f91ca9310e4319363de321b7e3d873fa16a"      # the 2008-2021 sheet
CLOSED = {"2022-01-17", "2022-02-21", "2022-04-15", "2022-05-30", "2022-06-20", "2022-07-04", "2022-09-05", "2022-11-24", "2022-12-26",
          "2023-01-02", "2023-01-16", "2023-02-20", "2023-04-07", "2023-05-29", "2023-06-19", "2023-07-04", "2023-09-04", "2023-11-23", "2023-12-25",
          "2024-01-01", "2024-01-15", "2024-02-19", "2024-03-29", "2024-05-27", "2024-06-19", "2024-07-04", "2024-09-02", "2024-11-28", "2024-12-25",
          "2025-01-01", "2025-01-09", "2025-01-20", "2025-02-17", "2025-04-18", "2025-05-26", "2025-06-19", "2025-07-04", "2025-09-01", "2025-11-27", "2025-12-25",
          "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25"}
r_, q_, x_ = L.r_, L.q_, L.x_
k_ = lambda y, acc: (acc, "tenk", "10-K__*", L.TK.format(y), f"{y - 2}-{y} EPS, revenue and diluted share counts, the business; the Q4 {y} print")
xe = lambda acc, d, ex, item, sup: (acc, "eightk", f"EX-{ex}__*", f"Prudential Financial 8-K of {d} ({item}, exhibit {ex})", sup)
# id: (accession, folder, main-document glob, title, what it supports); the dates come from the acceptance times in <dir>/allrows.json
NEW = {
    "PR188": r_("Q4 2021", "0001137774-22-000005"),
    "PR189": x_("0001137774-22-000005", "2022-02-03", "Item 7.01", "the quarterly dividend of $1.20"),
    "PR190": k_(2021, "0001137774-22-000038"),
    "PR191": x_("0001193125-22-092967", "2022-04-01", "Items 7.01 and 8.01", "the sale of a block of variable annuities completed"),
    "PR192": x_("0001193125-22-094497", "2022-04-04", "Items 2.01 and 7.01", "the sale of the full service retirement business completed"),
    "PR193": r_("Q1 2022", "0001137774-22-000046"),
    "PR194": q_("Q1 2022", "0001137774-22-000050"),
    "PR195": r_("Q2 2022", "0001137774-22-000076"),
    "PR196": q_("Q2 2022", "0001137774-22-000082"),
    "PR197": r_("Q3 2022", "0001137774-22-000106"),
    "PR198": q_("Q3 2022", "0001137774-22-000110"),
    "PR199": r_("Q4 2022", "0001137774-23-000011"),
    "PR200": x_("0001137774-23-000011", "2023-02-07", "Item 7.01", "the quarterly dividend of $1.25; the share repurchase programme for 2023"),
    "PR201": k_(2022, "0001137774-23-000040"),
    "PR202": xe("0001137774-23-000056", "2023-04-13", "99.1", "Item 7.01", "2021 and 2022 EPS, revenue and the end-2022 book value on the new accounting for long-duration contracts"),
    "PR203": r_("Q1 2023", "0001137774-23-000062"),
    "PR204": q_("Q1 2023", "0001137774-23-000067"),
    "PR205": r_("Q2 2023", "0001137774-23-000088"),
    "PR206": q_("Q2 2023", "0001137774-23-000094"),
    "PR207": x_("0001193125-23-230708", "2023-09-07", "Item 7.01", "a 20 percent interest in Prismic Life agreed"),
    "PR208": r_("Q3 2023", "0001137774-23-000114"),
    "PR209": q_("Q3 2023", "0001137774-23-000117"),
    "PR210": x_("0001193125-23-292641", "2023-12-11", "Item 8.01", "the share repurchase programme for 2024"),
    "PR211": r_("Q4 2023", "0001137774-24-000007"),
    "PR212": x_("0001137774-24-000007", "2024-02-06", "Item 7.01", "the quarterly dividend of $1.30"),
    "PR213": k_(2023, "0001137774-24-000045"),
    "PR214": r_("Q1 2024", "0001137774-24-000064"),
    "PR215": q_("Q1 2024", "0001137774-24-000068"),
    "PR216": r_("Q2 2024", "0001137774-24-000147"),
    "PR217": q_("Q2 2024", "0001137774-24-000151"),
    "PR218": r_("Q3 2024", "0001137774-24-000243"),
    "PR219": q_("Q3 2024", "0001137774-24-000247"),
    "PR220": x_("0001193125-24-274354", "2024-12-10", "Item 8.01", "the share repurchase programme for 2025"),
    "PR221": x_("0001193125-25-010444", "2025-01-22", "Item 7.01", "a second reinsurance with Prismic Life agreed"),
    "PR222": r_("Q4 2024", "0001137774-25-000021"),
    "PR223": x_("0001137774-25-000021", "2025-02-04", "Item 7.01", "the quarterly dividend of $1.35"),
    "PR224": k_(2024, "0001137774-25-000044"),
    "PR225": r_("Q1 2025", "0001137774-25-000057"),
    "PR226": q_("Q1 2025", "0001137774-25-000060"),
    "PR227": r_("Q2 2025", "0001137774-25-000104"),
    "PR228": q_("Q2 2025", "0001137774-25-000108"),
    "PR229": r_("Q3 2025", "0001137774-25-000174"),
    "PR230": q_("Q3 2025", "0001137774-25-000178"),
    "PR231": x_("0001193125-25-314231", "2025-12-10", "Item 8.01", "the share repurchase programme for 2026"),
    "PR232": x_("0001193125-26-015991", "2026-01-20", "Item 7.01", "the findings of an investigation at Prudential of Japan"),
    "PR233": r_("Q4 2025", "0001137774-26-000012"),
    "PR234": x_("0001137774-26-000012", "2026-02-03", "Item 7.01", "the quarterly dividend of $1.40"),
    "PR235": xe("0001137774-26-000012", "2026-02-03", "99.3", "Item 7.01", "new sales suspended at Prudential of Japan"),
    "PR236": k_(2025, "0001137774-26-000048"),
    "PR237": xe("0001193125-26-166839", "2026-04-21", "99.1", "Items 2.02 and 7.01", "the suspension at Prudential of Japan extended"),
    "PR238": r_("Q1 2026", "0001137774-26-000093"),
    "PR239": q_("Q1 2026", "0001137774-26-000095"),
    "PR240": r_("Q2 2026", "0001137774-26-000170"),
    "PR241": q_("Q2 2026", "0001137774-26-000176"),
    "PR242": xe("0001193125-26-418407", "2026-10-09", "99.1", "Item 7.01", "the orders of the Japanese regulator"),
    "PR243": x_("0001193125-26-425703", "2026-10-20", "Items 7.01 and 8.01", "the sale of the Brazilian and Mexican businesses agreed"),
    "PR244": r_("Q3 2026", "0001137774-26-000219"),
    "PR245": q_("Q3 2026", "0001137774-26-000221"),
    "PR246": xe("0001193125-26-480753", "2026-11-30", "99.1", "Item 7.01", "the business improvement plans submitted in Japan"),
}
SESSION = {"PR191", "PR213"}                          # accepted while the market was open: public before that day's close
TENK = {"PR190": 2021, "PR201": 2022, "PR213": 2023, "PR224": 2024, "PR236": 2025}
RECAST = "PR202"                                       # the supplement on the new accounting, between two 10-Ks
KEYS = L.KEYS


def statement(f, title, years, at=0, n=2):
    """The consolidated statement of operations with this period line: {line: [the year, a year before]} and the rows used. From 2023 it holds the change in
    value of market risk benefits (counted with realized gains and losses) and the change in estimates of the liability for future policy benefits
    (counted with policyholders' benefits)."""
    i = next(k for k, x in enumerate(f.lines) if x.startswith(title) and re.match(r"(Unaudited Interim )?Consolidated Statements of Operations$", f.lines[k - 1]))
    head = " ".join(f.lines[i + 1:i + 5])
    assert f"{years[0]} | {years[1]}" in head, (f.sid, title, head)
    f.quote(f.lines[i])
    pick = lambda x: [x[at], x[at + 1]]
    v, rows = {}, [f.lines[i]]
    lab = {**L.LINES, "gains": r"Realized investment gains \(losses\), net"}
    for k, w in lab.items():
        r, x = f.row(w, n, i, i + 32)
        v[k] = pick(x)
        rows.append(r)
    new = any(x.startswith("Change in value of market risk benefits") for x in f.lines[i:i + 32])
    assert new == (years[0] >= 2023), (f.sid, title, "the rows of the new accounting")
    for k, w in (("gains", "Change in value of market risk benefits, net of related hedging gains"), ("ben", "Change in estimates of liability for future policy benefits")) if new else ():
        r, x = f.row(w, n, i, i + 32)
        v[k] = [a + b for a, b in zip(v[k], pick(x))]
        rows.append(r)
    other = [f.row(w, n, i, i + 32) for w in ("Asset management and service fees", "Other income")]
    v["other"] = [sum(pick(x)[a] for _, x in other) for a in (0, 1)]
    rows += [r for r, _ in other]
    for a in (0, 1):
        assert abs(sum(v[k][a] for k in ("prem", "fees", "nii", "gains", "other")) - v["rev"][a]) <= 1, (f.sid, title, "revenue components")
        assert abs(v["rev"][a] - v["exp"][a] - v["pre"][a]) <= 1, (f.sid, title, "revenues less expenses")
    assert not any(re.search("discontinued operations", x, re.I) for x in f.lines[i:i + 40])
    return {"v": v, "rows": rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "facts", "PRU.json"))
    a = ap.parse_args()

    # ── the 2008-2021 sheet, unchanged ──
    fd, tmp = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    argv, sys.argv = sys.argv, ["gen_pru_2018.py", "--filings", a.filings, "--out", tmp]
    N.main()
    sys.argv = argv
    raw0 = open(tmp, "rb").read()
    os.remove(tmp)
    assert hashlib.sha256(raw0).hexdigest() == BASE_SHA, ("the 2008-2021 facts must stay as built", hashlib.sha256(raw0).hexdigest())
    facts, base = json.loads(raw0), json.loads(raw0)

    # ── dates from the acceptance times ──
    acc_t = {x[3]: x[1] for x in json.load(open(os.path.join(a.filings, "allrows.json")))}

    def dated(sid, acc):
        t = datetime.fromisoformat(acc_t[acc].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
        stamp, day, hour = t.strftime("%Y-%m-%d %H:%M"), t.date(), t.hour + t.minute / 60
        assert "2022-01-01" <= day.isoformat() <= "2026-12-18" and day.weekday() < 5 and day.isoformat() not in CLOSED, (sid, stamp)
        assert (9.5 <= hour < 16) == (sid in SESSION), (sid, stamp, "filed during market hours: decide its date")
        if sid in SESSION:
            return day.isoformat(), G.DURING.format(stamp)
        if hour < 9.5:
            return day.isoformat(), G.BEFORE.format(stamp)
        while True:
            day += timedelta(days=1)
            if day.weekday() < 5 and day.isoformat() not in CLOSED:
                return day.isoformat(), G.AFTER.format(stamp)

    for sid, (acc, sub, pat, title, sup) in NEW.items():
        G.SRC[sid] = (acc, sub, pat, *dated(sid, acc), title, sup)
        facts["sources"][sid] = {"published": G.SRC[sid][3], "filed": G.SRC[sid][4], "title": title, "url": G.URL.format(nodash=acc.replace("-", ""), acc=acc), "supports": sup}
    F = {sid: G.Filing(a.filings, sid) for sid in ("PR186", *NEW)}
    SUP = {sid: G.Filing(a.filings, sid, "EX-99.2__*") for sid in ("PR188", "PR199", "PR211", "PR222", "PR233")}      # the Q4 supplements
    pub = lambda sid: G.SRC[sid][3]
    assert [pub(s) for s in G.SRC] == sorted(pub(s) for s in G.SRC), "source ids follow publication order"
    Q = lambda sid, s: "'" + F[sid].quote(s) + "'"
    day = lambda sid: G.SRC[sid][4].split()[1]          # the day the filing was accepted
    FILED = {**{s: f"FY{y} 10-K" for s, y in TENK.items()}, RECAST: f"supplement of {day(RECAST)}"}

    # ── the annual statements (three years each) and the note on earnings per share ──
    Y, EPS, REV3, SH = {}, {}, {}, {}
    for sid, y in TENK.items():
        f, title = F[sid], f"Years Ended December 31, {y}, {y - 1} and {y - 2}"
        Y[sid] = statement(f, title, (y, y - 1), n=3)
        assert "Selected Financial Data" not in f.flat
        i = next(k for k, x in enumerate(f.lines) if x.startswith(title))
        j = next(k for k in range(i, i + 45) if f.lines[k].startswith("Diluted earnings per share-Common Stock"))
        row, v = f.row(r"Net income \(loss\) attributable to Prudential Financial, Inc", 3, j, j + 3)
        EPS[sid] = {"v": dict(zip(range(y, y - 3, -1), v)), "row": row}
        row, v = f.row("Total revenues", 3, i, i + 15)
        REV3[sid] = {"v": dict(zip(range(y, y - 3, -1), v)), "row": row}
        k = next(k for k, x in enumerate(f.lines) if re.match(r"Diluted earnings per share(\(1\))?$", x.strip()))
        row, v = f.row(r"Net income \(loss\) attributable to Prudential Financial available", 9, k, k + 4)
        for z in range(3):
            assert v[3 * z + 2] == EPS[sid]["v"][y - z], (sid, y - z, "the note's EPS against the statement")
            SH[(sid, y - z)] = (v[3 * z + 1], row)
    assert EPS["PR190"]["v"] == {2021: 19.51, 2020: -1.00, 2019: 10.11} and EPS["PR236"]["v"] == {2025: 9.99, 2024: 7.50, 2023: 6.74}

    # ── the supplement of 2023-04-13: 2021 and 2022 on the new accounting; its reconciliation gives the statement's lines on the GAAP basis ──
    f = F[RECAST]
    row, v = f.row(r"Net income \(loss\) \(diluted\)", 6)
    EPS[RECAST] = {"v": {2022: v[5], 2021: v[4]}, "row": row}
    bvrow, v = f.row("Book value", 6)
    bv22 = v[5]
    i = next(k for k, x in enumerate(f.lines) if x.startswith("Twelve Months Ended December 31, 2022 | Twelve Months Ended December 31, 2021"))
    f.quote(f.lines[i])
    div22 = F["PR201"].row("Dividends to policyholders", 3, next(k for k, x in enumerate(F["PR201"].lines) if x.startswith("Years Ended December 31, 2022, 2021 and 2020")))

    def both(label, start=i, g=None):
        """The GAAP column (the last of each period) of a row of the reconciliation, two periods side by side."""
        r = next(x for x in (g or f).lines[start:start + 40] if re.match(label + r"[^|]*\|", x))
        w = [num(c) for c in r.split("|")[1:]]
        assert None not in w and len(w) % 2 == 0, r
        return (g or f).quote(r), [w[len(w) // 2 - 1], w[-1]]

    got = {k: both(lab) for k, lab in (("prem", "Premiums"), ("fees", "Policy charges and fee income"), ("nii", "Net investment income"), ("gains", r"Realized investment gains \(losses\), net"),
                                       ("mrb", "Change in value of market risk benefits"), ("other", "Asset management fees, commissions and other income"), ("rev", "Total revenues"),
                                       ("iab", "Insurance and annuity benefits"), ("est", "Change in estimates of liability for future policy benefits"), ("exp", "Total benefits and expenses"))}
    t = {k: x for k, (_, x) in got.items()}
    t["gains"] = [p + q for p, q in zip(t["gains"], t.pop("mrb"))]
    t["ben"] = [t["iab"][k] - div22[1][k] + t["est"][k] for k in (0, 1)]      # the line includes the dividends to policyholders
    t["pre"] = [p - q for p, q in zip(t["rev"], t["exp"])]
    assert all(abs(sum(t[k][z] for k in ("prem", "fees", "nii", "gains", "other")) - t["rev"][z]) <= 1 for z in (0, 1)) and EPS[RECAST]["v"] == {2022: -4.49, 2021: 22.40}
    Y[RECAST] = {"v": {**t, "tax": None}, "rows": [r for r, _ in got.values()] + [div22[0], bvrow]}
    REV3[RECAST] = {"v": {2022: t["rev"][0], 2021: t["rev"][1]}, "row": got["rev"][0]}
    # the fourth quarter of 2022 on the new accounting, the quarter before Q1 2023
    i4 = next(k for k, x in enumerate(f.lines) if x.strip() == "Three Months Ended December 31, 2022" and "RECONCILIATION" in " ".join(f.lines[k - 3:k]))
    r4 = next(x for x in f.lines[i4:i4 + 15] if x.startswith("Total revenues"))
    q4r = num(f.quote(r4).split("|")[-1])
    assert q4r == 13433

    # ── the years kept and left out, each on its own report ──
    v20 = base["history_vintages"][-1]
    head, tail = v20["normalization"].split("; 2016-2020 from the FY2020 10-K")
    keep = "; FY2017's $17.86 stays" + tail.split("; FY2017's $17.86 stays")[1].split("; the other years stay at GAAP")[0]
    recur = "; the other years stay at GAAP" + tail.split("; the other years stay at GAAP")[1]
    assert "FY2020 is a loss" in keep and recur.count("; ") == 1
    ni21 = F["PR190"].row(r"NET INCOME \(LOSS\) ATTRIBUTABLE TO PRUDENTIAL FINANCIAL, INC", 3)[1][0]
    F["PR190"].quote("the Company recognized a non-cash goodwill impairment pre-tax charge of $1,060 million, ($837 million after-tax) for Assurance IQ")
    F["PR190"].quote("resulting in a pre-tax gain of $378 million")
    assert ni21 == 7724
    kept21 = (f"; FY2021's $19.51 stays at GAAP: its one-offs, a goodwill charge of $837M after tax and a gain of $378M before tax on a joint venture (FY2021 10-K), are far below its {M(ni21)} of net income")
    f = F["PR201"]
    ni22 = f.row(r"NET INCOME \(LOSS\) ATTRIBUTABLE TO PRUDENTIAL FINANCIAL, INC", 3)[1][0]
    f.quote("resulted in a $903 million pre-tax ($713 million after-tax) non-cash impairment charge")
    f.quote("resulting in a pre-tax gain of $852 million")
    f.quote("The Company recognized a net pre-tax gain on sale of $620 million in 2022")
    aoi22 = F["PR199"].row("After-tax adjusted operating income", 4, next(k for k, x in enumerate(F["PR199"].lines) if x.startswith("Earnings per share of Common Stock:")))[1][2]
    assert ni22 == -1438 and -ni22 > 713 and aoi22 == 9.46, (ni22, aoi22)
    out22 = (f"; FY2022 is a loss on this basis, {M(ni22)}, and stays one without its goodwill charge of $713M after tax, while two sales added gains of $852M and $620M before tax (FY2022 10-K); the company's "
             f"adjusted ${aoi22:.2f} leaves out realized losses and market marks, which recur, so the year has no P/E")
    seam = "; 2021 and 2022 are restated for the accounting for long-duration insurance contracts adopted on January 1, 2023, and years before 2021 are not, a seam"
    kept21r = kept21.replace("FY2021's $19.51 stays", "FY2021's $22.40 ($19.51 before the new accounting) stays").replace(M(ni21) + " of net income", M(ni21) + " of net income as first reported")
    assert kept21r.count("$22.40") == 1 and "first reported" in kept21r
    NORM = {"PR190": keep + kept21 + recur, "PR201": keep + kept21 + out22 + recur}
    NORM.update(dict.fromkeys((RECAST, "PR213", "PR224", "PR236"), seam + keep + kept21r + out22.replace("FY2022 is a loss on this basis,", "FY2022 is a loss on this basis, as first reported") + recur))
    old = "no filing recasts the earlier years' EPS."
    assert head.count(old) == 1
    HEAD = {s: head if s in ("PR190", "PR201") else head.replace(old, "no filing recasts the earlier years' EPS for that.") for s in NORM}

    # ── the business and the themes, each read on the 10-K in force ──
    LEAD = "Prudential Financial, Inc. (“Prudential Financial” or “PFI”), a global financial services leader and premier active global investment manager with approximately ${} trillion of assets under management as of December 31, {}, has operations in the United States, Asia, Europe and Latin America."
    AUM = {"PR190": "1.742", "PR201": "1.377", "PR213": "1.450", "PR224": "1.512", "PR236": "1.609"}
    COMP = "In each of our businesses, we face intense competition"
    CYC = re.compile(r"(counter[- ]?|non-|consumer )cyclical", re.I)          # sectors of the bond portfolio only
    climate = "climate change regulation may affect the prospects of companies and other entities whose securities we hold"
    online = "Shoppers can price and purchase many of Assurance IQ’s offerings completely online, without the involvement of an agent."
    attack = "affecting the internet, cloud services, and/or other financial services industry infrastructure"
    why, themes, cloud = {}, {}, {}
    for sid, y in TENK.items():
        f, doc = F[sid], FILED[sid]
        left = [m.start() for m in re.finditer("cyclical", f.flat, re.I) if not CYC.search(f.flat[max(0, m.start() - 12):m.end()])]
        assert not left, (sid, "the filing calls something cyclical: read it", [f.flat[k - 80:k + 40] for k in left])
        why[sid] = f"'{f.quote(LEAD.format(AUM[sid], y))}' ({doc}); '{f.quote(COMP)}' (Item 1A); the filing calls neither the company nor its business as a whole cyclical, so DURABLE (label only)"
        count = lambda w, flags=re.I: len(re.findall(w, f.flat, flags))
        for w in (r"e-commerce|electronic commerce|online (retail|shop|sales)|internet retail", r"\bstreaming|cord-cutting|pay[- ]tv", r"electric (vehicle|car)|battery[- ]electric",
                  r"crypto|bitcoin|blockchain|digital (asset|currenc)|virtual currenc", r"GLP-1|obesity|weight[- ]loss"):
            assert not count(w), (sid, w)
        assert not count(r"\bEVs?\b", 0) and count("television") == (y <= 2022)
        assert count(r"\bclouds?\b") == (y >= 2022)
        cloud[sid] = (f"the {doc} does not mention cloud computing" if y < 2022 else
                      f"the {doc} names cloud services only among the targets of a cyber-attack ('{f.quote(attack)}'), not as a rival to what it sells")
        tv = "such as direct mail and television"
        themes[sid] = {"ECOMMERCE": f"the {doc} does not mention e-commerce or online retail" + (f"; online buying appears as a channel of its own insurance platform ('{f.quote(online)}'), not as a rival to its products" if y <= 2022 else ""),
                       "STREAMING": f"the {doc} does not mention streaming" + (f", and television only as a marketing channel ('{f.quote(tv)}')" if y <= 2022 else " or television"),
                       "ENERGY_TRANSITION": f"the {doc} names climate change regulation as a risk to what it invests in ('{f.quote(climate)}'), not to what it sells",
                       "EV": f"the {doc} does not mention electric vehicles", "CRYPTO": f"the {doc} does not mention cryptocurrencies"}
        if y == 2021:
            assert not count(r"artificial intelligence|machine learning|\bAI\b")
            themes[sid]["GENAI"] = f"the {doc} does not mention artificial intelligence"
        elif y == 2022:
            assert not count("generative")
            q = f.quote("including the development and use of artificial intelligence (“AI”), increase our information security risks and exposure")
            themes[sid]["GENAI"] = f"the {doc} names artificial intelligence as a subject for insurance regulators and as a security risk ('{q}'), not as a rival to what it sells"
        else:
            gen = " or Generative AI" if y < 2025 else ""
            use = f.quote(f"we expect to use AI{gen.replace(' or', ' and')} to help deliver products and services and support critical functions")
            riv = f.quote(f"Our competitors may also adopt AI{gen} more quickly or more effectively than we do, which could cause competitive harm.")
            themes[sid]["GENAI"] = f"the {doc} expects to use it ('{use}') and sees the danger in the pace of rivals ('{riv}'), not in AI replacing insurance or asset management"
        if y >= 2023:
            themes[sid]["GLP1"] = f"the {doc} does not mention weight-loss drugs"
    why[RECAST], cloud[RECAST] = why["PR201"], cloud["PR201"]
    themes[RECAST] = {**themes["PR201"], "GLP1": "the FY2022 10-K does not mention weight-loss drugs"}

    K0 = {"PR119": "FY2015 10-K", "PR131": "FY2016 10-K", **{s: f"FY{y} 10-K" for s, y in N.TENK.items()}, **FILED}

    def spans(src):
        """'2019-2021 from the FY2021 10-K, 2018 from ...', newest first."""
        out = []
        for y in sorted(src, reverse=True):
            if out and out[-1][0] == src[y]:
                out[-1][1] = y
            else:
                out.append([src[y], y, y])
        return ", ".join((f"{lo}" if lo == hi else f"{lo}-{hi}") + f" from the {K0[s]}" for s, lo, hi in out)

    def vintage(sid, bvps):
        y = TENK.get(sid, 2022)
        p, lbl, doc = facts["history_vintages"][-1], f"FY{y % 100:02d}", FILED[sid]
        t, years = Y[sid]["v"], [str(k) for k in range(y - 9, y + 1)]
        eps, src, out = {}, {}, {}
        for k in years:
            x = EPS[sid]["v"].get(int(k))
            src[k] = sid if x is not None else p["eps_sources"][k]
            if x is not None and x < 0:
                assert k in ("2020", "2022")
                out[k] = f"a loss, $({-x:.2f}) a share from continuing operations ({doc})"
            elif x is not None:
                eps[k] = x
            elif k in p["eps_excluded"]:
                out[k] = p["eps_excluded"][k]
            else:
                eps[k] = p["eps_normalized"][k]
        R = {str(k): x for k, x in REV3[sid]["v"].items()}
        S = {str(k): x for (s, k), x in SH.items() if s == sid}
        pf = [t["prem"][k] + t["fees"][k] for k in (0, 1)]
        note = f"{lbl} income (loss) from continuing operations before income taxes and equity in earnings of operating joint ventures {M(t['pre'][0])} / total revenues {M(t['rev'][0])}, the whole company ({doc})"
        margin = round(t["pre"][0] / t["rev"][0] * 100, 2)
        v = {"published": pub(sid), "sources": [sid] + (["PR201"] if sid == RECAST else []), "company": "Prudential Financial, Inc.", "exchange": "NYSE", "fy_label": lbl,
             "eps_normalized": eps, "eps_sources": src, "eps_excluded": out, "eps_first_excluded": {},
             "revenue_usd_b": {k: round(R[k] / 1000, 3) if k in R else p["revenue_usd_b"][k] for k in years}, "revenue_sources": {k: sid if k in R else p["revenue_sources"][k] for k in years},
             "diluted_shares_m": {k: S[k][0] if k in S else p["diluted_shares_m"][k] for k in years}, "shares_sources": {k: sid if k in S else p["shares_sources"][k] for k in years},
             "shares_rows": {k: S[k][1] if k in S else p["shares_rows"][k] for k in years}, "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": margin, "prev_fy_op_margin_note": note, "prev_fy_pretax_margin": margin, "prev_fy_pretax_margin_note": note,
             "prev_fy_benefit_ratio": round(t["ben"][0] / pf[0] * 100, 1), "prev_fy_sales_growth": r1(pct(t["rev"][1], t["rev"][0])), "prev_fy_pf_growth": r1(pct(pf[1], pf[0])),
             "tax_rate": round(t["tax"][0] / t["pre"][0], 4) if t["tax"] else p["tax_rate"],
             "tax_note": f"{lbl} income tax {M(t['tax'][0])} on pre-tax {M(t['pre'][0])} ({doc})" if t["tax"] else p["tax_note"] + ", as first reported",
             "pe_window_start": "2002-01-01", "fiscal_year": "years ended December 31", "rows": [EPS[sid]["row"], REV3[sid]["row"]] + Y[sid]["rows"]}
        new = sid not in ("PR190", "PR201")
        v["groups"] = [[n, round(t[k][0] / 1000, 3), r1(pct(t[k][1], t[k][0])) if min(t[k]) > 0 else None] for k, n in
                       (("prem", "Premiums"), ("fees", "Policy charges and fees"), ("nii", "Net investment income"), ("other", "Asset mgmt fees and other"), ("gains", "Realized gains, risk benefits" if new else "Realized investment gains"))]
        assert abs(sum(g[1] for g in v["groups"]) - t["rev"][0] / 1000) < 0.003 and 340 < min(v["diluted_shares_m"].values())
        v.update(groups_basis=f"{lbl} total revenues by line ({lbl} growth)", business_line=v20["business_line"], kind="DURABLE", why=why[sid],
                 normalization=f"{HEAD[sid]}; {spans(src)}{NORM[sid]}", book_value_ps=bvps, cloud_note=cloud[sid], theme_notes=themes[sid], revenue_basis="total revenues, USD bn: the whole company")
        return v

    # ── the prints: the statement from the 10-Q or 10-K, per-share figures from the results release before it ──
    prints, releases = facts["prints"], facts["releases"]
    ORD = {1: "Three Months Ended March 31, {} and {}", 2: "Three and Six Months Ended June 30, {} and {}", 3: "Three and Nine Months Ended September 30, {} and {}"}
    NINE = {2021: statement(F["PR186"], ORD[3].format(2021, 2020), (2021, 2020), at=2, n=4)}
    GAPS = {}

    def add(q, y, rel, doc, next_print, note=""):
        g, what, new = F[doc], "10-K" if q == 4 else "10-Q", y >= 2023
        if q < 4:
            title = ORD[q].format(y, y - 1)
            c = statement(g, title, (y, y - 1), n=2 if q == 1 else 4)
            if q == 3:
                NINE[y] = statement(g, title, (y, y - 1), at=2, n=4)
            v, rows, how = c["v"], c["rows"], "the 10-Q's statement of operations"
        else:                                              # the year less the nine months, both columns; the supplement's reconciliation to GAAP is the check
            n, t = NINE[y], Y[doc]
            v = {k: [t["v"][k][i] - n["v"][k][i] for i in (0, 1)] for k in KEYS}
            rows, how = t["rows"] + n["rows"], "the 10-K's year less the third quarter 10-Q's nine months"
            s = SUP[rel]
            i = next(k for k, x in enumerate(s.lines) if x.startswith(f"Three Months Ended December 31, {y} | Three Months Ended December 31, {y - 1}"))
            GAPS[y] = [p - x for p, x in zip(v["rev"], both("Total revenues", i, s)[1])]
            assert not any(GAPS[y]), (y, GAPS[y])
        f = F[rel]
        i = next(k for k, x in enumerate(f.lines) if x.lower().startswith("earnings per share of common stock"))
        n_ = 2 if q == 1 else 4
        eps = f.row(r"Net income (\(loss\) )?attributable to Prudential Financial, Inc", n_, i)
        assert not any(re.search("discontinued operations", x) for x in f.lines[i:i + 20])
        op = f.row(r"After-tax adjusted operating income", 2, i)
        sh = f.row(r"Weighted average number of outstanding [Cc]ommon shares (\(|- )diluted", 2, i)
        eq = f.row(r"GAAP book value \(total PFI equity\)", 2, i)
        bv1 = f.row(r"GAAP book value per [Cc]ommon share ?- ?diluted", 2, i)
        bx = f.row(r"GAAP book value excluding AOCI per share", 2, i)
        raw = {"revenue_m": v["rev"][0], "revenue_prior_m": v["rev"][1], "revenue_prev_q_m": q4r if (q, y) == (1, 2023) else prints[-1]["raw"]["revenue_m"],
               "premiums_m": v["prem"][0], "premiums_prior_m": v["prem"][1], "fees_m": v["fees"][0], "fees_prior_m": v["fees"][1], "nii_m": v["nii"][0], "nii_prior_m": v["nii"][1],
               "other_m": v["other"][0], "other_prior_m": v["other"][1], "benefits_m": v["ben"][0], "benefits_prior_m": v["ben"][1], "pretax_m": v["pre"][0], "pretax_prior_m": v["pre"][1],
               "bvps": bv1[1][0], "bvps_prior": bv1[1][1]}
        d = derived(raw)
        if q == 4:
            assert eps[1][2] == EPS[doc]["v"][y], (y, "the release's EPS for the year against the 10-K")
        sg = lambda x: "n/r" if x is None else f"{x:+.1f}%"
        marks = "realized investment gains (losses)" + (" and the change in value of market risk benefits" if new else "")
        bens = "policyholders' benefits" + (" with the change in estimates of the liability for future benefits" if new else "")
        p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": pub(doc), "source": doc, "extra_sources": [rel], "release": pub(doc), "release_time": G.SRC[doc][4], "raw": raw, **d,
             "bvps_now": raw["bvps"], "eps_q": eps[1][0], "eps_q_prior": eps[1][1], "op_eps_q": op[1][0], "op_eps_q_prior": op[1][1], "diluted_shares_m": sh[1][0],
             "next_print": next_print,
             "sales_note": f"total revenues {M(raw['revenue_m'])} vs {M(raw['revenue_prior_m'])} a year earlier ({sg(d['sales_pct'])}; the whole company, {how}), {marks} of {M(v['gains'][0])} vs {M(v['gains'][1])} in",
             "pf_note": f"premiums and policy charges {M(raw['premiums_m'] + raw['fees_m'])} ({sg(d['pf_pct'])}), premiums alone {M(raw['premiums_m'])} ({sg(d['prem_pct'])}); net investment income {M(raw['nii_m'])} ({sg(d['nii_pct'])}); "
                        f"asset management fees and other income {M(raw['other_m'])} vs {M(raw['other_prior_m'])}; {bens} {M(raw['benefits_m'])}, {d['ben']:.1f}% of premiums and policy charges",
             "eps_note": f"quarter net income (loss) per diluted share of Common Stock {US(eps[1][0])} vs {US(eps[1][1])}, with no discontinued operations; on the company's adjusted operating basis {US(op[1][0])} vs {US(op[1][1])}; "
                         f"pre-tax income (loss) from continuing operations {M(raw['pretax_m'])} vs {M(raw['pretax_prior_m'])}",
             "shares_note": f"{sh[1][0]:,.1f}M average diluted shares in the quarter; equity per diluted share {US(bv1[1][0])} vs {US(bv1[1][1])} a year earlier ({US(bx[1][0])} vs {US(bx[1][1])} without accumulated other comprehensive income)",
             "rows": list(dict.fromkeys(rows)) + list(dict.fromkeys([eps[0], op[0], sh[0], eq[0], bv1[0], bx[0]]))}
        if note:
            p["note"] = note
        prints.append(p)
        year = f" and {US(eps[1][2])} for {y}" if q == 4 else ""
        releases.append({"published": pub(rel), "source": rel, "quarter": p["quarter"], "tag": f"({p['quarter']} release public, its {what} not yet)",
                         "text": f"the release of {day(rel)} gives {p['quarter']} at {US(eps[1][0])} a share{year}; its supplement gives revenue lines on the GAAP basis but not policyholders' benefits as the statement of "
                                 f"operations has them, so the quarter{' and the year' if q == 4 else ''} count{'' if q == 4 else 's'} from the {what}",
                         "next": f"the {what} for {p['quarter']}, whose results release is public"})

    NEXT = {1: "Q2 {} earnings (early August)", 2: "Q3 {} earnings (early November)", 3: "Q4 {} earnings (early February)"}
    nx = lambda q, y: f"Q1 {y + 1} earnings (early May)" if q == 4 else NEXT[q].format(y)
    F["PR196"].quote("The Company recognized a pre-tax gain on sale of $852 million in the second quarter of 2022")
    sold = "other income holds a gain of $852M before tax on the block of variable annuities sold, and a gain on the full service retirement business (Q2 2022 10-Q)"
    F["PR204"].quote("Prior period amounts adjusted for the implementation of ASU 2018-12: Targeted Improvements to the Accounting for Long-Duration Contracts.")
    ldti = "both years are on the accounting for long-duration contracts adopted on January 1, 2023; the quarter before is taken from the supplement of " + day(RECAST)
    off = ", with corresponding offsets in policyholders’ benefits"
    prt = {"PR198": "premiums rose in the retirement business (" + Q("PR198", "This increase primarily reflected higher pension risk transfer premiums due to a significant sale in the current quarter" + off) + ")",
           "PR209": "premiums fell in the retirement business (" + Q("PR209", "This decrease primarily reflected lower pension risk transfer premiums due to a significant sale in the prior period and the impact of the reinsurance of certain structured settlement annuity contracts" + off) + ")",
           "PR215": "revenues of the institutional retirement business rose (" + Q("PR215", "primarily reflecting higher pension risk transfer premiums due to significant sales in the current quarter" + off) + ")",
           "PR219": "revenues of the institutional retirement business rose by $9,252M (" + Q("PR219", "primarily reflecting the impact of the reinsurance of certain structured settlement annuity contracts in the prior year period and higher pension risk transfer premiums due to new sales in the current period" + off) + ")",
           "PR230": "premiums fell (" + Q("PR230", "primarily reflecting lower pension risk transfer premiums due to lower sales in the current period") + ")"}
    F["PR219"].quote("Revenues from our Institutional Retirement Strategies business increased $9,252 million")
    for q, y, rel, doc, note in ((4, 2021, "PR188", "PR190", "the quarter holds a goodwill charge of $1,060M before tax ($837M after tax) for the insurance platform bought in 2019"),
                                 (1, 2022, "PR193", "PR194", ""), (2, 2022, "PR195", "PR196", sold), (3, 2022, "PR197", "PR198", prt["PR198"]),
                                 (4, 2022, "PR199", "PR201", "the quarter holds a goodwill charge of $903M before tax ($713M after tax) for the insurance platform bought in 2019"),
                                 (1, 2023, "PR203", "PR204", ldti), (2, 2023, "PR205", "PR206", ""), (3, 2023, "PR208", "PR209", prt["PR209"]), (4, 2023, "PR211", "PR213", ""),
                                 (1, 2024, "PR214", "PR215", prt["PR215"]), (2, 2024, "PR216", "PR217", ""), (3, 2024, "PR218", "PR219", prt["PR219"]), (4, 2024, "PR222", "PR224", ""),
                                 (1, 2025, "PR225", "PR226", ""), (2, 2025, "PR227", "PR228", ""), (3, 2025, "PR229", "PR230", prt["PR230"]), (4, 2025, "PR233", "PR236", ""),
                                 (1, 2026, "PR238", "PR239", ""), (2, 2026, "PR240", "PR241", ""), (3, 2026, "PR244", "PR245", "")):
        add(q, y, rel, doc, nx(q, y), note)
    bv = lambda y: next(p["bvps_now"] for p in prints if (p["q"], p["fy"]) == (4, y))
    for sid in ("PR190", "PR201", RECAST, "PR213", "PR224", "PR236"):
        facts["history_vintages"].append(vintage(sid, bv22 if sid == RECAST else bv(TENK[sid])))

    # ── dividends and capital (text only: no number of it enters a rule) ──
    q4 = lambda sid, x, q: {"published": pub(sid), "annual": round(4 * x, 2), "source": sid, "note": f"${4 * x:.2f} a year, four times the quarterly ${x:.2f} ({q})"}
    facts["dividends"] += [q4(s, x, Q(s, f"Today the Company announced the declaration of a quarterly dividend of ${x:.2f} per share of Common Stock"))
                           for s, x in (("PR189", 1.20), ("PR200", 1.25), ("PR212", 1.30), ("PR223", 1.35), ("PR234", 1.40))]
    C = lambda sid, text, *qs: {"published": pub(sid), "source": sid, "text": text.format(*[Q(s, q) for s, q in ((x if isinstance(x, tuple) else (sid, x)) for x in qs)])}
    auth = "has authorized the repurchase of up to $1.0 billion of its outstanding Common Stock during the period from January 1, {0} through December 31, {0}."
    facts["capital"] += [
        C("PR191", "the block of variable annuities is sold: {0}", "completed the previously announced sale of a portion of its in-force legacy variable annuities block"),
        C("PR192", "the full service retirement business is sold: {0}", "completed the previously announced sale of its Full Service Retirement Business"),
        C("PR200", "the Board {0}", auth.format(2023)),
        C("PR206", "a block of guaranteed universal life policies is to be reinsured: {0}", "These policies represent approximately 30% of the Company’s reserves on its in-force guaranteed universal life block of business."),
        C("PR207", "structured settlement annuities are to be reinsured with Prismic Life, in which the company {0}: {1}", "has agreed to purchase a 20 percent interest as a limited partner",
          "representing approximately $10 billion of statutory reserves as of June 30, 2023, subject to the receipt of regulatory approval"),
        C("PR210", "the Board {0}", auth.format(2024)),
        C("PR215", "the insurance platform bought in 2019 is given up: {0}", "In March 2024, the Company committed to a plan to exit the operations of AIQ"),
        C("PR219", "a second block of guaranteed universal life policies is to be reinsured: {0}", "These policies represent approximately 40% of the Company’s remaining statutory reserves on its in-force guaranteed universal life block of business"),
        C("PR220", "the Board {0}", auth.format(2025)),
        C("PR221", "whole life policies from Japan are to be reinsured with Prismic Life: {0}", "to reinsure an approximately $7 billion block of U.S. Dollar denominated Japan whole life products originated by the Company’s Japan insurance subsidiaries"),
        C("PR231", "the Board {0}", auth.format(2026)),
        C("PR232", "a Japanese subsidiary reported {0}", "the findings of an internal investigation into incidents of misconduct involving current and former employees of Prudential of Japan"),
        C("PR235", "sales in Japan stop for a time: {0}", "today announced a voluntary 90-day suspension of new sales activity at Prudential of Japan."),
        C("PR237", "the stop in Japan is extended: {0}", "a decision to voluntarily extend the suspension of new sales activity at Prudential of Japan by an additional 180 days"),
        C("PR239", "the stop in Japan has a price: {0}", "We estimate that the suspension of new sales as extended will result in a reduction of pre-tax adjusted operating income in the range of $525 to $575 million for 2026"),
        C("PR242", "the Japanese regulator has issued orders: {0}", "the business suspension order extends the period in which POJ cannot solicit new business to January 31, 2027"),
        C("PR243", "the Brazilian and Mexican businesses are to be sold {0}: {1}", "for an aggregate purchase price of approximately $4.025 billion in cash, subject to certain closing adjustments",
          "The Company expects the transaction to close in the second half of 2027"),
        C("PR245", "the stop in Japan has a new price: {0}", "will result in a reduction of pre-tax adjusted operating income of approximately $500 million for 2026"),
        C("PR246", "the Japanese companies {0}", "submitted business improvement plans in accordance with the business improvement orders issued by the Financial Services Agency on October 9, 2026"),
    ]
    facts["_doc"] = base["_doc"].replace("gen_pru_2014.py and gen_pru_2018.py", "gen_pru_2014.py, gen_pru_2018.py and gen_pru_2022.py")
    assert facts["_doc"] != base["_doc"]

    # ── the earlier facts are unchanged ──
    for k, x in base.items():
        if isinstance(x, list):
            assert facts[k][:len(x)] == x, (k, "an earlier fact changed")
        elif k == "sources":
            assert all(facts[k][s] == y for s, y in x.items())
        elif k != "_doc":
            assert facts[k] == x, k
    for k in ("history_vintages", "prints", "releases", "dividends", "capital"):
        assert [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), (k, "publication order")
    json.dump(facts, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(G.CHECK, open(os.path.join(a.filings, "checklist_pru.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: " + ", ".join(f"{len(facts[k])} {k}" for k in ("history_vintages", "prints", "releases", "guides", "dividends", "capital", "sources")) + f"; {sum(map(len, G.CHECK.values()))} strings to verify")
    print("the fourth quarters against the supplements' reconciliation to GAAP:", GAPS)
    for v in facts["history_vintages"][len(base["history_vintages"]):]:
        print(v["published"], v["fy_label"], v["eps_normalized"], list(v["eps_excluded"]), v["prev_fy_op_margin"], v["prev_fy_benefit_ratio"], v["book_value_ps"], v["revenue_usd_b"], v["diluted_shares_m"])
    for p in prints[len(base["prints"]):]:
        print(p["quarter"], p["published"], *(p[k] for k in ("sales_pct", "seq_pct", "pf_pct", "ben_bp", "nii_pct", "bvps_pct", "pretax_margin_bp", "eps_q", "eps_q_prior", "op_eps_q", "bvps_now")))


if __name__ == "__main__":
    main()
