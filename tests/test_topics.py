import unittest
import numpy as np
import pandas as pd
from pizhou_weather.analysis.events import identify_events, event_analysis
from pizhou_weather.analysis.classification import classify
from pizhou_weather.analysis.changes import calculate_changes
from pizhou_weather.analysis.sensitivity import sensitivity
from pizhou_weather.analysis.summaries import METRICS
from pizhou_weather.analysis.descriptive import describe


def daily(dates, temperatures=None, rain=None):
    dates = pd.to_datetime(dates)
    n = len(dates)
    frame = pd.DataFrame(dict(date=dates, temperature_max=temperatures if temperatures is not None else [35.]*n,
                              temperature_mean=[25.]*n, temperature_min=[15.]*n,
                              precipitation=rain if rain is not None else [0.]*n,
                              sunshine_hours=np.arange(n,dtype=float), shortwave_radiation=[10.]*n,
                              temperature_range=[20.]*n,year=dates.year,month=dates.month,season=['冬季']*n))
    return frame


class TopicTests(unittest.TestCase):
    def test_compound_boundary_and_inclusive_heat(self):
        frame = daily(pd.date_range('2020-01-01',periods=6),[35,35,35,35,35,35],[0,0,0,.1,0,0])
        events = identify_events(frame,min_days=3)
        self.assertEqual(len(events),1)
        self.assertEqual(events.iloc[0].duration_days,3)
        self.assertTrue(events.iloc[0].left_censored)
        self.assertFalse(events.iloc[0].right_censored)
        self.assertEqual(events.iloc[0].temperature_excess_sum,0)

    def test_missing_calendar_date_breaks_run(self):
        frame = daily(['2020-01-01','2020-01-02','2020-01-04','2020-01-05'])
        self.assertTrue(identify_events(frame,min_days=3).empty)
        self.assertEqual(len(identify_events(frame,min_days=2)),2)

    def test_cross_year_event_not_split_and_days_allocated(self):
        frame = daily(pd.date_range('2020-12-30',periods=5))
        result = event_analysis(frame,35,.1,3)
        self.assertEqual(len(result['compound_events']),1)
        yearly = result['annual_events'].query("kind == 'compound'").set_index('year')
        self.assertEqual(yearly.loc[2020,'event_days'],2)
        self.assertEqual(yearly.loc[2021,'event_days'],3)
        self.assertEqual(yearly.events_started.sum(),1)
        self.assertEqual(result['event_daily_flags'].compound_event_id.ne('').sum(),5)

    def test_empty_and_duplicate_dates(self):
        frame = daily(pd.date_range('2020-01-01',periods=3),[20,20,20])
        result = event_analysis(frame,35,.1,3)
        self.assertTrue(result['compound_events'].empty)
        self.assertEqual(result['annual_events'].query("kind == 'compound'").event_days.sum(),0)
        with self.assertRaises(ValueError):
            identify_events(daily(['2020-01-01','2020-01-01']))

    def test_interval_boundaries_and_frequency_conservation(self):
        rain = [0,.1,9.9,10,25,50,100,250]
        frame = daily(pd.date_range('2020-01-01',periods=8),rain=rain)
        result = classify(frame)
        classes = result['classified_daily'].precipitation_class.astype(str).tolist()
        self.assertEqual(classes,['<0.1','0.1–<10','0.1–<10','10–<25','25–<50','50–<100','100–<250','≥250'])
        for _, group in result['class_frequencies'].groupby('variable'):
            self.assertEqual(group['count'].sum(),8)
            self.assertAlmostEqual(group.proportion.sum(),1)
        self.assertEqual(result['hot_dry_overall'].days.sum(),8)

    def test_same_month_yoy_uses_twelve_month_lag(self):
        dates = pd.date_range('2020-01-01',periods=24,freq='MS')
        monthly = pd.DataFrame({'year':dates.year,'month':dates.month})
        for var in METRICS: monthly[var] = np.arange(24,dtype=float)
        annual = monthly.groupby('year')[METRICS].mean()
        result = calculate_changes(daily(pd.date_range('2020-01-01',periods=2)),annual,monthly)
        diff = result['monthly_yoy_changes'].temperature_mean_yoy_difference
        self.assertTrue(diff.iloc[:12].isna().all())
        self.assertTrue((diff.iloc[12:] == 12).all())

    def test_sensitivity_grid_and_qualifying_day_monotonicity(self):
        frame = daily(pd.date_range('2020-01-01',periods=8),[34,35,36,37,38,36,35,34],
                      [0,0,.5,0,0,0,1,0])
        result = sensitivity(frame)['threshold_sensitivity']
        self.assertEqual(len(result),27)
        for _,group in result.groupby(['dry_limit','min_days']):
            self.assertTrue((group.sort_values('hot_threshold').event_days.diff().dropna() <= 0).all())
        for _,group in result.groupby(['hot_threshold','dry_limit']):
            self.assertTrue((group.sort_values('min_days').event_days.diff().dropna() <= 0).all())

    def test_iqr_flags_retain_original_values(self):
        frame = daily(pd.date_range('2020-01-01',periods=10),[35]*9+[50])
        original = frame.copy(deep=True)
        result = describe(frame)
        pd.testing.assert_frame_equal(frame,original)
        flagged = result['statistical_flags'].query("variable == 'temperature_max'")
        self.assertEqual(flagged.value.max(),50)


if __name__ == '__main__':
    unittest.main()
