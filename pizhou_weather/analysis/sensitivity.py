"""Predeclared threshold grid; no parameter selection based on desired findings."""
from itertools import product
import pandas as pd
from pizhou_weather import settings as c
from .events import identify_events


def sensitivity(frame):
    rows, annual = [], []
    for hot, rain, duration in product(c.SENSITIVITY_TEMPERATURES,c.SENSITIVITY_DRY_LIMITS,c.SENSITIVITY_DURATIONS):
        events = identify_events(frame,hot,rain,duration)
        rows.append(dict(hot_threshold=hot, dry_limit=rain, min_days=duration, event_count=len(events),
                         event_days=int(events.duration_days.sum()),
                         longest_event=int(events.duration_days.max()) if len(events) else 0))
        for year in sorted(frame.year.unique()):
            begin,end = pd.Timestamp(year=int(year),month=1,day=1),pd.Timestamp(year=int(year),month=12,day=31)
            overlaps = events[(events.start <= end) & (events.end >= begin)]
            days = sum((min(e.end,end)-max(e.start,begin)).days+1 for e in overlaps.itertuples())
            annual.append(dict(hot_threshold=hot,dry_limit=rain,min_days=duration,year=year,event_days=days))
    return dict(threshold_sensitivity=pd.DataFrame(rows), sensitivity_annual=pd.DataFrame(annual))
