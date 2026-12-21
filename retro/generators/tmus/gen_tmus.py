#!/usr/bin/env python3
"""Read TMUS SEC submissions split by retro/tools/edgar.py. See README.md."""
import argparse
from collections import defaultdict
from copy import deepcopy
import datetime as dt
import json
from pathlib import Path
import re
import sys

RETRO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RETRO / "tools"))
import edgar

CIK = 1283699
UNTIL = "2026-12-11"
CHECKS = defaultdict(list)
SOURCES = {}


def number(cell):
    if cell in ("—", "–", "-"):
        return 0
    cell = cell.replace(",", "").replace("$", "").replace("%", "").replace("(", "-").replace(")", "")
    return float(cell) if "." in cell else int(cell)


def verify(path, text):
    if text not in CHECKS[str(path)]:
        CHECKS[str(path)].append(text)
    return text


def matching(lines, pattern):
    return [line for line in lines if re.search(pattern, line, re.I)]


def document(directory, kind):
    found = list(directory.glob(kind + "__*.rows.txt"))
    assert len(found) == 1, (directory, kind, found)
    return found[0]


def source(sid, row, trading, title, supports, *docs):
    filed, acceptance, form, acc, primary = row[:5]
    date, time = edgar.published(acceptance, trading)
    base = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/"
    SOURCES[sid] = dict(published=date, title="T-Mobile US, Inc. " + title, url=base + primary,
                        filed=time, accession=acc, supports=supports)
    if docs:
        SOURCES[sid]["exhibits"] = [base + x.name.split("__")[1].removesuffix(".rows.txt") + ".htm" for x in docs]
    return date


def statement(path, fy, q=0):
    """As-reported columns, without the separate GAAP bridge, pro forma or highlights tables."""
    lines = path.read_text().splitlines()
    # Find the statements by their diluted EPS and consecutive weighted-average share rows.
    start = [i for i, line in enumerate(lines) if line.startswith("Diluted | ") and
             re.match(r"Diluted \| [\d,]{9,}", line)]
    assert start and (not q or len(start) == 1), (path, start)
    end = start[0]
    begin = max(i for i, s in enumerate(lines[:end]) if s.startswith("Total service revenues"))
    rows = lines[begin-6:end+1]
    n = 3 if q in (0, 1) else 5
    def read(label, which=0):
        hits = matching(rows, "^" + label + r"(?: ?\(1\))? \| ")
        assert hits, (path, label, rows)
        row = verify(path, hits[which])
        values = [number(cell) for cell in row.split(" | ")[1:]]
        assert n == len(values), (path, row, n)
        return values

    result = dict(revenue=read("Total revenues"), service=read("Total service revenues"),
                  equipment=read("Equipment revenues"), other=read("Other revenues"),
                  service_cost=read("Cost of services, exclusive of depreciation and amortization shown separately below"),
                  op=read(r"Operating income(?: \(loss\))?"), expense=read("Total operating expenses?"),
                  pretax=read(r".*before income taxes"), net=read(r"Net (?:\(loss\) )?income(?: \(loss\))?"),
                  tax=read(r"Income tax [^|]+"), diluted_eps=read("Diluted"), shares=read("Diluted", -1))
    if matching(rows, r"^Continuing operations \|"):
        result["diluted_eps"] = read("Continuing operations", -1)
        result["net"] = read(r"[^|]+from continuing operations")
    records = []
    for i in range(n):
        record = {k: v[i] for k, v in result.items()}
        assert record["op"] == record["revenue"] - record.pop("expense"), path
        assert record["revenue"] == record["equipment"] + record["service"] + record["other"], path
        assert abs(record["tax"]) == abs(record["pretax"] - record["net"]), path
        record["tax"] = record["pretax"] - record["net"]
        record["shares"] /= 1_000_000
        records.append(record)
    if q:
        # The factbook's multi-quarter churn table runs chronologically, unlike the income statement.
        # Its last two columns, except in Q1, are cumulative figures.
        churn = matching(lines, r"^(?:Branded )?postpaid (?:phone|account) churn \|")
        assert len(churn) == 1, (path, churn)
        measure = "account_churn" if "account" in churn[0] else "phone_churn"
        v = [number(x) for x in verify(path, churn[0]).split(" | ")[1:]]
        assert len(v) == 4 + q + 2 * (q != 1), (path, v)
        records[0][measure], records[2][measure] = v[q+3], v[q-1]
        dates = [dt.date(y, m, 30 if m in (6, 9) else 31) for y, m in [(fy, q*3), (fy-1, q*3)]]
        for date in dates:
            header = date.strftime("%B %d, %Y")
            assert any(header in line.replace(",", ", ").replace("  ", " ") for line in lines[begin-16:begin]), (path, header)
    return records


def ebitda(path, fy, q):
    """Display these guides, never substitute them for consolidated revenue, EPS or margin."""
    lines = path.read_text().splitlines()
    measure = "Core Adjusted EBITDA" if (fy, q) >= (2020, 4) else "Adjusted EBITDA"
    period = "FY" + str(fy + (q == 4))
    if fy == 2020 and q != 4:
        period = "'Q2 2020'" if q == 1 else "H2 2020"
    for line in lines:
        hit = re.search(measure + r"[^$]{0,135}?\$(\d+\.\d+)(?: billion)? (?:and|to|-) \$(\d+\.\d+) billion", line, re.I)
        if hit and re.search("target|expect|guidance|range", line, re.I):
            quote = hit[0]
            if (fy, q) == (2020, 1):
                quote += " in Q2 2020."
                assert quote in line
            if period == "FY2018":
                excerpt(path, "Including the estimated impact of the new revenue standard, Adjusted EBITDA")
                measure += " before the new revenue standard"
            if (fy, q) == (2018, 4):
                assert "excluding the impact of the new lease standard" in quote
                measure += " before the new lease standard"
            return dict(period=period, metric=measure, range_b=list(map(float, hit.groups())),
                        quote=verify(path, quote))
    raise ValueError(f"{path}: missing EBITDA guidance")


def calibration(filings):
    """The accounting acquirer's available 10-K history, frozen when FY2015 first qualifies."""
    years = defaultdict(dict)
    for fy in range(2013, 2016):
        path = filings[fy]
        lines = path.read_text().splitlines()
        for name, pattern, n in [
            ("revenue", r"Total revenues", 5), ("service", r"Total service revenues", 5),
            ("op", r"Operating income \(loss\)", 5),
            ("service_cost", "Cost of services, exclusive of depreciation and amortization shown separately below", 3),
            ("phone_churn", "Branded postpaid phone churn", 3),
        ]:
            if name == "phone_churn" and fy == 2013:
                continue  # The broader postpaid churn statistic includes non-phone customers.
            hit = matching(lines, "^" + pattern + r" \| ")[0]
            vals = verify(path, hit).split(" | ")[1:1+n]
            assert len(vals) == n
            for i, val in enumerate(vals):
                y = years[str(fy-i)]
                if name in y:
                    assert y[name] == number(val)
                y[name] = number(val)
                y[name + "_source"] = f"K{fy}"
    return dict(published=SOURCES["K2015"]["published"], years=dict(sorted(years.items())),
                sources=["K2013", "K2014", "K2015"])


def earnings(directory, row, trading, fy, q):
    rel, book = [document(directory, "EX-99." + n) for n in ("1", "2")]
    sid = f"R{fy}Q{q}"
    date = source(sid, row, trading, f"Q{q} {fy} results (Form 8-K, earnings release and financial supplement)",
                  "Exhibit 99.1 outlook and Exhibit 99.2 as-reported consolidated statements and churn table.", rel, book)
    records = statement(book, fy, q)
    out = dict(published=date, release_time=SOURCES[sid]["filed"], source=sid,
               fy=fy, q=q, quarter=f"Q{q} {fy}", current=records[0], prior=records[2],
               outlook=ebitda(rel, fy, q))
    if q == 4:
        out["annual"] = records[3]
        out["annual_prior"] = records[4]
    return out, rel, book


def gather(root, trading):
    rows = json.loads((root / "allrows.json").read_text())
    filings, books, releases, prints = {}, {}, {}, []
    for row in sorted(rows):
        date, _, form, acc, _, items = row[:6]
        if date > UNTIL:
            continue
        if form == "10-K" and date >= "2014-01-01":
            fy = int(date[:4])-1
            path = document(root / "tenk" / acc, form)
            source(f"K{fy}", row, trading, f"FY{fy} Form 10-K",
                   "Business, risk factors, consolidated financial statements and comparative financial data.")
            filings[fy] = path
        if form == "8-K" and "2.02" in items and date >= "2015-10-01":
            n = len(prints) + 2
            fy, q = 2015+n//4, n%4+1
            p, rel, book = earnings(root / "eightk" / acc, row, trading, fy, q)
            prints.append(p)
            releases[fy, q], books[fy, q] = rel, book
    assert len(prints) == 45 and len(filings) == 13
    return filings, releases, books, prints


def excerpt(path, pattern):
    m = re.search(pattern, path.read_text(), re.I)
    assert m, (path, pattern)
    return verify(path, m[0])


def gate(filings):
    """No predecessor valuation. Early releases are screened against the first 10-Ks."""
    out = []
    for year in (2013, 2014):
        path = filings[year]
        def first(label):
            line = matching(path.read_text().splitlines(), "^" + label + r" \| ")[0]
            return number(verify(path, line).split(" | ")[1])
        sid = f"K{year}"
        net = first(r"Net income \(loss\)")
        eps = first("Diluted")
        pretax = first(r"Income \(loss\) before income taxes")
        if year == 2013:
            charges = first("MetroPCS transaction and integration costs") + first("Restructuring costs")
            gains = 0
        else:
            charges = first("Cost of MetroPCS business combination")
            gains = -first("Gains on disposal of spectrum licenses")
        assert charges > pretax or gains > pretax-gains
        out.append(dict(published=SOURCES[sid]["published"], source=sid, fy=year,
                        net=net, pretax=pretax, diluted_eps=eps, charges=charges, gains=gains,
                        decision="No qualifying adjusted earnings per share."))
    return out


def screening(p, rel, book):
    """R2 charge and benefit tests on comparable pre-tax dollars, with the company's clean EPS where available."""
    year, values = p["fy"], p["annual"]
    item = {}
    for line in rel.read_text().splitlines():
        if line.count(" | ") < 9:
            continue
        if re.match(r"^(Cost of MetroPCS business combination|Cost associated with the Transactions|"
                    r"Other (?:\(income\) )?expense(?: \(income\))?, net|Other, net|Merger-related costs|"
                    r"COVID-19-related costs|Impairment expense|Legal-related|\(Gain\) loss on disposal group|"
                    r"Loss (?:\(gain\) )?on disposal group)", line, re.I):
            label = line.split(" | ")[0]
            if label not in item:
                item[label] = number(verify(rel, line).split(" | ")[-1])
    assert len(item) >= 3, (year, item)
    if year <= 2017:
        hit = matching(book.read_text().splitlines(), r"^Gains on disposal of spectrum licenses \| ")[0]
        item["Gains on disposal of spectrum licenses"] = number(verify(book, hit).split(" | ")[-2])
    charges = sum(max(0, v) for v in item.values())
    gains = sum(max(0, -v) for v in item.values())
    distorted = charges > values["pretax"] or 2*gains > values["pretax"]
    record = dict(published=p["published"], source=p["source"], fy=year, pretax=values["pretax"],
                  listed_pretax_m=item, charges=charges, gains=gains, net=values["net"],
                  diluted_eps=values["diluted_eps"])
    if year == 2016:
        record["quote"] = excerpt(book, r"Net income included after-tax spectrum gains of \$509 million and \$100 million for full-year 2016 and 2015")
    if year == 2017:
        record["exceptional_tax_and_gains"] = excerpt(rel, r"one-time net tax benefit of \$2.2 billion recognized in Q4 2017, after-tax spectrum gains of [^\n]+?in full-year 2017")
        record["quote"] = excerpt(rel, r"EPS excluding the impacts of the TCJA[^\n]+?respectively\.")
        record["adjusted_eps"] = float(re.search(r"\$(\d+\.\d+) in full-year 2017", record["quote"])[1])
        record["decision"] = "Use issuer EPS excluding tax effects, spectrum gains and hurricanes."
    elif year == 2021:
        record["quote"] = excerpt(rel, r"Net of taxes, Merger-related costs were [^\n]+?in full-year 2021\.")
    elif year == 2022:
        record["quote"] = excerpt(rel, r"net of tax, merger-related costs of [^\n]+?\$815 million")
    record["exclude"] = distorted
    assert distorted == (year == 2022), (year, record)
    if distorted:
        record["decision"] = "Exclude year. Merger costs alone exceed earnings. No clean full-year EPS was published."
    else:
        record.setdefault("decision", "GAAP diluted EPS from continuing operations.")
    return record


def annual_history(filings, releases, books, prints, recasts):
    by_year = {}
    history, decisions, events = [], [], []
    def update(year, sid, kind, records):
        for i, record in enumerate(records):
            k = str(year-i)
            if int(k) >= 2015:
                by_year[k] = dict(record, source=sid)
        first = max(2015, year-9)
        kept = {k: v for k, v in by_year.items() if int(k) >= first}
        history.append(dict(published=SOURCES[sid]["published"], source=sid, kind=kind, year=year,
                            fiscal_years=deepcopy(kept)))
    for p in prints:
        if p["q"] != 4:
            continue
        year = p["fy"]
        decisions.append(screening(p, releases[year, 4], books[year, 4]))
        sid = f"K{year}"
        assert p["published"] <= SOURCES[sid]["published"]
        if p["published"] < SOURCES[sid]["published"]:
            update(year, p["source"], "Q4 release", [p["annual"], p["annual_prior"]])
        statements = statement(filings[year], year)
        assert p["annual"] == statements[0], (year, p["annual"], statements[0])
        update(year, sid, "10-K", statements)
        if year in recasts:
            rid, path = recasts[year]
            new = statement(path, year)
            if year == 2017:  # cash-flow presentation, no income statement revisions
                assert new == statements
            else:
                assert year == 2016 and new[0]["revenue"] != statements[0]["revenue"]
                update(year, rid, "8-K recast", new)
        quote = excerpt(filings[year], r"The (?:wireless )?(?:telecommunications|communications services) industry is highly competitive\. [^\n]+?(?:as measured by [^.]+\.|for us and all our competitors\.)")
        debt = excerpt(filings[year], (r"The agreements governing our indebtedness[^.]*significant operating and financial restrictions on us\."
                                       if year < 2020 else r"Our substantial level of indebtedness could adversely affect[^.]+\."))
        events.append(dict(published=SOURCES[sid]["published"], source=sid, fy=year, quote=quote, debt_quote=debt,
                           kind="DURABLE", risk=2, theme_watch=[]))
    return history, decisions, events


def special_filings(root, trading):
    rows = {r[3]: r for r in json.loads((root / "allrows.json").read_text())}
    def add(sid, acc, title, supports, exhibit=True):
        row = rows[acc]
        path = document(root / "eightk" / acc, "EX-99.1" if exhibit else "8-K")
        source(sid, row, trading, title + ", Form 8-K", supports, *([path] if exhibit else []))
        return path
    eip = add("EIP", "0001193125-18-015298", "FY2016 retrospective reclassification",
              "Exhibit 99.1 moves imputed interest on installment receivables to revenue.")
    cash = add("Flows", "0001283699-18-000036", "FY2017 cash flow recast",
               "Exhibit 99.1. The revised cash flow presentation leaves income statement inputs unchanged.")
    events = []
    def event(sid, acc, title, note, pattern, exhibit=True):
        path = add(sid, acc, title, note, exhibit)
        events.append(dict(source=sid, published=SOURCES[sid]["published"], quote=excerpt(path, pattern), note=note))
    event("Sprint", "0001193125-20-093622", "Sprint closing",
          "Sprint closed April 1. T-Mobile withdrew standalone guidance. The last reported quarter still excludes Sprint.",
          r"withdraw its previously provided fiscal year 2020 guidance for T-Mobile operating on a standalone basis", False)
    event("Update", "0001140361-20-014081", "June business update",
          "The company revised customer additions and costs in June and kept its EBITDA range.",
          r"Other guidance elements for Q2 2020 remain unchanged\.", False)
    event("Plan", "0001193125-24-221282", "Capital Markets Day",
          "The capital markets presentation announces a common dividend and multiyear service revenue targets.",
          r"Service revenue growth is anticipated[^\n]*?\$75 to \$76 billion in 2027")
    event("Cellular", "0001193125-25-173566", "Acquisition of cellular assets",
          "The acquisition closed August 1, after the quarter. These results still exclude the new business.",
          r"acquisition of certain assets from Array Digital Infrastructure[^\n]+?closed on August 1, 2025\.", False)
    event("UScellular", "0001193125-25-195398", "UScellular guidance update",
          "The additional service revenue and EBITDA estimates apply only to the acquired business.",
          r"For Q3, T-Mobile expects the following financial impacts from the UScellular acquisition:\n[^\n]+\n[^\n]+")
    event("Service", "0001193125-26-045679", "Capital Markets Day update",
          "The service revenue target omits equipment and other revenues. BASE uses reported total revenue growth.",
          r"Service revenues are expected to be approximately \$77.0 billion in 2026")
    event("Reaffirm", "0001193125-26-490052", "December conference update",
          "The company reaffirmed its financial guidance.", r"T-Mobile also reiterated 2026 guidance\.")
    event("Synergies", "0001193125-21-077985", "Investor presentation",
          "The service revenue target spans multiple years and covers a portion of sales.",
          r"Service revenue is expected to be \$61 billion to \$62 billion in 2023")
    event("Deal", "0001104659-18-028086", "Sprint merger announcement",
          "The proposed deal estimates describe a combined business. The reported results cover T-Mobile alone.",
          r"Pro Forma 2018E Adjusted EBITDA[^\n]*?Margin of 40-42%")
    events.sort(key=lambda x: x["published"])
    div = add("D20230925", "0001193125-23-241344", "First common dividend",
              "Initial quarterly common cash dividend.", False)
    return {2016: ("EIP", eip), 2017: ("Flows", cash)}, events, div


def dividends(root, first, trading):
    """Use the date of the original issuer release, not the date of the website migration."""
    import html
    out = []
    q = excerpt(first, r"declared a cash dividend of \$0.65 per share")
    out.append(dict(source="D20230925", published=SOURCES["D20230925"]["published"],
                    declared="2023-09-25", quarterly=float(q.split("$")[1].split()[0]), quote=q))
    for file in sorted((root / "ir").glob("t-mobile-*.html")):
        data = file.read_text()
        body = data[data.index("field--name-field-nir-news-date"):]
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body)))
        date = re.search(r"\w+ \d+, 20\d\d", text)[0]
        d = dt.datetime.strptime(date, "%B %d, %Y").date().isoformat()
        hit = re.search(r"declared a cash dividend of \$(\d\.\d+) per share", text)
        assert hit and d <= UNTIL
        sid = "D" + d.replace("-", "")
        published = min(x for x in trading if x > d)
        # The capital markets 8-K reports the same declaration during the session.
        if d == "2024-09-18":
            assert hit[1] == "0.88"
            assert "$0.88 per share" in excerpt(document(root / "eightk" / "0001193125-24-221282", "EX-99.1"),
                                                  r"declared a cash dividend of \$0.88 per share")
            out.append(dict(source="Plan", published=SOURCES["Plan"]["published"], declared=d, quarterly=float(hit[1]),
                            quote="declared a cash dividend of $0.88 per share"))
            continue
        SOURCES[sid] = dict(published=published, title=f"T-Mobile quarterly dividend announcement, {d}",
                            url="https://investor.t-mobile.com/news-releases/news-release-details/" + file.stem,
                            supports="Issued dividend per common share. Eligible the next trading day after announcement.")
        clean = file.with_suffix(".rows.txt")
        clean.write_text(text)
        verify(clean, date)
        out.append(dict(source=sid, published=published, declared=d, quarterly=float(hit[1]), quote=verify(clean, hit[0])))
    assert len(out) == 14
    return sorted(out, key=lambda x: x["published"])


def programs(root, trading, rel):
    rows = {r[3]: r for r in json.loads((root / "allrows.json").read_text())}
    programs = []
    terms = [
        ("0001283699-17-000048", "1.5", "2018-12-31", "Stock repurchase authorization"),
        ("0001283699-18-000025", "7.5", "2020-12-31", "Additional repurchase authorization conditional on abandoning the Sprint agreement"),
        ("0001193125-22-241026", "14.0", "2023-09-30", "Stock repurchase authorization"),
        ("0001193125-23-229438", "19.0", "2024-12-31", "Dividend and repurchase authorization"),
        ("0001140361-24-049266", "14.0", "2025-12-31", "Dividend and repurchase authorization"),
        ("0001193125-25-315998", "14.6", "2026-12-31", "Dividend and repurchase authorization"),
        ("0001193125-26-173749", "18.2", "2026-12-31", "Revised dividend and repurchase authorization"),
    ]
    for acc, amt, until, purpose in terms:
        if acc == "0001283699-18-000025":
            sid, file = "R2018Q1", rel[2018, 1]
            quote = excerpt(file, r"The additional \$7.5 billion repurchase authorization is contingent[^.]+\.")
        else:
            sid = "A" + rows[acc][0].replace("-", "")
            source(sid, rows[acc], trading, "Capital return program, Form 8-K", purpose)
            file = document(root / "eightk" / acc, "8-K")
            quote = excerpt(file, r"authorized [^\n]{0,255}?" + re.escape("$" + amt + " billion"))
        assert "$" + amt + " billion" in quote
        end = dt.date.fromisoformat(until).strftime("%B %d, %Y")
        assert end in file.read_text()
        programs.append(dict(published=SOURCES[sid]["published"], source=sid,
                             cap_b=float(amt), purpose=purpose,
                             quotes=dict(authorization=quote, through=verify(file, end))))
    return programs


def operating_notes(root, trading, books, releases):
    rows = {r[3]: r for r in json.loads((root / "allrows.json").read_text())}
    acc = "0001283699-20-000165"
    source("Search", rows[acc], trading, "Q2 2020 Form 10-Q",
           "Advertising and search receipts moved to service revenue. Prior periods are comparable as presented.")
    notes = []
    for sid, path, text, quote in [
        ("R2017Q1", books[2017, 1], "Installment-plan interest moved into other revenue. The print recasts the comparison.",
         r"amortized imputed discount on EIP receivables previously recognized as Interest income has been retrospectively reclassified as Other revenues"),
        ("R2018Q1", releases[2018, 1], "The new revenue standard changes this year's figures. The comparison uses the release as presented.",
         r"adoption of the new revenue standard in Q1 2018"),
        ("R2020Q2", books[2020, 2], "Sprint enters reported operations from April 1. The year-ago comparison excludes Sprint.",
         r"On April 1, 2020, through a series of transactions, we completed our merger [^\n]+?Sprint Corporation"),
        ("Search", document(root / "tenq" / acc, "10-Q"), "Advertising and search revenue moved into service revenue.",
         r"Effective April 1, 2020, certain of our advertising and search revenues are now presented within Roaming and other service revenues"),
        ("R2020Q2", books[2020, 2], "The prepaid disposal is reported separately. EPS uses continuing operations.",
         r"on July 1, 2020, DISH Network Corporation[^\n]+?prepaid wireless business"),
    ]:
        notes.append(dict(published=SOURCES[sid]["published"], source=sid, note=text, quote=excerpt(path, quote)))
    return notes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--filings", required=True, type=Path)
    parser.add_argument("--out", type=Path, default=RETRO / "facts" / "TMUS.json")
    args = parser.parse_args()
    root = args.filings.resolve()
    trading = edgar.trading_days("TMUS")
    filings, releases, books, prints = gather(root, trading)
    recasts, events, div = special_filings(root, trading)
    history, decisions, profiles = annual_history(filings, releases, books, prints, recasts)
    listing = dict(published=SOURCES["K2013"]["published"], source="K2013", effective="2013-05-01",
                   exchange="NYSE", quotes=[
                       excerpt(filings[2013], r"Our common stock has traded[^\n]+?since May 1, 2013"),
                       excerpt(filings[2013], r"accounted for as a reverse acquisition[^\n]+?accounting acquirer")])
    transfer = dict(published=SOURCES["K2015"]["published"], source="K2015", effective="2015-10-27",
                    exchange="NASDAQ", quotes=[
                        excerpt(filings[2015], r"Since October 27, 2015, our common stock has traded on the NASDAQ Global Select Market"),
                        excerpt(filings[2015], r"We have never paid or declared any cash dividends on our common stock")])
    data = dict(_doc="TMUS. USD millions except per-share figures, shares in millions, monthly churn in percent. "
                     "Published is the first eligible close. Prints and annual income use continuing operations.",
                first_eligible=history[0]["published"], listings=[listing, transfer], gate=gate(filings),
                rule_t=calibration(filings), prints=prints, history_vintages=history, normalization=decisions,
                profiles=profiles, events=events, dividends=dividends(root, div, trading),
                buybacks=programs(root, trading, releases), accounting=operating_notes(root, trading, books, releases),
                sources=SOURCES)
    (root / "checklist_tmus.json").write_text(json.dumps(CHECKS, ensure_ascii=False, indent=2) + "\n")
    args.out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print(f"{len(prints)} releases, {len(history)} vintages, {len(SOURCES)} sources, {sum(map(len, CHECKS.values()))} checks")


if __name__ == "__main__":
    main()
