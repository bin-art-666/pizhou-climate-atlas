"""Research-question plots for the expanded course analysis."""
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from pizhou_weather import settings as c
from pizhou_weather.analysis.classification import RAIN_LABELS, TEMP_LABELS


def plot_topics(frame, tables, save):
    fig, axes = plt.subplots(2,3,figsize=(13,8))
    for ax, variable, label, unit in zip(axes.flat,
            ['temperature_mean','temperature_range','sunshine_hours','precipitation','shortwave_radiation','temperature_max'],
            ['日平均气温','日温差','日照时数','日降水量','日短波辐射','日最高气温'],
            ['℃','℃','h','mm','MJ/m²','℃']):
        sns.histplot(frame[variable],bins=35,ax=ax,color='#4484a5',stat='probability')
        stats = tables['descriptive_statistics'].set_index('variable').loc[variable]
        ax.axvline(stats['mean'],color='#c25535',label=f"均值 {stats['mean']:.2f}")
        ax.axvline(stats['median'],color='#408158',linestyle='--',label=f"中位数 {stats['median']:.2f}")
        ax.set(title=label,xlabel=f'{label}（{unit}）',ylabel='频率')
        ax.legend(fontsize=9)
    save(fig,'09_distributions')

    fig, axes = plt.subplots(2,1,figsize=(12,9))
    rain = tables['monthly_precipitation_class_shares'].set_index('month')[RAIN_LABELS]
    (rain*100).plot.bar(stacked=True,ax=axes[0],colormap='YlGnBu',width=.8)
    axes[0].set(title='各月份逐日降水量区间构成',xlabel='月份',ylabel='占当月观测日比例（%）')
    axes[0].legend(title='降水区间（mm）',fontsize=9,loc='upper left',bbox_to_anchor=(1.01,1))
    temp = tables['annual_temperature_classes'].set_index('year')[TEMP_LABELS]
    temp.plot.bar(stacked=True,ax=axes[1],colormap='Spectral_r',width=.8)
    axes[1].set(title='各年份日最高气温区间构成',xlabel='年份',ylabel='天数')
    axes[1].legend(title='温度区间（℃）',fontsize=9,loc='upper left',bbox_to_anchor=(1.01,1))
    for ax in axes: ax.tick_params(axis='x',rotation=0)
    save(fig,'10_classification')

    fig, axes = plt.subplots(2,1,figsize=(12,8))
    change = tables['daily_changes']
    axes[0].plot(change.date,change.temperature_mean_change,linewidth=.55,color='#4a8baf')
    axes[0].axhline(0,color='#666666',linewidth=.7)
    axes[0].set(title='相邻两日日平均气温差',xlabel='日期',ylabel='温度变化（℃）')
    yoy = tables['monthly_yoy_changes'].dropna(subset=['temperature_mean_yoy_difference'])
    sns.heatmap(yoy.pivot(index='year',columns='month',values='temperature_mean_yoy_difference'),
                cmap='RdBu_r',center=0,ax=axes[1],cbar_kws={'label':'同月同比气温差（℃）'})
    axes[1].set(title='月平均气温与上年同月的差值',xlabel='月份',ylabel='年份')
    save(fig,'11_temperature_changes')

    names = ['temperature_mean','precipitation','sunshine_hours']
    labels = ['气温距平','降水距平','日照距平']
    fig, axes = plt.subplots(1,3,figsize=(14,4.6))
    for ax,method in zip(axes,['pearson','spearman','kendall']):
        matrix = tables['monthly_anomalies'][names].corr(method=method)
        matrix.index=labels; matrix.columns=labels
        sns.heatmap(matrix,annot=True,fmt='.2f',vmin=-1,vmax=1,cmap='RdBu_r',square=True,ax=ax,
                    cbar=method=='kendall')
        ax.set_title(method.capitalize())
    fig.suptitle('去除月份均值后的要素关联：三种方法对照',y=.985)
    save(fig,'12_correlation_methods')

    fig, ax = plt.subplots(figsize=(9,5))
    joint = tables['hot_dry_overall'].pivot(index='hot',columns='dry',values='days').reindex(index=[False,True],columns=[False,True])
    joint.index=['非高温日','高温日']; joint.columns=['降水≥0.1 mm','降水＜0.1 mm']
    sns.heatmap(joint,annot=True,fmt='d',cmap='YlOrBr',ax=ax,cbar_kws={'label':'天数'})
    ax.set(title='高温与无雨状态交叉表（逐日，不要求连续）',xlabel='',ylabel='')
    save(fig,'13_hot_dry_joint')

    event_year = tables['annual_events'].query("kind == 'compound'").set_index('year')
    fig, axes = plt.subplots(2,1,figsize=(11,7))
    for ax,var,title in [(axes[0],'events_started','各年开始的复合事件次数'),
                          (axes[1],'event_days','各年落入复合事件的天数')]:
        ax.bar(event_year.index,event_year[var],color='#ba6a45')
        ax.set(title=title,xlabel='年份',ylabel='次' if var=='events_started' else '天',xticks=event_year.index)
    fig.suptitle(f'高温无雨连续过程：Tmax≥{c.HIGH_TEMP_C:g}℃、P＜{c.WET_DAY_MM:g}mm、至少{c.EVENT_MIN_DAYS}天')
    save(fig,'14_compound_annual')

    fig, ax = plt.subplots(figsize=(10,5))
    monthly = tables['monthly_compound_events']
    ax.bar(monthly.month,100*monthly.event_day_proportion,color='#b96943')
    ax.set(title='各月份落入复合事件的日数占比（2015—2025年合计）',
           xlabel='月份',ylabel='占该月观测日比例（%）',xticks=range(1,13))
    save(fig,'15_compound_months')

    cases = tables['event_cases']
    case_ids = cases.case_event_id.unique()
    fig, axes = plt.subplots(max(len(case_ids),1),2,figsize=(13,max(4,len(case_ids)*3.1)),squeeze=False)
    if not len(case_ids):
        for ax in axes.flat:
            ax.text(.5,.5,'当前阈值下没有符合条件的复合事件',ha='center',va='center',transform=ax.transAxes)
            ax.set_axis_off()
    for row, event_id in enumerate(case_ids):
        case = cases[cases.case_event_id == event_id]
        event = tables['compound_events'].set_index('event_id').loc[event_id]
        left,right = axes[row]
        left.plot(case.date,case.temperature_max,color='#bd553b',marker='.',label='日最高气温')
        left.plot(case.date,case.temperature_mean,color='#dbaf75',label='日平均气温')
        left.axhline(c.HIGH_TEMP_C,color='#777777',linestyle='--',label='高温阈值')
        left.set(title=f'{event_id}：{event.start:%Y-%m-%d}至{event.end:%m-%d}',ylabel='温度（℃）')
        left.legend(fontsize=8,loc='upper left')
        right.bar(case.date,case.precipitation,color='#4d9bc0',label='日降水')
        right.set(title=f'持续{int(event.duration_days)}天，阴影为事件时段',ylabel='日降水（mm）')
        twin = right.twinx()
        twin.plot(case.date,case.sunshine_hours,color='#bc9c31',marker='.',label='日照')
        twin.set_ylabel('日照（h）'); twin.grid(False)
        right.legend(fontsize=8,loc='upper left'); twin.legend(fontsize=8,loc='upper right')
        for ax in (left,right):
            ax.axvspan(event.start,event.end+np.timedelta64(1,'D'),alpha=.12,color='#e29454')
            ax.xaxis.set_major_locator(mdates.AutoDateLocator(minticks=3,maxticks=6))
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
    save(fig,'16_typical_events')

    sensitivity = tables['threshold_sensitivity']
    maximum = max(1,sensitivity.event_days.max())
    fig, axes = plt.subplots(1,3,figsize=(13,4.7))
    for ax,minimum in zip(axes,c.SENSITIVITY_DURATIONS):
        matrix = sensitivity[sensitivity.min_days == minimum].pivot(index='hot_threshold',columns='dry_limit',values='event_days')
        sns.heatmap(matrix,annot=True,fmt='d',cmap='YlOrRd',vmin=0,vmax=maximum,
                    ax=ax,cbar=minimum==c.SENSITIVITY_DURATIONS[-1],cbar_kws={'label':'事件总日数'})
        ax.set(title=f'至少连续{minimum}天',xlabel='逐日降水上限（mm，严格小于）',ylabel='最高温下限（℃）')
    fig.suptitle('27组阈值敏感性：满足连续条件的事件总日数',y=.985)
    save(fig,'17_threshold_sensitivity')

    values = tables['sensitivity_annual'].copy()
    values['parameters'] = values.apply(lambda r:f'T≥{r.hot_threshold:g}, P<{r.dry_limit:g}, d≥{r.min_days:g}',axis=1)
    fig, ax = plt.subplots(figsize=(12,10))
    sns.heatmap(values.pivot(index='parameters',columns='year',values='event_days'),annot=True,fmt='d',
                cmap='YlOrRd',ax=ax,cbar_kws={'label':'事件日数'})
    ax.set(title='不同阈值下的逐年复合事件日数',xlabel='年份',ylabel='温度、降水和持续日数阈值')
    save(fig,'18_sensitivity_years')
