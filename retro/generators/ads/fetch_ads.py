#!/usr/bin/env python3
"""
Download the documents of the ADS series (adidas AG) into DIR and convert each to text (one .txt beside each file).

    python3 retro/generators/ads/fetch_ads.py DIR

The annual reports are the PDFs that adidas's own page https://company.adidas.com/en/investors/financial-reports links to (its robots.txt
allows every page; the files sit on res.cloudinary.com, whose robots.txt disallows nothing). The ad hoc releases are the company's own
text on presseportal.ch (news aktuell, the distributor of 'euro adhoc'; its robots.txt leaves /de/pm/ open). The nine-month 2013 release is the
company's own text on EuropaWire (robots.txt open; its licence allows the use of press releases with the source named). A refusal is final: no way round it.
The releases from 2014 on are the PDFs that the pages under https://company.adidas.com/en/media/press-releases link to, on the same file host; the reports from 2017 on and the half-year reports are on the first page.
"""
import concurrent.futures as cf
import html
import os
import re
import subprocess
import sys
import time
import urllib.request

UA = "retro-research/1.0"
AR = "https://res.cloudinary.com/confirmed-web/raw/upload/{}/adidas-group/investors/financial-publications/{}"
PR = "https://res.cloudinary.com/confirmed-web/raw/upload/{}/adidas-group/press-releases/{}"
AI, PI = AR.replace("/raw/", "/image/"), PR.replace("/raw/", "/image/")      # the file host's folders since 2024
PM = "https://res.cloudinary.com/confirmed-web/image/upload/{}/adidas-group/media/press_releases/{}"
PP = "https://www.presseportal.ch/de/pm/100007772/{}"
URLS = {
    "ar2003": AR.format("v1706002640", "2003/gb03_gesamt_en_ic9iab.pdf"), "ar2004": AR.format("v1706002625", "2004/gb04_englisch_odytby.pdf"),
    "ar2005": AR.format("v1706002612", "2005/gb05_en_wbwymq.pdf"), "ar2006": AR.format("v1706002596", "2006/gb2006_en_nehkei.pdf"),
    "ar2007": AR.format("v1706002554", "2007/gb_2007_en_qu8twd.pdf"), "ar2008": AR.format("v1706002534", "2008/gb_2008_en_koklwm.pdf"),
    "ar2009": AR.format("v1706002505", "2009/gb_2009_en_1_i5utcg.pdf"), "ar2010": AR.format("v1706002487", "2010/gb_2010_en_aokbn0.pdf"),
    "ar2011": AR.format("v1706002463", "2011/gb_2011_en_1_e8xunj.pdf"), "ar2012": AR.format("v1706002438", "2012/gb_2012_en_ddi8fb.pdf"),
    "h12013": AR.format("v1706080591", "2013/q2_2013_en_c5ctxh.pdf"),
    "outlook2010": PP.format("100602071?langid=2"), "bond2012": PP.format("100714789?langid=2"),
    "9m2013": "https://news.europawire.eu/adidas-group-posts-nine-months-2013-results-sales-stable-on-currency-neutral-basis-76543212343456789/eu-press-release/2013/11/14/21/03/16/20269/",
    "ol201309": "https://company.adidas.com/en/investors/statutory-publications/ad-hoc-news/ad-hoc-adidas-ag-amends-full-year-2013-guidance-2013-09-19",
    "notice2006": PP.format("100526197"), "buyback1": PP.format("100553692"), "buyback2": PP.format("100572045"), "9m2008": PP.format("100572778"),
    "ar2013": AR.format("v1706080610", "2013/adidas_gb_2013_en_ieumvn.pdf"),
    "ar2014": AR.format("v1706020773", "2014/2014_gb_en_x4qhsc.pdf"),
    "ar2015": AR.format("v1706019536", "2015/2015_gb_en_zb56ow.pdf"),
    "ar2016": AR.format("v1706017410", "2016/2016_eng_gb_py3hyk.pdf"),
    # the results and ad hoc releases linked on https://company.adidas.com/en/media/press-releases (2014-2017)
    "q42013": PR.format("v1706279398", "2014/adidasag_2013fyresults-en_1_nrke54.pdf"),
    "q12014": PR.format("v1706275142", "2014/press_release_q12014_en_ycjaxn.pdf"),
    "ol201407": PR.format("v1706273635", "2014/adidasgroup_july31_updatefinancialoutlook_release-en_meab9x.pdf"),
    "h12014": PR.format("v1706273088", "2014/adidasgroup_2014firsthalfresults-en_osczrk.pdf"),
    "sr201410": PR.format("v1706272685", "2014/adidasgroup_oct1_shareholderreturn_press_release_en_udk1hc.pdf"),
    "9m2014": PR.format("v1706271675", "2014/adidasgroup_2014q3results-en_rhvchi.pdf"),
    "pre201501": PR.format("v1706280264", "2015/jan23_adidasgroup_2014prelimresults_en_vg8d8l.pdf"),
    "rockport1": PR.format("v1706280500", "2015/jan23_adidasgroup_rockportdivestiture_en_onpkfp.pdf"),
    "q42014": PR.format("v1706278346", "2015/050315_adidasag_2014fyresults_en_ziidre.pdf"),
    "plan2020": PR.format("v1706274418", "2015/press_release_adidas_group_strategy_2020_en_gdff3i.pdf"),
    "q12015": PR.format("v1706273373", "2015/adidasag_2015q1results_en_hgzwoq.pdf"),
    "rockport2": PR.format("v1706271632", "2015/adidasgroup_rockportclosing_en_g4dw9i.pdf"),
    "runtastic": PR.format("v1706271453", "2015/adidasgroup_runtastic-en_freofv.pdf"),
    "h12015": PR.format("v1706270795", "2015/adidasag_2015firsthalfresults_en_ehdtia.pdf"),
    "9m2015": PR.format("v1706599042", "2015/adidasag_2015q3results_en_dzrdqp.pdf"),
    "ol201512": PR.format("v1706266397", "2015/dec9_adidasgroup_irtutorial_en_tvzjqp.pdf"),
    "pre201602": PR.format("v1706529445", "2016/feb11_adidasgroup_2015prelimresults_en_aocjvz.pdf"),
    "q42015": PR.format("v1706528047", "2016/adidasag_2015fyresults_en_nwnchi.pdf"),
    "ol201604": PR.format("v1706515588", "2016/apr27_adidasgroup_q12016_prelimresults_en_kln5ha.pdf"),
    "golf1": PR.format("v1706515278", "2016/may4_adidasgroup_adhoc_golf_en_kl36j9.pdf"),
    "q12016": PR.format("v1706514948", "2016/adidasag_2016q1results_en_jmsb3x.pdf"),
    "ol201605": PR.format("v1706513898", "2016/may11_adidasag_adhoc_cfc_en_cfaiyc.pdf"),
    "ol201607": PR.format("v1706271556", "2016/jul28_adidasgroup_q22016_prelimresults_en_otqtsl.pdf"),
    "h12016": PR.format("v1706271159", "2016/adidasag_2016q2results_en_nlqj3e.pdf"),
    "9m2016": PR.format("v1706266726", "2016/adidasag_2016q3results-en_bdrvqk.pdf"),
    "tranche3": PR.format("v1706266287", "2016/adidasgroup_sharebuyback-en_v79qwg.pdf"),
    "buyback2017": PR.format("v1706609534", "2017/2017-02-01-pr_3rd_tranche_sharebuyback_completion_en_izvo2y.pdf"),
    "q42016": PR.format("v1706608932", "2017/2017-03-08-2-adidasag_2016fyresults-en_vk9hrf.pdf"),
    "plan2017": PR.format("v1706605110", "2017/2017-03-08-1-adidasag_strategyacceleration-en_s7mswb.pdf"),
    "q12017": PR.format("v1706537843", "2017/2017-05-04-adidasag_2017q1results_en_phnybs.pdf"),
    "golf2": PR.format("v1706523826", "2017/2017-05-10-1-adidasag_divestiture_of_golf_brands_en_bmghoq.pdf"),
    "ol201707": PR.format("v1706277141", "2017/2017-07-27-1-adidasag_prelimqr_q22017_e_final_tf0cdr.pdf"),
    "ccm1": PR.format("v1706277767", "2017/2017-07-27-2-adidasag_divestiture_of_ccm_e_vstvrs.pdf"),
    "h12017": PR.format("v1706274854", "2017/2017-08-03-adidasag_2017q2results-en_p6rqmo.pdf"),
    "ccm2": PR.format("v1706274324", "2017/2017-09-04-sep4_ccm_closing_en_bqqwvf.pdf"),
    "golf3": PR.format("v1706272133", "2017/2017-10-04-2-oct4_tm_closing_en_recxjs.pdf"),
    "9m2017": PR.format("v1706265261", "2017/2017-11-09-adidasag_2017q3results_en_a1iiy7.pdf"),
    # the reports of 2017-2020 and the half-year reports, linked on https://company.adidas.com/en/investors/financial-reports
    "ar2017": AR.format("v1706013787", "2017/annual_report_gb-2017_en_secured_zmes2m.pdf"),
    "ar2018": AR.format("v1706011536", "2018/annual_report_gb-2018-en_secured_pd1wlc.pdf"),
    "ar2019": AR.format("v1706010480", "2019/annual_report_gb-2019_en_d7lmdh.pdf"),
    "ar2020": AR.format("v1706007167", "2020/adidas_ar20_en_vn3oph.pdf"),
    "hr2018": AR.format("v1706011528", "2018/report_h1_2018_en_xmg5jy.pdf"),
    "hr2019": AR.format("v1706010470", "2019/report_h1_2019_en_jnixfl.pdf"),
    "hr2020": AR.format("v1706007156", "2020/adidas_h1_2020_report_en_yrdy1e.pdf"),
    "hr2021": AR.format("v1706005114", "2021/adidas_h1_2021_report_en_ivvqg8.pdf"),
    # the results and ad hoc releases of 2018-2021, linked on https://company.adidas.com/en/media/press-releases
    "bb201803": PR.format("v1706262799", "2018/20180313_pressrelease_adidas_ag__sharebuyback_en_liqmnp.pdf"),
    "q42017": PR.format("v1706262480", "2018/adidasag_2017fyresults_en_final_v7jpf8.pdf"),
    "q12018": PR.format("v1706261495", "2018/adidasag_2018q1results_en_ekwbxv.pdf"),
    "h12018": PR.format("v1706261017", "2018/adidasag_2018q2results_en_cpxiwh.pdf"),
    "bond2018": PR.format("v1706260611", "2018/20180905_pressrelease_adidas_ag__convertiblebond_pricing_en_n78crs.pdf"),
    "9m2018": PR.format("v1706259152", "2018/adidasag_2018q3results_en_nfelam.pdf"),
    "bb201812": PR.format("v1706258906", "2018/20181213_pressrelease_adidas_ag__1st_tranche_completed_en_p1vaap.pdf"),
    "bb201901": PR.format("v1706527340", "2019/20190107_pressrelease_adidas_ag__2nd_tranche_start_en_cqocus.pdf"),
    "q42018": AR.format("v1706011149", "2018/adidasag_2018fyresults_final_en_didfkl.pdf"),      # the same release; the copy among the press releases has its tables as pictures
    "q12019": PR.format("v1706525514", "2019/adidasag_q12019results_final_en_arg1ll.pdf"),
    "h12019": PR.format("v1706522793", "2019/20190808_adidasag_q22019results_en_sent_adp6qb.pdf"),
    "9m2019": PR.format("v1706262312", "2019/20191106_adidasag_2019q3results_en_unlmnd.pdf"),
    "bb201912": PR.format("v1706260005", "2019/Adidas_2nd_Tranche_Press_Release_ji4yau.pdf"),
    "bb202001": PR.format("v1706266409", "2020/20200107_pressrelease_adidas_ag__3rd_tranche_start_en_dx7uza.pdf"),
    "q42019": PR.format("v1706265740", "2020/adidasag_2019fyresults_en_final_cdqegu.pdf"),
    "bbstop": PR.format("v1706264837", "2020/adidasag_adhoc_adidas_stops_share_buyback_program_en_u9lizx.pdf"),
    "kfw": PR.format("v1706264712", "2020/adidasag_kfw_en_dicl3g.pdf"),
    "q12020": PR.format("v1706264566", "2020/adidasag_q12020results_final_en_qpvdqm.pdf"),
    "may2020": PR.format("v1706264382", "2020/adidasag_mayupdate_en_final_rkq5qb.pdf"),
    "h12020": PR.format("v1706263027", "2020/adidasag_q22020results_final_en_tjdowr.pdf"),
    "9m2020": PR.format("v1706260829", "2020/20201110_pressrelease_adidas_ag_adidas_records_strong_recovery_in_third_quarter_en_srtk4b.pdf"),
    "kfw2": PR.format("v1706260973", "2020/20201110_pressrelease_adidasag_adidas_replaces_kfw_syndicated_loan_facility_en_tlwunx.pdf"),
    "reebok1": PR.format("v1706260688", "2020/20201214_pressrelease_adidasag_reebok_en_f44ihw.pdf"),
    "reebok2": PR.format("v1706264404", "2021/20210216_pressrelease_adidasag_reebok_en_gssnoq.pdf"),
    "div2021": PR.format("v1706264200", "2021/20210222_adidasag_adidas_intends_to_resume_dividend_payments_pljjzm.pdf"),
    "q42020": PR.format("v1706264109", "2021/20210310_press_release_adidas_ag_adidas_delivers_strong_finish_to_2020_en_o8oy5p.pdf"),
    "q12021": PR.format("v1706263440", "2021/20210507_pressrelease_adidas_ag_2021q1results_en_ad7tw8.pdf"),
    "bb202106": PR.format("v1706263133", "2021/20210629_adidasag_pressrelease_sharebuyback_e_final_clean_rgmcg9.pdf"),
    "h12021": PR.format("v1706262812", "2021/adidasag_q22021results_final_en_zo2fru.pdf"),
    "reebok3": PR.format("v1706262643", "2021/20210812_adidasag_pressrelease_reebok_sale_en_sent_k8jfgv.pdf"),
    "bb202110": PR.format("v1706262393", "2021/20211014_adidasag_pressrelease_additionalsharebuyback_e_final_ezff2o.pdf"),
    "9m2021": PR.format("v1706260982", "2021/20211110_press_release_adidasag_q32021results_en_fntmv6.pdf"),
    "bb202112": PR.format("v1706258305", "2021/20211201_pressrelease_adidasag_completion_of_additional_share_buyback_en_ufg6wb.pdf"),
    "bb2025": PR.format("v1706258003", "2021/20211216_pressrelease_adidasag_new_share_buyback_en_qm5cua.pdf"),
    # the reports of 2021-2026, linked on https://company.adidas.com/en/investors/financial-reports
    "ar2021": AR.format("v1706005125", "2021/ar21_en_gfzgnv.pdf"),
    "ar2022": AR.format("v1712819567", "2022/annual_report_2022_en_secured_o5hwex.pdf"),
    "ar2023": AI.format("v1714487129", "2023/2023_annual_report_adidas_EN_final_cctsob.pdf"),
    "ar2024": AI.format("v1742283416", "2024/Q4/adidas_annual_report_2024_EN_Final_secured_c8nukv.pdf"),
    "ar2025": AI.format("v1790580010", "2025/FY/2025_annual_report_adidas_EN_kpmxtm.pdf"),
    "hr2022": AR.format("v1712819663", "2022/adidas_half_year_report_2022_en_jm4jkf.pdf"),
    "hr2023": AR.format("v1706000399", "2023/h1_2023_report_en_e0yzjv.pdf"),
    "hr2024": AI.format("v1722403492", "2024/Q2/2024_H1_Report_EN_mmjmwp.pdf"),
    "hr2025": AI.format("v1753852841", "2025/Q2/H1_2025_Report_EN_Final_xvs0k3.pdf"),
    "hr2026": AI.format("v1785388904", "2026/Q2/EN/H1_Report_2026_en_emhpcd.pdf"),
    # the fact sheets (diluted share count, share price) and financial supplements (cash flow, balance sheet) that came out with the annual results, on the same page
    "fs2021": AR.format("v1706004828", "2021/fact_sheet_fy2021_en_ewslxn.pdf"),
    "fs2022": AR.format("v1706003769", "2022/fact_sheet_2022_fy_en_hw3p5d.pdf"),
    "fs2023": AR.format("v1710499218", "2023/2023_fy_fact_sheet_en_final_ve4ks3.pdf"),
    "fs2024": AI.format("v1741155735", "2024/Q4/FY_2024_Fact_Sheet_EN_Final_sopdhu.pdf"),
    "fs2025": AI.format("v1772605768", "2025/Q4/FY_2025_Fact_Sheet_EN_fddlox.pdf"),
    "su2021": AR.format("v1706005408", "2021/financial_supplement_fy2021_en_ptrpw2.pdf"),
    "su2022": AR.format("v1706004084", "2022/financial_supplement_fy_2022_en_rws2ro.pdf"),
    "su2023": AR.format("v1710499176", "2023/2023_fy_financial_supplement_en_final_qd4cns.pdf"),
    "su2024": AI.format("v1741155589", "2024/Q4/FY_2024_Financial_Supplement_EN_Final_s5nsb8.pdf"),
    "su2025": AI.format("v1772605768", "2025/Q4/FY_2025_Financial_supplement_EN_dyq0os.pdf"),
    # two releases of 2025 have their tables as pictures: the supplement of the same day holds them
    "suh12025": AI.format("v1753852841", "2025/Q2/H1_Financial_supplement_EN_Final_dwd6iy.pdf"),
    "su9m2025": AI.format("v1761718887", "2025/Q3/Q3_2025_Financial_Supplement_EN_final_p3y7xl.pdf"),
    # the results and ad hoc releases of 2022-2026, linked on https://company.adidas.com/en/media/press-releases
    "bb202201": PR.format("v1706258360", "2022/20220110_pressrelease_adidas_ag_adidas_starts_its_multi-year_share_buyback_program_en_gu3ko8.pdf"),
    "reebok4": PR.format("v1706257907", "2022/20220301_adidasag_pressrelease_reebok_en_sent_trtc3u.pdf"),
    "q42021": PR.format("v1706257563", "2022/20220309_adidas_ag_fy2021_results_en_kfyclv.pdf"),
    "q12022": PR.format("v1706257082", "2022/adidasag_q1_2022results_en_h3gtju.pdf"),
    "ol202207": PR.format("v1706256848", "2022/20220726_adidasag_adidas_adjusts_outlook_for_fy_2022_mw8agu.pdf"),
    "h12022": PR.format("v1706256678", "2022/adidasag_q2_2022_results_en_final_haz35b.pdf"),
    "ceo2022": PR.format("v1706256503", "2022/20220822_pressrelease_adidasag_ceo_en_mcfgiu.pdf"),
    "bb202210": PR.format("v1706255928", "2022/20221017_adidasag_pressrelease_completion_of_share_buyback_en_aiplcn.pdf"),
    "ol202210": PR.format("v1706255659", "2022/20221020_adidasag_preliminary_q3_results_tpyprx.pdf"),
    "yeezy": PR.format("v1706255541", "2022/20221025_adidasag_pressrelease_adidas_yeezy_en_svkvi3.pdf"),
    "ceo2023": PR.format("v1706254810", "2022/20221108_adidasag_pressrelease_ceo_en_vykbe1.pdf"),
    "9m2022": PR.format("v1706254384", "2022/adidasag_q3_2022results_en_final_ktbgpi.pdf"),
    "ol202302": PR.format("v1706263390", "2023/2023-02-09-adidasag_fy_2023_guidance_en_iaecky.pdf"),
    "q42022": PR.format("v1706263112", "2023/20230308_2_adidas_ag_fy2022_results_en_dj4qok.pdf"),
    "q12023": PR.format("v1706262203", "2023/20230505_adidasag_q1_2023results_en_qiyteh.pdf"),
    "ol202307": PR.format("v1706541831", "2023/2023-07-24-adidasag_q22023_pre-announcement_final_en_axg6bt.pdf"),
    "h12023": PR.format("v1706194564", "2023/2023-08-03-adidasag_q2_2023results_en_pnlb8a.pdf"),
    "ol202310": PR.format("v1706193538", "2023/2023-10-17-adidasag_q32023_pre-announcement_final_en_bpeyen.pdf"),
    "9m2023": PR.format("v1705997000", "2023/adidasag_q3_2023results_final_en_yvmx25.pdf"),
    "pre202401": PR.format("v1706869503", "2024/adidasag_preliminary_fy_2023_results_final_en_t7ecs8.pdf"),
    "q42023": AR.format("v1710499226", "2023/adidas_ag_fy2023_results_en_final_bmt7gz.pdf"),
    "ol202404": PM.format("v1713281350", "2024/adidasAG_Q12024_Pre-Announcement_FINAL_EN_ldbnkx.pdf"),
    "q12024": PM.format("v1714452796", "2024/adidasAG_Q1_2024Results_EN_final_ymuce3.pdf"),
    "ol202407": PM.format("v1721143744", "2024/Q22024_Pre-Announcement_Final_EN_bqoiik.pdf"),
    "h12024": PM.format("v1722401381", "2024/adidasAG_Q2_2024_Results_EN_cajlvg.pdf"),
    "ol202410": PI.format("v1729006848", "2024/Q3_2024_Pre-Announcement_FINAL_EN_ijjmaa.pdf"),
    "9m2024": PI.format("v1730180867", "2024/adidasAG_Q3_2024_Results_EN_final_h1eioi.pdf"),
    "pre202501": PI.format("v1737477006", "2025/Q4_2024_Pre-Announcement_EN_Final_lw0btm.pdf"),
    "q42024": PI.format("v1741154682", "2025/adidasAG_FY_2024_Results_EN_ekqxws.pdf"),
    "pre202504": PI.format("v1745424337", "2025/Q1_2025_Pre-Announcement_EN_Final_kxbxzb.pdf"),
    "q12025": PI.format("v1745902348", "2025/adidasAG_Q1_2025_Results_EN_Final_oa4skj.pdf"),
    "h12025": PI.format("v1753850744", "2025/adidasAG_Q2_2025_Results_EN_Final_b3q5ao.pdf"),
    "ol202510": PI.format("v1761062073", "2025/Q3_2025_Pre-Announcement_EN_Final_khhavq.pdf"),
    "9m2025": PI.format("v1761717606", "2025/adidasAG_Q3_2025_Results_EN_Final_b00fjt.pdf"),
    "pre202601": PI.format("v1769708313", "2026/Q4_2025_Pre-Announcement_EN_etc1uv.pdf"),
    "q42025": PI.format("v1772603940", "2026/adidasAG_FY_2025_Results_EN_Final_rsmsmo.pdf"),
    "q12026": PI.format("v1777437888", "2026/EN_adidasAG_Q1_2026_Results_mhnokc.pdf"),
    "bb202606": "https://res.cloudinary.com/confirmed-web/image/upload/v1782134870/adidas-group/investors/sharebuyback/adidasAG_SBB_2026_Tranche2_EN_Final_c91ykt.pdf",
    "h12026": PI.format("v1785387337", "2026/adidasAG_Q2_2026_Results_EN_Final_uuu39l.pdf"),
    "ol202610": PI.format("v1792511959", "2026/Q3_2026_Pre-Announcement_EN_Final_pibe5f.pdf"),
    "9m2026": PI.format("v1793253420", "2026/EN_Q3_2026_Results_Final_sgrtti.pdf"),
}


def page_text(raw):
    t = re.sub(r"(?s)<(script|style).*?</\1>", "", raw)
    t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?i)</(p|tr|h\d|li|div)>|<br[^>]*>", "\n", t)))
    return "\n".join(x for x in (re.sub(r"\s+", " ", line).strip() for line in t.split("\n")) if x)


def fetch(name, d):
    out = os.path.join(d, name + ".txt")
    if os.path.exists(out):
        return f"{name}: there already"
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(URLS[name], headers={"User-Agent": UA}), timeout=50) as r:
                body = r.read()
            break
        except OSError as e:
            if getattr(e, "code", None) in (401, 403, 404, 410) or i == 3:
                return f"{name}: FAILED {e}"
            time.sleep(2 ** i)
    if body[:4] == b"%PDF":
        pdf = os.path.join(d, name + ".pdf")
        with open(pdf, "wb") as fh:
            fh.write(body)
        subprocess.run(["pdftotext", "-layout", pdf, out], check=True, stderr=subprocess.DEVNULL)
    else:
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(page_text(body.decode("utf-8", errors="replace")))
    return f"{name}: {os.path.getsize(out):,} bytes"


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    with cf.ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda n: fetch(n, sys.argv[1]), URLS))
    print("\n".join(res))
    sys.exit(any("FAILED" in r for r in res))
