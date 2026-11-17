"""Event-duration primitives shared by summaries and future compound-event analysis."""

def longest_run(values):
    longest = current = 0
    for value in values:
        current = current + 1 if value else 0
        longest = max(longest, current)
    return longest


def identify_events(frame, hot_threshold=35.0, dry_limit=0.1, min_days=3, kind='compound'):
    """Require all days in an event to meet the selected condition.

    Runs can cross year boundaries; a missing calendar date breaks a run.
    Dataset-edge events are explicitly marked as censored.
    """
    import pandas as pd
    if min_days < 1 or dry_limit <= 0:
        raise ValueError('min_days must be positive and dry_limit > 0')
    data = frame.sort_values('date').reset_index(drop=True)
    if data.date.duplicated().any():
        raise ValueError('Duplicate dates make event duration ambiguous')
    hot = data.temperature_max >= hot_threshold
    dry = data.precipitation < dry_limit
    if kind not in ('compound','heat','dry'):
        raise ValueError(f'Unknown event kind: {kind}')
    condition = {'compound':hot & dry, 'heat':hot, 'dry':dry}[kind]
    boundary = condition.ne(condition.shift(fill_value=False)) | data.date.diff().dt.days.ne(1)
    groups = boundary.cumsum()
    rows = []
    for _, group in data[condition].groupby(groups[condition]):
        if len(group) < min_days:
            continue
        rows.append(dict(event_id=f'{kind}-{len(rows)+1:03d}', kind=kind,
                         start=group.date.iloc[0], end=group.date.iloc[-1], duration_days=len(group),
                         max_temperature=group.temperature_max.max(),
                         mean_temperature=group.temperature_mean.mean(),
                         temperature_excess_sum=(group.temperature_max-hot_threshold).clip(lower=0).sum(),
                         precipitation_sum=group.precipitation.sum(), sunshine_hours=group.sunshine_hours.sum(),
                         left_censored=group.index[0] == 0, right_censored=group.index[-1] == len(data)-1,
                         hot_threshold=hot_threshold, dry_limit=dry_limit, min_days=min_days))
    columns = ['event_id','kind','start','end','duration_days','max_temperature','mean_temperature',
               'temperature_excess_sum','precipitation_sum','sunshine_hours','left_censored',
               'right_censored','hot_threshold','dry_limit','min_days']
    return pd.DataFrame(rows, columns=columns)


def event_analysis(frame, hot_threshold, dry_limit, min_days):
    import pandas as pd
    event_sets = {kind: identify_events(frame, hot_threshold, dry_limit, min_days, kind)
                  for kind in ['heat','dry','compound']}
    all_events = pd.concat(event_sets.values(),ignore_index=True)
    annual = []
    for kind, events in event_sets.items():
        for year in sorted(frame.year.unique()):
            start, end = pd.Timestamp(year=int(year),month=1,day=1), pd.Timestamp(year=int(year),month=12,day=31)
            overlapping = events[(events.start <= end) & (events.end >= start)]
            overlap_days = [(min(row.end,end)-max(row.start,start)).days+1 for row in overlapping.itertuples()]
            annual.append(dict(year=year, kind=kind, events_started=int((events.start.dt.year == year).sum()) if len(events) else 0,
                               events_overlapping=len(overlapping), event_days=sum(overlap_days),
                               longest_overlap_days=max(overlap_days,default=0)))
    daily = frame[['date','year','month','temperature_max','precipitation','sunshine_hours']].copy()
    daily['compound_event_id'] = ''
    for event in event_sets['compound'].itertuples():
        daily.loc[daily.date.between(event.start,event.end),'compound_event_id'] = event.event_id
    monthly = daily.assign(in_event=daily.compound_event_id.ne('')).groupby('month').agg(
        event_days=('in_event','sum'), observed_days=('in_event','size')).reset_index()
    monthly['event_day_proportion'] = monthly.event_days/monthly.observed_days
    cases = []
    top = event_sets['compound'].sort_values(['duration_days','temperature_excess_sum','start'],
                                             ascending=[False,False,True]).head(3)
    for event in top.itertuples():
        case = frame[frame.date.between(event.start-pd.Timedelta(days=7),event.end+pd.Timedelta(days=7))].copy()
        case['case_event_id'] = event.event_id
        case['is_event_day'] = case.date.between(event.start,event.end)
        cases.append(case)
    cases = pd.concat(cases,ignore_index=True) if cases else pd.DataFrame(columns=list(frame.columns)+['case_event_id','is_event_day'])
    if int(daily.compound_event_id.ne('').sum()) != int(event_sets['compound'].duration_days.sum()):
        raise AssertionError('Event-day totals do not reconcile')
    return dict(events=all_events, compound_events=event_sets['compound'],
                annual_events=pd.DataFrame(annual), monthly_compound_events=monthly,
                event_daily_flags=daily, event_cases=cases)
