import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import pandas as pd
from pizhou_weather.analysis.events import longest_run
from pizhou_weather.analysis.summaries import aggregate
from pizhou_weather.analysis.pipeline import analyze


class EventTests(unittest.TestCase):
    def test_runs_at_edges_and_all_dry(self):
        self.assertEqual(longest_run([]), 0)
        self.assertEqual(longest_run([True,True,False,True]), 2)
        self.assertEqual(longest_run([False,True,True,True]), 3)
        self.assertEqual(longest_run([True]*5), 5)
        self.assertEqual(longest_run([False]*5), 0)

    def test_thresholds_and_year_boundary(self):
        frame = pd.DataFrame({'date':pd.to_datetime(['2020-12-30','2020-12-31','2021-01-01','2021-01-02']),
                              'temperature_mean':[10.]*4, 'temperature_max':[35.,34.9,36.,30.],
                              'temperature_min':[0.]*4, 'temperature_range':[35.,34.9,36.,30.],
                              'precipitation':[0.,0.,0.,0.1], 'sunshine_hours':[1.]*4,
                              'shortwave_radiation':[2.]*4})
        frame['wet_day'] = frame.precipitation >= .1
        frame['high_temperature_day'] = frame.temperature_max >= 35
        a, b = [aggregate(g) for _,g in frame.groupby(frame.date.dt.year)]
        self.assertEqual(a.longest_dry_days,2)
        self.assertEqual(b.longest_dry_days,1)
        self.assertEqual(b.wet_days,1)
        self.assertEqual(a.high_temperature_days,1)
        self.assertAlmostEqual(a.precipitation+b.precipitation,.1)

    def test_complete_winter_and_incomplete_edges(self):
        dates = pd.date_range('2015-01-01','2025-12-31')
        frame = pd.DataFrame({'date':dates,'temperature_mean':10.,'temperature_max':20.,
                              'temperature_min':0.,'temperature_range':20.,'precipitation':1.,
                              'sunshine_hours':2.,'shortwave_radiation':3.,
                              'high_temperature_day':False,'wet_day':True})
        frame['year'] = frame.date.dt.year
        frame['month'] = frame.date.dt.month
        frame['season'] = frame.month.map({12:'冬季',1:'冬季',2:'冬季',3:'春季',4:'春季',5:'春季',
                                          6:'夏季',7:'夏季',8:'夏季',9:'秋季',10:'秋季',11:'秋季'})
        frame['season_year'] = frame.year + (frame.month == 12).astype(int)
        with tempfile.TemporaryDirectory() as folder, patch('pizhou_weather.settings.ROOT',Path(folder)):
            (Path(folder)/'outputs/tables').mkdir(parents=True)
            # Use a varying signal so correlation statistics are well defined.
            frame['temperature_mean'] += frame.month / 10 + frame.year / 1000
            frame['precipitation'] += frame.month / 100
            frame['sunshine_hours'] += frame.year / 1000
            frame['shortwave_radiation'] += frame.month / 100
            tables = analyze(frame)
        winter = tables['seasonal'].query("season == '冬季'").set_index('season_year')
        self.assertEqual(len(tables['seasonal']),43)
        self.assertEqual(set(winter.index),set(range(2016,2026)))
        self.assertEqual(winter.loc[2016,'days'],91)  # Dec 2015 + leap Feb 2016.
        self.assertEqual(winter.loc[2017,'days'],90)


if __name__ == '__main__':
    unittest.main()
