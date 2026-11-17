"""Summarize year leadership without treating parameter choices as probabilities."""
import pandas as pd


def assess_robustness(values):
    keys = ['hot_threshold','dry_limit','min_days']
    leaders, counts = [], {int(y):0 for y in values.year.unique()}
    active = 0
    for parameters, group in values.groupby(keys,sort=True):
        maximum = int(group.event_days.max())
        winners = sorted(group.loc[group.event_days == maximum,'year'].astype(int)) if maximum else []
        if maximum:
            active += 1
            for year in winners: counts[year] += 1
        leaders.append(dict(zip(keys,parameters), maximum_event_days=maximum,
                            leading_years=','.join(map(str,winners)),
                            informative=maximum>0))
    summary = pd.DataFrame([dict(year=year,top_or_tied_settings=count,informative_settings=active)
                            for year,count in sorted(counts.items())])
    return summary,pd.DataFrame(leaders)
