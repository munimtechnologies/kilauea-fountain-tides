# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""Offline unit tests for rift_tides.py (arm A5). No onset list is read; no network."""
import csv
import os
import tempfile
import unittest
from datetime import datetime, timezone

import numpy as np

import rift_tides as rt

UTC = timezone.utc


def _csv(path, rows, header=None):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header or rt.CSV_HEADER)
        for r in rows:
            w.writerow(r)


class TestHelpers(unittest.TestCase):
    def test_tt_for_year(self):
        self.assertAlmostEqual(rt.tt_for_year(2009), 66.184)
        self.assertAlmostEqual(rt.tt_for_year(2005), 64.184)
        self.assertTrue(45.0 < rt.tt_for_year(1977) < 52.0)
        with self.assertRaises(ValueError):
            rt.tt_for_year(1999)

    def test_frozen_hash(self):
        h = "a" * 64
        self.assertEqual(rt.frozen_hash("x\nSHA-256: %s\n" % h), h)
        self.assertIsNone(rt.frozen_hash("no hash here"))

    def test_prereg_mark(self):
        self.assertTrue(rt.PREREG_MARK_RE.search("Status: FROZEN 2026-12-14 RIFTS"))
        self.assertTrue(rt.PREREG_MARK_RE.search("# FROZEN 2026-12-11 RIFTS: are the dike intrusions"))
        self.assertFalse(rt.PREREG_MARK_RE.search("DRAFT (not frozen)"))

    def test_two_sided(self):
        null = np.linspace(-1, 1, 201)
        ps, pn_, p2 = rt.two_sided(0.99, null)
        self.assertLess(ps, 0.02)
        self.assertGreater(pn_, 0.9)
        self.assertAlmostEqual(p2, 2 * ps)

    def test_bounds_are_sane(self):
        for ep, e in rt.EPISODES.items():
            self.assertLess(e["uz_max"][0], e["uz_max"][1], ep)
            self.assertLess(e["uz_min"][0], e["uz_min"][1], ep)
            self.assertGreater(e["uz_max"][0], 0.0, ep)
            self.assertLess(e["uz_min"][1], 0.0, ep)


class TestOnsets(unittest.TestCase):
    def test_read_good_and_bad(self):
        with tempfile.TemporaryDirectory(prefix="mv2-rift-test-") as d:
            p = os.path.join(d, "x.csv")
            _csv(p, [
                ["K01", "krafla", "1977-04-27T12:00Z", "day", "test", ""],
                ["K02", "krafla", "1978-01-07T03:10Z", "hour", "test", ""],
                ["M01", "manda_hararo", "2007-08-14T05:20Z", "minute", "test", ""],
                ["M02", "manda_hararo", "2007-08-15T05:20Z", "day", "test", "not at noon"],
                ["M03", "manda_hararo", "2003-01-01T00:00Z", "hour", "test", "outside"],
                ["X01", "etna", "2007-08-14T05:20Z", "hour", "test", "bad episode"],
                ["K02", "krafla", "1979-01-07T03:10Z", "hour", "test", "repeated id"],
                ["K03", "krafla", "1979-01-07T03:10Z", "hour", "", "no source"],
            ])
            rows, problems = rt.read_onsets(p)
        ids = [r["event_id"] for r in rows]
        self.assertEqual(ids[:3], ["K01", "K02", "M01"])
        self.assertEqual(len(problems), 5)

    def test_header_checked(self):
        with tempfile.TemporaryDirectory(prefix="mv2-rift-test-") as d:
            p = os.path.join(d, "x.csv")
            _csv(p, [], header=["id", "episode"])
            rows, problems = rt.read_onsets(p)
        self.assertEqual(rows, [])
        self.assertEqual(len(problems), 1)

    def test_select_declusters_per_episode(self):
        def r(eid, ep, y, mo, d, h, prec):
            return {"event_id": eid, "episode": ep, "utc": datetime(y, mo, d, h, 0, tzinfo=UTC),
                    "precision": prec, "source": "t", "note": ""}
        rows = [r("K1", "krafla", 1977, 4, 27, 12, "day"),
                r("K2", "krafla", 1977, 4, 27, 20, "hour"),     # 8 h later: dropped
                r("K3", "krafla", 1978, 1, 7, 3, "hour"),
                r("M1", "manda_hararo", 2007, 8, 14, 5, "minute")]
        all_, dropped = rt.select(rows)
        self.assertEqual([x["event_id"] for x in all_], ["K1", "K3", "M1"])
        self.assertEqual(dropped, 1)
        ph, _ = rt.select(rows, rt.PHASE_PRECISIONS)
        self.assertEqual([x["event_id"] for x in ph], ["K3", "M1"])


class TestFreezeCheck(unittest.TestCase):
    def test_check_frozen_offline(self):
        body = b"event_id,episode,onset_utc,precision,source,note\n"
        h = rt.sha256_bytes(body)
        pages = {rt.ONSETS_REPO_PATH: body,
                 rt.FROZEN_REPO_PATH: ("SHA-256 %s\n" % h).encode(),
                 rt.PREREG_REPO_PATH: b"Status: FROZEN 2026-12-14 RIFTS\n"}

        def fake(url):
            return pages[url[len(rt.REPO_RAW):]]

        with tempfile.TemporaryDirectory(prefix="mv2-rift-test-") as d:
            p = os.path.join(d, "rift_onsets.csv")
            with open(p, "wb") as f:
                f.write(body)
            self.assertTrue(rt.check_frozen(p, fetcher=fake)["ok"])
            pages[rt.PREREG_REPO_PATH] = b"DRAFT\n"
            self.assertFalse(rt.check_frozen(p, fetcher=fake)["ok"])


class TestStatistics(unittest.TestCase):
    def _fake_tide(self):
        g = np.arange(0.0, 1000 * 86400.0, 600.0)
        syn = 29.530589 * 86400.0
        return {"grid_t": g, "cos2E": np.cos(4 * np.pi * g / syn)}

    def test_fortnightly_locked_and_random(self):
        tide = self._fake_tide()
        syn = 29.530589 * 86400.0
        half = syn / 2.0
        t0 = np.ceil(400 * 86400.0 / half) * half
        t = t0 + np.arange(14) * half          # exactly on spring peaks, 400-600 d
        groups = [(tide, list(range(len(t))))]
        shifts = [k for k in range(-365, 366) if abs(k) >= 4]
        r = rt.fortnightly(t, groups, shifts, n_draws=2000, seed=1)
        self.assertGreater(r["C"], 0.99)
        self.assertLess(r["p_two"], 0.01)
        # the whole-list joint shift keeps C high near whole half-months: weaker, as documented
        self.assertGreater(r["report_whole_list"]["p_spring"], r["p_spring"])
        rng = np.random.default_rng(5)
        t2 = rng.uniform(400, 430, 14) * 86400.0
        r2 = rt.fortnightly(t2, [(tide, list(range(14)))], shifts, n_draws=2000, seed=1)
        self.assertEqual(r2["n"], 14)
        self.assertLess(abs(r2["C"]), 0.9)
        self.assertTrue(0.0 < r2["p_two"] <= 1.0)

    def test_verdict_labels(self):
        v = rt.verdict({"n": 20, "p_two": 0.5}, {"n": 9, "p_schuster": 0.01, "p_independent_shift": 0.01}, True)
        self.assertEqual(v["label"], "P6 NULL; P7 POSITIVE")
        v = rt.verdict({"n": 10, "p_two": 0.001}, {"n": 3}, True)
        self.assertEqual(v["label"], "P6 UNDERPOWERED (report only); P7 UNDERPOWERED (report only)")
        v = rt.verdict({"n": 20, "p_two": 0.001}, {"n": 9}, False)
        self.assertTrue(v["label"].startswith("TIDE MODEL CHECK FAILED"))


class TestTideModel(unittest.TestCase):
    """Real body tide on short grids at both sites (pyerfa)."""

    def test_selftest(self):
        s = rt.run_selftest(n_draws=1000)
        for ep, g in s["gates"].items():
            self.assertTrue(g["refs_ok"], (ep, g))
        self.assertGreater(s["locked_phase"]["R"], 0.9)
        self.assertLessEqual(s["locked_phase"]["p_independent_shift"], rt.ALPHA)
        self.assertGreater(s["locked_spring"]["C"], 0.9)
        self.assertLessEqual(s["locked_spring"]["p_spring"], rt.ALPHA)
        self.assertTrue(s["selftest_pass"])

    def test_gate_only_on_short_grid(self):
        """The gate-only writer on a short grid (uz bounds are not asserted on a short grid)."""
        with tempfile.TemporaryDirectory(prefix="mv2-rift-test-") as d:
            tide = rt.build_tide("manda_hararo", rt.SELFTEST_GRIDS["manda_hararo"])
            g = rt.gate("manda_hararo", tide)
            self.assertTrue(g["refs_ok"])
            self.assertIn("uz_max_m", g)
            rt._write(d, "rift_gates.json", {"RG1": {"manda_hararo": g}})
            self.assertTrue(os.path.exists(os.path.join(d, "rift_gates.json")))


if __name__ == "__main__":
    unittest.main()
