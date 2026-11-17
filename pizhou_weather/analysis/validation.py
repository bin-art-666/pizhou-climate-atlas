"""Cross-check related results using independently exported summaries."""
import numpy as np
from pizhou_weather import settings as c


def validate_results(frame, tables):
    checks = {}
    for variable, group in tables['class_frequencies'].groupby('variable'):
        checks[f'{variable}_count'] = int(group['count'].sum()) == len(frame)
        checks[f'{variable}_proportion'] = bool(np.isclose(group.proportion.sum(),1))
    checks['joint_day_count'] = int(tables['hot_dry_overall'].days.sum()) == len(frame)
    checks['month_joint_day_count'] = int(tables['hot_dry_crosstab'].days.sum()) == len(frame)
    events = tables['compound_events']
    event_days = int(events.duration_days.sum())
    checks['event_flags'] = int(tables['event_daily_flags'].compound_event_id.ne('').sum()) == event_days
    annual = tables['annual_events'].query("kind == 'compound'")
    checks['event_year_allocation'] = int(annual.event_days.sum()) == event_days
    checks['event_start_allocation'] = int(annual.events_started.sum()) == len(events)
    checks['event_month_allocation'] = int(tables['monthly_compound_events'].event_days.sum()) == event_days
    sensitivity = tables['threshold_sensitivity']
    baseline = sensitivity[(sensitivity.hot_threshold == c.HIGH_TEMP_C) &
                           (sensitivity.dry_limit == c.WET_DAY_MM) & (sensitivity.min_days == c.EVENT_MIN_DAYS)]
    checks['sensitivity_baseline'] = (len(baseline) == 1 and int(baseline.iloc[0].event_count) == len(events)
                                      and int(baseline.iloc[0].event_days) == event_days)
    totals = tables['sensitivity_annual'].groupby(['hot_threshold','dry_limit','min_days']).event_days.sum()
    reference = sensitivity.set_index(['hot_threshold','dry_limit','min_days']).event_days
    checks['sensitivity_year_allocation'] = bool(totals.sort_index().equals(reference.sort_index()))
    checks['same_month_yoy_first_year_missing'] = bool(tables['monthly_yoy_changes'].iloc[:12].filter(like='_yoy_difference').isna().all().all())
    if not all(checks.values()):
        raise AssertionError(f'Result validation failed: {checks}')
    return checks
