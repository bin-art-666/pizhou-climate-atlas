"""Numeric interval classification, frequencies and cross-tabulation."""
import numpy as np
import pandas as pd
from pizhou_weather import settings as c

RAIN_BINS = [0, .1, 10, 25, 50, 100, 250, np.inf]
RAIN_LABELS = ['<0.1', '0.1–<10', '10–<25', '25–<50', '50–<100', '100–<250', '≥250']
TEMP_BINS = [-np.inf, 0, 10, 20, 30, 35, 37, 40, np.inf]
TEMP_LABELS = ['<0', '0–<10', '10–<20', '20–<30', '30–<35', '35–<37', '37–<40', '≥40']


def classify(frame):
    daily = frame[['date','year','month','season']].copy()
    daily['precipitation_class'] = pd.cut(frame.precipitation, RAIN_BINS, labels=RAIN_LABELS, right=False)
    daily['temperature_class'] = pd.cut(frame.temperature_max, TEMP_BINS, labels=TEMP_LABELS, right=False)
    if frame.sunshine_hours.nunique() == 1:
        edges = [frame.sunshine_hours.iloc[0], frame.sunshine_hours.iloc[0]]
        daily['sunshine_quantile'] = 'constant'
    else:
        quantiles, edges = pd.qcut(frame.sunshine_hours, 4, retbins=True, duplicates='drop')
        daily['sunshine_quantile'] = quantiles.astype(str)
    daily['hot'] = frame.temperature_max >= c.HIGH_TEMP_C
    daily['dry'] = frame.precipitation < c.WET_DAY_MM
    frequencies = []
    for variable in ['precipitation_class', 'temperature_class', 'sunshine_quantile']:
        for label, count in daily[variable].value_counts(sort=False).items():
            frequencies.append(dict(variable=variable, category=str(label), count=int(count),
                                    proportion=count/len(daily)))
    cross = pd.crosstab(daily.month, daily.precipitation_class, dropna=False).reindex(range(1,13), fill_value=0)
    cross.index.name = 'month'
    shares = cross.div(cross.sum(axis=1), axis=0)
    shares.index.name = 'month'
    heat = pd.crosstab(daily.year, daily.temperature_class, dropna=False)
    heat.index.name = 'year'
    joint = []
    for (year, month), group in daily.groupby(['year','month']):
        for hot in (False, True):
            for dry in (False, True):
                count = int(((group.hot == hot) & (group.dry == dry)).sum())
                joint.append(dict(year=year, month=month, hot=hot, dry=dry,
                                  days=count, proportion=count/len(group)))
    overall = pd.DataFrame(joint).groupby(['hot','dry'],as_index=False).days.sum()
    overall['proportion'] = overall.days/len(daily)
    return dict(classified_daily=daily, class_frequencies=pd.DataFrame(frequencies),
                monthly_precipitation_classes=cross.reset_index(),
                monthly_precipitation_class_shares=shares.reset_index(),
                annual_temperature_classes=heat.reset_index(), hot_dry_crosstab=pd.DataFrame(joint),
                hot_dry_overall=overall,
                sunshine_quantile_edges=pd.DataFrame({'edge_number':range(len(edges)), 'hours':edges}))
