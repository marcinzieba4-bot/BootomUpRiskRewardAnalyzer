#!/usr/bin/env python3
"""Build the BAC weeks after 2026-12-04 from the source revision that made July 2025 to December 2026.

No fact, rule or line of engine changes. The builder and the fact sheet of revision 576f3f45 both end on 2026-12-04 and refuse any later
date; this script writes the revision's own files to SCRATCH, moves that one date to 2026-12-24 in the builder (LATER_DRAFT_INTERVAL) and in
the fact sheet (later_draft_interval), and runs the builder. The end is a range bound, not a fact. The fact sheet at the head of the
repository is the one through 2024 and is not used here.

    git fetch --depth 1 origin 576f3f45edbc96c7ed8b60755766710ca3a5da2a      # only in a shallow checkout
    python3 retro/generators/bac/build_gap_2026.py SCRATCH --weekly 2026-12-07 2026-12-24

SCRATCH must be outside the repository. The models go to SCRATCH/models. Yahoo prices come from this checkout's retro/.cache.
"""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
REVISION = "576f3f45edbc96c7ed8b60755766710ca3a5da2a"
OLD_END, NEW_END = "2026-12-04", "2026-12-24"
FILES = ["retro/build_bac.py", "retro/build_wfc.py", "retro/build_acn.py", "retro/build_unp.py", "retro/retro_tool.py",
         "retro/taxonomy_eras.json", "retro/templates/bac_engine.py.tmpl", "retro/facts/BAC.json", "scripts/quality_classify.py"]
MOVED = {"retro/build_bac.py": f'LATER_DRAFT_INTERVAL = ("2025-07-16", "{OLD_END}")',
         "retro/facts/BAC.json": f'"later_draft_interval": [\n    "2025-07-16",\n    "{OLD_END}"\n  ]'}


def materialise(scratch):
    """Write the revision's files to scratch/source with the end date moved, and link the price cache."""
    source = scratch / "source"
    for name in FILES:
        text = subprocess.run(["git", "show", f"{REVISION}:{name}"], cwd=ROOT, check=True, capture_output=True, encoding="utf-8").stdout
        if name in MOVED:
            if text.count(MOVED[name]) != 1:
                sys.exit(f"{name}: expected the date range once")
            text = text.replace(MOVED[name], MOVED[name].replace(OLD_END, NEW_END))
        path = source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    cache = ROOT / "retro" / ".cache"
    cache.mkdir(exist_ok=True)
    link = source / "retro" / ".cache"
    if not link.exists():
        link.symlink_to(cache)
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("dates", nargs="*")
    parser.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    args = parser.parse_args()
    scratch = args.scratch.resolve()
    if scratch.is_relative_to(ROOT):
        parser.error("SCRATCH must be outside the repository")
    source = materialise(scratch)
    command = [sys.executable, str(source / "retro" / "build_bac.py"), "--provisional", "--out", str(scratch / "models"), *args.dates]
    if args.weekly:
        command += ["--weekly", *args.weekly]
    sys.exit(subprocess.run(command, cwd=source).returncode)


if __name__ == "__main__":
    main()
