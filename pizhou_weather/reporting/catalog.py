"""Inventory reproducible outputs, table schemas and raw-input fingerprint."""
import hashlib
import json
from datetime import datetime, timezone
from pizhou_weather import settings as c


def write_catalog(tables):
    def fingerprint(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()
    raw = c.ROOT/'data/raw/pizhou_era5_2015_2025.json'
    inventory = {'generated_at_utc':datetime.now(timezone.utc).isoformat(),
                 'raw_input_sha256':fingerprint(raw),
                 'thresholds':dict(temperature_c=c.HIGH_TEMP_C,precipitation_mm=c.WET_DAY_MM,min_days=c.EVENT_MIN_DAYS),
                 'tables':{}}
    for name, table in tables.items():
        path = c.ROOT/'outputs/tables'/f'{name}.csv'
        exported = table.reset_index() if name in ['annual','monthly_climatology'] else table
        inventory['tables'][name] = dict(rows=len(exported),columns=list(exported.columns),
                                         dtypes={name:str(dtype) for name,dtype in exported.dtypes.items()},
                                         path=path.relative_to(c.ROOT).as_posix(),sha256=fingerprint(path))
    inventory['figures'] = [path.relative_to(c.ROOT).as_posix() for path in sorted((c.ROOT/'outputs/figures').glob('*.png'))]
    (c.ROOT/'outputs/manifest.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')
