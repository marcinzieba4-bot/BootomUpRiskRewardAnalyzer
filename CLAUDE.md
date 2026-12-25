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
  outcomes or findings enters another's models. The staging tickers sit in `staging/retrospective/` until the owner adds them
  to the archive. The live `nke_signal_model.py`, `avgo_*.py`, `msft_signal_model.py`, `rcl_signal_model.py`,
  `wmt_signal_model.py`, `mar_signal_model.py` and `bmy_signal_model.py` (other branches) and `cat_signal_model.py`,
  `mu_signal_model.py`, `v_signal_model.py`, `spgi_signal_model.py` and `lly_signal_model.py` (other branches) files
  and today's profiles in `data/business_profiles.json` (NVDA's, SO's, V's, SPGI's, CB's, LLY's, UNH's, CRM's and
  NEE's included) are 2026 analyses: never inputs to a retrospective.
- **Ticker notes:** the range built for each ticker and its method notes are in [retro/TICKERS.md](retro/TICKERS.md), moved there
  from this file on 2026-12-22 because every session loads this file whole (it had reached 607 KB). Before working on a ticker,
  read its paragraph there and its section of `retro/README.md`. Don't load either file whole:
  `grep -n "^  TICKER (" retro/TICKERS.md` and `grep -n "^##* TICKER" retro/README.md` give the lines. Add new notes there, not here.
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
- **TTWO, TMUS, VZ, T, DTEGY and EA** have 5,492 weekly starts in staging. See the [checks and sensitivities](retro/extended_checks.md) and each issuer's ledger under `retro/generators/`. TMUS starts on 2016-02-18. EA stops on 2026-08-04 with no outcome file on the final day. Preserve the EA price history adapter and the AT&T dividend conversion when scoring. The six `FINDINGS.md` files and all `outcome.json` files are hindsight.

- **GE, DIS, AIG, HPQ, MDT, CVS, USB and FNMA** have 990 weekly dates each (2008-01-04 to 2026-12-18) in staging: names the history needs that today's list lacked. See [retro/HISTORICAL_UNIVERSE.md](retro/HISTORICAL_UNIVERSE.md) for the rule (top 50 of the S&P 500 fund's holdings at five dates), the names still blocked for want of prices, the next in line and the open calls. FNMA's classes follow a near-zero EPS anchor in conservatorship; HPQ's from November 2015 follow the separation's encoding. Their `FINDINGS.md` files and outcomes are hindsight.

- **MET, BNY, PNC, EBAY, BIIB, APA, FDX and TRV** have 990 weekly dates each (2008-01-04 to 2026-12-18; BIIB 985 from 2008-02-07) in staging: the second batch of [retro/HISTORICAL_UNIVERSE.md](retro/HISTORICAL_UNIVERSE.md), which lists the names still to build and the open calls. The folder BNY is Yahoo's symbol (BK in the models until June 2026). EBAY, MET, FDX and BIIB encode a distribution by the spin-off rule; Yahoo has no factor for BIIB's of 2017-02-01. Their `FINDINGS.md` files and outcomes are hindsight.

- **PRU, GD, BAX, GLW, AMAT, STT, TJX and ALL** have 990 weekly dates each (2008-01-04 to 2026-12-18) in staging: the third batch of [retro/HISTORICAL_UNIVERSE.md](retro/HISTORICAL_UNIVERSE.md), which lists the names still to build and the open calls. BAX from July 2015 compares prices from before a distribution with restated EPS, and its 2022-2026 dates stand on fiscal 2021. STT's EPS basis changes at FY2010 and FY2017. Their `FINDINGS.md` files and outcomes are hindsight.

- **Never use the owner's personal email** in request headers to external
  services (SEC asks for a contact in the User-Agent).
