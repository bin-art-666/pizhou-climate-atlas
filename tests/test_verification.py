import unittest
import math
from pizhou_weather.verification import parse_jma


class ReferenceParsingTests(unittest.TestCase):
    def test_missing_precipitation_is_not_zero(self):
        html = '<table><tr><td>2025年7月1日</td><td>30.1</td><td>35.0</td><td>25.1</td><td>--</td></tr>'
        html += '<tr><td>2025年7月2日</td><td>31.0</td><td>36.0</td><td>26.0</td><td>0.0</td></tr></table>'
        rows = parse_jma(html)
        self.assertTrue(math.isnan(rows.iloc[0].reference_precipitation))
        self.assertEqual(rows.iloc[1].reference_precipitation,0)

    def test_layout_change_fails_explicitly(self):
        with self.assertRaises(ValueError):
            parse_jma('<table><tr><td>2025年7月1日</td><td>30</td></tr></table>')
