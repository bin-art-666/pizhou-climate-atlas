"""Supplementary external-evidence review; deliberately separate from calibration.

Run after main.py: python -m pizhou_weather.verification
The archived reference pages are read offline. No observations are substituted
into the project's ERA5 series and no station-accuracy metrics are computed.
"""
import json
import math
import re
from datetime import datetime
from html.parser import HTMLParser
from zoneinfo import ZoneInfo
import pandas as pd
from . import settings as c
from .reporting.analysis import markdown_table


class Rows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self.row, self.cell = [], [], None

    def handle_starttag(self, tag, attrs):
        if tag == 'tr': self.row = []
        if tag in ('td','th'): self.cell = []

    def handle_data(self, value):
        if self.cell is not None: self.cell.append(value)

    def handle_endtag(self, tag):
        if tag in ('td','th') and self.cell is not None:
            self.row.append(''.join(self.cell).strip())
            self.cell = None
        if tag == 'tr' and self.row: self.rows.append(self.row)


def parse_jma(html):
    parser = Rows()
    parser.feed(html)
    rows = []
    for row in parser.rows:
        if not row: continue
        date = re.fullmatch(r'(\d{4})年(\d{1,2})月(\d{1,2})日',row[0])
        if not date: continue
        if len(row) != 5: raise ValueError(f'Unexpected JMA row: {row}')
        values = [float(value) if re.fullmatch(r'-?\d+(?:\.\d+)?',value) else float('nan') for value in row[1:]]
        rows.append([pd.Timestamp(*map(int,date.groups())),*values])
    if not rows: raise ValueError('No daily rows in the archived JMA page')
    return pd.DataFrame(rows,columns=['date','reference_mean','reference_max','reference_min','reference_precipitation'])


def distance_km(lat1,lon1,lat2,lon2):
    lat1,lon1,lat2,lon2 = map(math.radians,[lat1,lon1,lat2,lon2])
    a = math.sin((lat2-lat1)/2)**2+math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2
    return 6371*2*math.asin(math.sqrt(a))


def main():
    folder = c.ROOT/'outputs/verification'
    folder.mkdir(parents=True,exist_ok=True)
    references = []
    for period in ['202206','202507']:
        path = c.ROOT/f'data/external/raw/jma_xuzhou_{period}.html'
        frame = parse_jma(path.read_text(encoding='utf-8'))
        frame = frame[frame.date.dt.strftime('%Y%m') == period].copy()
        frame['station_id'] = '58027'
        frame['source_period'] = period
        # Review trigger, not an established local record or automatic correction.
        frame['manual_review_flag'] = frame.reference_max > 45
        frame['review_reason'] = frame.manual_review_flag.map({True:'Tmax >45C: verify original SYNOP, do not auto-correct',False:''})
        references.append(frame)
    reference = pd.concat(references,ignore_index=True)
    reference.to_csv(folder/'nearby_station_reference.csv',index=False,encoding='utf-8-sig')
    daily = pd.read_csv(c.ROOT/'data/processed/daily.csv',parse_dates=['date'])
    comparison = daily.merge(reference,on='date',validate='one_to_one')
    selected = comparison[comparison.date.between('2022-06-17','2022-06-21') |
                          comparison.date.between('2025-07-02','2025-07-06')].copy()
    if len(selected) != 10: raise AssertionError('Expected 10 case-window calendar labels')
    selected['comparison_scope'] = 'nearby station / different daily windows / context only'
    selected.to_csv(folder/'case_window_reference.csv',index=False,encoding='utf-8-sig')
    metadata = json.loads((c.ROOT/'data/raw/metadata.json').read_text(encoding='utf-8'))
    separation = distance_km(metadata['returned_latitude'],metadata['returned_longitude'],34.28,117.15)
    sunshine = pd.read_csv(c.ROOT/'outputs/tables/annual.csv').sunshine_hours
    source_2022 = 'https://www.thepaper.cn/newsDetail_forward_18625255'
    source_2025 = 'https://www.cneb.gov.cn/yjxx/csyj/20250705/t20250705_527246103.html'
    jma = {period:f'https://www.data.jma.go.jp/cpd/monitor/dailyview/graph_mkhtml_d.php?d={30 if period=="202206" else 31}&e=0&k=0&m={6 if period=="202206" else 7}&n=58027&r=1&s=1&y={period[:4]}' for period in ['202206','202507']}
    jma_method = 'https://www.data.jma.go.jp/cpd/monitor/dailyview/explanation.html'
    gov = 'https://ggzy.zwb.xz.gov.cn/xzggzy/9956bbb7-9298-4868-a544-8cace757322b/c94dab30-5f1d-4bd1-a3f8-00a6ae98a3dc/邳州高铁片区（二期）施工招标文件.pdf'
    evidence = [
        dict(id='warning_2022',source=source_2022,type='local_forecast_warning_republished',
             finding='2022-06-17 local warning forecasts >=37C on June 18',scope='heat context only; not observed temperature or rain verification'),
        dict(id='warning_2025',source=source_2025,type='official_warning_archive',
             finding='2025-07-05 warning includes Pizhou and forecasts >=37C, locally around 40C',scope='heat context only'),
        dict(id='jma_method',source=jma_method,type='provider_methodology',
             finding='SYNOP-derived preliminary daily data, UTC day; erroneous reports may remain',scope='not equivalent to Beijing calendar-day ERA5 or local official daily observations'),
        dict(id='sunshine_lead',source=gov,type='government_hosted_project_document_search_excerpt',
             value_hours=2350,reference_period=None,full_text_verified=False,
             scope='order-of-magnitude lead only; PDF request timed out; not a same-period accuracy baseline'),
    ]
    for period,url in jma.items():
        evidence.append(dict(id='jma_'+period,source=url,type='archived_nearby_station_preliminary_daily_data',
                             latitude=34.28,longitude=117.15,station='58027',separation_km=separation,
                             raw_file=f'data/external/raw/jma_xuzhou_{period}.html'))
    (folder/'evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
    table = selected[['date','temperature_max','precipitation','reference_max','reference_precipitation','manual_review_flag']].rename(columns={
        'date':'日期标签','temperature_max':'ERA5最高温℃','precipitation':'ERA5降水mm',
        'reference_max':'徐州站通报衍生最高温℃','reference_precipitation':'徐州站通报衍生降水mm','manual_review_flag':'需核查'})
    report = f'''# 外部资料核验记录

核验日期：{datetime.now(ZoneInfo('Asia/Shanghai')):%Y-%m-%d}。本次完成公开证据审查，尚未完成邳州站同地点、同日界的准确度验证。

## 一、结论与证据等级

| 对象 | 找到的证据 | 能支持什么 | 不能支持什么 |
|---|---|---|---|
| 2022年6月17—21日 | 邳州当地高温预警信息、附近徐州站通报衍生日值 | 区域高温背景与项目过程在时间上相符 | 不证明邳州逐日温度、0降水或恰好5天的实际持续长度 |
| 2025年7月2—6日 | 覆盖邳州的高温预警、附近徐州站通报衍生日值 | 高温背景和区域性过程有独立旁证 | 不替代邳州站观测，不直接验证基准事件日界 |
| 年日照时数 | 政府平台工程文件搜索摘录的2350h长期背景线索 | 提醒进一步核查模型推导日照的量级 | 参考期不明、原文未完整获取，不能计算同期观测误差或据此订正 |

## 二、高温预警与实际观测的区别

2022年6月17日当地政务信息转述邳州市气象台预警，预报次日最高温可达37℃以上。同期预报还提到局地雷阵雨可能，故不能把晴热预报理解为全市实际无雨。[当地预警信息]({source_2022})

2025年7月5日徐州市气象台高温橙色预警覆盖邳州，预报最高温37℃以上、部分地区约40℃。这支持该时段高温背景，但预警不是温度实测记录。[国家应急广播原文]({source_2025})

## 三、附近站资料的可比性

已存档日本气象厅ClimatView提供的徐州站58027两个月的日值，位置34.28°N、117.15°E，距离ERA5返回网格点约{separation:.1f}km。页面值基于国际交换SYNOP通报加工，属于速報性质，不是中国气象部门发布的本地最终日值。

JMA说明以UTC 00时为日界，降水在资料不足时还可能采用其他截止时刻。本项目采用北京时间自然日，日界不同。JMA还明确提醒通报错误可能残留。因此下表仅按日期标签并列展示，不把两列相减作为ERA5偏差，也不计算MAE、RMSE或校准系数。[使用说明]({jma_method})、[计算方法](https://ds.data.jma.go.jp/gmd/cpd/monitor/dailyview/method.html)

{markdown_table(table)}

徐州站2022年6月20日页面最高温为50.1℃，已触发人工核查标记。这里的45℃仅为本次参考资料的核查阈值，不是认定记录无效的正式标准。保留原值，不改成推测值，也不使用它估算模型误差。原始页面见data/external/raw，提取后的两个月共{len(reference)}行参考数据见nearby_station_reference.csv。

由于空间距离、日界和数据质量限制，2025年7月2—6日参考站较高的温度只能说明附近存在高温过程，不能据此认定研究网格低估了固定的温度幅度。参考站的0降水也不能证明邳州全市无雨。

## 四、日照量级审查

项目2015—2025年模型推导的平均年日照为{sunshine.mean():.2f}h，逐年范围{sunshine.min():.2f}—{sunshine.max():.2f}h。政府公共资源交易平台一份工程文件的搜索摘录列出年平均日照2350h，原文请求超时，未核实该数值参考期和原始气象来源。[待复核文件]({gov})

两者存在明显量级差异线索，但不是同期、同方法比较，因此不报告为“偏差百分比”。现有证据不足以校准，也不应把2350h强制作为每年目标值。论文中温度和降水可保持主体，光照以日短波辐射为主要物理量，日照时数作为模型推导的补充变量，并保留未验证声明。不得通过比例缩放让结果迎合背景资料。

## 五、可写入论文的表述

> 公开高温预警与附近徐州站的国际通报衍生资料，为两段研究过程的区域高温背景提供了旁证。由于参考站空间位置、日统计边界及资料质量与研究网格不一致，本研究未将其用于误差校准，事件识别仍是ERA5网格资料上的操作性结果。日照时数为模型推导量，未通过当地同期观测验证。

## 六、尚未满足的准确度验证条件

仍需邳州58026站同一时段的质量控制后逐日温度、降水及日照资料，并核对站址历史和日统计时段。只有在空间与日界对齐后，才适合计算偏差、MAE、RMSE和事件识别一致率。当前不宣称这一步已经完成。

复现本次离线核验：运行`python -m pizhou_weather.verification`。公开网页来自既有本地存档，不联网，不改动原始ERA5数据。证据链接和等级见evidence.json。
'''
    (folder/'verification.md').write_text(report,encoding='utf-8')
    print(f'External evidence reviewed: {len(reference)} reference days, {len(selected)} case labels. No calibration performed.')


if __name__ == '__main__':
    main()
