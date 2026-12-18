#!/usr/bin/env python3
"""Read MMC's changes to reported annual data from six SEC Form 8-Ks.

    python3 retro/tools/edgar.py index 62709 "$DIR"
    python3 retro/tools/edgar.py fetch 62709 "$DIR" --acc 0000062709-07-000132 0001193125-08-191004 0001193125-09-183826 0001193125-10-203651 0000062709-13-000019 0000062709-18-000020
    python3 retro/generators/mrsh/recasts.py "$DIR"
    python3 -I retro/tools/verbatim.py "$DIR/recasts_verbatim.json"

The first four and last exhibits contain a five-year summary. FY2012 uses the
three-year amended income statement. Revisions apply only from each release's
eligibility date. The source URL covers all exhibits in its SEC submission.
Historical supplemental pro formas never replace reported statements here.
"""
import argparse
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import edgar

# Fiscal year, SEC accession, subject, diluted continuing EPS in descending
# year order, current-year Risk and Insurance Services and Consulting ($m).
AMENDMENTS = [
    (2006, "0000062709-07-000132", "Putnam discontinued",
     [1.14, 0.37, 0.33, 2.21, 1.79], 5463, 4225),
    (2007, "0001193125-08-191004", "Investment income and segment presentation",
     [0.99, 1.14, 0.37, 0.33, 2.21], 5400, 4884),
    (2008, "0001193125-09-183826", "Kroll Government Services discontinued and accounting changes",
     [-0.15, 0.98, 1.11, 0.36, 0.33], 5466, 5196),
    (2009, "0001193125-10-203651", "Kroll discontinued",
     [0.96, 0.70, 0.88, 1.01, 0.27], 5284, 4609),
    (2012, "0000062709-13-000019", "Corporate Benefits and Association segment transfer",
     [2.13, 1.73, 1.00], 6350, 5613),
    (2017, "0000062709-18-000020", "ASC 715 pension cost presentation",
     [2.87, 3.38, 2.98, 2.61, 2.42], 7630, 6444),
]


def number(value):
    value = value.strip().replace(",", "").replace("$", "").strip()
    if value.startswith("(") and value.endswith(")"):
        return -number(value[1:-1])
    return float(value) if "." in value else int(value)


def extract(directory, pattern, checks):
    path, = directory.glob(pattern + ".rows.txt")
    lines = path.read_text(encoding="utf-8").splitlines()
    quotes = checks.setdefault(str(path), [])

    def locate(label, start=0, stop=None):
        for i in range(start, len(lines) if stop is None else stop):
            if re.fullmatch(label, lines[i].split(" | ")[0], flags=re.I):
                if lines[i] not in quotes:
                    quotes.append(lines[i])
                return i
        raise ValueError(f"{path}: missing {label}")

    def values(label, n, start=0, stop=None):
        cells = lines[locate(label, start, stop)].split(" | ")[1:]
        selected = [v for v in cells if not re.fullmatch(r"(?:\([a-z]\))+", v)][:n]
        values = [number(v) for v in selected]
        if len(values) != n:
            raise ValueError(f"{path}: wrong column count for {label}")
        return values

    return locate, values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    directory = parser.parse_args().directory.resolve()
    rows = {r[3]: r for r in edgar.load_rows(directory)}
    trading_days = edgar.trading_days("MRSH")
    sources, vintages, checks = {}, [], {}
    for year, acc, subject, expected_eps, risk, consulting in AMENDMENTS:
        key = f"R{year % 100:02d}"
        folder = directory / "eightk" / acc
        published, filed = edgar.published(rows[acc][1], trading_days)
        sources[key] = dict(
            title=f"Marsh & McLennan Companies FY{year} Form 8-K revised financials, {subject}",
            url=f"https://www.sec.gov/Archives/edgar/data/62709/{acc.replace('-', '')}/{acc}.txt",
            published=published, filed=filed)
        n = len(expected_eps)
        summary = {2006: "EX-99__e99-1*", 2012: "EX-99.2__*"}.get(year, "EX-99.1__*")
        segments = {2006: "EX-99__e99-2*", 2012: "EX-99.1__*",
                    2017: "EX-99.1__*"}.get(year, "EX-99.2__*")
        locate, read = extract(folder, summary, checks)
        header = locate(r".*except per share figures\)")
        column_years = list(range(year, year - n, -1))
        sources[key]["supports"] = (
            f"Revised {column_years[-1]}–{year} revenue, operating and pretax income, taxes, "
            f"diluted continuing EPS and shares. FY{year} segment revenue in the revised presentation.")
        if year == 2006:
            sources[key]["supports"] += " Settlement and restructuring charges relative to continuing income."
        if read(r".*except per share figures\)", n) != column_years:
            raise ValueError(f"{acc}: incorrect fiscal year order")
        columns = {
            "revenue": read(r"(?:Total )?Revenue", n, header),
            "op": read(r"Operating Income(?: \(a\))?", n, header),
            "pretax": read(r"Income Before Income Taxes.*", n, header),
            "tax": read(r"Income Tax(?:es| Expense.*)", n, header),
        }
        if year == 2012:
            columns["eps"] = read(r"Diluted net income per share . Continuing operations", n, header)
            columns["shares"] = read(r". Diluted", n, header)
        else:
            diluted = locate(r"Diluted .*Per Share Information:", header)
            columns["eps"] = read(r"(?:\(Loss\) )?Income From Continuing Operations", n, diluted)
            columns["shares"] = read(r"Average Number of Shares Outstanding", n, diluted)
        years = {y: dict(source=key, **{k: values[i] for k, values in columns.items()})
                 for i, y in enumerate(column_years)}
        _, segment_values = extract(folder, segments, checks)
        years[year]["risk"] = segment_values("Total Risk and Insurance Services", 1)[0]
        years[year]["consulting"] = segment_values("Total Consulting", 1)[0]
        if (columns["eps"] != expected_eps or years[year]["risk"] != risk
                or years[year]["consulting"] != consulting):
            raise ValueError(f"{acc}: compare to original statement")
        vintages.append(dict(year=year, source=key, published=published, years=years))

    data = {"sources": sources, "history_vintages": vintages}
    for name, result in (("recasts.json", data), ("recasts_verbatim.json", checks)):
        (directory / name).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
