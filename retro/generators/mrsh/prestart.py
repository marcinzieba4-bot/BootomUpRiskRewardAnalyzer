#!/usr/bin/env python3
"""Verify and write MMC's starting FY1997–2006 annual ledger.

From the repo with an external EDGAR scratch directory and the MRSH price cache:

    python3 retro/tools/edgar.py index 62709 "$DIR"
    python3 retro/tools/edgar.py fetch 62709 "$DIR" --from 2002-01-01 --to 2007-03-01 --forms 10-K
    python3 retro/generators/mrsh/prestart.py "$DIR"
    python3 -I retro/tools/verbatim.py "$DIR/prestart_verbatim.json"

Uses the Five-Year Statistical Summary of Operations and the segment note.
Dollar amounts and diluted shares are millions. Per-share amounts use the share
basis in force at the first model. The FY2002 10-K restates FY1998 onward
for the June 2002 distribution. Only FY1997 needs manual conversion.
No later statements, market returns or model outputs enter this extraction.
"""
import argparse
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import edgar

# The original text exhibits have manually laid-out ASCII financial tables.
# For the later HTML filings edgar.py produces normalized table rows.
FILES = {
    "K01": ("0000930413-02-001103", "EX-13__c23478_ex-13.txt"),
    "K02": ("0000930413-03-000907", "EX-13__c27369_ex13.txt"),
    "K04": ("0000062709-05-000062", "10-K__f10kdec31-2004.txt"),
    "K05": ("0001145443-06-000555", "10-K__d18669_10k.rows.txt"),
    "K06": ("0001206774-07-000563", "10-K__fscmarsh_10k.rows.txt"),
}

# Independent cross-check against the selected columns, in pre-2008 share units.
# FY2001 and 2002 have a later continuing-operations presentation, but the
# last individual Risk and Insurance Services and Consulting rows are in K04.
# From FY2003 the segments reflect MMC's organizational changes in the K05 note.
# Do not force them to sum to consolidated revenue.
# year  source segment  revenue op   risk  consulting diluted EPS  diluted shares
CHECK = [
    (1997, "K01", "K01", 6009,  798, 2789, 1338, 0.865, 502),
    (1998, "K02", "K02", 7305, 1420, 3351, 1658, 1.49,  527),
    (1999, "K02", "K02", 9293, 1467, 4523, 2086, 1.31,  543),
    (2000, "K04", "K04", 10263, 2179, 4780, 2286, 2.05,  569),
    (2001, "K05", "K04", 9593, 1739, 5152, 2308, 1.67,  572),
    (2002, "K06", "K04", 10106, 2236, 5910, 2364, 2.42,  557),
    (2003, "K06", "K05", 11200, 2448, 6133, 3290, 2.77,  548),
    (2004, "K06", "K06", 11727,  597, 6205, 3637, 0.29,  535),
    (2005, "K06", "K06", 11578,  853, 5592, 3802, 0.67,  543),
    (2006, "K06", "K06", 11921, 1458, 5463, 4225, 1.45,  557),
]


def read_statement(path, fiscal_year, checks):
    """Read the first five columns, never the trailing compound growth rate."""
    text = path.read_text(encoding="utf-8", errors="replace")
    checks[str(path)] = quotes = []
    summary = text.split("FIVE-YEAR STATISTICAL SUMMARY OF OPERATIONS", 1)[1]
    summary = summary.split("Return on Average", 1)[0]
    diluted = re.split(r"Diluted (?:Net )?Income Per Share Information:", summary)[1]

    def values(label, block=summary, *, count=5):
        row = next(line for line in block.splitlines() if line.strip().startswith(label))
        quotes.append(" ".join(row.split()))
        tokens = re.findall(r"\d*\.\d+|\d+", row.replace(",", ""))[:count]
        if len(tokens) != count:
            raise ValueError(f"{path}: missing columns in {row}")
        return [float(s) if "." in s else int(s) for s in tokens]

    header = next(row.strip() for row in summary.splitlines() if "per share figures" in row.lower())
    quotes.append(" ".join(header.split()))
    if list(map(int, re.findall(r"\d{4}", header)[:5])) != list(range(fiscal_year, fiscal_year - 5, -1)):
        raise ValueError(f"{path}: unexpected year columns")
    early = fiscal_year <= 2004
    eps = "Net Income Per Share" if early else "Income From Continuing Operations"
    columns = {
        "revenue": values("Total Revenue"),
        "op": values("Operating Income"),
        "pretax": values("Interest |" if fiscal_year == 2006 else "Income Before Income Taxes"),
        "tax": values("Income Taxes"),
        "net": values("Net Income " if early else "Net Income |"),
        "eps": values(eps, diluted),
        "shares": values("Average Number of Shares Outstanding", diluted),
        "dividend": values("Dividends Paid Per Share"),
    }
    if early:
        columns["risk"] = values("Risk and Insurance Services")
        columns["consulting"] = values("Consulting")
    if fiscal_year == 2002:
        quotes.append("a two-for-one stock distribution of MMC common stock, "
                      "which was issued as a stock dividend on June 28, 2002")
    if fiscal_year == 2004:
        quotes.extend([
            "goodwill impairment tests as of December 31, 2004 and determined that such "
            "assets were not impaired",
            "$850 million charge related to the settlement agreement with the NYAG and the "
            "NYSID, charges of $224 million related to Putnam's settlement agreements",
        ])
    if fiscal_year == 2006:
        quotes.extend([
            "Regulatory and Other Settlements | — | 40 | 969 | 10 | —",
            "Includes net restructuring costs of $87 million, $317 million and $337 million "
            "in 2006, 2005 and 2004, respectively.",
            "Income From Continuing Operations | 818 | 367 | 152 | 1,516 | 1,346",
        ])
    years = {}
    for i in range(5):
        year = fiscal_year - i
        row = {k: v[i] for k, v in columns.items()}
        if not early and i < 3:
            segment = text.split("Selected information about MMC’s operating segments", 1)[1]
            block = re.split(rf"\n{year}[–—]\n", segment)[1].split("Total Operating Segments", 1)[0]
            row["risk"] = values("Risk and Insurance Services |", block, count=1)[0]
            row["consulting"] = values("Consulting |", block, count=1)[0]
        if fiscal_year == 2001:
            row["eps"] /= 2
            row["shares"] *= 2
            row["dividend"] /= 2
        years[year] = row
    return years


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    directory = parser.parse_args().directory.resolve()
    rows = {r[3]: r for r in edgar.load_rows(directory)}
    trading_days = edgar.trading_days("MRSH")
    sources, statements, checks = {}, {}, {}
    for key, (accession, filename) in FILES.items():
        filed, accepted, form = rows[accession][:3]
        published, timing = edgar.published(accepted, trading_days)
        if form != "10-K" or published >= "2008-01-04":
            raise ValueError(f"Incorrect source or eligibility for {accession}")
        fy = int(key[1:]) + 2000
        document = filename.split("__")[1].replace(".rows.txt", ".htm")
        title = f"Marsh & McLennan Companies FY{fy} Form 10-K"
        if filename.startswith("EX-13"):
            title += ", Exhibit 13"
        sources[key] = {
            "title": title,
            "url": f"https://www.sec.gov/Archives/edgar/data/62709/{accession.replace('-', '')}/{document}",
            "published": published,
            "filed": timing,
            "filing_date": filed,
        }
        statements[key] = read_statement(directory / "tenk" / accession / filename, fy, checks)

    years = {}
    for year, source, segments, *expected in CHECK:
        record = statements[source][year].copy()
        section = statements[segments][year]
        record.update(source=source, risk=section["risk"], consulting=section["consulting"])
        if source != segments:
            record["segment_source"] = segments
        actual = [record[k] for k in ("revenue", "op", "risk", "consulting", "eps", "shares")]
        if actual != expected or year == 2006 and (record["pretax"], record["tax"]) != (1219, 388):
            raise ValueError(f"Check FY{year} against source: {record}")
        years[year] = record
    for key, src in sources.items():
        fy = [str(y) for y, row in years.items() if row["source"] == key]
        segments = [str(y) for y, row in years.items() if row.get("segment_source", row["source"]) == key]
        src["supports"] = (f"Five-year summary for {', '.join(fy)}. Revenue, operating income, taxes, "
                           f"diluted EPS and shares. Risk and Insurance Services and Consulting revenue "
                           f"for {', '.join(segments)}.")
    for name, result in (("prestart.json", {"sources": sources, "years": years}),
                         ("prestart_verbatim.json", checks)):
        (directory / name).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
