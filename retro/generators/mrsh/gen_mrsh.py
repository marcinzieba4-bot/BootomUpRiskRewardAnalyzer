#!/usr/bin/env python3
"""Read MMC/MRSH dated operating records from EDGAR filings.

    python3 retro/generators/mrsh/gen_mrsh.py SCRATCH
    python3 -I retro/tools/verbatim.py SCRATCH/checklist.json

SCRATCH contains edgar.py index 62709, the split 10-K and 8-K files (earnings
plus the recasts listed below), and the prestart.py, recasts.py and
dividends.py outputs. The issuer reports
in millions of dollars and shares. Revenue, operating income and quarterly
comparisons are GAAP. Annual diluted EPS uses the continuing-operations line
and the issuer's reconciliation where it excludes only special items.
"""
import argparse
import json
from pathlib import Path
import re
import sys

RETRO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(RETRO), str(RETRO / "tools")]
from build_acn import load_series
import edgar
import retro_tool
from dividends import declarations
from profiles import readings


def number(cell):
    val = cell.replace("$", "").replace(",", "").replace(" ", "").strip()
    if val in {"—", "–", "-"}:
        return 0
    if val.startswith("("):
        return -number(val[1:-1])
    return float(val) if "." in val else int(val)


class Document:
    def __init__(self, base, record, pattern, title, days):
        folder = base / edgar.sub(record[2]) / record[3]
        files = list(folder.glob(pattern + ".rows.txt"))
        if len(files) != 1:
            raise ValueError((folder, pattern, files))
        self.path = files[0]
        self.lines = self.path.read_text(encoding="utf-8").splitlines()
        self.quotes = []
        filename = self.path.name.split("__", 1)[1][:-len(".rows.txt")] + ".htm"
        if not (folder / (self.path.name[:-len(".rows.txt")] + ".htm")).exists():
            raise ValueError(self.path)
        published, filed = edgar.published(record[1], days)
        self.source = dict(title=title, published=published, filed=filed,
                           url=f"https://www.sec.gov/Archives/edgar/data/62709/{record[3].replace('-', '')}/{filename}")

    def quote(self, text):
        assert any(text in line for line in self.lines), (self.path, text)
        if text not in self.quotes:
            self.quotes.append(text)
        return text

    def values(self, line, count):
        parts = [v.strip() for v in self.quote(line).split("|")[1:]]
        assert len(parts) >= count, (self.path, parts)
        return [number(v) for v in parts[:count]]

    def statement(self, count):
        choices = [i for i, line in enumerate(self.lines)
                   if "consolidated statements of income" in line.lower() and len(line) < 170
                   and "impact of revenue standard" not in line.lower()
                   and sum("diluted" in x.lower() for x in self.lines[i:i+35]) == 2]
        assert len(choices) == 1, (self.path, choices)
        start = choices[0]
        lines = self.lines[start:start+35]
        self.quote(lines[0])

        def row(pattern):
            line = next((line for line in lines if re.fullmatch(pattern, line.split(" | ")[0], re.I) and " | " in line), None)
            assert line, (self.path, pattern)
            return self.values(line, count)

        eps, shares = [i for i, line in enumerate(lines) if "diluted" in line.lower()]
        if "|" not in lines[eps]:
            self.quote(lines[eps])
            eps += 1
            assert "continuing operations" in lines[eps].lower(), self.path
        cols = dict(revenue=row(r"(?:total |operating )?revenue"),
                    op=row(r"operating .*?(?:income|loss\))"),
                    pretax=row(r".*before income taxes.*"), tax=row(r"income tax.*"),
                    eps=self.values(lines[eps], count), shares=self.values(lines[shares], count))
        assert all(350 <= v < 700 for v in cols["shares"]), self.path
        assert all(abs(v) < 20 for v in cols["eps"]), self.path
        return [{k: values[i] for k, values in cols.items()} for i in range(count)]

    def adjusted(self, fy):
        """Read the Q4 bridge, avoiding discontinued operations and the add-back of Kroll."""
        if fy < 2008 or fy >= 2018:
            return {}
        label = ("Income from continuing operations, as adjusted"
                 if fy in (2008, 2010, 2011) else "Adjusted income, net of tax")
        lines = [l for l in self.lines if l.lower().startswith(label.lower() + " |")]
        def read(row, index):
            return number(self.quote(lines[row]).split("|")[index])
        if fy == 2008:
            return {fy: read(1, 2), fy-1: read(1, 4)}
        if fy in (2009, 2010, 2011, 2012):
            return {fy: read(1, -1), fy-1: read(3, -1)}
        return {fy: read(1, 2), fy-1: read(1, 4)}

    def reconcile_fourth_quarter(self, fy, release, annual):
        """Compare *both* columns of the 8-K with the subsequent 10-K.

        The quarterly table ends with FY2020. Check the full-year figures
        against the release in every year to catch new exceptions.
        """
        assert release["fy"] == fy and release["q"] == 4
        diff = {k for k, v in annual.items() if release["actual"][k] != v}
        assert diff == ({"op", "pretax", "tax", "eps"} if fy == 2009 else set()), (fy, diff)
        if fy > 2020:
            assert not any(line.startswith("SELECTED QUARTERLY FINANCIAL DATA") for line in self.lines)
            return
        start = self.lines.index("SELECTED QUARTERLY FINANCIAL DATA AND")
        table = self.lines[start:start+40]
        self.quote(table[0])
        self.quote("FirstQuarter | SecondQuarter | ThirdQuarter | FourthQuarter")
        rows = []

        def q4(y):
            idx = table.index(f"{y}:")
            revenue, op = table[idx+1:idx+3]
            diluted = next(i for i in range(idx+3, idx+13) if table[i].startswith("Diluted Per Share Data"))
            eps = table[diluted+1]
            assert revenue.startswith("Revenue |") and op.startswith("Operating ")
            assert "continuing operations" in eps.lower() or eps.startswith("Net income attributable")
            rows.extend([table[idx], revenue, op, table[diluted], eps])
            self.quote(table[idx])
            self.quote(table[diluted])
            return dict(revenue=self.values(revenue, 4)[3], op=self.values(op, 4)[3], eps=self.values(eps, 4)[3])

        current, prior = q4(fy), q4(fy-1)
        original = dict(release["current"], eps=release["eps_q"])
        changes = {("current", k) for k, v in current.items() if v != original[k]}
        changes |= {("prior", k) for k, v in prior.items() if v != release["prior"][k]}
        expected = {2009: {("current", "op"), ("current", "eps")}, 2010: {("prior", "revenue")}}
        assert changes == expected.get(fy, set()), (fy, changes)
        if changes:
            # Keep the earnings release immutable and retain the segments
            # and share count which the quarterly table does not restate.
            revision = dict(source=f"K{fy}", published=self.source["published"],
                            eps_q=current.pop("eps"), current=current, prior=prior, rows=rows)
            if fy == 2009:
                # Only Q4 absorbs the additional settlement accrual.
                revision["quote"] = self.quote(
                    "subsequently agreed to opt in to the settlement for an additional payment of $25 million. "
                    "This additional settlement cost has been accrued in the consolidated balance sheet at December 31, 2009.")
                charge = release["actual"]["op"] - annual["op"]
                revision["note"] = (f"The additional ${charge} million settlement accrual changed "
                                    f"a ${original['op']} million operating profit to a ${-current['op']} million loss.")
                for k in ("op", "pretax", "tax"):
                    revised = original[k] + annual[k] - release["actual"][k]
                    assert k not in current or current[k] == revised
                    current[k] = revised
            else:
                revision["note"] = (f"Prior-year Q4 revenue is ${prior['revenue']:,} million "
                                    f"in the quarterly table versus ${release['prior']['revenue']:,} million in the release.")
            release["restated"] = [revision]

    def quarterly(self, fy, q, key):
        data = self.statement(4 if q == 4 else 2)
        for k, label in [("risk", "Total Risk and Insurance Services"), ("consulting", "Total Consulting")]:
            lines = [line for line in self.lines if line.startswith(label + " | ")]
            for j in range(len(data) // 2):
                for i, v in enumerate(self.values(lines[j], 2)):
                    data[2*j + i][k] = v
        for obs in data:
            # The remainder contains other businesses, corporate and eliminations.
            residual = obs["revenue"] - obs["risk"] - obs["consulting"]
            assert -.06 < residual/obs["revenue"] < .18, (self.path, obs)
        print_fact = dict(source=key, published=self.source["published"], quarter=f"Q{q} FY{fy}",
                          fy=fy, q=q, eps_q=data[0].pop("eps"), current=data[0], prior=data[1])
        if q == 4:
            print_fact["actual"] = data[2]
            print_fact["comparative"] = data[3]
            print_fact["normalized"] = self.adjusted(fy)
        return print_fact


def publications(base, records, days):
    """Gather changes in filing order. Later filings never rewrite older entries."""
    prints, dividends, listings, annual, docs = [], [], [], [], {}
    annual_docs = {}
    for r in records:
        day, _, form, acc = r[:4]
        if acc == "0001206774-07-000563":
            annual_docs[2006] = Document(base, r, "10-K*", "FY2006 Form 10-K", days)
        if not "2007-05-01" <= day <= "2026-12-11":
            continue
        if form == "8-K" and "2.02" in r[5]:
            # Calendar quarter just ended. Q4 is reported early in the next year.
            q = (int(day[5:7]) - 1) // 3 or 4
            fy = int(day[:4]) - (q == 4)
            key = f"Q{q}-{fy}"
            pattern = "8-K*" if day == "2013-02-12" else "EX-99*"
            doc = docs[key] = Document(base, r, pattern, f"Q{q} FY{fy} results (Form 8-K)", days)
            pub = doc.source["published"]
            item = doc.quarterly(fy, q, key)
            doc.source["supports"] = (
                f"Q{q} FY{fy} and the prior-year quarter. Consolidated revenue, operating and pretax income, "
                "taxes, diluted EPS and shares. Risk and Insurance Services and Consulting revenue.")
            prints.append(item)
            if q == 4:
                doc.source["supports"] += f" Full-year statements and segment revenue for FY{fy} and FY{fy-1}."
                if item["normalized"]:
                    doc.source["supports"] += " Adjusted diluted EPS reconciliation for both years."
                year_data = {fy: item["actual"], fy-1: item["comparative"]}
                annual.append(dict(year=fy, source=key, published=pub, years=year_data,
                                   normalized=item["normalized"]))
                if fy == 2018:
                    doc.quote("Mark-to-market adjustments for investments classified as available for sale")
                if fy == 2025:
                    doc.quote("Identified intangible amortization expense | 475 | 74 | — | 549")
            if fy == 2009 and q in (1, 2):
                label = ("Adjusted Earnings Per Share, calculated using the two class method" if q == 1
                         else "Adjusted earnings per share, as restated")
                row = next(l for l in doc.lines if l.startswith(label + " |"))
                eps = number(doc.quote(row).split("|")[6 if q == 1 else 5])
                doc.source["supports"] += " Revised FY2008 adjusted earnings per share."
                annual.append(dict(year=2008, source=key, published=pub, years={}, normalized={2008: eps}))
            for line in doc.lines:
                m = re.search(r"quarterly dividend[^.]{0,40}?(?:from \$\.\d+ (?:per share )?)?to \$(0?\.\d+)", line, re.I)
                if m and (not dividends or dividends[-1]["quarterly"] != float(m[1])):
                    doc.source["supports"] += " Quarterly dividend increase."
                    dividends.append(dict(source=key, published=pub, quarterly=float(m[1]), quote=doc.quote(m[0])))
        elif acc == "0001193125-11-212186":
            # The June balance sheet recognizes a dividend payable. The per-share
            # amounts declared less paid give the outstanding quarterly rate.
            key = "D11"
            doc = docs[key] = Document(base, r, "10-Q*", "Q2 FY2011 Form 10-Q, dividend payable", days)
            declared = doc.quote("Dividends declared – (per share amounts: $0.64 in 2011")
            paid = doc.quote("paid dividends on its common shares of $235 million ($0.42 per share)")
            doc.quote("Dividends payable | 120 | —")
            doc.source["supports"] = ("Dividend payable at June 30 and per-share dividends declared less "
                                      "payments in the first half, confirming the quarterly rate.")
            dividends.append(dict(source=key, published=doc.source["published"],
                                  quarterly=round(number(declared.split()[-3])-number(paid.split()[-3].lstrip("(")), 3),
                                  quotes=[declared, paid]))
        elif form == "10-K":
            fy = int(day[:4]) - 1
            key = f"K{fy}"
            doc = docs[key] = Document(base, r, "10-K*", f"FY{fy} Form 10-K, consolidated income statements", days)
            annual_docs[fy] = doc
            data = {fy-i: v for i, v in enumerate(doc.statement(3))}
            doc.reconcile_fourth_quarter(fy, prints[-1], data[fy])
            doc.source["supports"] = (f"FY{fy-2} to FY{fy} revenue, operating and pretax income, "
                                      "taxes, diluted EPS and shares.")
            if fy <= 2020:
                doc.source["supports"] += " Selected quarterly data for Q4 and its prior-year comparison."
            if fy == 2009:
                doc.source["supports"] += " Additional settlement accrual and revised fourth-quarter income."
            annual.append(dict(year=fy, source=key, published=doc.source["published"], years=data))
            if fy >= 2023:
                doc.quote("the threat of digital disruption and other technological change such as generative AI")
                annual[-1]["watch"] = True
        elif acc == "0000062709-26-000008":
            key = "L26"
            doc = docs[key] = Document(base, r, "8-K*", "Form 8-K, exchange and trading symbol", days)
            doc.source["supports"] = "Cover page lists the common stock under MRSH on the New York Stock Exchange."
            listings.append(dict(source=key, published=doc.source["published"], effective=day, exchange="NYSE",
                                 symbol="MRSH", quote=doc.quote("Common Stock, par value $1.00 per share | MRSH | New York Stock Exchange")))
    assert len(prints) == 79 and len(listings) == 1
    assert [p["fy"] * 4 + p["q"] for p in prints] == list(range(2007*4+1, 2026*4+4))
    assert len(dividends) == 19, dividends
    return prints, dividends, listings, annual, docs, annual_docs


def histories(recasts, annual):
    """Keep annual vintages immutable. A newer release can replace an EPS basis
    only for the periods it restates. Every carried value retains its own source.
    """
    ledger, normalized, history = {}, {}, []
    watch = None
    for v in sorted(recasts + annual, key=lambda x: x["published"]):
        source, year = v["source"], v["year"]
        if v.get("watch"):
            watch = source
        if source == "R08":
            # The new two-class EPS and discontinued KGS presentation supersede
            # the FY2007 adjustment. The company separately reconciled FY2008.
            normalized.pop(2007, None)
        if source == "R09":
            # Kroll left continuing operations. The old adjustments included it.
            normalized.clear()
        for fy, item in v["years"].items():
            fy = int(fy)
            current = dict(item, source=source)
            if fy == year and "risk" not in current:
                old = ledger[fy]
                assert old["revenue"] == current["revenue"]
                current.update(risk=old["risk"], consulting=old["consulting"], segment_source=old["source"])
            ledger[fy] = current
        for fy, eps in v.get("normalized", {}).items():
            normalized[fy] = (eps, source)
        # FY2004 settlements and FY2005 restructuring exceed continuing income.
        # The Putnam recast gives no usable adjusted amount on this basis.
        years = {y: ledger[y] for y in range(max(2006, year - 9), year + 1)}
        eps = {y: normalized[y][0] if y in normalized else item["eps"] for y, item in years.items()}
        assert all(v > 0 for v in eps.values()), (source, eps)
        history.append(dict(fy_label=f"FY{year}", year=year, published=v["published"], source=source,
                            years=years, eps_normalized=eps,
                            eps_sources={y: normalized[y][1] for y in years if y in normalized}, watch=watch))
    return history


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("--out", type=Path, default=RETRO / "facts" / "MRSH.json")
    args = parser.parse_args()
    base = args.base.resolve()
    records = edgar.load_rows(base)
    calibration = json.loads((base / "prestart.json").read_text())
    amended = json.loads((base / "recasts.json").read_text())
    days = sorted(load_series("MRSH"))
    prints, confirmations, listings, annual, docs, annual_docs = publications(base, records, days)
    if retro_tool.split_factor(retro_tool.chart("MRSH"), "2007-01-01") != 1:
        raise ValueError("Reconcile dividend share basis before rebuilding")
    _, cash = retro_tool.fetch_prices("MRSH")
    check = {}
    dividends, issuer = declarations(base / "issuer", days, cash, confirmations, check)
    sources = {**calibration["sources"], **amended["sources"], **{k: d.source for k, d in docs.items()}, **issuer}
    profiles = readings(annual_docs)
    for event in profiles:
        src = sources[event["source"]]
        assert src["published"] == event["published"]
        src["supports"] += " Business and risk disclosures. " + " / ".join(event["quotes"])
    assert all(src.get("supports") for src in sources.values())
    recasts = amended["history_vintages"]
    history = histories(recasts, annual)
    # For consolidated comparisons ending FY2003–06 use the pre-start Putnam
    # recast on both sides. FY02 vs FY01 stays on the earlier published basis.
    rule_t = dict(published=recasts[0]["published"], years=calibration["years"],
                  continuing=recasts[0]["years"])
    summary = next((base / "eightk" / "0000062709-07-000132").glob("EX-99__e99-1k2007.rows.txt"))
    exclusion_rows = ["Regulatory and Other Settlements | — | 30 | 618 | — | —",
                      "Income From Continuing Operations | 632 | 201 | 175 | 1,208 | 995 | 1%",
                      "Includes net restructuring costs of $87 million, $317 million and $322 million in 2006, 2005 and 2004, respectively."]
    assert all(x in summary.read_text() for x in exclusion_rows)
    exclusions = dict(source="R06", published=recasts[0]["published"], rows=exclusion_rows,
                      years=[2004, 2005], pe_window_start="2006-01-01")
    facts = dict(_doc="Marsh & McLennan Companies, Inc. CIK 62709. Dollars and diluted shares in millions. "
                      "SEC sources use EDGAR acceptance times. Issuer dividends enter the trading day after declaration. "
                      "See retro/generators/mrsh/README.md.",
                 sources=sources, rule_t=rule_t, exclusions=exclusions, prints=prints, history_vintages=history,
                 dividends=dividends, listings=listings, profiles=profiles)
    check.update({str(d.path): d.quotes for d in [annual_docs[2006], *docs.values()]})
    check[str(summary)] = exclusion_rows
    (base / "checklist.json").write_text(json.dumps(check, indent=2, ensure_ascii=False) + "\n")
    args.out.write_text(json.dumps(facts, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(sources)} sources, {len(prints)} quarters, {len(history)} vintages, {len(dividends)} dividend rates")


if __name__ == "__main__":
    main()
