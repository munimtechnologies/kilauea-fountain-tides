# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
# Written by AI agents working in MV2's name. Offline tests for stage2_prep.py.
import base64
import hashlib
import os
import tempfile
import unittest

import stage2_prep as sp

LIST = b"event_id,episode,onset_utc,precision,source,note\nK01,krafla,1975-12-20T12:00Z,day,x,y\n"
CODE = {p: ("# code %s\n" % p).encode() for p in sp.CODE}


def b64(data):
    return base64.b64encode(hashlib.sha256(data).digest()).decode()


class FakeNet:
    def __init__(self, frozen_md=None, main_list=LIST, frozen_code=None):
        self.frozen_md = frozen_md
        self.main_list = main_list
        self.frozen_code = frozen_code if frozen_code is not None else CODE["rifts/rift_tides.py"]

    def __call__(self, url, tries=5, bust=False):
        if url.endswith("main/rifts/ONSETS-FROZEN.md"):
            if self.frozen_md is None:
                raise RuntimeError("404")
            return self.frozen_md.encode()
        if url.endswith("main/rifts/rift_onsets.csv"):
            return self.main_list
        if url.endswith(sp.PIN + "/rifts/rift_onsets.csv"):
            return LIST
        if url.startswith(sp.REPO + sp.FREEZE_COMMIT):
            return self.frozen_code
        for p, d in CODE.items():
            if url.endswith(sp.PIN + "/" + p):
                return d
        raise RuntimeError("unexpected url " + url)


class Stage2PrepTest(unittest.TestCase):
    def setUp(self):
        self._old = os.getcwd()
        self._td = tempfile.TemporaryDirectory(prefix="mv2-stage2-prep-test-")
        os.chdir(self._td.name)
        self._jsd = dict(sp.JSD_B64)
        sp.JSD_B64["rifts/rift_onsets.csv"] = b64(LIST)
        sp.JSD_B64["rifts/rift_tides.py"] = b64(CODE["rifts/rift_tides.py"])

    def tearDown(self):
        sp.JSD_B64.clear()
        sp.JSD_B64.update(self._jsd)
        os.chdir(self._old)
        self._td.cleanup()

    def run_main(self, net, tries=3):
        return sp.main(["--tries", str(tries), "--wait", "0"], fetcher=net, sleep=lambda s: None)

    def test_frozen_hash_rule(self):
        h = "ab" * 32
        self.assertEqual(sp.frozen_hash("x\nSHA-256 %s\n" % h), h)
        self.assertIsNone(sp.frozen_hash("no hash here " + h))
        self.assertEqual(sp.frozen_hash("SHA-256 of the list: `%s` then %s" % (h, "cd" * 32)), h)

    def test_hex_and_base64_agree(self):
        hx, bb = sp.digests(LIST)
        self.assertEqual(base64.b64decode(bb).hex(), hx)

    def test_match_returns_0(self):
        hx = hashlib.sha256(LIST).hexdigest()
        self.assertEqual(self.run_main(FakeNet("# t\nFROZEN\nSHA-256 %s\n" % hx)), 0)
        with open("rift_onsets.csv", "rb") as f:
            self.assertEqual(f.read(), LIST)

    def test_wrong_recorded_hash_returns_3(self):
        self.assertEqual(self.run_main(FakeNet("SHA-256 %s\n" % ("0" * 64))), 3)

    def test_missing_frozen_file_returns_4(self):
        self.assertEqual(self.run_main(FakeNet(None), tries=2), 4)

    def test_main_differs_from_pin_returns_2(self):
        hx = hashlib.sha256(LIST).hexdigest()
        self.assertEqual(self.run_main(FakeNet("SHA-256 %s" % hx, main_list=LIST + b"x\n")), 2)

    def test_code_changed_since_freeze_returns_2(self):
        hx = hashlib.sha256(LIST).hexdigest()
        self.assertEqual(self.run_main(FakeNet("SHA-256 %s" % hx, frozen_code=b"other\n")), 2)


if __name__ == "__main__":
    unittest.main()
