import json
import numpy as np
import pandas as pd
from pizhou_weather import settings as c


def clean(payload):
    units = payload['daily_units']
    expected_units = dict(temperature_2m_mean='°C', temperature_2m_max='°C',
                          temperature_2m_min='°C', precipitation_sum='mm',
                          sunshine_duration='s', shortwave_radiation_sum='MJ/m²')
    for variable, unit in expected_units.items():
        if units.get(variable) != unit:
            raise ValueError(f'Unexpected unit: {variable}={units.get(variable)}')
    frame = pd.DataFrame(payload['daily']).rename(columns={'time': 'date', **c.VARIABLES})
    frame['date'] = pd.to_datetime(frame['date'], errors='raise')
    frame = frame.sort_values('date').reset_index(drop=True)
    expected_dates = pd.date_range(c.START_DATE, c.END_DATE)
    for name in c.VARIABLES.values():
        frame[name] = pd.to_numeric(frame[name], errors='raise')
    checks = {
        'expected_rows': len(expected_dates), 'actual_rows': len(frame),
        'duplicate_dates': int(frame.date.duplicated().sum()),
        'missing_dates': expected_dates.difference(frame.date).strftime('%Y-%m-%d').tolist(),
        'extra_dates': frame.date[~frame.date.isin(expected_dates)].dt.strftime('%Y-%m-%d').tolist(),
        'missing_values': {name: int(frame[name].isna().sum()) for name in c.VARIABLES.values()},
        'nonfinite_values': int((~np.isfinite(frame[list(c.VARIABLES.values())].to_numpy())).sum()),
        'temperature_order_violations': int(((frame.temperature_min > frame.temperature_mean) |
                                              (frame.temperature_mean > frame.temperature_max)).sum()),
        'negative_values': {name: int((frame[name] < 0).sum()) for name in
                            ['precipitation', 'sunshine_hours', 'shortwave_radiation']},
    }
    valid = (len(frame) == len(expected_dates) and checks['duplicate_dates'] == 0
             and not checks['missing_dates'] and not checks['extra_dates']
             and checks['nonfinite_values'] == 0 and checks['temperature_order_violations'] == 0
             and not any(checks['negative_values'].values()))
    checks['passed'] = valid
    out = c.ROOT / 'outputs/tables'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'data_quality.json').write_text(json.dumps(checks, ensure_ascii=False, indent=2), encoding='utf-8')
    if not valid:
        raise ValueError('Data quality checks failed; see outputs/tables/data_quality.json. No automatic filling/deletion.')
    frame['sunshine_hours'] /= 3600
    frame['year'] = frame.date.dt.year
    frame['month'] = frame.date.dt.month
    frame['season'] = frame.month.map({12:'冬季',1:'冬季',2:'冬季',3:'春季',4:'春季',5:'春季',
                                      6:'夏季',7:'夏季',8:'夏季',9:'秋季',10:'秋季',11:'秋季'})
    frame['season_year'] = frame.year + (frame.month == 12).astype(int)
    frame['temperature_range'] = frame.temperature_max - frame.temperature_min
    frame['high_temperature_day'] = frame.temperature_max >= c.HIGH_TEMP_C
    frame['wet_day'] = frame.precipitation >= c.WET_DAY_MM
    folder = c.ROOT / 'data/processed'
    folder.mkdir(parents=True, exist_ok=True)
    frame.to_csv(folder / 'daily.csv', index=False, encoding='utf-8-sig')
    return frame, checks
