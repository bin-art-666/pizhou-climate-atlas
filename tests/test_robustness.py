import unittest
import pandas as pd
from pizhou_weather.analysis.robustness import assess_robustness


class RobustnessTests(unittest.TestCase):
    def test_zero_settings_excluded_and_ties_retained(self):
        rows=[]
        for temp,days in [(33,[4,4]),(35,[1,3]),(37,[0,0])]:
            for year,value in zip([2022,2025],days):
                rows.append(dict(hot_threshold=temp,dry_limit=.1,min_days=3,year=year,event_days=value))
        summary,leaders=assess_robustness(pd.DataFrame(rows))
        summary=summary.set_index('year')
        self.assertEqual(summary.loc[2022,'top_or_tied_settings'],1)
        self.assertEqual(summary.loc[2025,'top_or_tied_settings'],2)
        self.assertTrue((summary.informative_settings==2).all())
        self.assertEqual(leaders.informative.sum(),2)
