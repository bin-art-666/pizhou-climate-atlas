from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START_DATE = '2015-01-01'
END_DATE = '2025-12-31'
LATITUDE = 34.31
LONGITUDE = 117.95
TIMEZONE = 'Asia/Shanghai'
MODEL = 'era5'
API_URL = 'https://archive-api.open-meteo.com/v1/archive'
HIGH_TEMP_C = 35.0
WET_DAY_MM = 0.1
# Operational compound-event definition, not an agricultural drought criterion.
EVENT_MIN_DAYS = 3
SENSITIVITY_TEMPERATURES = (33.0, 35.0, 37.0)
SENSITIVITY_DRY_LIMITS = (0.1, 1.0, 2.0)
SENSITIVITY_DURATIONS = (2, 3, 5)
VARIABLES = {
    'temperature_2m_mean': 'temperature_mean',
    'temperature_2m_max': 'temperature_max',
    'temperature_2m_min': 'temperature_min',
    'precipitation_sum': 'precipitation',
    'sunshine_duration': 'sunshine_hours',
    'shortwave_radiation_sum': 'shortwave_radiation',
}
