#!/usr/bin/env python3
"""Write a training export of the staged or archived retrospectives (retro/README.md, "Exporting as
training data").

Each date becomes model.py, report.txt and analysis.json (without `generated` and `_doc`), plus the
date's outcome.json copied unread as the label. Owner decision 7 (2026-12-22) leaves the second
review's post-scoring display out of every export. That display was added to the TTWO, TMUS, VZ, T,
DTEGY and EA reports after returns were seen.
- Removed from model.py: every block between `# [post-scoring display: start]` and
  `# [post-scoring display: end]`, and every header constant that only those blocks read.
- report.txt and analysis.json come from running the stripped model with retro_tool's validation and
  classifier. The run must reproduce the staged analysis exactly, apart from its summary, which may
  only lose words.
- The report may only lose words: the staged report's words must contain the export's words in
  order. A date without markers must reproduce its staged report byte for byte.

    python3 retro/tools/export_training.py OUT [TICKER ...]

OUT must not exist yet. Pass tickers to limit the export. Without tickers, every ticker under
staging/retrospective and archive/retrospective is exported.
"""
import argparse
import ast
import functools
import glob
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
ROOTS = [os.path.join(REPO, "staging", "retrospective"), os.path.join(REPO, "archive", "retrospective")]
START = "# [post-scoring display: start]"
END = "# [post-scoring display: end]"
DROP = ("generated", "_doc")


def strip(src):
    """Remove the marked blocks and the constants only they read. Returns (text, removed lines, removed names)."""
    kept, inside, removed = [], False, 0
    for line in src.splitlines(keepends=True):
        mark = line.strip()
        if mark.startswith(START):
            if inside:
                raise ValueError("nested post-scoring marker")
            inside = True
        if inside:
            removed += 1
        else:
            kept.append(line)
        if mark.startswith(END):
            if not inside:
                raise ValueError("unmatched post-scoring end marker")
            inside = False
    if inside:
        raise ValueError("unclosed post-scoring marker")
    if not removed:
        return src, 0, []
    text = "".join(kept)
    split = text.index("\n# ═")      # constants above, the engine below (every builder writes this rule)

    original = src.index("\n# ═")
    before, after = reads(src[original:]), reads(text[split:])
    header = ast.parse(text[:split])
    lines = text[:split].splitlines(keepends=True)
    names, drop = [], set()
    for node in header.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in before and name not in after:
                names.append(name)
                drop.update(range(node.lineno - 1, node.end_lineno))
    head = "".join(line for i, line in enumerate(lines) if i not in drop)
    return head + text[split:], removed + len(drop), names


@functools.lru_cache(maxsize=16)      # one engine per ticker: parse it once
def reads(code):
    """Names the code reads."""
    return frozenset(n.id for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load))


def in_order(words, within):
    """True if `words` appear in `within` in the same order (only removals happened)."""
    it = iter(within)
    return all(w in it for w in words)


def export_date(folder, out, retro_tool, tax):
    with open(os.path.join(folder, "model.py"), encoding="utf-8") as fh:
        src = fh.read()
    text, removed, names = strip(src)
    os.makedirs(out)
    with open(os.path.join(out, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(text)
    for leftover in (START, END):
        assert leftover not in text, (folder, leftover)
    g, report, written = retro_tool.load_model(out)
    errs, warns = retro_tool.pit_checks(g, written, tax)
    assert not errs, (folder, errs)
    analysis = retro_tool.build_analysis(g, report, warns, tax)
    with open(os.path.join(folder, "analysis.json"), encoding="utf-8") as fh:
        staged = json.load(fh)
    with open(os.path.join(folder, "report.txt"), encoding="utf-8") as fh:
        staged_report = fh.read()
    for key in set(staged) | set(analysis):
        if key in DROP or key == "summary":
            continue
        assert analysis.get(key) == staged.get(key), (folder, key)
    if removed:
        assert in_order(report.split(), staged_report.split()), folder
        assert in_order(analysis["summary"].split(), staged["summary"].split()), folder
    else:
        assert report == staged_report and analysis["summary"] == staged["summary"], folder
    for key in DROP:
        analysis.pop(key, None)
    with open(os.path.join(out, "report.txt"), "w", encoding="utf-8") as fh:
        fh.write(report)
    with open(os.path.join(out, "analysis.json"), "w", encoding="utf-8") as fh:
        json.dump(analysis, fh, ensure_ascii=False, indent=1)
    label = os.path.join(folder, "outcome.json")
    if os.path.exists(label):
        shutil.copyfile(label, os.path.join(out, "outcome.json"))      # the label, copied unread
    return len(staged_report.splitlines()) - len(report.splitlines()), names


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("out")
    parser.add_argument("tickers", nargs="*")
    args = parser.parse_args()
    if os.path.exists(args.out):
        sys.exit(f"{args.out} already exists")
    sys.path.insert(0, os.path.dirname(HERE))
    import retro_tool
    tax = retro_tool.load_taxonomy()
    found = {}
    for root in ROOTS:
        for path in sorted(glob.glob(os.path.join(root, "*", ""))):
            ticker = os.path.basename(os.path.dirname(path))
            if glob.glob(os.path.join(path, "20*", "model.py")):
                if ticker in found:
                    sys.exit(f"{ticker} is both staged and archived")
                found[ticker] = path
    tickers = args.tickers or sorted(found)
    missing = [t for t in tickers if t not in found]
    if missing:
        sys.exit(f"not found: {', '.join(missing)}")
    for ticker in tickers:
        dates = sorted(glob.glob(os.path.join(found[ticker], "20*", "model.py")))
        lines, stripped, names = 0, 0, set()
        for model in dates:
            folder = os.path.dirname(model)
            gone, dropped = export_date(folder, os.path.join(args.out, ticker, os.path.basename(folder)),
                                        retro_tool, tax)
            lines += gone
            stripped += gone > 0
            names.update(dropped)
        print(f"{ticker}: {len(dates)} dates exported, {stripped} lost report lines ({lines} in all); "
              f"constants dropped: {', '.join(sorted(names)) or 'none'}", flush=True)


if __name__ == "__main__":
    main()
