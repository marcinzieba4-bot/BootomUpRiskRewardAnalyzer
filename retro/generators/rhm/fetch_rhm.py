#!/usr/bin/env python3
"""
Download the Rheinmetall documents of the RHM series (2008-2021) into DIR and convert them to text (never committed).

    python3 retro/generators/rhm/fetch_rhm.py DIR            # skips a file already there
    python3 retro/generators/rhm/fetch_rhm.py --urls         # the document URLs, one per line

The annual and quarterly reports are Rheinmetall's own PDFs on its investor-relations file host (irpages2.eqs.com, which redirects to
ir-api.eqs.com); the ad hoc and press releases are pages of www.rheinmetall.com. Neither file host has a robots.txt (retro/README.md, "RHM"). A plain
client name, no contact address. Each PDF becomes a .txt by `pdftotext -layout`, each page a one-line .txt.
"""
import concurrent.futures as cf
import html
import os
import re
import subprocess
import sys

F = "https://irpages2.eqs.com/download/companies/rheinmetall/"
A, Q = F + "Annual%20Reports/", F + "Quarterly%20Reports/DE0007030009-"
H = "https://www.rheinmetall.com/en/ir-data/rheinmetall_ag__"
URLS = {"ar2002.pdf": A + "en_gf_rhag_2002.pdf", "ar2003.pdf": A + "rhag_gb2003_engl.pdf", "ar2004.pdf": A + "rhag_gb_2004_en.pdf",
        "ar2006.pdf": A + "DE0007030009-JA-2006-EQ-E-00.pdf",
        **{f"ar{y}.pdf": A + f"DE0007030009-JA-{y}-EQ-E-01.pdf" for y in (2005, 2007, 2008)},
        "q3-2006.pdf": Q + "Q3-2006-EQ-E-00.pdf",
        **{f"q{n}-{y}.pdf": Q + f"Q{n}-{y}-EQ-E-00.pdf" for y in (2007, 2008, 2009) for n in (1, 2, 3)},
        "adhoc_1047875.html": H + "slump_in_call_orders_from_automotive_customers_downscales_rheinmetall_s_profit_forecast_by_some_10_/1047875",
        "adhoc_1047872.html": H + "rheinmetall_resolves_capital_increase/1047872",
        "adhoc_1047869.html": H + "rheinmetall_successfully_places_capital_increase/1047869"}
# 2010-2013 (gen_rhm_2010.py)
URLS.update({"ar2009.pdf": A + "DE0007030009-JA-2009-EQ-E-01.pdf",
             **{f"ar{y}.pdf": A + f"DE0007030009-JA-{y}-EQ-E-00.pdf" for y in (2010, 2011, 2012)},
             **{f"q{n}-{y}.pdf": Q + f"Q{n}-{y}-EQ-E-00.pdf" for y in (2010, 2011, 2012, 2013) for n in (1, 2, 3)},
             "adhoc_1047854.html": H + "rheinmetall_is_analysing_the_continuation_of_its_two_pillar_strategy/1047854",
             "adhoc_1047851.html": H + "rheinmetall_plans_ipo_of_automotive_division_in_the_first_half_of_2012/1047851",
             "adhoc_1047848.html": H + "rheinmetall_reduces_annual_forecast_for_defence_and_confirms_outlook_for_automotive/1047848"})

# 2014-2017 (gen_rhm_2014.py)
URLS.update({"ar2013.pdf": A + "DE0007030009-JA-2013-EQ-E-00.pdf", "ar2014.pdf": A + "DE0007030009-JA-2014-EQ-E-00.pdf",
             "ar2015.pdf": A + "DE0007030009-JA-2015-EQ-E-04.pdf", "ar2016.pdf": A + "DE0007030009-JA-2016-EQ-E-00.pdf",
             **{f"q{n}-{y}.pdf": Q + f"Q{n}-{y}-EQ-E-{'01' if (n, y) == (1, 2016) else '00'}.pdf" for y in (2014, 2015, 2016, 2017) for n in (1, 2, 3)},
             "adhoc_1047845.html": H + "rheinmetall_updates_outlook_for_2014/1047845",
             "adhoc_1047842.html": H + "rheinmetall_adjusts_group_forecasts__automotive_stronger__defence_weaker/1047842",
             "adhoc_1047839.html": H + "rheinmetall_s_bremen_subsidiary_accepts_imposition_of_fine/1047839",
             "adhoc_1047836.html": H + "rheinmetall_resolves_on_capital_increase_against_cash_contributions/1047836",
             "adhoc_1047833.html": H + "rheinmetall_successfully_places_shares_from_capital_increase/1047833"})

# 2018-2021 (gen_rhm_2018.py): the reports, the seven ad hoc releases and six releases of the company's own press archive
N = "https://www.rheinmetall.com/en/media/news-watch/news/"
URLS.update({"ar2017.pdf": A + "DE0007030009-JA-2017-EQ-E-01.pdf", "ar2018.pdf": A + "DE0007030009-JA-2018-EQ-E-00.pdf",
             "ar2019.pdf": A + "DE0007030009-JA-2019-EQ-E-01.pdf", "ar2020.pdf": A + "DE0007030009-JA-2020-EQ-E-00.pdf",
             **{f"q{n}-{y}.pdf": Q + f"Q{n}-{y}-EQ-E-{'01' if (n, y) in ((3, 2020), (1, 2021), (2, 2021)) else '00'}.pdf" for y in (2018, 2019, 2020, 2021) for n in (1, 2, 3)},
             "adhoc_1047830.html": H + "australian_government_selects_rheinmetall_as_preferred_supplier_for_land_400_project/1047830",
             "adhoc_1047827.html": H + "rheinmetall_ag_confirms_talks_regarding_a_potential_acquisition_of_a_stake_in_knds_leading_to_an_indirect_acquisition_of_knds__subsidiary_krauss_maffei_wegmann_gmbh___co__kg/1047827",
             "adhoc_1047824.html": H + "regional_disruption_of_production_due_to_malware_at_rheinmetall_automotive/1047824",
             "adhoc_1047821.html": H + "non_cash_impairment_charges_for_automotive_sector_in_second_quarter_of_2020___quarterly_result_better_than_consensus/1047821",
             "adhoc_1047818.html": H + "preliminary_figures_for_the_first_quarter_of_2021__rheinmetall_has_strong_start_to_the_year/1047818",
             "adhoc_1047815.html": H + "record_first_half_result_further_value_adjustment_in_piston_business/1047815",
             "adhoc_1047812.html": H + "full_year_forecast_for_operating_profit_margin_raised_to_around_10__despite_slightly_slower_sales_growth_due_to_shortage_of_semiconductors__divesting_process_pistons_continues/1047812",
             "pr_2018-03-01.html": N + "2018/2018-03-01_rheinmetall-presents-preliminary-figures-for-fiscal-2017",
             "pr_2019-03-01.html": N + "2019/2019-03-01_provisional-figures-for-fiscal-2018-",
             "pr_2020-03-02.html": N + "2020/2020-03-02_provisional-figures-for-fiscal-2019",
             "pr_2020-05-08.html": N + "2020/2020-05-08_rheinmetall-in-the-first-quarter-of-2020",
             "pr_2021-02-05.html": N + "2021/2021-02-05_strategy-update",
             "pr_2021-03-18.html": N + "2021/2021-03-18_rheinmetall-achieves-success-in-crisis-year-2020"})


def get(item):
    name, url = item
    p = os.path.join(sys.argv[1], name)
    if not os.path.exists(p):
        subprocess.run(["curl", "-sS", "-L", "--fail", "-m", "90", "-o", p, url], check=True)
    t = os.path.splitext(p)[0] + ".txt"
    if name.endswith(".pdf"):
        assert open(p, "rb").read(4) == b"%PDF", (name, "not a PDF")
        subprocess.run(["pdftotext", "-layout", p, t], check=True)
    else:
        x = re.sub(r"(?s)<(script|style).*?</\1>", "", open(p, encoding="utf-8").read())
        x = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x)))
        with open(t, "w", encoding="utf-8") as fh:
            fh.write(x[x.index("siteLogo") + 9:] + "\n")
    return name


if __name__ == "__main__":
    if sys.argv[1:] == ["--urls"]:
        print("\n".join(URLS.values()))
    else:
        os.makedirs(sys.argv[1], exist_ok=True)
        with cf.ThreadPoolExecutor(4) as ex:
            print(len(list(ex.map(get, URLS.items()))), "documents")
