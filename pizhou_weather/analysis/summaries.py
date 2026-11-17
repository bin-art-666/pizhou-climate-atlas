"""Daily to annual, monthly and complete-season summaries."""
import calendar
import pandas as pd
from .events import longest_run

METRICS = ['temperature_mean', 'precipitation', 'sunshine_hours', 'shortwave_radiation']

def aggregate(group):
    return pd.Series({
        'temperature_mean': group.temperature_mean.mean(),
        'temperature_max': group.temperature_max.max(),
        'temperature_min': group.temperature_min.min(),
        'temperature_range_mean': group.temperature_range.mean(),
        'precipitation': group.precipitation.sum(),
        'sunshine_hours': group.sunshine_hours.sum(),
        'shortwave_radiation': group.shortwave_radiation.sum(),
        'high_temperature_days': int(group.high_temperature_day.sum()),
        'wet_days': int(group.wet_day.sum()),
        'longest_dry_days': longest_run(~group.wet_day),
        'max_daily_precipitation': group.precipitation.max(),
        'days': len(group),
    })

def summarize(frame):
    annual = pd.DataFrame({key: aggregate(g) for key, g in frame.groupby('year')}).T
    annual.index.name = 'year'
    monthly = pd.DataFrame([dict(year=y, month=m, **aggregate(g))
                            for (y,m), g in frame.groupby(['year','month'])])
    variables = METRICS
    climatology = monthly.groupby('month')[variables].mean()
    anomaly = monthly[['year','month'] + variables].copy()
    anomaly[variables] = monthly[variables] - monthly.groupby('month')[variables].transform('mean')
    seasons = []
    for (year, season), group in frame.groupby(['season_year','season']):
        months = {'春季': [3,4,5], '夏季':[6,7,8], '秋季':[9,10,11], '冬季':[12,1,2]}[season]
        expected = sum(calendar.monthrange(int(year)-(month == 12), month)[1] for month in months)
        if len(group) == expected:
            seasons.append(dict(season_year=year, season=season, **aggregate(group)))
    seasonal = pd.DataFrame(seasons)
    return dict(annual=annual, monthly=monthly, monthly_climatology=climatology,
                monthly_anomalies=anomaly, seasonal=seasonal)
