"""Distribution statistics, ranked dates and non-destructive IQR flags."""
import pandas as pd

VARIABLES = ['temperature_mean', 'temperature_max', 'temperature_min',
             'precipitation', 'sunshine_hours', 'shortwave_radiation', 'temperature_range']


def describe(frame):
    statistics = frame[VARIABLES].describe(percentiles=[.05, .25, .5, .75, .95]).T
    statistics.index.name = 'variable'
    statistics = statistics.rename(columns={'std': 'sample_std', '50%': 'median'})
    statistics['population_std'] = frame[VARIABLES].std(ddof=0)
    statistics['sample_variance'] = frame[VARIABLES].var(ddof=1)
    statistics['skewness'] = frame[VARIABLES].skew()
    statistics['zero_days'] = (frame[VARIABLES] == 0).sum()
    seasonal = []
    for season, group in frame.groupby('season'):
        for variable in VARIABLES:
            seasonal.append(dict(season=season, variable=variable, n=len(group),
                                 mean=group[variable].mean(), median=group[variable].median(),
                                 sample_std=group[variable].std(), min=group[variable].min(),
                                 max=group[variable].max()))
    ranked = []
    for variable, direction in [('temperature_max', 'highest'), ('temperature_min', 'lowest'),
                                 ('precipitation', 'highest'), ('sunshine_hours', 'highest')]:
        ordered = frame.sort_values([variable, 'date'], ascending=[direction == 'lowest', True])
        for position, row in enumerate(ordered.head(10).itertuples(), 1):
            ranked.append(dict(variable=variable, direction=direction, rank=position,
                               date=row.date, value=getattr(row, variable)))
    flags = []
    for month, group in frame.groupby('month'):
        for variable in VARIABLES:
            q1, q3 = group[variable].quantile([.25, .75])
            lower, upper = q1 - 1.5 * (q3-q1), q3 + 1.5 * (q3-q1)
            flagged = group[(group[variable] < lower) | (group[variable] > upper)]
            for row in flagged.itertuples():
                flags.append(dict(date=row.date, month=month, variable=variable,
                                  value=getattr(row, variable), lower=lower, upper=upper,
                                  action='flag_only_retained'))
    return dict(descriptive_statistics=statistics.reset_index(),
                seasonal_statistics=pd.DataFrame(seasonal), extreme_dates=pd.DataFrame(ranked),
                statistical_flags=pd.DataFrame(flags, columns=['date','month','variable','value','lower','upper','action']))
