# Pizhou Climate Atlas 邳州气象图谱

基于 Python 与 ERA5 数据的邳州地区2015—2025年气象特征、高温少雨过程及阈值敏感性分析课程项目。

## 当前报告

按用户提供的论文模板整理的最新版为[邳州气象分析报告 模板版](reports/paper/邳州气象分析报告_模板版.docx)，含中英文摘要、前言、方法、结果分析、结论、参考文献与独立自我评价页。正文中文字符约7200，个人身份与学年学期栏保留待填写。模板原件未修改，转换与排版检查材料位于outputs/template_report。

已形成[邳州气象分析报告 Word版](reports/paper/邳州气象分析报告.docx)，11页、5张关键图、8张表。正文围绕“哪些年份高温少雨过程突出，以及判断对阈值是否敏感”，包含关键天气过程的公开证据核验，不开展具体作物研究。可编辑文字源见同目录Markdown文件。

报告明确区分区域高温背景旁证与邳州站准确度校验，不将附近站不同时空口径的数据当作校准真值。首位频次采用24组有事件参数，保留并列，不把参数频次当作概率。

`scripts/prepare_report_results.py`使用项目分析环境生成年度稳健性统计和报告专用图。`scripts/build_course_report.py`使用提供python-docx的文档运行环境生成Word与Markdown。排版检查使用本机Word导出临时PDF，渲染文件存放在outputs/report_build，不属于提交材料。

Python课程项目：下载ERA5逐日再分析数据，完成清洗、年度/月度/季节统计、事件指标、相关分析、31份分析表和18张中文图表。

## 项目结构

```text
lilun/
├─ main.py                         # PyCharm与终端启动入口
├─ requirements.txt                # 直接依赖
├─ requirements-lock.txt           # 已验证环境版本
├─ pizhou_weather/                 # 项目代码
│  ├─ __main__.py                  # 支持python -m pizhou_weather
│  ├─ settings.py                  # 地区、时间、变量与阈值
│  ├─ pipeline.py                  # 整体流程
│  ├─ data/
│  │  ├─ download.py               # 数据获取与原始缓存
│  │  └─ clean.py                  # 质量检查、清洗与辅助字段
│  ├─ analysis/
│  │  ├─ summaries.py              # 年月季统计与月距平
│  │  ├─ events.py                 # 高温、无雨及复合事件
│  │  ├─ descriptive.py            # 描述统计、排名和IQR标记
│  │  ├─ classification.py         # 离散化、频次及交叉表
│  │  ├─ changes.py                # 日温变、年度差值和同月同比
│  │  ├─ sensitivity.py            # 27组参数对照
│  │  ├─ validation.py             # 分析结果一致性核验
│  │  ├─ relationships.py          # 趋势和相关分析
│  │  └─ pipeline.py               # 分析编排、汇总核对与导出
│  ├─ visualization/
│  │  ├─ charts.py                 # 基础中文图表
│  │  └─ topics.py                 # 专题分析图表
│  └─ reporting/
│     ├─ summary.py                # 基础摘要
│     ├─ analysis.py               # 逐图解释及研究结果
│     └─ catalog.py                # 结果清单与指纹
├─ data/
│  ├─ raw/                         # 原始响应及来源元数据
│  └─ processed/                   # 清洗后的逐日数据
├─ outputs/                        # 可由程序重建的结果
│  ├─ tables/                      # 统计表与质量报告
│  ├─ figures/                     # 论文用原图
│  ├─ reports/                     # 自动结果摘要
│  └─ previews/                    # 图表检查预览
├─ docs/
│  ├─ architecture.md              # 结构、职责和扩展规划
│  └─ course/                      # 课件提取及方法对应表
├─ reports/                        # 手工撰写的提交材料
│  ├─ paper/                       # 论文提纲、后续正文
│  └─ slides/                      # 后续答辩PPT和讲稿
└─ tests/                          # 算法与统计边界验证
```

详细模块职责和后续扩展见[目录设计](docs/architecture.md)，课堂方法覆盖情况见[方法对应表](docs/course/method_mapping.md)。课件对应的描述统计、分级交叉分析、差分、三种相关系数、复合事件和27组阈值敏感性已实现。完整口径见[分析方法](docs/methods.md)。

## 运行（Windows PowerShell）

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

首次运行联网下载；后续默认读取本地原始JSON，可离线重建结果。重新获取原始数据：

```powershell
.\.venv\Scripts\python.exe main.py --refresh
```

PyCharm解释器选择本目录`.venv/Scripts/python.exe`，运行`main.py`。需要系统具有微软雅黑、黑体、宋体或Noto Sans CJK SC字体。

也可在项目根目录运行`.\.venv\Scripts\python.exe -m pizhou_weather`。参数配置统一在`pizhou_weather/settings.py`。

## 输出

- `data/raw/pizhou_era5_2015_2025.json`：未经清洗的API响应。
- `data/raw/metadata.json`：下载时间、精确请求、网格坐标、原始单位及来源。
- `data/processed/daily.csv`：日期及六个气象变量，附年份、月份、跨年季节、日温差和事件标记。
- `outputs/tables/data_quality.json`：完整性及物理一致性检查。
- `outputs/tables/annual.csv`、`monthly.csv`：11年及132个月统计表。
- `outputs/tables/monthly_climatology.csv`：研究时段各月份多年平均值，不是标准30年气候正常值。
- `outputs/tables/seasonal.csv`：完整季节统计，冬季12月归入下一年，不完整季节排除。
- `outputs/tables/monthly_anomalies.csv`：减去对应月份均值的月距平。
- `outputs/tables/trends.csv`、`correlations.csv`：年度回归和月值/月距平相关分析。
- `outputs/figures/`：18张PNG图片。
- `outputs/reports/results.md`：基础结果摘要。
- `outputs/reports/analysis.md`：完整分析报告，含事件清单、18张图及逐图解释。
- `outputs/manifest.json`：31份分析表的行数、字段、类型、SHA256及输入数据指纹。
- `outputs/tables/analysis_validation.json`：分类、事件分配、敏感性等一致性检查。
- `reports/paper/论文提纲.md`：手工论文写作提纲，不随程序运行覆盖。

CSV采用UTF-8 BOM编码，便于Excel打开。气温单位℃，降水mm，日照h，短波辐射MJ/m²；天数指标以天计。

## 口径

请求坐标34.31°N、117.95°E，实际网格位置见metadata。模型固定ERA5；日统计采用Asia/Shanghai。数据代表附近网格点，并非58026站实测资料或全市平均。

平均气温取逐日均值；降水、日照、辐射按时段求和。高温日为日最高温≥35℃，降水日为降水≥0.1mm；最长连续无雨日按降水＜0.1mm计算，在分组边界截断。阈值作为项目操作性定义，正式论文需补充引用依据。

清洗遇到缺失日期、重复、非有限数值、温度顺序错误或负降水/日照/辐射时保存检查报告并停止，不自动填0或删除异常。年度/月度累计值与逐日总量自动核对。

复合事件要求每一天Tmax≥35℃且P＜0.1mm、连续至少3天；事件跨年不拆分，年度次数按开始年份计、日数按实际日期分配。基准定义为高温无雨过程，0.1/1/2mm和33/35/37℃等阈值网格见settings.py。该定义不是农业干旱判据。

图08比较原始月值与月距平相关系数；相关p值未校正时间自相关和多重比较。不能据此证明因果关系或直接推断农业干旱、产量变化。11年趋势仅解释本时段。

## 课程报告建议

依次撰写：绪论、区域与数据、分析方法、结果、讨论、结论。以`outputs/reports/results.md`和图表作为实证材料，在`reports/paper/`中撰写正文，并结合前期大作业所学方法与农业背景进一步展开。当前实现包括描述统计、分组聚合、cut/qcut、频次交叉、diff/shift思想的时间变化与事件分段、三种相关系数、距平及27组敏感性。完整对应见课件方法表。

数据文档：https://open-meteo.com/en/docs/historical-weather-api

## 验证

除了算法测试，还保留了两段典型过程的[外部核验记录](outputs/verification/verification.md)。它区分高温预警、附近站通报衍生资料和同期本地实测，不把旁证当作校准。外部原始页面保存在`data/external/raw/`，不覆盖ERA5资料。

复现离线核验：

```powershell
.\.venv\Scripts\python.exe -m pizhou_weather.verification
```

参考站是徐州58027，日界与本项目不一致，并有需核查的极端值。未计算MAE/RMSE，未进行偏差订正。日照背景资料只获得搜索摘录，参考期及原始来源待核实，不能当作同期观测误差基准。

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

`requirements-lock.txt`记录实施时实际安装的完整依赖版本，复现同一环境可使用`pip install -r requirements-lock.txt`。
