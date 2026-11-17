"""Adjacent-day changes, annual differences and same-month year-on-year changes."""
from .summaries import METRICS


def calculate_changes(frame, annual, monthly):
    daily = frame[['date', 'temperature_mean', 'temperature_max', 'precipitation']].copy()
    daily['temperature_mean_change'] = daily.temperature_mean.diff()
    daily['temperature_max_change'] = daily.temperature_max.diff()
    daily['precipitation_change'] = daily.precipitation.diff()
    yearly = annual[METRICS].copy()
    for variable in METRICS:
        yearly[f'{variable}_difference'] = yearly[variable].diff()
    yearly = yearly.reset_index()
    month = monthly[['year','month'] + METRICS].sort_values(['year','month']).reset_index(drop=True)
    for variable in METRICS:
        month[f'{variable}_yoy_difference'] = month[variable].diff(12)
    extremes = []
    for direction, ascending in [('cooling',True), ('warming',False)]:
        selected = daily.dropna(subset=['temperature_mean_change']).sort_values(
            ['temperature_mean_change','date'], ascending=[ascending,True]).head(10).copy()
        selected['direction'] = direction
        extremes.append(selected)
    import pandas as pd
    return dict(daily_changes=daily, annual_changes=yearly, monthly_yoy_changes=month,
                temperature_change_extremes=pd.concat(extremes,ignore_index=True))
