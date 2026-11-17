"""Orchestrate analysis, validate totals and export calculation tables."""
import numpy as np
import pandas as pd
import json
from pizhou_weather import settings as c
from .summaries import summarize
from .relationships import calculate_trends, calculate_correlations
from .descriptive import describe
from .classification import classify
from .changes import calculate_changes
from .events import event_analysis
from .sensitivity import sensitivity
from .validation import validate_results


def analyze(frame):
    tables = summarize(frame)
    annual, monthly = tables['annual'], tables['monthly']
    tables['trends'] = calculate_trends(annual)
    tables['correlations'] = calculate_correlations(monthly, tables['monthly_anomalies'])
    tables.update(describe(frame))
    tables.update(classify(frame))
    tables.update(calculate_changes(frame, annual, monthly))
    tables.update(event_analysis(frame, c.HIGH_TEMP_C, c.WET_DAY_MM, c.EVENT_MIN_DAYS))
    tables.update(sensitivity(frame))
    for name in ['precipitation', 'sunshine_hours', 'shortwave_radiation']:
        if (not np.isclose(annual[name].sum(), frame[name].sum())
                or not np.isclose(monthly[name].sum(), frame[name].sum())):
            raise AssertionError(f'Aggregation mismatch: {name}')
    dates = pd.date_range(c.START_DATE, c.END_DATE)
    if len(monthly) != dates.to_period('M').nunique() or len(annual) != dates.year.nunique():
        raise AssertionError('Unexpected annual/monthly group count')
    out = c.ROOT / 'outputs/tables'
    out.mkdir(parents=True, exist_ok=True)
    checks = validate_results(frame,tables)
    (out/'analysis_validation.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    for name, table in tables.items():
        table.to_csv(out / f'{name}.csv', index=name in ['annual', 'monthly_climatology'], encoding='utf-8-sig')
    return tables
