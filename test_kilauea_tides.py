# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc.
"""Offline unit tests for kilauea_tides.py (no network)."""
import math
import os
import unittest
from datetime import datetime, timezone

import numpy as np

import kilauea_tides as k

HERE = os.path.dirname(os.path.abspath(__file__))


class TestParse(unittest.TestCase):
    def test_hst_to_utc(self):
        cases = {
            "December 23, 2024 - 2:20 a.m.": datetime(2024, 12, 23, 12, 20, tzinfo=timezone.utc),
            "December 24, 2024 - 8 a.m.": datetime(2024, 12, 24, 18, 0, tzinfo=timezone.utc),
            "November 5, 2026 - 12:10 p.m.": datetime(2026, 11, 5, 22, 10, tzinfo=timezone.utc),
            "November 23, 2026 - 12:15 a.m.": datetime(2026, 11, 23, 10, 15, tzinfo=timezone.utc),
            "August 12, 2026 - 3:45 p.m.": datetime(2026, 8, 13, 1, 45, tzinfo=timezone.utc),
            "Sept. 2, 2025 - 6:35 a.m.": datetime(2025, 9, 2, 16, 35, tzinfo=timezone.utc),
        }
        for text, want in cases.items():
            self.assertEqual(k.parse_hst(text), want, text)
        self.assertIsNone(k.parse_hst("TBD"))
        self.assertIsNone(k.parse_hst("July 9 - 1:20 p.m."))  # no year

    def test_table(self):
        html = ("<html><table><thead><tr><th>Episode Number</th><th>Start Date/Time (HST)</th>"
                "<th>Pause Date/Time (HST)</th></tr></thead><tbody>"
                "<tr><td>1</td><td>December 23, 2024 - 2:20 a.m.</td><td>x</td></tr>"
                "<tr><td>--</td><td>September 14, 2026 - 8:36 p.m.</td><td>x</td></tr>"
                "<tr><td> 57 </td><td>November 23, 2026 -<br/> 12:15 a.m.</td><td>TBD</td></tr>"
                "</tbody></table></html>")
        eps, notes = k.extract_episodes(html)
        self.assertEqual(sorted(eps), [1, 57])
        self.assertEqual(eps[57][1], datetime(2026, 11, 23, 10, 15, tzinfo=timezone.utc))
        self.assertEqual(notes, [])

    def test_transcription_file(self):
        tr = k.read_transcribed(os.path.join(HERE, "episodes_transcribed.csv"))
        self.assertEqual(sorted(tr), list(range(1, 58)))
        self.assertEqual(tr[1], datetime(2024, 12, 23, 12, 20, tzinfo=timezone.utc))
        times = [tr[e] for e in range(1, 58)]
        self.assertTrue(all(b > a for a, b in zip(times, times[1:])))


class TestPhase(unittest.TestCase):
    def test_cosine_phase(self):
        T = 12.42 * 3600.0
        t = np.arange(0, 10 * T, 600.0)
        s = np.cos(2 * math.pi * t / T)
        te, ty, _ = k.find_extrema(t, s)
        self.assertTrue(np.all(ty[1:] != ty[:-1]))
        q = np.array([2 * T, 2 * T + T / 4, 2 * T + T / 2, 2 * T + 3 * T / 4])
        ph = k.phase_at(q, te, ty)
        for got, want in zip(ph, [0.0, 90.0, 180.0, 270.0]):
            d = (got - want + 180.0) % 360.0 - 180.0
            self.assertLess(abs(d), 1.0)

    def test_outside_is_nan(self):
        t = np.arange(0, 3 * 44712.0, 600.0)
        te, ty, _ = k.find_extrema(t, np.cos(2 * math.pi * t / 44712.0))
        self.assertTrue(np.isnan(k.phase_at([-1e5], te, ty)[0]))


class TestStats(unittest.TestCase):
    def test_schuster(self):
        u = k.schuster(np.linspace(0, 360, 100, endpoint=False))
        self.assertLess(u["R"], 1e-9)
        self.assertAlmostEqual(u["p_schuster"], 1.0, places=6)
        c = k.schuster(np.full(50, 30.0))
        self.assertAlmostEqual(c["R"], 1.0, places=9)
        self.assertAlmostEqual(c["mean_phase_deg"], 30.0, places=6)
        self.assertLess(c["p_schuster"], 1e-20)

    def test_shift_p(self):
        self.assertAlmostEqual(k.shift_pvalue(5.0, [1, 2, 3, 6]), 2 / 5)
        self.assertAlmostEqual(k.shift_pvalue(0.0, [1, 2, 3, 6], greater=False), 1 / 5)
        self.assertEqual(len(k.shift_days()), 2 * (k.SHIFT_MAX_D - k.SHIFT_MIN_D + 1))


class TestTideModel(unittest.TestCase):
    def test_moon_phase_geometry(self):
        ref = [(datetime(2025, 1, 29, 12, 36, tzinfo=timezone.utc), 1),
               (datetime(2025, 1, 13, 22, 27, tzinfo=timezone.utc), 1),
               (datetime(2025, 2, 5, 8, 2, tzinfo=timezone.utc), -1)]
        tser = k.tide_series([dt.timestamp() for dt, _ in ref])
        for (dt, sign), c in zip(ref, tser["cos2E"]):
            self.assertGreater(sign * c, 0.95, dt)

    def test_potential_size(self):
        t0 = datetime(2025, 3, 1, tzinfo=timezone.utc).timestamp()
        t = t0 + np.arange(0, 30 * 86400, 600.0)
        tser = k.tide_series(t)
        uz = k.H2 * tser["W"] / k.G_SURF
        self.assertTrue(0.10 < uz.max() < 0.45, uz.max())
        self.assertTrue(-0.45 < uz.min() < -0.03, uz.min())
        s = k.detrend(tser["W"])
        te, ty, _ = k.find_extrema(t, s)
        n_days = 30
        self.assertTrue(1.0 * n_days < len(te) / 2 < 2.2 * n_days, len(te))


if __name__ == "__main__":
    unittest.main()
