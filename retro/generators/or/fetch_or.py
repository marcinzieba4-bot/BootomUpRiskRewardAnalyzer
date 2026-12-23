#!/usr/bin/env python3
"""
Download the L'Oréal documents (session scratchpad, never committed) and convert them to text for gen_or.py.

    python3 retro/generators/or/fetch_or.py DIR

Three official French registers and two sites that reprinted the company's releases; a generic client name, no contact address:
  - bdif.amf-france.org, the AMF's own database (issuer RS00001556): the documents de référence and the older releases;
  - info-financiere.gouv.fr, the register of regulated information (dataset flux-amf-new-prod, ISIN FR0000120321): releases from October 2008;
  - journal-officiel.gouv.fr, the BALO, the official gazette of compulsory legal notices (SIREN 632 012 100);
  - francebourse.com, whose pages reprint five releases of 2008-2009 and one of 2017 that none of the registers holds;
  - bnains.org, an archive of listed companies' releases, for two of 2017 and two of 2018 that none of the registers holds, and for the 2018
    annual results, whose file on the register is damaged (kept beside it for the comparison).
The government's file server (echanges.dila.gouv.fr) holds three releases of 2018-2020 that the register's own index doesn't list.
The company's own site is not used: its robots.txt reserves the content against AI training ("ai-train=no"), and this archive is training data.
Later ranges append to the lists below.
"""
import html
import io
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

UA = {"User-Agent": "retro-research/1.0"}
REG = "https://fr.ftp.opendatasoft.com/datadila/INFOFI/CNS/"
REG_MKW, DILA = "https://fr.ftp.opendatasoft.com/datadila/INFOFI/MKW/", "https://echanges.dila.gouv.fr/OPENDATA/AMF/"
AMF = "https://bdif.amf-france.org/back/api/v1/documents/"
URLS = {
    "D.07-0241": AMF + "2007/D.07-0241/5EDEE311475E733091CDA2160DB48FACD4876E07667C12AFB22CFFCA73930BFF.pdf",
    "D.08-0153": AMF + "2008/D.08-0153/3DC39B9C5A5B7EDE2310F595F01CCEE1A17A6D6624D7A103D3F6F4162A5EDCF6.pdf",
    "D.09-0141": AMF + "2009/D.09-0141/B59F504DB2C25E167D4EC53D9143041B3B49450FB2967D4F5FAA63870DA7C0AC.pdf",
    "D.07-0241-fiche": AMF + "2007/D.07-0241/7867E1AC338BD16FA6CD7C85DBB5DFD0C9D344189E703B782DD884952B241E94.pdf",
    "D.08-0153-fiche": AMF + "2008/D.08-0153/1380CF56E231AA933D82DE623EFE40D44FBF43DFF824B10BD4A6130CF35C1614.pdf",
    "D.09-0141-fiche": AMF + "2009/D.09-0141/B54495C2B61EC5269D88FE3165B87BF923100F4D1C7FA54BE56D65D64100A1F5.pdf",
    "CP.06.028179": AMF + "2006/CP.06.028179/90ACD41FA29F8598637F0E71B14834D9E33E0992BBEFA14BD3852A2EEF3A9C42.PDF",
    "FCCNS014781_20081030": REG + "2008/10/FCCNS014781_20081030.pdf",
    "FCCNS017260_20090216": REG + "2009/02/FCCNS017260_20090216.pdf",
    "FCCNS019261_20090506": REG + "2009/05/FCCNS019261_20090506.pdf",
    "FCCNS021890_20090827": REG + "2009/08/FCCNS021890_20090827.pdf",
    "FCCNS023487_20091105": REG + "2009/11/FCCNS023487_20091105.pdf",
    # 2010-2013
    "D.10-0131-fiche": AMF + "2010/D.10-0131/2CA132A37B606847D510612CD9CCE1EC949B0E22347AD75BB98DECC839D6DF00.pdf",
    "D.10-0131": AMF + "2010/D.10-0131/DEC78A6D6A67AB07E3B083A0BC3553D9BA1330B58E1CA750A50F9DA8FA724B8D.pdf",
    "D.11-0143-fiche": AMF + "2011/D.11-0143/C45F24A0B79B0B4FA067B5AE83ED81D68C065185A0A9647994329387DA290F6F.pdf",
    "D.11-0143": AMF + "2011/D.11-0143/6150168126A2AAF626B6ECE5642B4A318AF8C67616BB35FEE3E37F9C178A3592.pdf",
    "D.11-0143-ra": AMF + "2011/D.11-0143/387B299AC4B8B27D01B994F02712C3C016FA8AE74B70434BD0F358642610847A.pdf",
    "D.12-0155-fiche": AMF + "2012/D.12-0155/654C1D251B5A8BB481A0B06C3CBB62B210D7E7ECD350F3E861276308D07FA95B.pdf",
    "D.12-0155": AMF + "2012/D.12-0155/FC08D2E61F0D5885E96E54279B5540F311EE2F3BF64A8A7FF03D65596AB0C9EB.pdf",
    "D.13-0171-fiche": AMF + "2013/D.13-0171/C0CF8F6D01C51F740B211D7B79214F9D9B3964DE83FD7C129F4FEF1C51DC022E.pdf",
    "D.13-0171": AMF + "2013/D.13-0171/FFB5F0E76FB9A346B27B24173DAC1B67A350165CD86A7E651DF2FBFFB7165626.pdf",
    "FCCNS024439_20100105": REG + "2010/01/FCCNS024439_20100105.pdf",
    "FCCNS025389_20100215": REG + "2010/02/FCCNS025389_20100215.pdf",
    "FCCNS026690_20100421": REG + "2010/04/FCCNS026690_20100421.pdf",
    "FCCNS026739_20100422": REG + "2010/04/FCCNS026739_20100422.pdf",
    "FCCNS027942_20100601": REG + "2010/06/FCCNS027942_20100601.pdf",
    "FCCNS028794_20100712": REG + "2010/07/FCCNS028794_20100712.pdf",
    "FCCNS029600_20100825": REG + "2010/08/FCCNS029600_20100825.pdf",
    "FCCNS030722_20101021": REG + "2010/10/FCCNS030722_20101021.pdf",
    "FCCNS100345_20101213": REG + "2010/12/FCCNS100345_20101213.pdf",
    "FCCNS100378_20101213": REG + "2010/12/FCCNS100378_20101213.pdf",
    "FCCNS101337_20110210": REG + "2011/02/FCCNS101337_20110210.pdf",
    "FCCNS101606_20110225": REG + "2011/02/FCCNS101606_20110225.pdf",
    "FCCNS102653_20110419": REG + "2011/04/FCCNS102653_20110419.pdf",
    "FCCNS104787_20110712": REG + "2011/07/FCCNS104787_20110712.pdf",
    "FCCNS105647_20110830": REG + "2011/08/FCCNS105647_20110830.pdf",
    "FCCNS106994_20111107": REG + "2011/11/FCCNS106994_20111107.pdf",
    "FCCNS107132_20111110": REG + "2011/11/FCCNS107132_20111110.pdf",
    "FCCNS107653_20111215": REG + "2011/12/FCCNS107653_20111215.pdf",
    "FCCNS108525_20120213": REG + "2012/02/FCCNS108525_20120213.pdf",
    "FCCNS109681_20120412": REG + "2012/04/FCCNS109681_20120412.pdf",
    "FCCNS110020_20120426": REG + "2012/04/FCCNS110020_20120426.pdf",
    "FCCNS111846_20120713": REG + "2012/07/FCCNS111846_20120713.pdf",
    "FCCNS112095_20120726": REG + "2012/07/FCCNS112095_20120726.pdf",
    "FCCNS112610_20120828": REG + "2012/08/FCCNS112610_20120828.pdf",
    "FCCNS113660_20121024": REG + "2012/10/FCCNS113660_20121024.pdf",
    "FCCNS113821_20121031": REG + "2012/10/FCCNS113821_20121031.pdf",
    "FCCNS113935_20121106": REG + "2012/11/FCCNS113935_20121106.pdf",
    "FCCNS114299_20121126": REG + "2012/11/FCCNS114299_20121126.pdf",
    "FCCNS115546_20130211": REG + "2013/02/FCCNS115546_20130211.pdf",
    "FCCNS116816_20130415": REG + "2013/04/FCCNS116816_20130415.pdf",
    "FCCNS116941_20130418": REG + "2013/04/FCCNS116941_20130418.pdf",
    "FCCNS119077_20130716": REG + "2013/07/FCCNS119077_20130716.pdf",
    "FCCNS119868_20130815": REG + "2013/08/FCCNS119868_20130815.pdf",
    "FCCNS120012_20130829": REG + "2013/08/FCCNS120012_20130829.pdf",
    "FCCNS120916_20131015": REG + "2013/10/FCCNS120916_20131015.pdf",
    "FCCNS120977_20131017": REG + "2013/10/FCCNS120977_20131017.pdf",
    "FCCNS121212_20131030": REG + "2013/10/FCCNS121212_20131030.pdf",
    "FCCNS121744_20131119": REG + "2013/11/FCCNS121744_20131119.pdf",
    "FCCNS121905_20131129": REG + "2013/11/FCCNS121905_20131129.pdf",
    "FCCNS122179_20131213": REG + "2013/12/FCCNS122179_20131213.pdf",
    # 2014-2017
    "D.14-0136-fiche": AMF + "2014/D.14-0136/B6FFBD4EC72FAACFB586B1B610B6385963438F0F0D633382C54326C3556753A4.pdf",
    "D.14-0136": AMF + "2014/D.14-0136/4ABA63FABC95B78B236A144566CCB7496A7095FB1FE280AF9465AD33BE8BC4D3.pdf",
    "D.15-0145-fiche": AMF + "2015/D.15-0145/DB46FECC2F504EE7484AB159C03C5F33964EB7151BEEA4B28584E2E06A7C1994.pdf",
    "D.15-0145": AMF + "2015/D.15-0145/8423A9371142858AD24A0834BC7987A57B17F1577071142E1C3382AECA4989EB.pdf",
    "D.16-0137-fiche": AMF + "2016/D.16-0137/2B3898D2F3D298333EF79184C685C05BDFD0278707B2CC68FB0D14593E79F9D1.pdf",
    "D.16-0137": AMF + "2016/D.16-0137/DAF0B865065BBA3BD9CAB1774847F93956380E568C5C79537D14A20AB1083609.pdf",
    "D.17-0168-fiche": AMF + "2017/D.17-0168/5A3BF7A8C733B73ACA98C0D0C6CA5F3437F9A332E198713D6CEF84993C491A24.pdf",
    "D.17-0168": AMF + "2017/D.17-0168/C9BBB7866D7A02C60DE5ED31E6F38BEFD531A4F9DF53B29461308EEB875EAC35.pdf",
    "FCCNS123208_20140210": REG + "2014/02/FCCNS123208_20140210.pdf",
    "FCCNS123215_20140211": REG + "2014/02/FCCNS123215_20140211.pdf",
    "FCCNS123503_20140220": REG + "2014/02/FCCNS123503_20140220.pdf",
    "FCCNS124146_20140324": REG + "2014/03/FCCNS124146_20140324.pdf",
    "FCCNS124610_20140408": REG + "2014/04/FCCNS124610_20140408.pdf",
    "FCCNS124800_20140414": REG + "2014/04/FCCNS124800_20140414.pdf",
    "FCCNS125378_20140430": REG + "2014/04/FCCNS125378_20140430.pdf",
    "FCCNS126696_20140618": REG + "2014/06/FCCNS126696_20140618.pdf",
    "FCCNS127193_20140708": REG + "2014/07/FCCNS127193_20140708.pdf",
    "FCCNS127936_20140731": REG + "2014/07/FCCNS127936_20140731.pdf",
    "FCCNS128752_20140908": REG + "2014/09/FCCNS128752_20140908.pdf",
    "FCCNS130030_20141103": REG + "2014/11/FCCNS130030_20141103.pdf",
    "FCCNS130683_20141127": REG + "2014/11/FCCNS130683_20141127.pdf",
    "FCCNS131158_20141218": REG + "2014/12/FCCNS131158_20141218.pdf",
    "FCCNS132341_20150212": REG + "2015/02/FCCNS132341_20150212.pdf",
    "FCCNS133579_20150331": REG + "2015/03/FCCNS133579_20150331.pdf",
    "FCCNS134175_20150420": REG + "2015/04/FCCNS134175_20150420.pdf",
    "FCCNS137302_20150730": REG + "2015/07/FCCNS137302_20150730.pdf",
    "FCCNS139445_20151029": REG + "2015/10/FCCNS139445_20151029.pdf",
    "FCCNS140847_20160104": REG + "2016/01/FCCNS140847_20160104.pdf",
    "FCCNS141954_20160211": REG + "2016/02/FCCNS141954_20160211.pdf",
    "FCCNS143788_20160418": REG + "2016/04/FCCNS143788_20160418.pdf",
    "FCCNS145965_20160630": REG + "2016/06/FCCNS145965_20160630.pdf",
    "FCCNS146673_20160722": REG + "2016/07/FCCNS146673_20160722.pdf",
    "FCCNS146937_20160728": REG + "2016/07/FCCNS146937_20160728.pdf",
    "FCCNS147603_20160831": REG + "2016/08/FCCNS147603_20160831.pdf",
    "FCCNS149305_20161103": REG + "2016/11/FCCNS149305_20161103.pdf",
    "FCCNS150887_20170110": REG + "2017/01/FCCNS150887_20170110.pdf",
    "FCCNS152263_20170306": REG + "2017/03/FCCNS152263_20170306.pdf",
    "FCCNS153583_20170418": REG + "2017/04/FCCNS153583_20170418.pdf",
    "FCCNS154146_20170502": REG + "2017/05/FCCNS154146_20170502.pdf",
    "FCCNS155266_20170609": REG + "2017/06/FCCNS155266_20170609.pdf",
    "FCCNS155636_20170627": REG + "2017/06/FCCNS155636_20170627.pdf",
    "FCCNS156952_20170803": REG + "2017/08/FCCNS156952_20170803.pdf",
    "FCCNS157619_20170908": REG + "2017/09/FCCNS157619_20170908.pdf",
    # on no register: the releases of 9 February and 27 July 2017 in the archive of bnains.org
    "bn_20170209": "https://www.bnains.org/archives/communiques/L_Oreal/20170209_Communique_resultats_annuels_2016_L_Oreal.pdf",
    "bn_20170727": "https://www.bnains.org/archives/communiques/L_Oreal/20170727_Communique_resultats_semestriels_2017_L_Oreal.pdf",
    # 2018-2021
    "D.18-0124-fiche": AMF + "2018/D.18-0124/112F97AF78FED9FE4F9833AB63B482B919216BBB262D4B767434DC02C80A442C.pdf",
    "D.18-0124": AMF + "2018/D.18-0124/4FF7DE1A01D32E75B7F57EC5F774279FCA2F11863CBC00B329CA4856B5A78058.pdf",
    "D.19-0151-fiche": AMF + "2019/D.19-0151/8CBA039797C4B18FB1D2C9F4B8E3C14779F85E172D677D6C32645953675A89BF.pdf",
    "D.19-0151": AMF + "2019/D.19-0151/5D9546781F2864BB0DFE922E9E36B68ADC8361011E0D3BA5077486468F7D0E58.pdf",
    "D.20-0133-fiche": AMF + "2020/D.20-0133/832C9313F2E0F65CA6EF96AD8366F77A0B5A3425684CF2CD854550E777838C67.pdf",
    "D.20-0133": AMF + "2020/D.20-0133/E6F196854B88C60E5C9CD507177B6D748F551BA7E615EE1D6280F1131B7FB7E2.pdf",
    "D.21-0125-fiche": AMF + "2021/D.21-0125/5984DD018CDAD45A13FBD658D589408FBB80AEEDD5475AF59FE0553C87F3A3FF.pdf",
    "D.21-0125": AMF + "2021/D.21-0125/9165AB8B415D767C7565414DC41ABDDF597BADB9385434AAE2E3EB5256D1E966.pdf",
    "FCCNS162168_20180316": REG + "2018/03/FCCNS162168_20180316.pdf",
    "FCCNS162984_20180412": REG + "2018/04/FCCNS162984_20180412.pdf",
    "FCCNS163097_20180417": REG + "2018/04/FCCNS163097_20180417.pdf",
    "FCCNS163678_20180502": REG + "2018/05/FCCNS163678_20180502.pdf",
    "FCCNS164335_20180525": REG + "2018/05/FCCNS164335_20180525.pdf",
    "FCCNS168375_20181030": DILA + "CNS/2018/10/FCCNS168375_20181030.pdf",
    "FCMKW137254_20190207": REG_MKW + "2019/02/FCMKW137254_20190207.pdf",
    "FCMKW138177_20190416": REG_MKW + "2019/04/FCMKW138177_20190416.pdf",
    "FCMKW130347_20190702": REG_MKW + "2019/07/FCMKW130347_20190702.pdf",
    "FCMKW114894_20190730": DILA + "MKW/2019/07/FCMKW114894_20190730.pdf",
    "FCMKW133836_20190920": REG_MKW + "2019/09/FCMKW133836_20190920.pdf",
    "FCMKW139039_20191021": REG_MKW + "2019/10/FCMKW139039_20191021.pdf",
    "FCMKW130503_20191029": REG_MKW + "2019/10/FCMKW130503_20191029.pdf",
    "FCMKW136850_20200204": REG_MKW + "2020/02/FCMKW136850_20200204.pdf",
    "FCMKW137380_20200206": REG_MKW + "2020/02/FCMKW137380_20200206.pdf",
    "FCMKW111466_20200416": DILA + "MKW/2020/04/FCMKW111466_20200416.pdf",
    "FCMKW133491_20200618": REG_MKW + "2020/06/FCMKW133491_20200618.pdf",
    "FCMKW135062_20200629": REG_MKW + "2020/06/FCMKW135062_20200629.pdf",
    "FCMKW130107_20200730": REG_MKW + "2020/07/FCMKW130107_20200730.pdf",
    "FCMKW133886_20201022": REG_MKW + "2020/10/FCMKW133886_20201022.pdf",
    "FCMKW137483_20201223": REG_MKW + "2020/12/FCMKW137483_20201223.pdf",
    "FCMKW133845_20210201": REG_MKW + "2021/02/FCMKW133845_20210201.pdf",
    "FCMKW136053_20210211": REG_MKW + "2021/02/FCMKW136053_20210211.pdf",
    "FCMKW138673_20210415": REG_MKW + "2021/04/FCMKW138673_20210415.pdf",
    "FCMKW139522_20210420": REG_MKW + "2021/04/FCMKW139522_20210420.pdf",
    "FCMKW138946_20210729": REG_MKW + "2021/07/FCMKW138946_20210729.pdf",
    "FCMKW133598_20211021": REG_MKW + "2021/10/FCMKW133598_20211021.pdf",
    "FCMKW132621_20211207": REG_MKW + "2021/12/FCMKW132621_20211207.pdf",
    "FCMKW132827_20211208": REG_MKW + "2021/12/FCMKW132827_20211208.pdf",
    # the releases of 8 February and 26 July 2018 (on no register) and of 7 February 2019 (damaged on the register), and the French text of 30 July 2019, for a comparison
    "bn_20180208": "https://www.bnains.org/archives/communiques/L_Oreal/20180208_Communique_resultats_annuels_2017_L_Oreal.pdf",
    "bn_20180726": "https://www.bnains.org/archives/communiques/L_Oreal/20180726_Communique_resultats_semestriels_2018_L_Oreal.pdf",
    "bn_20190207": "https://www.bnains.org/archives/communiques/L_Oreal/20190207_Communique_resultats_annuels_2018_L_Oreal.pdf",
    "bn_20190730": "https://www.bnains.org/archives/communiques/L_Oreal/20190730_Communique_resultats_semestriels_2019_L_Oreal.pdf",
    # 2022-2026: from the 2021 document on, the AMF holds the filing slip as a PDF and the document as an XHTML page (the 2025 one inside a ZIP package)
    "D.22-0118-fiche": AMF + "2022/D.22-0118/EA9B3490EC9D80EDF1B1E88492071411D4C18BCAB00709B5AD71ACE5F66540CB.pdf",
    "D.22-0118": AMF + "2022/D.22-0118/5BA3A0AD388BB48EA16A91189661241817FFBA10F23B9C4736A34142DF34F409.xhtml",
    "D.23-0098-fiche": AMF + "2023/D.23-0098/72BEAFFE52DE31CF849B97579C372B7718FE18891332DF4E867DD7759990B8C7.pdf",
    "D.23-0098": AMF + "2023/D.23-0098/BEC969B6D48E39ECEF9D95FF9997A6DFAE10D36D12EC2C846EE04C88100F80BF.xhtml",
    "D.24-0139-fiche": AMF + "2024/D.24-0139/9D257BF7A051F679ABD467295364F1D03E787DF3AA650DFE51468D48585B27A1.pdf",
    "D.24-0139": AMF + "2024/D.24-0139/1C33035C671B357B962FD7B59C2C8A17DD020695ACBD7AFAF17999421B9F5AE2.xhtml",
    "D.25-0138-fiche": AMF + "2025/D.25-0138/56EFC18E965EA1248FBBC0F24AE0D38A039D4EF48F02C6700F8560F09A27DC39.pdf",
    "D.25-0138": AMF + "2025/D.25-0138/4F6A1FA7F60E9CCF2E75A020F42858EF6939BB248DE427B1A24F305C7F4617B6.XHTML",
    "D.26-0105-fiche": AMF + "2026/D.26-0105/E063BE724E30B917DDECEA7E1A90A51EDB7309A56A91DDC1202B431E8213D7D2.pdf",
    "D.26-0105": AMF + "2026/D.26-0105/1DF6DADA80E88CA237A06FBF70690D79EC4614FB9DDE78784A87ABE144E4A1EC.zip",
    "FCMKW133846_20220209": REG_MKW + "2022/02/FCMKW133846_20220209.pdf",
    "FCMKW137744_20220419": REG_MKW + "2022/04/FCMKW137744_20220419.pdf",
    "FCMKW136989_20220728": REG_MKW + "2022/07/FCMKW136989_20220728.pdf",
    "FCMKW137010_20220923": REG_MKW + "2022/09/FCMKW137010_20220923.pdf",
    "FCMKW132085_20221020": REG_MKW + "2022/10/FCMKW132085_20221020.pdf",
    "FCMKW131827_20230209": REG_MKW + "2023/02/FCMKW131827_20230209.pdf",
    "FCMKW132074_20230403": REG_MKW + "2023/04/FCMKW132074_20230403.pdf",
    "FCMKW134881_20230419": REG_MKW + "2023/04/FCMKW134881_20230419.pdf",
    "FCMKW131926_20230727": REG_MKW + "2023/07/FCMKW131926_20230727.pdf",
    "FCMKW137200_20230830": REG_MKW + "2023/08/FCMKW137200_20230830.pdf",
    "FCMKW134974_20231019": REG_MKW + "2023/10/FCMKW134974_20231019.pdf",
    "FCMKW132823_20240208": REG_MKW + "2024/02/FCMKW132823_20240208.pdf",
    "FCMKW135562_20240418": REG_MKW + "2024/04/FCMKW135562_20240418.pdf",
    "FCMKW134112_20240730": REG_MKW + "2024/07/FCMKW134112_20240730.pdf",
    "FCMKW134956_20240805": REG_MKW + "2024/08/FCMKW134956_20240805.pdf",
    "FCMKW138870_20241022": REG_MKW + "2024/10/FCMKW138870_20241022.pdf",
    "FCMKW136223_20250203": REG_MKW + "2025/02/FCMKW136223_20250203.pdf",
    "FCMKW137159_20250206": REG_MKW + "2025/02/FCMKW137159_20250206.pdf",
    "FCMKW131019_20250417": REG_MKW + "2025/04/FCMKW131019_20250417.pdf",
    "FCMKW130301_20250729": REG_MKW + "2025/07/FCMKW130301_20250729.pdf",
    "FCMKW133884_20251019": REG_MKW + "2025/10/FCMKW133884_20251019.pdf",
    "FCMKW134278_20251021": REG_MKW + "2025/10/FCMKW134278_20251021.pdf",
    "FCMKW133482_20251208": REG_MKW + "2025/12/FCMKW133482_20251208.pdf",
    "FCMKW134530_20260212": REG_MKW + "2026/02/FCMKW134530_20260212.pdf",
    "FCMKW133480_20260331": REG_MKW + "2026/03/FCMKW133480_20260331.pdf",
    "FCMKW137362_20260422": REG_MKW + "2026/04/FCMKW137362_20260422.pdf",
    "FCMKW138400_20260618": REG_MKW + "2026/06/FCMKW138400_20260618.pdf",
    "FCMKW131727_20260707": REG_MKW + "2026/07/FCMKW131727_20260707.pdf",
    "FCMKW135054_20260729": REG_MKW + "2026/07/FCMKW135054_20260729.pdf",
    "FCMKW139433_20261022": REG_MKW + "2026/10/FCMKW139433_20261022.pdf",
}
# the company's releases as France Bourse reprints them (web pages, tags stripped)
PAGES = {f"fb_{n}": f"https://www.francebourse.com/fiche_news_{n}.fb" for n in (22761, 23729, 26030, 28990, 49168, 128259)}      # the last: nine-month 2017 sales
BALO = ["2005021682595", "200708060712404", "200709210714509", "200711140717083", "200802080800929", "200805140806146", "200808130811405",
        "202005252001862"]      # the last: the notice of the general meeting of June 2020
balo_url = lambda n: f"https://www.journal-officiel.gouv.fr/telechargements/BALO/pdf/{n[:4]}/{n[4:8]}/{n}.pdf"


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
        return r.read()


OVERPRINTED = {"FCCNS102653_20110419"}        # the first-quarter 2011 release prints parts of its words twice


def overprinted(p):
    """Text of a PDF that prints parts of its words twice, one on top of the other: a word whose box lies inside the box of another on its line is dropped."""
    x = subprocess.run(["pdftotext", "-bbox", p, "-"], check=True, capture_output=True, text=True).stdout
    out = []
    for page in x.split("<page ")[1:]:
        lines = {}
        for a, b, c, d, w in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', page):
            lines.setdefault(round(float(d)), []).append((float(a), float(c), html.unescape(w)))
        for y in sorted(lines):
            ws = lines[y]
            keep = [v for i, v in enumerate(ws) if not any(j != i and u[0] <= v[0] + 0.1 and v[1] <= u[1] + 0.1 and (u[1] - u[0] > v[1] - v[0] + 0.05 or j < i) for j, u in enumerate(ws))]
            out.append(" ".join(w for _, _, w in sorted(keep)))
        out.append("")
    return "\n".join(out)


def xhtml_text(b):
    """The text of an annual document published as an XHTML page (inline XBRL): images and styles dropped, inline tags joined, every other tag a line break."""
    t = b.decode("utf-8")
    t = re.sub(r"data:[a-z/+-]+;base64,[A-Za-z0-9+/=\s]+", "", t[t.index("<body"):])
    t = re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", t)
    t = re.sub(r"</?(?:span|a|b|i|sup|sub|em|strong|ix:[A-Za-z]+)\b[^>]*>", "", t)
    t = html.unescape(re.sub(r"(?s)<[^>]+>", "\n", t))
    return re.sub(r"[ \t\u00a0\u202f\u2009]+", " ", re.sub(r"\s*\n\s*", "\n", t)).strip() + "\n"


def main(d):
    os.makedirs(d, exist_ok=True)

    def page_or_package(name, url):              # the annual documents from 2021: an XHTML page, or a ZIP with one inside (read in memory)
        p = os.path.join(d, name + ".txt")
        if not os.path.exists(p):
            b = get(url)
            if url.endswith(".zip"):
                with zipfile.ZipFile(io.BytesIO(b)) as z:
                    inner = [n for n in z.namelist() if n.endswith(".xhtml")]
                    assert len(inner) == 1, (name, inner)
                    b = z.read(inner[0])
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(xhtml_text(b))

    def pdf(x):
        name, url = x
        if url.lower().endswith((".xhtml", ".zip")):
            return page_or_package(name, url)
        p = os.path.join(d, name + ".pdf")
        if not os.path.exists(p):
            b = get(url)
            with open(p, "wb") as fh:
                fh.write(b)
        subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "pdf2text.py"), p], check=True)
        if name in OVERPRINTED:
            with open(p[:-4] + ".txt", "w", encoding="utf-8") as fh:
                fh.write(overprinted(p))

    def notice(n):                               # the gazette's own text field, one record per notice
        q = urllib.parse.urlencode({"where": f"fichiers_joints_fichier_pdf_text='{n}.pdf'", "limit": 1})
        r = json.loads(get("https://www.journal-officiel.gouv.fr/api/explore/v2.1/catalog/datasets/balo/records?" + q))
        assert r["total_count"] == 1, n
        with open(os.path.join(d, n + ".txt"), "w", encoding="utf-8") as fh:
            fh.write(f"BALO {r['results'][0]['dateparution']}\n{r['results'][0]['ftcontent']}\n")

    def page(x):                                 # only the release: the site's own menus carry the day of the download
        name, url = x
        p = os.path.join(d, name + ".txt")
        if os.path.exists(p):
            return
        t = re.sub(r"(?s)<(script|style).*?</\1>", " ", get(url).decode("utf-8", "replace"))
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", t)))
        i, j = t.index("Article du "), t.index("Imprimer cette page")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(t[i:j].strip() + "\n")

    with ThreadPoolExecutor(5) as ex:
        list(ex.map(pdf, URLS.items()))
        list(ex.map(page, PAGES.items()))
        list(ex.map(notice, BALO))


if __name__ == "__main__":
    main(sys.argv[1])
