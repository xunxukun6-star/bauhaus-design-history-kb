# -*- coding: utf-8 -*-
"""包豪斯专题知识库 —— 文献来源表。

分层著录：
  WD*  二手-教材章节：知识元与关系的主要事实抽取来源（章节+页码级出处）
  P*   一手-原典/图录/实物著录：宣言、原始出版物、展览图录、器物图像
  S*   二手-权威专题研究：教材章末参考文献及经核验的专题研究
  D*   学术数据库/机构图像著录：藏品数据库、数字化图录、开放档案

核验分级（status）：
  A = 已核验书目信息与合法获取地址，可直接用于交叉核对
  B = 已核验书目信息，全文待获取；仅作扩展著录，未用于抽取史实知识元
"""
from collections import Counter

# id, 类型, 题名, 作者/责任者, 出处/出版信息, 纳入用途, 获取地址/合法渠道, 核验级别
SOURCES = [
    # ---------- A1 二手：教材分章语料（事实抽取主源） ----------
    ("WD21","二手-教材章节","《世界设计史》第21章 魏玛德国(1918—1933)","[美] 教材编写组","课程指定教材，分章PDF经 MinerU 解析","核心语料：包豪斯魏玛/德绍/柏林三时期、人物、作品、运动、章末参考文献","课程提供分章 PDF；本地 corpus/ch21_魏玛德国.txt","A"),
    ("WD28","二手-教材章节","《世界设计史》第28章 美国(1917—1941)","课程指定教材","分章PDF经 MinerU 解析","交叉验证：包豪斯成员流散美国、新包豪斯、黑山学院、1938 MoMA 展览","课程提供分章 PDF；本地 corpus/ch28_美国.txt","A"),
    ("WD20","二手-教材章节","《世界设计史》第20章 苏联(1905—1928)","课程指定教材","分章PDF经 MinerU 解析","交叉验证：构成主义、罗德琴科、包豪斯旅赴苏","课程提供分章 PDF；本地 corpus/ch20_苏联.txt","A"),
    ("WD22","二手-教材章节","《世界设计史》第22章 法国(1918—1939)","课程指定教材","分章PDF经 MinerU 解析","交叉验证：风格派、纯粹主义、柯布西耶机器美学论争","课程提供分章 PDF；本地 corpus/ch22_法国.txt","A"),
    ("WD10","二手-教材章节","《世界设计史》第10章 手工艺理想与艺术运动","课程指定教材","分章PDF经 MinerU 解析","前史边界：工艺美术运动与莫里斯手工艺理想","课程提供分章 PDF；本地 corpus/ch10_手工艺理想.txt","A"),
    ("WD12","二手-教材章节","《世界设计史》第12章 新艺术和装饰的冲动","课程指定教材","分章PDF经 MinerU 解析","前史边界：新艺术运动","课程提供分章 PDF；本地 corpus/ch12_新艺术.txt","A"),
    ("WD17","二手-教材章节","《世界设计史》第17章 欧美现代设计","课程指定教材","分章PDF经 MinerU 解析","背景边界：现代主义与工业化","课程提供分章 PDF；本地 corpus/ch17_欧美现代设计.txt","A"),
    ("WD18","二手-教材章节","《世界设计史》第18章 先锋派的艺术与文学","课程指定教材","分章PDF经 MinerU 解析","背景：达达与先锋派","课程提供分章 PDF；本地 corpus/ch18_先锋派.txt","A"),
    ("WD25","二手-教材章节","《世界设计史》第25章 中欧和东欧","课程指定教材","分章PDF经 MinerU 解析","背景：中欧设计教育","课程提供分章 PDF；本地 corpus/ch25_中欧和东欧.txt","A"),
    ("WD27","二手-教材章节","《世界设计史》第27章 意大利、德国、苏联和葡萄牙","课程指定教材","分章PDF经 MinerU 解析","背景：德苏设计交流","课程提供分章 PDF；本地 corpus/ch27_意大利德国苏联葡萄牙.txt","A"),
    ("WD37","二手-教材章节","《世界设计史》第37章 二战时期","课程指定教材","分章PDF经 MinerU 解析","背景：战争与流散","课程提供分章 PDF；本地 corpus/ch37_二战时期.txt","A"),

    # ---------- A2 一手：原典、原始出版物、实物著录 ----------
    ("P01","一手-宣言原典","包豪斯宣言(1919)","Walter Gropius 起草","载《世界设计史》第21章 p10；封面木刻 Lyonel Feininger","原典：总体艺术与手工业合并主张","WD21 解析本","A"),
    ("P02","一手-原始出版物","《包豪斯》丛书 Bauhausbücher(1925—1929)","格罗皮乌斯、莫霍利·纳吉 主编","14 册，含克利《写生教学》、康定斯基《点线面》等","原典：包豪斯教育思想第一手文献","WD21 解析本 p21","A"),
    ("P03","一手-原始出版物","《新版式》Die Neue Typographie(1928)","Jan Tschichold","第21章 p33—34 著录；另见 1928 年 Berlin: Verlag des Bildungsverbandes der Deutschen Buchdrucker 初版","原典：新版式十项准则","WD21 解析本；WorldCat / 高校图书馆","A"),
    ("P04","一手-期刊","《新版式》随笔 The New Typography(1923)","László Moholy-Nagy","载 1923 年包豪斯展览目录，第21章 p14","原典：交流优先、摄影核心论","WD21 解析本","A"),
    ("P05","一手-期刊","《物象》Veshch(1922)","El Lissitzky、Ilya Ehrenburg 编","柏林出版，第21章 p7","原典：构成主义组织者宣言","WD21 解析本","A"),
    ("P06","一手-原典引文","《走向新建筑》Toward a New Architecture(1923)","Le Corbusier","第22章 p46 引述","论争：机器美学与反装饰","WD22 解析本","A"),
    ("P07","一手-实物著录","瓦西里椅、MR10椅、康登灯等实物图像著录","Various","第21章 图 21.17、21.18、21.21","图像著录：作品知识元","WD21 解析本图版","A"),
    ("P08","一手-展览图录","Bauhaus 1919–1928（《包豪斯 1919—1928》）","Herbert Bayer、Walter Gropius、Ise Gropius 编","New York: Museum of Modern Art, 1938；224 页 / 550 图；ISBN 0870702408；书末 p222—223 为 Beaumont Newhall 编《包豪斯出版物书目》","扩展著录：1938 年 MoMA 机构化追认的一手图录；论文 3.4、5.2「神话层累」证据","MoMA 官方免费全文 PDF：https://www.moma.org/documents/moma_catalogue_2735_300190238.pdf","A"),
    ("P09","一手-原典","Vision in Motion（《运动中的视觉》）","László Moholy-Nagy","Chicago: Paul Theobald, 1947；作者前言说明本书集中讨论芝加哥设计学院教学","扩展著录：论文 3.2 / 4.1「基础课语义偏移」的芝加哥时期自述","Internet Archive 受控借阅 https://archive.org/details/visioninmotion0000lasz ；普林斯顿课程合法节选 https://commons.princeton.edu/eng574-s23/wp-content/uploads/sites/348/2023/03/0-intro.pdf","A"),
    ("P10","一手-原典","Language of Vision（《视觉语言》）","Gyorgy Kepes","Chicago: Paul Theobald, 1944；Sigfried Giedion、S. I. Hayakawa 序","扩展著录：论文 5.1 师承链末端（REL-187）、教材第28章 p57 已著录","Internet Archive 受控借阅 https://archive.org/details/languageofvision0000kepe","A"),
    ("P11","一手-批评文本","Industrial Design: A Practical Guide（《工业设计：实用手册》）","Harold Van Doren","New York: McGraw-Hill, 1940；批评意见转引自第28章 p14","扩展著录：论文 1.1 / 4.3「缺乏现实品质」反证的原文来源","WorldCat / 高校图书馆；教材第28章转引","B"),
    ("P12","一手-原典","Interaction of Color（《色彩的相互作用》）","Josef Albers","New Haven: Yale University Press, 1963","扩展著录：基础课「四次变形」终点（包豪斯→黑山→耶鲁）","Internet Archive 受控借阅 https://archive.org/details/interactionofcol0000albe","B"),
    ("P13","一手-原典","On Designing(1959) / On Weaving(1965)","Anni Albers","New Haven: Connecticut College, 1959；Middletown, CT: Wesleyan University Press, 1965","扩展著录：黑山编织车间「为工业生产设计」，支撑 REL-181 与论文 5.3","高校图书馆 / WorldCat","B"),
    ("P14","一手-流亡期自述","The New Architecture and the Bauhaus（《新建筑与包豪斯》）","Walter Gropius","London: Faber & Faber, 1935","扩展著录：检验「自我著录」在流散中如何延续，呼应论文 5.2","Internet Archive 受控借阅 / 高校图书馆","B"),

    # ---------- A3 二手：章末权威研究与专题研究 ----------
    ("S01","二手-权威研究","Bauhaus: Weimar, Dessau, Berlin, Chicago","Hans M. Wingler","Cambridge, MA: MIT Press, 1969","章末参考文献：档案图像权威来源","教材第21章章末著录","A"),
    ("S02","二手-权威研究","Bauhaus（《包豪斯》）","Frank Whitford","London: Thames & Hudson, 1984（World of Art 丛书）","章末参考文献：短篇概要","教材第21章章末著录","A"),
    ("S03","二手-权威研究","Bauhaus and Bauhaus People","Eckhard Neumann 编","New York: Van Nostrand Reinhold, 1970；包豪斯成员及同代人回忆录","章末参考文献：第一手回忆资料","教材第21章章末著录","A"),
    ("S04","二手-权威研究","包豪斯现代社会主义：追随与崇拜","Winfried Nerdinger","教材第21章章末著录（德文原题未核，按教材译名著录）","章末参考文献：纳粹时期研究","教材第21章章末著录","B"),
    ("S05","二手-权威研究","The Struggle for Utopia: Rodchenko, Lissitzky, Moholy-Nagy, 1917—1946（《乌托邦的奋斗》）","Victor Margolin","Chicago: University of Chicago Press, 1997；ISBN 0226505154；第2章「Constructivism in Germany」、第6章「Design for Business or Design for Life?」","章末参考文献：构成主义脉络；论文 5.1 上游与 3.2 芝加哥时期","Internet Archive 受控借阅 https://archive.org/details/struggleforutopi0000marg","A"),
    ("S06","二手-专题研究","Lilly Reich: Designer and Architect（《莉莉·赖希：设计师和建筑师》）","Matilda McQuaid","New York: Museum of Modern Art, 1996；ISBN 0870701444；含 Magdalena Droste 论文","章末参考文献：报告 1.1 已提及但初版 sources 表漏收，本轮补入；论文 5.3 女性盲区","MoMA 官方免费全文 PDF：https://www.moma.org/documents/moma_catalogue_278_300199443.pdf","A"),
    ("S07","二手-制度史","The Arts at Black Mountain College","Mary Emma Harris","Cambridge, MA: MIT Press, 1987","扩展著录：把 REL-143 / REL-180 / REL-181 由教材单源升级为双证的候选来源","高校图书馆 / WorldCat","B"),
    ("S08","二手-展览图录","Design in America: The Cranbrook Vision 1925–1950","Detroit Institute of Arts / Metropolitan Museum of Art","New York: Harry N. Abrams, 1983","扩展著录：论文 4.2 的对照路径，防止把战前美国设计教育全归于包豪斯","高校图书馆 / WorldCat","B"),
    ("S09","二手-图录型通史","Bauhaus（《包豪斯》）","Magdalena Droste","Bauhaus-Archiv / Köln: Taschen；作品与人物图录","扩展著录：为 23 件作品知识元提供独立第二出处的候选来源","Bauhaus-Archiv 官网 / 高校图书馆","B"),
    ("S10","二手-专题研究","Women's Work: Textile Art from the Bauhaus","Sigrid Wortmann Weltge","London: Thames & Hudson, 1993","扩展著录：论文 5.3「叙事边缘化 vs 历史承载作用」落差的性别史旁证","高校图书馆 / WorldCat","B"),

    # ---------- A4 学术数据库 / 机构图像著录（模块1 明文要求类型） ----------
    ("D01","学术数据库-机构藏品","Bauhaus-Archiv Berlin / Museum für Gestaltung 藏品数据库与 Walter Gropius Open Archive","Bauhaus-Archiv e.V.","Bauhaus Collection Online 约 500 件作品；Gropius Open Archive 约 14,000 封书信(1910—1969)、约 6,000 张照片、1917—1925 剪报；目录走 Kalliope / KOBV / K10plus","图像著录与档案核验：为作品/人物知识元提供独立于教材图版的第二出处；馆藏聚焦 1937 年芝加哥 New Bauhaus / Institute of Design，正补论文第三章","https://www.bauhaus.de/en/research/collection/ ；Bauhaus Dessau Foundation https://bauhaus-dessau.de/","A"),
    ("D02","学术数据库-数字图录","MoMA 数字化展览图录库（含 1938 Bauhaus 1919–1928 全文 PDF）","Museum of Modern Art, New York","官方开放全文 PDF，含展览图录书目与作品图像著录","图像著录：1938 年展览图录及书末《包豪斯出版物书目》可支撑「著录/引证」关系扩展","https://www.moma.org/documents/moma_catalogue_2735_300190238.pdf","A"),
    ("D03","学术数据库-开放档案","Internet Archive 受控数字馆藏 / HathiTrust / JSTOR","Internet Archive 等","免费注册后受控借阅，合法获取绝版原典","开放档案：P09 / P10 / S05 / P12 等绝版原典的合法获取渠道","https://archive.org/ ；https://www.hathitrust.org/ ；https://www.jstor.org/","A"),
    ("D04","学术数据库-聚合检索","Bauhaus 专题开放资源索引（BAC LibGuides）","Boston Architectural College Library","聚合 Harvard Art Museums Bauhaus Special Collection、Syracuse Marcel Breuer Digital Archive、Met Heilbrunn Timeline、Getty、Tate、UNESCO、Bauhaus100","检索入口：用于扩展著录层的发现与去重，不直接产生史实知识元","https://the-bac.libguides.com/bauhaus/onlineresources","A"),
]

FIELDS = ["id","type","title","author","bibliography","use","access","status"]
SOURCES_DICT = [dict(zip(FIELDS, row)) for row in SOURCES]

if __name__ == "__main__":
    print("文献来源总数:", len(SOURCES_DICT))
    for k, v in Counter(s["id"][0] for s in SOURCES_DICT).most_common():
        print(f"  {k}*: {v}")
    print("核验级别:", dict(Counter(s["status"] for s in SOURCES_DICT)))
