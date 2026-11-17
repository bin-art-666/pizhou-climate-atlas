# 项目目录与扩展约定

## 设计目标

按数据、计算、图表和写作材料划分职责。Python源代码集中在`pizhou_weather`包，项目根目录保留运行入口、依赖与说明，便于PyCharm运行及课程提交。避免为每张图、每个函数建立一个文件。

## 目录职责

| 位置 | 职责 | 是否程序自动生成 |
|---|---|---|
| `main.py` | 终端与PyCharm的简短启动入口 | 否 |
| `pizhou_weather/settings.py` | 地区、日期、变量、阈值和项目根路径 | 否 |
| `pizhou_weather/pipeline.py` | 串联下载、清洗、分析、绘图和结果摘要 | 否 |
| `pizhou_weather/data/` | 外部接口获取、字段转换与质量检查 | 否 |
| `pizhou_weather/analysis/` | 可复用的统计与事件计算 | 否 |
| `pizhou_weather/visualization/` | 从计算结果绘图，避免重复计算指标 | 否 |
| `pizhou_weather/reporting/` | 将真实结果转换为文字摘要 | 否 |
| `data/raw/` | 原始API响应与来源元数据，清洗不覆盖原始响应 | 下载产生；显式refresh可更新 |
| `data/processed/` | 清洗、单位统一后的逐日数据 | 是 |
| `outputs/tables/` | 分析结果表与质量报告 | 是 |
| `outputs/figures/` | 分析图片 | 是 |
| `outputs/reports/` | 自动生成的结果文字摘要 | 是 |
| `outputs/previews/` | 图表检查缩略图，不作为论文原图 | 检查产物，可重建 |
| `docs/` | 项目设计、方法对应表及开发参考 | 否 |
| `docs/course/` | 课件提取文字与课程方法参考 | 提取产生；原始课件仍在用户原路径 |
| `reports/paper/` | 论文提纲、后续正文和提交版 | 否 |
| `reports/slides/` | 后续答辩PPT及讲稿 | 否 |
| `tests/` | 事件边界、跨年季节等必要的正确性验证 | 否 |

自动摘要放在`outputs/reports/`，手写论文放在`reports/paper/`。重新运行程序只更新计算产物，不覆盖论文正文。

## 分析代码划分

- `summaries.py`：时段聚合，年度、月度、完整季节及月距平计算。
- `events.py`：连续天数等事件计算，已支持连续高温、无雨及复合事件清单。
- `relationships.py`：线性拟合和要素关联。
- `pipeline.py`：组织分析调用，核对汇总守恒，导出结果表。

分析函数接受DataFrame并返回DataFrame或结果字典，不在函数内下载数据；来源与质量检查由数据层负责。文件写入集中在数据处理、分析编排、绘图和报告出口，便于测试计算函数。

## 扩展模块（已实现）

| 扩展内容 | 模块 | 预期结果 |
|---|---|---|
| 描述统计、分位数与极值排名 | `analysis/descriptive.py` | 分布统计、突出日期清单 |
| 离散化、频次与交叉表 | `analysis/classification.py` | 等级频率、月份与等级交叉表 |
| 日际差分、同月同比和典型过程 | `analysis/changes.py` | 日温变、同比差值、过程数据 |
| Spearman与Kendall对照 | `analysis/relationships.py` | 多种相关系数对比 |
| 高温少雨复合事件 | `analysis/events.py` | 起止日期、持续时间、强度清单 |
| 阈值敏感性分析 | `analysis/sensitivity.py` | 不同参数下事件结果对比 |

以上模块现已接入主流程；分析口径与来源见methods.md，完整结果见outputs/reports/analysis.md。31份分析表、18张图以及输入指纹记录在outputs/manifest.json。正式论文和答辩PPT仍需另行编写。

## 迁移说明

原`src/`源文件按职责移入`pizhou_weather/`；原`config.py`移入包内并修正根路径。

原`report/results.md`移至`outputs/reports/results.md`；论文提纲移至`reports/paper/`；课件提取文本移至`docs/course/slide_text.txt`。现有原始数据、清洗数据、统计表及8张原图保持原位置。

运行入口仍为`python main.py`，也支持`python -m pizhou_weather`。移动的是项目文件，不修改用户原始课件。
