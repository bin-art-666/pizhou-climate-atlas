# 数据与结果字段说明

所有CSV采用UTF-8 BOM。完整输出文件、行数、字段类型和指纹见outputs/manifest.json。

## 逐日气象数据

| 字段 | 含义 | 单位或说明 |
|---|---|---|
| date | 北京时间自然日 | YYYY-MM-DD |
| temperature_mean | 日平均气温 | ℃ |
| temperature_max/min | 日最高/最低气温 | ℃ |
| precipitation | 日总降水 | mm，包含固态降水水当量 |
| sunshine_hours | 日照时数 | h，辐射推导，原接口秒除以3600 |
| shortwave_radiation | 日短波辐射总量 | MJ/m² |
| temperature_range | 日最高温减日最低温 | ℃ |
| year/month/season | 年、月、季节 | 季节按三个月划分 |
| season_year | 跨年季节编号 | 12月归入次年冬季 |
| high_temperature_day | 是否Tmax≥35℃ | 布尔值 |
| wet_day | 是否降水≥0.1mm | 布尔值 |

## 事件清单（events、compound_events）

| 字段 | 含义 |
|---|---|
| event_id/kind | 唯一事件编号及heat/dry/compound类型 |
| start/end | 完整连续过程起止日期，包含两端 |
| duration_days | 满足条件的连续日数 |
| max_temperature | 事件最高温，℃ |
| mean_temperature | 事件日平均气温的平均，℃ |
| temperature_excess_sum | Σmax(Tmax−温度阈值,0)，℃·日，不是作物积温 |
| precipitation_sum | 事件累计降水，mm |
| sunshine_hours | 事件累计日照，h |
| left_censored/right_censored | 是否触及资料起止边界，真实过程可能更长 |
| hot_threshold/dry_limit/min_days | 温度下限、降水严格上限、最短连续日数 |

## 事件年度统计（annual_events）

- events_started：在当年开始的事件次数。
- events_overlapping：与当年有重叠的事件次数，跨年事件可在两年各计一次重叠。
- event_days：事件实际落入当年的日数，跨年分配后总量守恒。
- longest_overlap_days：单次事件落入当年的最长日数，不等于完整事件长度。

事件清单不在年界拆分；annual.csv中的longest_dry_days是年内截断的最长无雨长度，两者口径不同。

## 其他专题结果

- descriptive_statistics：count、mean、median、sample_std、population_std、sample_variance、分位数、skewness、zero_days；数值单位沿用变量，方差为单位平方，偏度无量纲。
- extreme_dates：按指标排序的前10条日期；相同值按日期排序，rank是展示顺序。
- statistical_flags：同月IQR核查记录；action始终为flag_only_retained，不对原数据截断或删除。
- class_frequencies：分类次数count和占比proportion，占比0—1。
- monthly_precipitation_classes及shares：11年各月份合计频数及按行归一化比例。
- hot_dry_crosstab：逐年月的高温/无雨四种组合，days之和等于该月观测日数。
- hot_dry_overall：整个研究期四种组合，不带连续日数要求。
- daily_changes：相邻日变化；第一日差值为空。
- annual_changes：相邻年变化；首年差值为空。
- monthly_yoy_changes：当月减上年同月；首12个月差值为空，不是数据缺失错误。
- correlations：dataset区分monthly与monthly_anomaly，method区分pearson/spearman/kendall；r为相关系数，p_value仅作探索。
- trends：slope_per_year为每年的变化斜率，r_squared为决定系数，n为年度样本量，standard_error为斜率标准误。
- event_cases：每个典型事件前后各7天的过程资料，case_event_id区分案例，is_event_day标识事件时段；不同案例窗口可能重叠。
- threshold_sensitivity：各阈值组合的事件次数、总日数和最长过程。
- sensitivity_annual：各参数下的实际年度事件日数。

方法、阈值依据、分母和解释边界见methods.md。
