"""Generate a reproducible narrative, with figures linked to computed evidence."""
from datetime import datetime
from zoneinfo import ZoneInfo
from pizhou_weather import settings as c


def markdown_table(frame, columns=None, digits=2):
    data = frame[columns] if columns else frame
    def cell(value):
        if hasattr(value,'strftime'):
            return value.strftime('%Y-%m-%d')
        if isinstance(value,float):
            return f'{value:.{digits}f}'
        return str(value).replace('|','/')
    rows = ['| '+' | '.join(map(str,data.columns))+' |',
            '| '+' | '.join(['---']*len(data.columns))+' |']
    rows += ['| '+' | '.join(cell(v) for v in row)+' |' for row in data.itertuples(index=False,name=None)]
    return '\n'.join(rows)


def write_analysis(frame, tables, quality):
    annual, climate = tables['annual'], tables['monthly_climatology']
    stats = tables['descriptive_statistics'].set_index('variable')
    events = tables['compound_events']
    yearly = tables['annual_events'].query("kind == 'compound'").set_index('year')
    joint = tables['hot_dry_overall']
    hot_dry = int(joint.loc[joint.hot & joint.dry,'days'].sum())
    hot_days = int(joint.loc[joint.hot,'days'].sum())
    zero_rain = int((frame.precipitation == 0).sum())
    summer_share = frame.loc[frame.month.isin([6,7,8]),'precipitation'].sum()/frame.precipitation.sum()
    seasonal = tables['seasonal_statistics'].query("variable == 'temperature_mean'")
    most_variable = seasonal.loc[seasonal.sample_std.idxmax()]
    rain_min, rain_max = int(annual.precipitation.idxmin()),int(annual.precipitation.idxmax())
    annual_rain_mean = annual.precipitation.mean()
    rain_min_anomaly = 100*(annual.loc[rain_min,'precipitation']/annual_rain_mean-1)
    rain_max_anomaly = 100*(annual.loc[rain_max,'precipitation']/annual_rain_mean-1)
    trends = tables['trends'].set_index('variable')
    correlation = tables['correlations']
    pair = correlation[(correlation.variable_a == 'precipitation') & (correlation.variable_b == 'sunshine_hours')]
    def r(dataset,method):
        return pair.loc[(pair.dataset==dataset)&(pair.method==method),'r'].iloc[0]
    temperature_changes = tables['daily_changes'].dropna(subset=['temperature_mean_change'])
    cooling = temperature_changes.loc[temperature_changes.temperature_mean_change.idxmin()]
    warming = temperature_changes.loc[temperature_changes.temperature_mean_change.idxmax()]
    sensitivity = tables['threshold_sensitivity']
    baseline = sensitivity[(sensitivity.hot_threshold==c.HIGH_TEMP_C)&
                           (sensitivity.dry_limit==c.WET_DAY_MM)&(sensitivity.min_days==c.EVENT_MIN_DAYS)].iloc[0]
    if baseline.event_count != len(events) or baseline.event_days != events.duration_days.sum():
        raise AssertionError('Baseline and sensitivity analysis disagree')
    figure_comments = [
        ('01_temperature_mean','年度平均气温',f'年均温从{int(annual.temperature_mean.idxmin())}年的最低值{annual.temperature_mean.min():.2f}℃到{int(annual.temperature_mean.idxmax())}年的最高值{annual.temperature_mean.max():.2f}℃。拟合斜率为{trends.loc["temperature_mean","slope_per_year"]:.4f}℃/年，仅描述这11年的线性变化。'),
        ('02_precipitation','年度降水',f'平均年降水量为{annual_rain_mean:.2f}mm。{rain_max}年最多，较本时段年均值偏离{rain_max_anomaly:+.1f}%；{rain_min}年最少，偏离{rain_min_anomaly:+.1f}%。此处参考值来自2015—2025年，不是1991—2020年气候正常值。'),
        ('03_sunshine_hours','年度日照',f'年日照时数范围为{annual.sunshine_hours.min():.2f}—{annual.sunshine_hours.max():.2f}h。该变量是API依据辐射推导的日照时长，不宜直接与站点实测日照等同。'),
        ('04_monthly_climate','月度气温与降水',f'多年平均气温最高和月降水量最多的月份分别为{int(climate.temperature_mean.idxmax())}月、{int(climate.precipitation.idxmax())}月。6—8月累计降水占研究期总降水的{summer_share:.1%}，反映降水季节集中性。'),
        ('05_temperature_boxplot','各月气温分布','箱体展示中间50%的日平均气温，箱外点只表示与所在月分布差异较大，不能据此认定数据错误。月间差异包含季节变化。'),
        ('06_precipitation_heatmap','逐年月降水','同一色标用于定位年内集中降水及同月年际差异。应结合月降水总量表解释，不能从颜色直接认定洪涝。'),
        ('07_weather_events','单指标日数',f'高温日按Tmax≥{c.HIGH_TEMP_C:g}℃统计；最长无雨过程按日降水＜{c.WET_DAY_MM:g}mm计算。本图在年界处截断，与跨年连续事件清单口径不同。'),
        ('08_correlations','原始月值与距平关联',f'月降水与日照的Pearson系数从原始月值的{r("monthly","pearson"):.3f}变为月距平的{r("monthly_anomaly","pearson"):.3f}。去除各月均值后关联发生变化，说明共同季节背景会影响原始相关结果。'),
        ('09_distributions','分布与描述统计',f'日降水均值为{stats.loc["precipitation","mean"]:.2f}mm，中位数为{stats.loc["precipitation","median"]:.2f}mm，偏度为{stats.loc["precipitation","skewness"]:.2f}；{zero_rain/len(frame):.1%}的日期降水为0，说明少数较大降水会拉高均值，不能将均值理解为典型日降水。'),
        ('10_classification','离散化与频次','温度按日最高温固定区间分类，降水按数值区间分类；每个观测日只进入一个区间，使用左闭右开规则。降水月构成比例的分母为该月11年合计观测日数。另保存日照qcut分位区间和频次表。'),
        ('11_temperature_changes','差分与同月同比',f'最大日降温出现在{cooling.date:%Y-%m-%d}，日平均气温较前一天变化{cooling.temperature_mean_change:.2f}℃；最大日升温出现在{warming.date:%Y-%m-%d}，变化{warming.temperature_mean_change:+.2f}℃。月同比使用相隔12个月的差值，2015年无前一年数据，不填0。'),
        ('12_correlation_methods','相关系数对照',f'月降水与日照距平的Pearson、Spearman、Kendall系数分别为{r("monthly_anomaly","pearson"):.3f}、{r("monthly_anomaly","spearman"):.3f}、{r("monthly_anomaly","kendall"):.3f}。三种系数的定义和量级不同，应比较方向与稳定性，不能只按绝对值大小评选最优方法。'),
        ('13_hot_dry_joint','高温与无雨交叉表',f'高温日共{hot_days}天，其中高温且无雨{hot_dry}天，占高温日的{hot_dry/hot_days:.1%}。这是一日一条的联合状态统计，未施加连续至少3天的条件，且关联不代表因果。'),
        ('14_compound_annual','复合事件年度分布',f'基准规则识别{len(events)}次复合事件，共{int(events.duration_days.sum())}个事件日。年度次数按开始年份计，年度日数按实际落入各年的日期分配。没有事件的年份同样保留为0。'),
        ('15_compound_months','复合事件月份分布','本图以各月份的全部观测日为分母展示事件日比例，不是以高温日为分母。它回答事件集中在哪些月份，不单凭频率解释作物受害程度。'),
        ('16_typical_events','典型事件过程','按持续天数降序、累计超阈温度降序、起始日期升序选取前3次事件，固定展示前后各7天。阴影为事件时段。选择规则提前固定，避免只挑选支持预设结论的案例。'),
        ('17_threshold_sensitivity','阈值敏感性',f'温度阈值33/35/37℃、日降水上限0.1/1/2mm、最短持续2/3/5天，共27种组合。事件数范围为{int(sensitivity.event_count.min())}—{int(sensitivity.event_count.max())}次，事件总日数为{int(sensitivity.event_days.min())}—{int(sensitivity.event_days.max())}天。说明“发生多少事件”依赖定义，应同时报告参数。'),
        ('18_sensitivity_years','各年结果的阈值对照','各行是一套参数，各列是一年。比较突出年份是否随定义改变。某些严格参数下所有年份可能均为0，此时不能解读为“没有高温少雨现象”，只表示没有符合该连续定义的事件。'),
    ]
    blocks = []
    for filename,title,comment in figure_comments:
        blocks.append(f'### 图{filename[:2]} {title}\n\n![{title}](../figures/{filename}.png)\n\n{comment}\n')
    events_display = events[['event_id','start','end','duration_days','max_temperature','precipitation_sum']].rename(
        columns={'event_id':'事件编号','start':'开始日期','end':'结束日期','duration_days':'持续天数',
                 'max_temperature':'最高气温℃','precipitation_sum':'累计降水mm'})
    if len(events):
        longest = int(events.duration_days.max())
        longest_events = events[events.duration_days == longest]
        event_conclusion = f'最长持续{longest}天，对应'+ '、'.join(f'{e.start:%Y-%m-%d}至{e.end:%Y-%m-%d}' for e in longest_events.itertuples())+'。'
    else:
        event_conclusion = '本定义下未识别到符合持续时间条件的事件。'
    annual_display = yearly.reset_index()[['year','events_started','event_days','longest_overlap_days']].rename(
        columns={'year':'年份','events_started':'开始次数','event_days':'事件日数','longest_overlap_days':'年内最长重叠日数'})
    report = f'''# 邳州地区2015—2025年气象特征与高温少雨复合事件分析

生成时间：{datetime.now(ZoneInfo('Asia/Shanghai')):%Y-%m-%d %H:%M:%S}（北京时间）

本文由真实数据和固定分析规则生成，作为课程研究报告的实证材料。所有数值可由项目代码重新计算，正式论文需补充区域背景、相关文献和教师要求的格式。

## 一、研究问题与数据

研究问题包括气象要素的时间分布、天气等级频次、气温变化、要素关联，以及高温和少雨同时出现的连续过程。

数据来自Open-Meteo提供的ERA5再分析资料，时间为{c.START_DATE}至{c.END_DATE}，共{len(frame)}个逐日样本。请求坐标34.31°N、117.95°E，实际网格位置见`data/raw/metadata.json`。日统计时区为Asia/Shanghai。资料代表附近网格点，不是58026站实测资料或邳州市全域平均。

质量检查通过：{quality['passed']}。日期、重复、空值、有限数值、非负量及温度顺序均检查；没有进行人为插补或删除极端值。按月份的1.5倍IQR规则额外标记{len(tables['statistical_flags'])}条“日期—变量”记录，仅供核查并全部保留。同日多个变量可能分别被标记。

## 二、方法和课程对应

1. 描述统计：均值、中位数、分位数、样本标准差（ddof=1）、总体标准差（ddof=0）、样本方差和偏度。研究时段逐日样本的离散程度不等于年度均值的不确定度。
2. 分组与聚合：气温取日均值的平均，降水、日照、辐射按时段累加；完整冬季按12月至次年2月归入次年，不完整季节排除。
3. 离散化与交叉表：cut固定区间、qcut日照分位区间、频次、月份与等级分布，以及高温/无雨联合状态。固定区间左闭右开。
4. 差分与排序：相邻日温差、相邻年度差值、相隔12个月的同月同比和突出日期排名。diff(12)为12期滞后差分，不是重复进行12阶差分。
5. 相关与趋势：比较Pearson、Spearman、Kendall；用各月值减去该月份11年平均值获得月距平；年度简单线性拟合作描述性趋势。
6. 连续事件：Tmax≥{c.HIGH_TEMP_C:g}℃且逐日降水＜{c.WET_DAY_MM:g}mm，连续至少{c.EVENT_MIN_DAYS}天。高温、无雨及复合事件分别识别，缺少日期会中断连续段；连续事件不在年界拆分。数据集两端的截断过程有标记。
7. 敏感性：预设3×3×3参数网格，报告全部组合，不根据结果挑选有利阈值。

35℃高温阈值有气象科普依据；无雨与连续3天为本项目操作性定义，复合事件不是官方农业干旱指标。降水区间参考常用24小时量级边界，但本数据为北京时间自然日网格总降水，包含固态降水，不直接命名为实测降雨灾害等级。

方法对应课件第127、138、150—153、155—181、185—203、204—220页，详见`docs/course/method_mapping.md`。

## 三、主要结果

研究期日平均气温均值为{stats.loc['temperature_mean','mean']:.2f}℃，样本标准差为{stats.loc['temperature_mean','sample_std']:.2f}℃，其中很大部分反映季节差异。按三个月合并的季节分布中，{most_variable.season}日均温样本标准差最大，为{most_variable.sample_std:.2f}℃；该量同时包含季节内升降温及年际差异。

11年平均年降水量为{annual_rain_mean:.2f}mm，夏季6—8月占总降水的{summer_share:.1%}。日降水分布明显右偏，零降水日期占{zero_rain/len(frame):.1%}，因此均值和中位数应同时报告。

高温且无雨的单日共有{hot_dry}天，加入连续性要求后形成{len(events)}次事件、共{int(events.duration_days.sum())}天。{event_conclusion}单日联合状态和连续事件是不同统计对象。

### 基准复合事件清单

{markdown_table(events_display)}

### 逐年复合事件统计

{markdown_table(annual_display)}

## 四、逐图解释

{chr(10).join(blocks)}

## 五、农业意义与局限

温度、降水和日照可用于描述区域附近的热量、水分输入和光照条件。高温叠加少雨的连续过程值得在作物生育期内进一步核查，但本项目没有作物产量、土壤水分、灌溉或实际受灾资料，不能据此宣称作物减产或认定农业干旱。典型事件分析应作为后续农业问题研究的线索。

ERA5网格数据可能平滑局地极端情况；温度和事件日数未与本地实测站校验。日照时长是辐射推导量，和站点实测日照可能有系统差异。统计相关不能证明因果关系，月距平仍可能存在时间自相关；表中p值未校正自相关与多重比较。仅11个年度样本，不适合气候归因，也不把短时段斜率外推为未来预测。

研究期各月平均值仅对应2015—2025年，本次没有下载1991—2020年参考期资料，因此未开展气候正常值对照。本项目也未通过加入合成噪声来伪造数据清洗工作量。

## 六、结论

1. 邳州附近代表网格的气象特征具有明确季节差异，夏季是本研究时段的主要降水季节。
2. 年降水量存在明显波动，{rain_max}年与{rain_min}年分别为研究期最多和最少年份；具体异常以研究期均值为参照。
3. 降水与日照月距平的三种相关系数方向可对照，直接分析原始月值会混入共同季节背景。
4. 本项目的固定基准定义识别{len(events)}次高温无雨复合事件，共{int(events.duration_days.sum())}天。事件数量随阈值和最短持续时间变化，应连同敏感性结果一起报告。
5. 本研究完成气象特征描述和事件筛查，农业损失解释仍需独立资料支持。

## 七、数据、方法依据与复现

- [Open-Meteo历史资料与变量定义](https://open-meteo.com/en/docs/historical-weather-api)
- [中国天气网：高温介绍](https://www.weather.com.cn/hot/)
- [中国气象局公开的GB/T 28592—2012文本：降水量等级](https://www.cma.gov.cn/zfxxgk/gknr/flfgbz/bz/202209/P020220921551942529160.pdf)（本项目只参考数值区间边界，使用总降水变量，不直接套用雨雪类别）
- 用户提供的《第17章 数据分析、科学计算与可视化》，见项目课件方法对应表。

在项目根目录运行`python main.py`。原始数据缓存、请求元信息、清洗数据、{len(tables)}份分析表和18张图片分别位于data及outputs目录。当前报告为可复现分析报告，不替代按学校格式完善的正式论文及答辩材料。
'''
    folder = c.ROOT/'outputs/reports'
    folder.mkdir(parents=True,exist_ok=True)
    if (c.ROOT/'outputs/verification/verification.md').exists():
        report += '\n## 八、外部资料核验\n\n已补充[外部核验记录](../verification/verification.md)：公开预警及附近徐州站资料提供高温背景旁证，但参考站日界、空间位置与数据质量不一致，尚未完成邳州站同期误差验证。日照存在待核查的量级差异线索，不能当作已测定偏差，也未据此订正。\n'
    (folder/'analysis.md').write_text(report,encoding='utf-8')
