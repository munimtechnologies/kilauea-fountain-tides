# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""Offline tests for wait_hash.py (no network)."""
import os
import tempfile
import unittest

import wait_hash

HEAD = "event_id,episode,onset_utc,precision,source,note\n"


class TestCheckList(unittest.TestCase):
    def test_good_list(self):
        data = (HEAD + "K01,krafla,1975-12-20T12:00Z,day,EB2021,x\n"
                "A01,manda_hararo,2006-06-17T12:39Z,minute,Belachew,y\n").encode()
        problems, rows = wait_hash.check_list(data)
        self.assertEqual(problems, [])
        self.assertEqual(len(rows), 2)

    def test_day_row_must_be_noon(self):
        data = (HEAD + "K01,krafla,1975-12-20T10:00Z,day,EB2021,x\n").encode()
        problems, _ = wait_hash.check_list(data)
        self.assertTrue(any("12:00Z" in p for p in problems))

    def test_extra_comma_caught(self):
        data = (HEAD + "K01,krafla,1975-12-20T12:00Z,day,EB2021,x,y\n").encode()
        problems, _ = wait_hash.check_list(data)
        self.assertTrue(any("fields" in p for p in problems))

    def test_decluster(self):
        data = (HEAD + "K01,krafla,1976-10-31T02:00Z,minute,T,x\n"
                "K02,krafla,1976-10-31T10:00Z,minute,T,x\n").encode()
        problems, _ = wait_hash.check_list(data)
        self.assertTrue(any("12 h" in p for p in problems))

    def test_bad_header(self):
        problems, rows = wait_hash.check_list(b"id,episode\nK01,krafla\n")
        self.assertEqual(rows, [])
        self.assertTrue(problems)

    def test_real_list_if_present(self):
        here = os.path.dirname(os.path.abspath(__file__))
        p = os.path.join(here, "rift_onsets.csv")
        if not os.path.exists(p):
            self.skipTest("no rift_onsets.csv next to the test")
        with open(p, "rb") as f:
            problems, rows = wait_hash.check_list(f.read())
        self.assertEqual(problems, [])
        self.assertEqual(len(rows), 34)
        self.assertEqual(sum(1 for r in rows if r[3] in ("minute", "hour")), 17)

    def test_sha_of_file(self):
        with tempfile.TemporaryDirectory(prefix="mv2-waithash-") as d:
            p = os.path.join(d, "x.csv")
            with open(p, "wb") as f:
                f.write(b"abc")
            with open(p, "rb") as f:
                self.assertEqual(wait_hash.sha256_bytes(f.read()),
                                 "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")


if __name__ == "__main__":
    unittest.main()
