import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
import seaborn as sns
from pizhou_weather import settings as c
from .topics import plot_topics


def visualize(frame, tables):
    available = {font.name for font in font_manager.fontManager.ttflist}
    font = next((name for name in ['Microsoft YaHei','SimHei','Noto Sans CJK SC','SimSun'] if name in available), None)
    if font is None:
        raise RuntimeError('A Chinese font is required: install Microsoft YaHei or Noto Sans CJK SC.')
    sns.set_theme(style='whitegrid', rc={'font.family':font,'axes.unicode_minus':False})
    folder = c.ROOT / 'outputs/figures'
    folder.mkdir(parents=True, exist_ok=True)
    annual, monthly = tables['annual'], tables['monthly']
    years = annual.index.to_numpy(dtype=int)

    def save(fig, name):
        fig.text(.5,.01,'邳州附近代表性网格点 | 2015—2025年 | 来源：Open-Meteo / ERA5再分析数据',
                 ha='center', fontsize=9, color='#555555')
        fig.tight_layout(rect=(0,.04,1,1))
        fig.savefig(folder / f'{name}.png', dpi=180)
        plt.close(fig)

    for name, label, unit, style, number in [
        ('temperature_mean','年平均气温','℃','line','01'),
        ('precipitation','年降水量','mm','bar','02'),
        ('sunshine_hours','年日照时数','h','line','03')]:
        fig, ax = plt.subplots(figsize=(10,5))
        if style == 'bar':
            ax.bar(years,annual[name],color='#408ab5')
        else:
            ax.plot(years,annual[name],marker='o',color='#cc6338')
        trend = tables['trends'].set_index('variable').loc[name]
        if number == '01':
            ax.plot(years,trend.intercept+trend.slope_per_year*years,'--',color='#555555',
                    label=f'线性拟合：{trend.slope_per_year:.3f} ℃/年')
            ax.legend()
        ax.set(title=f'邳州地区2015—2025年{label}',xlabel='年份',ylabel=f'{label}（{unit}）',xticks=years)
        save(fig,f'{number}_{name}')

    climate = tables['monthly_climatology']
    fig, ax = plt.subplots(figsize=(10,5))
    twin = ax.twinx()
    ax.bar(climate.index,climate.precipitation,color='#579cca',alpha=.7,label='多年平均月降水量')
    twin.plot(climate.index,climate.temperature_mean,color='#c65036',marker='o',label='多年平均月气温')
    ax.set(xlabel='月份',ylabel='月降水量（mm）',xticks=range(1,13),title='多年平均月气温与月降水量')
    twin.set_ylabel('气温（℃）')
    twin.grid(False)
    ax.legend(loc='upper left'); twin.legend(loc='upper right')
    save(fig,'04_monthly_climate')

    fig, ax = plt.subplots(figsize=(10,5))
    sns.boxplot(data=frame,x='month',y='temperature_mean',ax=ax,color='#91bcd6',fliersize=1)
    ax.set(title='各月份日平均气温分布',xlabel='月份',ylabel='日平均气温（℃）')
    save(fig,'05_temperature_boxplot')

    fig, ax = plt.subplots(figsize=(11,6))
    sns.heatmap(monthly.pivot(index='year',columns='month',values='precipitation'),
                cmap='YlGnBu',ax=ax,cbar_kws={'label':'月降水量（mm）'})
    ax.set(title='2015—2025年逐月降水量',xlabel='月份',ylabel='年份')
    save(fig,'06_precipitation_heatmap')

    fig, axes = plt.subplots(2,1,figsize=(10,7))
    for ax,name,title in zip(axes,['high_temperature_days','longest_dry_days'],
                             ['高温日数（日最高气温≥35℃）','年内最长连续无雨日数（日降水量＜0.1 mm，年界截断）']):
        ax.bar(years,annual[name],color='#d78352' if name.startswith('high') else '#669c80')
        ax.set(title=title,xlabel='年份',ylabel='天数',xticks=years)
    save(fig,'07_weather_events')

    names = ['temperature_mean','precipitation','sunshine_hours']
    labels = ['月平均气温','月降水量','月日照时数']
    fig, axes = plt.subplots(2,2,figsize=(12,9))
    for ax,data,title in [(axes[0,0],monthly,'原始月值相关系数'),
                          (axes[0,1],tables['monthly_anomalies'],'去除月份均值后的距平相关系数')]:
        corr = data[names].corr()
        corr.columns = labels; corr.index = labels
        sns.heatmap(corr,annot=True,fmt='.2f',vmin=-1,vmax=1,cmap='RdBu_r',ax=ax,square=True)
        ax.set_title(title)
    for ax,data,title in [(axes[1,0],monthly,'原始月值'),(axes[1,1],tables['monthly_anomalies'],'月距平')]:
        sns.scatterplot(data=data,x='precipitation',y='sunshine_hours',hue='month',palette='viridis',legend=False,ax=ax)
        ax.set(title=f'{title}：降水与日照',xlabel='降水量（mm）',ylabel='日照时数（h）')
    save(fig,'08_correlations')
    plot_topics(frame, tables, save)
