# Notes for Claude sessions in this repo

## Retrospective (point-in-time) history: `retro/`, `archive/retrospective/`

The owner builds this history as training data. Its one rule: **never infer anything
from information that was not public before the as-of date.** You know what happened
later; the process exists to keep that knowledge out. Read `retro/README.md` before
touching either directory.

- **Facts:** enter only through `retro/facts/<TICKER>.json`, each with a source and
  its `published` date. Never type a number straight into a generated `model.py`.
- **Parameters:** derive them by the frozen method rules. Never carry assumptions
  from a later-dated analysis back to an earlier one. Never hand-tune per date.
- **Outcomes:** `outcome.json` and any pattern found in it are labels, not inputs.
  Don't fold outcome-derived rules into the archive. Changing a rule means a new
  method version and a full re-run, with the reason recorded.
- **Before you report a result:** run `retro/retro_tool.py run` (point-in-time
  validation) on every date you built. Grep earlier dates for facts from later
  prints. Say plainly which judgement calls remain and could carry hindsight.
- **Adding dates:** follow `retro/README.md`, "Adding dates" (tools in `retro/tools/`). Results so far,
  labelled as hindsight, are in `archive/retrospective/ACN/FINDINGS.md`; they are hypotheses, never inputs.
- **Tickers are separate.** Each has its own fact sheet, builder and engine; nothing from one ticker's facts,
  outcomes or findings enters another's models. UNP (2008-2026 so far), LOW (2008-2026 so far), AAPL (2008-2026 so far),
  NKE (2008-2026 so far), AVGO (from its 2009-08-06 listing to 2026-10-30 so far), PEP (2008 to 2026-10-30 so far), MSFT
  (2008 to 2026-10-30 so far) and XOM (2008 to 2026-10-30 so far) sit in `staging/retrospective/` until the owner adds them to the archive (retro/README.md,
  "UNP", "LOW", "AAPL", "NKE", "AVGO", "PEP", "MSFT", "XOM"). The live `nke_signal_model.py`, `avgo_*.py` and `msft_signal_model.py` files
  and today's profiles in `data/business_profiles.json` are 2026 analyses: never inputs to a retrospective. AVGO did not trade
  before its IPO, so its series starts at the listing (the listing and bounds rules of method r2).
- **MS, BRK.B and MRSH** have 989 weeks each through 2026-12-11 in staging. See retro/README.md,
  “Weekly coverage for MS, BRK.B and MRSH”, and [retro/financial_checks.md](retro/financial_checks.md).
  Run `python3 retro/tools/check_financial_vintages.py` offline and `python3 retro/tools/replay_staged.py TICKER --cache retro/.cache`
  with the original Yahoo responses. Use the independent sensitivity script only for input checks.
  MS keeps revenue and shares for loss years. Its Q4 FY2007 net revenue is negative and FY2012 diluted continuing EPS
  reaches $0.02 in the 10-K. Both can cause extreme model values. BRK.B uses Yahoo BRK-B, with 30 Class B shares
  per Class A equivalent before 2010-01-21 and 1,500 thereafter. It retains GAAP investment marks and skips
  FY2017 and FY2022 for EPS. The FY2021–22 insurance recast enters on 2023-05-08. MRSH reports show MMC
  until the ticker change in January 2026. Its P/E history starts in FY2006 after the Putnam recast. Its dividend
  changes enter the session after declaration. Keep the two overlapping cost signals visible as a limitation.
  The three FINDINGS.md files, their table generator and outcomes are hindsight only.
- **TTWO, TMUS, VZ, T, DTEGY and EA** have 4,849 weekly starts in staging. See the [checks and sensitivities](retro/extended_checks.md) and each issuer's ledger under `retro/generators/`. TMUS starts on 2016-02-18 and TTWO on 2008-12-19. EA stops on 2026-08-04 with no outcome file on the final day. Preserve the EA price history adapter and the AT&T dividend conversion when scoring. The six `FINDINGS.md` files and all `outcome.json` files are hindsight. A Claude review on 2026-12-21 fixed builder deviations and report text; its open owner decisions are in [retro/six_ticker_review.md](retro/six_ticker_review.md). TTWO and EA then moved to method r3 (the full-year revenue guide sets BASE; retro/README.md, "Method r3"). TTWO, EA and DTEGY then moved to method r4, which adds `retro/anchor_cap.py`: weeks whose EPS anchor is over two fiscal years old are not built (TTWO 241, DTEGY 208, EA 194 dropped; retro/README.md, "Method r4"). DTEGY's Rule T was then recalibrated on the ten FY1997–FY2006 changes, with German GAAP years from its 2002–2004 annual reports and the 2002 seam kept as published. It is still r4 ([details](retro/generators/dtegy/README.md#decade-rule-t-owner-decision-3-2026-12-21)). Since owner decision 4 (2026-12-22), T's FY2008 pension-recast loss is a gap, not a cut: earlier years stay as published (r2, "A year inside the history"), and T stays on r2. Owner decision 5 (the same day) kept the merger-year items as they are: TMUS's Sprint-swollen BASE, its GAAP FY2020-21, its 2016 start, and T's and VZ's merger-year Rule T bands. Owner decision 6 (the same day): VZ's EPS outlooks that exclude acquisition amortization give no anchor from 2022-01-26, so the last full year carries forward (reported on both sides), and T's P/E readings keep one perimeter after the WarnerMedia spin-off (r2, "A distribution of a business"). VZ's BEAR seams and T's pension marks stay as published. VZ follows the spin-off rule too, from dated recasts in its fact sheet (Idearc FY2005–06, Frontier FY2010; 16 price states). Every other ticker stays on r2. Owner decision 7 (the same day): training exports leave out the second review's post-scoring display, marked `# [post-scoring display: start]`/`end` in the six engines. Write exports only with `retro/tools/export_training.py`, which checks that no metric, class or tier moves.

- **Never use the owner's personal email** in request headers to external
  services (SEC asks for a contact in the User-Agent).
