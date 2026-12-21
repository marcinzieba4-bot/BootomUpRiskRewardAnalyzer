"""Marsh's investor-relations dividend table, with a second check from press releases.

    python3 retro/generators/mrsh/dividends.py DIR

Fetch the public investor page and the same dividend table it renders. Keep
the raw responses only in DIR. gen_mrsh.py subsequently reads those files.
"""
import argparse
import datetime as dt
import json
from pathlib import Path
import re
from urllib.request import urlopen


HISTORY = "https://www.marsh.com/en/corp/investors/stocks-dividend-information.html"
NEWS = "https://www.marsh.com/en/corp/about/news/"
RELEASES = {
    "2023": "2023-july-marsh-mclennan-increases-quarterly-cash-dividend.html",
    "2024": "marsh-mcLennan-increases-quarterly-cash-dividend.html",
    "2025": "marsh-mclennan-increases-quarterly-cash-dividend0.html",
    "2026": "marsh-increases-quarterly-cash-dividend.html",
}


def fetch(folder):
    folder.mkdir(parents=True, exist_ok=True)

    def download(url, name):
        with urlopen(url, timeout=30) as response:
            data = response.read()
        (folder / name).write_bytes(data)
        return data.decode()

    page = download(HISTORY, "div.html")
    # Use the public widget settings embedded by the issuer, never store its
    # run-time key in source control or an archived model.
    key = re.search(r"init_dividend_widget\(\{\s*'api_key': '([0-9a-f-]+)'", page)[1]
    download(f"https://api.kscope.io/ks-ir-js?key={key}&content=dividend", "div.json")
    for filename in RELEASES.values():
        download(NEWS + filename, filename)


def declarations(folder, days, cash, filed_rates, checklist):
    """The declaration sets the rate. Later SEC and ex-date data only verify it."""
    path = folder / "div.json"
    raw = path.read_text(encoding="utf-8")
    rows = sorted(json.loads(raw), key=lambda x: x["declarationDate"])
    changes, sources, checks = [], {}, []
    checklist[str(path)] = checks
    matched = []
    for row in rows:
        day = row["declarationDate"][:10]
        if not "2007-01-01" <= day <= "2026-12-11":
            continue
        rate = row["dividend"]
        events = [(ex, amount) for ex, amount in cash if day < ex <= row["recordDate"][:10]]
        assert len(events) == 1 and events[0][1] == rate, (day, rate, events)
        matched.extend(events)
        fields = {k: row[k] for k in ("declarationDate", "dividend")}
        quote = json.dumps(fields, separators=(",", ":"))[1:-1]
        assert quote in raw, (day, rate)
        checks.append(quote)
        if changes and changes[-1]["quarterly"] == rate:
            continue
        # The table's noon UTC field is a date placeholder, not a wire time.
        published = next(d for d in days if d > day)
        key = "DIV" + day[:4]
        assert key not in sources and published <= events[0][0]
        record = dict(source=key, published=published, declared=day, quarterly=rate, quote=quote)
        src = dict(title="Quarterly cash dividend declaration", published=published, url=HISTORY,
                   filed=f"Declared {day}, time unavailable. Dated the next trading day.",
                   supports=f"Dividend history, declaration date {day}, quarterly rate per common share.")
        if day[:4] in RELEASES:
            filename = RELEASES[day[:4]]
            release = folder / filename
            text = release.read_text(encoding="utf-8")
            date = re.search(r"NEW YORK \|\s*(July \d+, \d{4})", text)[1]
            amount = re.search(r"today declared .*?to \$(\d+\.\d+) per share", text)
            assert dt.datetime.strptime(date, "%B %d, %Y").date().isoformat() == day
            assert float(amount[1]) == rate
            checklist[str(release)] = [date, amount[0]]
            record["quotes"] = [date, amount[0]]
            src.update(url=NEWS + filename, history_url=HISTORY)
        changes.append(record)
        sources[key] = src
    assert matched == [(d, v) for d, v in cash if "2007-01-01" <= d <= "2026-12-11"]
    assert len(matched) == 80
    assert [r["quarterly"] for r in changes] == [r["quarterly"] for r in filed_rates]
    for event, filing in zip(changes, filed_rates):
        assert event["published"] <= filing["published"]
        # The confirmation stays a separately dated fact. A model never sees
        # its text or timing while using a board declaration.
        event["confirmation"] = filing
    return changes, sources


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    fetch(parser.parse_args().base / "issuer")
