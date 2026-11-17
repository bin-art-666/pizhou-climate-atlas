"""Prepare research ranking tables and readable report-sized scientific figures."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from pizhou_weather.analysis.robustness import assess_robustness

ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'outputs/research'
figures=out/'figures'
figures.mkdir(parents=True,exist_ok=True)
summary,leaders=assess_robustness(pd.read_csv(ROOT/'outputs/tables/sensitivity_annual.csv'))
summary.to_csv(out/'year_robustness.csv',index=False,encoding='utf-8-sig')
leaders.to_csv(out/'parameter_leaders.csv',index=False,encoding='utf-8-sig')
sns.set_theme(style='whitegrid',rc={'font.family':'Microsoft YaHei','axes.unicode_minus':False,'font.size':11,'axes.labelsize':11,'axes.titlesize':11,'xtick.labelsize':10,'ytick.labelsize':10})

def save(fig,name):
    fig.tight_layout()
    fig.savefig(figures/name,dpi=220)
    plt.close(fig)

climate=pd.read_csv(ROOT/'outputs/tables/monthly_climatology.csv')
fig,ax=plt.subplots(figsize=(7,3.25));twin=ax.twinx()
ax.bar(climate.month,climate.precipitation,color='#74a7c5',label='月降水量')
twin.plot(climate.month,climate.temperature_mean,color='#bb5536',marker='o',label='月平均气温')
ax.set(xlabel='月份',ylabel='降水量（mm）',xticks=range(1,13));twin.set_ylabel('气温（℃）');twin.grid(False)
ax.legend(loc='upper left',fontsize=10);twin.legend(loc='upper right',fontsize=10)
save(fig,'r01_monthly.png')

yearly=pd.read_csv(ROOT/'outputs/tables/annual_events.csv').query("kind == 'compound'")
fig,axes=plt.subplots(2,1,figsize=(7,4.3),sharex=True)
for ax,column,label in [(axes[0],'events_started','事件次数'),(axes[1],'event_days','事件日数')]:
    ax.bar(yearly.year,yearly[column],color='#bc7249');ax.set_ylabel(label)
    ax.set_yticks(range(0,int(yearly[column].max())+1,1 if column=='events_started' else 2))
axes[1].set(xlabel='年份',xticks=yearly.year);axes[1].tick_params(axis='x',rotation=35)
save(fig,'r02_annual.png')

daily=pd.read_csv(ROOT/'data/processed/daily.csv',parse_dates=['date'])
fig,axes=plt.subplots(2,1,figsize=(7,5.1))
for ax,start,end in zip(axes,['2022-06-17','2025-07-02'],['2022-06-21','2025-07-06']):
    begin,finish=pd.Timestamp(start),pd.Timestamp(end)
    case=daily[daily.date.between(begin-pd.Timedelta(days=3),finish+pd.Timedelta(days=3))]
    ax.plot(case.date,case.temperature_max,color='#bd5539',marker='o',label='最高温')
    ax.plot(case.date,case.temperature_mean,color='#b99a60',marker='.',label='平均温')
    ax.axhline(35,color='#777777',linestyle='--',label='35℃阈值')
    ax.axvspan(begin,finish+pd.Timedelta(hours=12),color='#e3a66c',alpha=.17)
    ax.set(title=f'{start} 至 {end}',ylabel='气温（℃）')
    ticks=case.date.iloc[::2];ax.set_xticks(ticks,[d.strftime('%m-%d') for d in ticks])
axes[0].legend(ncol=3,fontsize=9,loc='lower left')
save(fig,'r03_cases.png')

sensitivity=pd.read_csv(ROOT/'outputs/tables/threshold_sensitivity.csv')
fig,axes=plt.subplots(1,3,figsize=(7,3))
for i,(ax,duration) in enumerate(zip(axes,[2,3,5])):
    matrix=sensitivity[sensitivity.min_days==duration].pivot(index='hot_threshold',columns='dry_limit',values='event_days')
    sns.heatmap(matrix,annot=True,fmt='d',cmap='YlOrRd',vmin=0,vmax=200,cbar=False,ax=ax,annot_kws={'size':11})
    ax.set(title=f'连续至少{duration}天',xlabel='降水上限（mm）',ylabel='温度下限（℃）' if i==0 else '')
    ax.set_yticklabels(['33','35','37'],rotation=0)
save(fig,'r04_thresholds.png')

fig,axes=plt.subplots(1,2,figsize=(7,3.35))
years=[2017,2022,2025]
base=yearly.set_index('year').loc[years]
axes[0].bar([str(y) for y in years],base.event_days,color='#bc7249')
axes[0].set(title='基准定义下事件日数',xlabel='年份',ylabel='天数',yticks=range(0,9,2))
counts=summary.set_index('year').loc[years].top_or_tied_settings
axes[1].bar([str(y) for y in years],counts,color='#4f8b99')
axes[1].set(title='24组定义中首位或并列次数',xlabel='年份',ylabel='参数组合数',yticks=range(0,17,4))
save(fig,'r05_years.png')
print('Prepared 2 research tables and 5 report-sized figures.')
