from datetime import datetime, timezone
from pizhou_weather import settings as c
from .analysis import write_analysis


def write_report(frame, tables, quality):
    a = tables['annual']
    m = tables['monthly_climatology']
    t = tables['trends'].set_index('variable').loc['temperature_mean']
    def extreme(name, maximum=True):
        year = a[name].idxmax() if maximum else a[name].idxmin()
        return f'{int(year)}年（{a.loc[year,name]:.2f}）'
    report = f'''# 邳州地区2015—2025年气象特征分析：自动结果摘要

生成时间（UTC）：{datetime.now(timezone.utc).isoformat()}

## 数据与质量

- 来源：Open-Meteo Historical Weather API，固定ERA5模型。
- 数据性质：再分析网格点数据；并非邳州站实测数据，也非全市空间平均值。
- 代表位置：请求34.31°N、117.95°E；实际网格坐标以data/raw/metadata.json为准。
- 时区：Asia/Shanghai；时段：{c.START_DATE}—{c.END_DATE}。
- 逐日数据{len(frame)}条、年度数据{len(a)}条、月度数据{len(tables['monthly'])}条。
- 日期完整性、重复、空值、有限数值、温度顺序和非负检查通过：{quality['passed']}。
- 未对缺失值插补，未自动删除极端值；日照时长由秒转换为小时。

## 由实际数据生成的主要结果

1. 期间平均气温为{frame.temperature_mean.mean():.2f}℃；年均温最高为{extreme('temperature_mean')}℃，最低为{extreme('temperature_mean',False)}℃。
2. 年降水量最高为{extreme('precipitation')}mm，最低为{extreme('precipitation',False)}mm；11个年份平均年降水量为{a.precipitation.mean():.2f}mm。
3. 年日照时数最多为{extreme('sunshine_hours')}h，最少为{extreme('sunshine_hours',False)}h。
4. 多年平均气温最高的月份为{int(m.temperature_mean.idxmax())}月；多年平均月降水量最高的月份为{int(m.precipitation.idxmax())}月。
5. 高温日数最多为{extreme('high_temperature_days')}天；年内最长连续无雨日数最高为{extreme('longest_dry_days')}天。
6. 年平均气温线性拟合斜率为{t.slope_per_year:.4f}℃/年，R²={t.r_squared:.3f}，p={t.p_value:.4f}，年度样本量11。这是研究时段内的描述性拟合。

## 图表阅读与解释

- 01—03：比较气温、降水和日照的年度差异。趋势线不意味着长期气候变化已得到证明。
- 04：多年平均月气温为各年月均温的平均，降水为各年月降水总量的平均。
- 05：箱线图展示各月份日平均气温的分布，离群点不直接等同于错误数据。
- 06：年月降水热力图用于寻找降水集中月份和年际差异。
- 07：高温日按日最高温≥35℃统计；无雨日按日降水＜0.1mm统计。连续无雨过程在年界处截断。这些是项目操作性阈值。
- 08：比较原始月值与去除月份均值后的距平相关性，避免把共同季节变化直接解释为独立联系。

## 方法与局限

月平均温度取逐日均值；月降水、日照和辐射取逐日总和。季节采用3—5月、6—8月、9—11月及12月至次年2月。12月计入下一季节年，排除不完整季节。

相关分析比较Pearson、Spearman和Kendall系数，p值未对时间自相关和多重比较校正，仅供探索。11个年度样本与11年研究跨度不支持长期气候归因。相关性不能证明因果关系。扩展分析和图09—18的解释见同目录analysis.md。

日照是辐射推导量，日降水包含液态和固态降水。网格数据会平滑局地极端情况；农业应用讨论应结合具体作物、生育期、土壤及灌溉信息。本项目不直接认定农业干旱、霜冻危害或作物减产。

## 来源

- https://open-meteo.com/en/docs/historical-weather-api
- 精确请求、下载时间、返回坐标与原始单位：data/raw/metadata.json。

本文件为程序生成的结果摘要，可作为论文素材，正式论文仍需结合课堂方法和参考资料展开讨论。
'''
    folder = c.ROOT / 'outputs/reports'
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'results.md').write_text(report, encoding='utf-8')
    write_analysis(frame, tables, quality)
