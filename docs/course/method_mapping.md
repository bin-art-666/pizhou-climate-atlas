# 课件方法与项目对应

来源：用户提供的《第17章 数据分析、科学计算与可视化》220页课件。页码按幻灯片顺序计数，提取文字保存在slide_text.txt；原始课件未复制或修改。

| 方法 | 课件页码 | 实现位置 | 结果 |
|---|---|---|---|
| 描述统计、标准差、方差、分位数 | 127、213—220 | analysis/descriptive.py | descriptive_statistics、seasonal_statistics |
| 排序、极值筛选和排名 | 138、150—153 | analysis/descriptive.py | extreme_dates，取前10条，日期打破并列 |
| 缺失、重复和物理异常检查 | 155—169 | data/clean.py | data_quality.json，不进行无依据插补 |
| IQR统计标记 | 异常值处理的拓展应用 | analysis/descriptive.py | statistical_flags，按月份核查并保留原值 |
| 离散化cut/qcut | 178—179 | analysis/classification.py | classified_daily、sunshine_quantile_edges |
| 频次和交叉统计 | 180—181、193—197 | analysis/classification.py | class_frequencies、hot_dry_crosstab等 |
| 分组与聚合 | 185—189 | analysis/summaries.py | annual、monthly、seasonal、monthly_climatology |
| 透视表 | 193—197 | visualization/charts.py、topics.py | 年月热力图、分级堆叠图和交叉表图 |
| 移位思想与差分 | 181、198—201 | analysis/changes.py、events.py | 日温变、同月同比、连续过程边界 |
| Pearson、Spearman、Kendall | 202—203 | analysis/relationships.py | correlations，原始月值和月距平对照 |
| 多种图形 | 88—113、204—211 | visualization/ | 18张图及逐图解释 |
| CSV文件读写 | 212 | data/、analysis/pipeline.py | 原始JSON缓存、清洗CSV和分析CSV |

## 综合扩展

复合事件识别综合使用布尔筛选、shift、分组和聚合；27组敏感性分析考察研究定义的影响。这两部分是课堂方法的应用扩展，并非课件直接规定的农业灾害算法。

线性回归、月距平、IQR标记等扩展均在docs/methods.md中交代口径。中值滤波、矩阵分解、三维曲面等课件内容未强行加入，以免影响极端事件识别或偏离研究问题。未通过修改真实数据来制造缺失或噪声。

本表只证明与该份课件的方法对应，不能替代教师对前期具体作业或论文格式的要求。
