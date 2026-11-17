"""Download a fixed model and cache the unmodified response for offline runs."""
import json
import time
from datetime import datetime, timezone

import requests
from pizhou_weather import settings as c


def download(refresh=False):
    folder = c.ROOT / 'data/raw'
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / 'pizhou_era5_2015_2025.json'
    if path.exists() and not refresh:
        return json.loads(path.read_text(encoding='utf-8'))
    params = dict(latitude=c.LATITUDE, longitude=c.LONGITUDE,
                  start_date=c.START_DATE, end_date=c.END_DATE,
                  daily=','.join(c.VARIABLES), timezone=c.TIMEZONE, models=c.MODEL)
    for attempt in range(3):
        try:
            response = requests.get(c.API_URL, params=params, timeout=(15, 120))
            response.raise_for_status()
            payload = response.json()
            if payload.get('error') or 'daily' not in payload:
                raise ValueError(f'Invalid API response: {payload}')
            break
        except (requests.RequestException, ValueError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)
    metadata = {
        'downloaded_at_utc': datetime.now(timezone.utc).isoformat(),
        'source': 'Open-Meteo Historical Weather API / ERA5',
        'documentation': 'https://open-meteo.com/en/docs/historical-weather-api',
        'request_url': response.url, 'parameters': params,
        'returned_latitude': payload['latitude'],
        'returned_longitude': payload['longitude'],
        'returned_elevation_m': payload.get('elevation'),
        'units': payload['daily_units'],
        'limitations': 'Reanalysis grid point; not station observations or citywide mean. Sunshine is derived.',
    }
    # Only replace the cache after a successful response.
    temporary = path.with_suffix('.tmp')
    temporary.write_text(response.text, encoding='utf-8')
    temporary.replace(path)
    (folder / 'metadata.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
    return payload
