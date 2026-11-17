"""Build the course report from saved results using the bundled DOCX runtime."""
import csv
from pathlib import Path
from datetime import date
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'reports/paper'
OUT.mkdir(parents=True,exist_ok=True)


def read(name, directory='outputs/tables'):
    with (ROOT/directory/f'{name}.csv').open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def f(value, digits=2):
    return f'{float(value):.{digits}f}'


annual=read('annual')
events=read('compound_events')
yearly=[r for r in read('annual_events') if r['kind']=='compound']
thresholds=read('threshold_sensitivity')
ranking=read('year_robustness','outputs/research')
leaders=read('parameter_leaders','outputs/research')
reference=read('case_window_reference','outputs/verification')
active=[r for r in leaders if r['informative']=='True']
joint_winners=sum(bool(set(r['leading_years'].split(',')) & {'2022','2025'}) for r in active)
rank={r['year']:int(r['top_or_tied_settings']) for r in ranking}
mean_rain=sum(float(r['precipitation']) for r in annual)/len(annual)
rain_low=min(annual,key=lambda r:float(r['precipitation']))
rain_high=max(annual,key=lambda r:float(r['precipitation']))

blocks=[]
def title(text): blocks.append(('title',text))
def h(text): blocks.append(('heading',text))
def p(text): blocks.append(('paragraph',text))
def table(caption,headers,rows,widths): blocks.append(('table',(caption,headers,rows,widths)))
def image(name,caption,width=6.15): blocks.append(('image',(name,caption,width)))
def page(): blocks.append(('page',None))

title('邳州地区高温少雨过程\n及阈值敏感性分析')
p('2015至2025年 Python 数据分析课程报告')
h('摘要')
p('本报告使用邳州附近代表性网格2015—2025年的4018条ERA5逐日数据，围绕“哪些年份高温少雨过程较突出，以及这一判断对阈值是否敏感”开展分析。以温度、降水和光照的分布特征为背景，综合使用描述统计、分组聚合、离散化、交叉表、差分和多种相关系数，识别连续事件并比较27组阈值组合。')
p(f'结果表明，在日最高温≥35℃、日降水＜0.1毫米且连续至少3天的基准定义下，共识别7次高温无雨事件、25个事件日。2022年事件日数最多，为8天；2022年6月17—21日和2025年7月2—6日均持续5天。27组参数中24组至少识别一次事件，2025年在其中{rank["2025"]}组、2022年在{rank["2022"]}组位居事件日数首位或并列首位，两年中至少一年在{joint_winners}组处于首位。突出年份具有一定共同性，但“哪一年最多”依赖具体定义。')
p('公开预警和附近徐州站资料为两段关键过程的区域高温背景提供了旁证。由于参考站空间距离、日统计边界及数据质量与研究网格不同，本报告未将其作为邳州实测真值，也未进行误差校准。结论限定于ERA5网格上的气象过程描述，不涉及具体作物、生育期和产量影响。')
p('关键词：Python；邳州；ERA5；高温少雨；连续事件；阈值敏感性')
h('一 研究目标与范围')
p('本研究将基础气象统计作为背景，重点回答三个相互衔接的问题：第一，固定基准下哪些年份的高温无雨事件较突出；第二，改变温度、少雨和持续时间阈值后，突出年份是否保持一致；第三，公开天气资料能在何种程度上支持两个最长过程的解释。事件日数是年度比较的主要指标，事件次数和持续长度作为补充，避免将不同统计对象混为一谈。')
p('研究对象是邳州附近单一网格点，不是邳州市全域平均。本报告不开展具体作物研究，也不根据气象条件推断实际受灾或减产。')
page()

h('二 数据来源与质量控制')
p('通过Open-Meteo历史气象接口获取固定ERA5模型资料[1]，请求坐标为34.31°N、117.95°E，接口实际返回坐标为34.25°N、118.00°E。起止日期为2015年1月1日与2025年12月31日，共11个完整年份、4018天。日统计采用Asia/Shanghai，即北京时间自然日。接口返回的海拔为30米。')
table('表1 数据变量与使用范围',['变量','单位','用途'],[
 ['日平均气温','℃','时段均值、分布和日际变化'],['日最高气温','℃','高温状态、连续事件与强度'],
 ['日最低气温','℃','温度范围与质量检查'],['日总降水量','mm','分级、无雨状态与事件筛选'],
 ['日照时数','h','模型推导的补充光照指标'],['日短波辐射总量','MJ/m²','光照条件的物理量描述']], [1.5,.75,3.9])
p('原始JSON、请求参数、下载时间和单位保存在data/raw目录。日照原始单位为秒，除以3600后转为小时。数据完整性检查发现：重复日期0个、缺失日期0个，六项核心变量空值均为0；气温顺序检查及降水、日照、辐射非负检查均通过。没有人为插补、缩放或删除极端值。')
p('为区分统计离群与数据错误，对同一月份跨11年的样本计算四分位距，使用Q1−1.5IQR与Q3+1.5IQR作核查界限，共标记1303条“日期—变量”记录。同日不同变量可能被重复计入，因此这不是1303个独立异常日。所有记录均保留。降水本身右偏，统计离群不能直接作为删除依据。')
page()
h('三 分析方法')
p('方法对应课件的数据统计、离散化、分组聚合、频次、交叉表、差分与相关分析内容[2]。样本标准差采用ddof=1，总体标准差采用ddof=0。温度按时段取平均，降水、日照和辐射按时段求和；完整冬季定义为12月至次年2月，归入次年，不完整冬季排除。')
p('分类采用cut固定区间和qcut样本分位区间；区间统一左闭右开。月度气温同比为当月减上年同月，即12期滞后差分，首12个月没有可比前值，保留为空。月距平为月值减去该月份2015—2025年均值，不是相对30年气候正常值的异常。Pearson、Spearman和Kendall用于比较线性与秩关联；相关不作为因果证据，p值也未校正时间自相关和多重比较。')
p('基准高温状态取日最高温达到或超过35℃，这一温度参考气象高温介绍[3]。基准无雨状态取日总降水严格小于0.1毫米。只有连续至少3天的每一天同时满足两项条件，才识别为一次复合事件。该定义准确地说是“连续高温无雨过程”，属于高温少雨研究中的严格操作性基准，不是农业干旱或官方灾害等级。')
p('事件不在年界拆分；次数计入开始年份，事件日按实际日期分配到各年。日期缺口打断连续段，重复日期拒绝处理；触及资料起止边界的事件单独标记。事件强度采用日最高温超过阈值部分的逐日累加，单位为℃·日，只用于比较热量超阈程度，不作为作物积温。')
table('表2 敏感性分析的预设参数',['参数','取值','解释'],[
 ['温度下限','33、35、37℃','33℃为宽松对照，不称为标准高温'],
 ['日降水严格上限','0.1、1、2mm','0.1mm为无雨基准，其余为少雨对照'],
 ['最短持续日数','2、3、5天','每个事件日都必须满足两项条件']], [1.3,1.65,3.2])
p('三类参数组合成27套定义，全部保留，避免依据结果挑选阈值。年度排序主要依据满足连续条件的事件总日数。若某套定义下所有年份均为0，该组合不提供“突出年份”的排序信息，因此不计入首位统计的分母；这不代表实际没有高温或少雨现象。')
p('首位频次的计算规则是：对每套有事件的参数组合，保留全部并列第一年份，再累计各年份出现次数。并列情况下多个年份都会增加一次，所以各年份次数相加可超过组合数。这是参数网格下的描述性稳健性指标，不是概率、置信度或独立重复试验。')
page()
h('四 气象特征背景')
p(f'研究期日平均气温为15.79℃，11年平均年降水量为{mean_rain:.2f}毫米。年降水量在{rain_low["year"]}年的{f(rain_low["precipitation"])}毫米与{rain_high["year"]}年的{f(rain_high["precipitation"])}毫米之间波动。6—8月降水占研究期总降水约59.5%，气温与降水均呈明显季节变化。')
image('r01_monthly.png','图1 研究期多年平均月气温与月降水量',5.2)
p('日降水均值为2.49毫米，中位数为0，约64.8%的日期降水为0，偏度为6.83。少量较大降水拉高均值，因此年降水总量偏多并不意味着高温时段就不会出现连续无雨。基础分布分析为复合事件研究提供背景，而不直接判断灾害。')
table('表3 年度背景统计',['年份','平均气温℃','降水量mm','日照时数h'],[
 [r['year'],f(r['temperature_mean']),f(r['precipitation'],1),f(r['sunshine_hours'],1)] for r in annual],[1.0,1.65,1.65,1.75])
page()

h('五 基准定义下的事件与年度差异')
p('研究期共有109个高温日，其中高温且无雨的单日为71天。加入连续至少3天的要求后，仅25天组成7次事件。前者是逐日联合状态，后者是连续过程，不能互相替代。基准事件全部发生在5—8月。')
table('表4 基准复合事件清单',['开始日期','结束日期','持续天数','最高温℃','超阈量℃·日'],[
 [r['start'][:10],r['end'][:10],str(int(float(r['duration_days']))),f(r['max_temperature'],1),f(r['temperature_excess_sum'],1)] for r in events], [1.35,1.35,.8,1.05,1.6])
image('r02_annual.png','图2 基准定义下各年事件次数与事件日数',5.65)
p('2022年有2次事件、8个事件日最多；2017年同为2次但仅6天，2025年1次持续5天。可见次数与日数描述不同侧面，本文以事件日数为主。未识别出连续事件的年份仍可能存在高温和无雨日。')
page()

h('六 两段最长事件的过程特征')
image('r03_cases.png','图3 两段最长过程的气温变化 阴影为事件时段',6.15)
p('2022年6月17—21日持续5天，ERA5网格日最高温依次为38.2、37.5、36.4、35.3、35.6℃，累计降水为0，累计超阈量为8.0℃·日。过程后段气温回落，但仍满足基准条件。')
p('2025年7月2—6日同样持续5天，日最高温依次为36.2、37.3、37.6、38.0、37.8℃，累计降水为0，累计超阈量为11.9℃·日。两段过程虽然同长，后者超阈量更大，说明持续长度不足以单独描述热强度。')
p('图3选取持续时间最长的两段过程，并展示前后各3天的气温变化；事件内日降水均为0，其前后降水序列保留在项目案例表中。案例用于解释网格序列上的变化，不代替本地站实测验证。')
page()

h('七 事件数量对阈值的敏感性')
image('r04_thresholds.png','图4 不同定义下的事件总日数 所有面板采用同一色标',6.15)
p('27组定义得到的事件次数为0—56次，事件总日数为0—200天。数值范围的变化不应理解为算法不稳定，而是反映研究对象随条件改变：较低温度阈值纳入更多偏热日期，较宽降水上限允许少量降水，较长持续要求会排除短过程。')
selected_parameters=[(35,.1,2),(35,.1,3),(35,.1,5),(35,1,3),(35,2,3),(37,.1,3),(37,.1,5)]
rows=[]
for temp,rain,days in selected_parameters:
    r=next(r for r in thresholds if float(r['hot_threshold'])==temp and float(r['dry_limit'])==rain and int(r['min_days'])==days)
    rows.append([f'{temp:g}',f'{rain:g}',str(days),r['event_count'],r['event_days'],r['longest_event']])
table('表5 代表性参数对照',['温度℃','降水上限mm','最短天数','次数','总日数','最长天数'],rows,[.8,1.25,1.05,.8,1.05,1.2])
p('温度35℃、降水上限0.1毫米不变时，将最短持续日数从2天提高到3天，再提高到5天，事件总日数从51天下降到25天和10天。温度35℃、持续至少3天不变时，将降水上限从0.1毫米放宽至1毫米、2毫米，总日数增加到43天、47天。温度37℃且连续至少5天时，三个降水上限均未识别到事件。')
p('更严格条件下满足连续要求的总日数不会增加，但事件次数并不一定单调下降：严格阈值可能把一段长过程切分成数段。因此，事件日数更适合用于跨阈值比较，事件次数作为补充。')
page()

h('八 哪些年份突出以及判断是否稳健')
image('r05_years.png','图5 基准定义的年度结果与跨阈值首位次数',6.15)
table('表6 有事件参数组合中的首位或并列首位次数',['年份','首位或并列次数','有效组合数'],[
 ['2017',str(rank['2017']),str(len(active))],['2022',str(rank['2022']),str(len(active))],['2025',str(rank['2025']),str(len(active))]], [1.4,2.7,2.05])
p(f'27组中有3组全年均无符合条件事件，其余24组用于排序。2025年在{rank["2025"]}组中首位或并列首位，2022年在{rank["2022"]}组中首位或并列首位，2017年为{rank["2017"]}组，其余年份为0。24组中有{joint_winners}组的首位集合包含2022年或2025年至少一年，说明这两年是需要重点关注的年份。')
p('但“2022年始终最多”并不成立：基准条件为2022年最多，35℃、降水＜1毫米、连续至少3天时2025年为12天并居首；37℃、降水＜0.1毫米、连续至少3天时仅2025年保留4天。较宽温度阈值及较长持续要求还可能突出2017年。因此，稳健结论是2022和2025总体较突出，具体第一名与事件数量依赖定义。')
page()

h('九 关键天气过程的外部核验')
p('本次核验分为公开预警背景与附近站参考值两层。2022年6月17日发布的当地政务信息转述邳州市气象台高温预警，预报次日最高温达37℃以上，并提醒局地雷阵雨可能[4]。2025年7月5日徐州市气象台高温橙色预警覆盖邳州，预报最高温37℃以上、部分地区约40℃[5]。两条信息与研究过程的高温背景相符，但都不是逐日实测记录，不能证明连续无雨。')
p('日本气象厅ClimatView公开了附近徐州站58027的日值。站址为34.28°N、117.15°E，与研究网格相距约78.2公里；已存档2022年6月和2025年7月共61条记录[8—9]。JMA说明这些值基于国际交换SYNOP加工，通常采用UTC日界，可能残留通报错误，降水在资料不足时还可能调整截止时刻[6—7]。因此下表仅并列日期标签，不做逐日差值校准。')
table('表7 两段过程的网格值与附近站参考值',['日期','网格最高温℃','参考最高温℃','网格降水mm','参考降水mm'],[
 [r['date'][5:10],f(r['temperature_max'],1),f(r['reference_max'],1)+('※' if r['manual_review_flag']=='True' else ''),f(r['precipitation'],1),f(r['reference_precipitation'],1)] for r in reference], [1.05,1.25,1.3,1.25,1.3])
p('注：前5行为2022年6月，后5行为2025年7月。※为需核查记录。参考值使用其来源日统计口径，与项目北京时间自然日不同。')
p('2022年6月20日参考页面列出50.1℃，触发人工核查标记。本报告保留原值，不猜测订正，不用于误差计算。2025年参考站高温也只支持区域过程旁证，不能把两地差异直接归因于ERA5低估。参考站零降水不能证明邳州全市无雨。')
p('核验结论为：两段过程的区域高温背景得到公开旁证；邳州站同地点、同日界的逐日温度和降水准确度验证尚未完成。本次公开检索未取得可直接比对的质量控制后邳州站完整日值，故不报告MAE、RMSE或事件识别准确率。')
page()

h('十 讨论与结论')
p('本报告最主要的发现是，突出年份与事件定义需要同时报告。仅给出“某年最严重”会掩盖指标选择和阈值影响。事件日数、次数、持续长度及超阈量各自描述不同方面，不能把其中一个指标替代综合严重程度，也不能据此认定实际气象灾害。')
p('模型数据具有可重复获取、时间连续和变量一致的优点，适合作为Python课程的分析对象。但单网格的空间代表性有限，网格化资料可能平滑局地极端；11个年度样本不能支持长期气候归因。相关系数仍受共同季节背景、时间自相关和样本定义影响。研究期各月均值不是30年正常值，短时段拟合也不作未来预测。')
p('光照仅作为补充背景。项目推导的平均年日照时数为3152.57小时，尚未通过当地同期观测验证。已发现其他公开背景材料存在不同量级线索，但参考期与原始来源不足，故不把其作为订正基准。日短波辐射与日照时数分别解释，不将辐射、日长和实际日照混用。')
p('结论一：基准35℃、日降水＜0.1毫米且连续至少3天时，识别7次事件、25个事件日，2022年事件日数最多。2022年6月和2025年7月的两段最长过程均为5天，后者累计超阈量更大。')
p(f'结论二：27组阈值中24组有事件，2025年和2022年分别在{rank["2025"]}组和{rank["2022"]}组居首或并列居首。两年总体较突出，但具体第一名及事件数量随定义改变，不能给出脱离阈值的唯一排名。')
p('结论三：当地与区域预警、附近站参考值支持两段过程的区域高温背景，尚不足以完成邳州逐日实测准确度校准。保留未验证边界比给出不具可比性的误差指标更符合数据分析要求。')
p('结论四：项目已将课件中的统计、离散化、分组、交叉、差分及相关方法用于真实数据，并通过连续事件与参数网格形成综合分析。本报告不开展具体作物背景、受灾认定或产量影响研究。')
h('复现与材料说明')
p('在项目根目录运行python main.py可重建基础统计、31份分析表和18张图；python -m pizhou_weather.verification可重建外部核验记录。scripts/prepare_report_results.py生成年度首位统计与报告用图；scripts/build_course_report.py生成本报告。原始资料和来源元数据保留，可按文件指纹复核。')
page()

h('参考资料')
references=[
 ('[1] Open-Meteo 历史气象接口文档 数据模型与变量定义','https://open-meteo.com/en/docs/historical-weather-api'),
 ('[2] 董付国 第17章 数据分析 科学计算与可视化 课程课件 共220页',None),
 ('[3] 中国天气网 高温介绍','https://www.weather.com.cn/hot/'),
 ('[4] 邳州当地政务信息 准备就绪 邳州3.4万中考生加油 2022年6月17日','https://www.thepaper.cn/newsDetail_forward_18625255'),
 ('[5] 国家应急广播 江苏省徐州市发布高温橙色预警 2025年7月5日','https://www.cneb.gov.cn/yjxx/csyj/20250705/t20250705_527246103.html'),
 ('[6] 日本气象厅 ClimatView日值使用说明','https://www.data.jma.go.jp/cpd/monitor/dailyview/explanation.html'),
 ('[7] 日本气象厅 ClimatView日值计算方法','https://ds.data.jma.go.jp/gmd/cpd/monitor/dailyview/method.html'),
 ('[8] 日本气象厅 徐州58027站2022年6月日值页面','https://www.data.jma.go.jp/cpd/monitor/dailyview/graph_mkhtml_d.php?d=30&e=0&k=0&m=6&n=58027&r=1&s=1&y=2022'),
 ('[9] 日本气象厅 徐州58027站2025年7月日值页面','https://www.data.jma.go.jp/cpd/monitor/dailyview/graph_mkhtml_d.php?d=31&e=0&k=0&m=7&n=58027&r=1&s=1&y=2025')]
for label,url in references: blocks.append(('reference',(label,url)))
p('网页资料最近核查日期为2026年11月17日。参考站原始页面、来源链接与核验记录已在项目中存档。图表均由项目ERA5数据计算绘制；未将预警预报当作实测数据。')
h('课件方法与实现对应')
table('表8 主要课程方法及项目应用',['课件方法','页码','应用'],[
 ['描述统计与方差','127、213—220','气象分布、分位数与波动'],
 ['离散化与频次','178—181','天气区间及联合状态统计'],
 ['分组与聚合','185—189','年、月、季节与事件汇总'],
 ['透视与交叉表','193—197','年月矩阵和高温无雨组合'],
 ['移位与差分','181、198—201','连续段边界、日温变、同月同比'],
 ['三种相关系数','202—203','原始月值与距平关系'],
 ['绘图与文件读写','204—212','图表和可复现CSV结果']], [1.6,1.3,3.25])
p('连续事件、月距平、参数网格与首位频次是结合研究问题的扩展应用，不表述为课件直接规定的气象灾害算法。')


def font(run,size=11,bold=False):
    run.font.name='Times New Roman';run.font.size=Pt(size);run.bold=bold
    run.font.color.rgb=RGBColor(0,0,0)
    run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'宋体')


doc=Document()
section=doc.sections[0]
section.page_width=Inches(8.5);section.page_height=Inches(11)
section.top_margin=Inches(.65);section.bottom_margin=Inches(.65)
section.left_margin=Inches(.85);section.right_margin=Inches(.85)
section.header_distance=Inches(.25);section.footer_distance=Inches(.25)
normal=doc.styles['Normal'];normal.font.name='Times New Roman';normal.font.size=Pt(11)
normal.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'宋体')
normal.paragraph_format.line_spacing=1.25
normal.paragraph_format.space_after=Pt(7)
for style_name in ['Title','Heading 1','Heading 2']:
    style=doc.styles[style_name];style.font.color.rgb=RGBColor(0,0,0)
    style.font.name='Times New Roman';style.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'黑体')
doc.styles['Title'].font.size=Pt(20)
doc.styles['Heading 1'].font.size=Pt(14)
doc.styles['Heading 1'].paragraph_format.space_before=Pt(8)
doc.styles['Heading 1'].paragraph_format.space_after=Pt(8)
head=section.header.paragraphs[0];head.alignment=WD_ALIGN_PARAGRAPH.RIGHT
font(head.add_run('邳州地区气象数据分析报告'),9)
footer=section.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)


def hyperlink(paragraph,label,url):
    link=OxmlElement('w:hyperlink')
    link.set(qn('r:id'),paragraph.part.relate_to(url,RT.HYPERLINK,is_external=True))
    run=OxmlElement('w:r');properties=OxmlElement('w:rPr')
    color=OxmlElement('w:color');color.set(qn('w:val'),'174B70');properties.append(color)
    run.append(properties);t=OxmlElement('w:t');t.text=label;run.append(t);link.append(run)
    paragraph._p.append(link)


markdown=[]
pending_page=False
for kind,content in blocks:
    if kind=='title':
        paragraph=doc.add_paragraph(content,'Title');paragraph.alignment=WD_ALIGN_PARAGRAPH.CENTER
        markdown += ['# '+content.replace('\n',' '),'']
    elif kind=='heading':
        heading=doc.add_heading(content,level=1)
        if pending_page:
            heading.paragraph_format.page_break_before=True
            pending_page=False
        markdown += ['## '+content,'']
    elif kind=='paragraph':
        paragraph=doc.add_paragraph();paragraph.paragraph_format.first_line_indent=Pt(22)
        font(paragraph.add_run(content));markdown += [content,'']
    elif kind=='page':
        pending_page=True;markdown += ['<!-- pagebreak -->','']
    elif kind=='reference':
        label,url=content;paragraph=doc.add_paragraph()
        if url: hyperlink(paragraph,label,url)
        else:font(paragraph.add_run(label))
        markdown += [f'- [{label}]({url})' if url else '- '+label,'']
    elif kind=='table':
        caption,headers,rows,widths=content
        paragraph=doc.add_paragraph();paragraph.paragraph_format.keep_with_next=True
        paragraph.alignment=WD_ALIGN_PARAGRAPH.CENTER;font(paragraph.add_run(caption),10,bold=True)
        t=doc.add_table(rows=1, cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
        for col,width in zip(t.columns,widths):col.width=Inches(width)
        for i,label in enumerate(headers):t.rows[0].cells[i].text=label
        for row in rows:
            cells=t.add_row().cells
            for cell,value in zip(cells,row):cell.text=str(value)
        repeat=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(repeat)
        for ri,row in enumerate(t.rows):
            cant=OxmlElement('w:cantSplit');row._tr.get_or_add_trPr().append(cant)
            for ci,cell in enumerate(row.cells):
                cell.width=Inches(widths[ci]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
                pr=cell._tc.get_or_add_tcPr();borders=OxmlElement('w:tcBorders')
                for side in ['top','left','bottom','right']:
                    edge=OxmlElement('w:'+side);edge.set(qn('w:val'),'single');edge.set(qn('w:sz'),'4');edge.set(qn('w:color'),'D9D9D9');borders.append(edge)
                pr.append(borders)
                shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E4EDF4' if ri==0 else ('F7F9FB' if ri%2==0 else 'FFFFFF'));pr.append(shade)
                margins=OxmlElement('w:tcMar')
                for side in ['top','bottom','left','right']:
                    margin=OxmlElement('w:'+side);margin.set(qn('w:w'),'75');margin.set(qn('w:type'),'dxa');margins.append(margin)
                pr.append(margins)
                for paragraph in cell.paragraphs:
                    paragraph.alignment=WD_ALIGN_PARAGRAPH.CENTER
                    paragraph.paragraph_format.space_after=Pt(2);paragraph.paragraph_format.space_before=Pt(2)
                    paragraph.paragraph_format.line_spacing=1.1
                    for run in paragraph.runs:font(run,9.5,bold=ri==0)
        spacer=doc.add_paragraph();spacer.paragraph_format.space_after=Pt(1)
        markdown += ['**'+caption+'**','','| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']
        markdown += ['| '+' | '.join(map(str,row))+' |' for row in rows]+['']
    elif kind=='image':
        name,caption,width=content
        paragraph=doc.add_paragraph();paragraph.alignment=WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.keep_with_next=True
        picture=ROOT/'outputs/research/figures'/name
        paragraph.add_run().add_picture(str(picture),width=Inches(width))
        paragraph=doc.add_paragraph();paragraph.alignment=WD_ALIGN_PARAGRAPH.CENTER
        font(paragraph.add_run(caption),10)
        markdown += [f'![{caption}](../../outputs/research/figures/{name})','',caption,'']
doc.core_properties.title='邳州地区2015至2025年高温少雨过程及阈值敏感性分析'
doc.core_properties.subject='Python数据分析课程报告'
doc.core_properties.author=''
for element in list(doc.element.xpath('//w:pBdr'))+list(doc.styles.element.xpath('//w:pBdr')):
    element.getparent().remove(element)
doc.save(OUT/'邳州气象分析报告.docx')
(OUT/'邳州气象分析报告.md').write_text('\n'.join(markdown),encoding='utf-8')
print('Saved DOCX and Markdown report; sections:',sum(k=='heading' for k,_ in blocks))
