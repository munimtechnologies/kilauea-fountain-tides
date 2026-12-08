# SPDX-License-Identifier: Apache-2.0
import hashlib
import unittest

import check_csv

HEAD = "event_id,kind,onset_utc,precision,source,note\n"


def good(n=8):
    lines = [HEAD]
    for i in range(n):
        lines.append("D%02d,dike,2024-%02d-10T05:30Z,minute,src,\"a, b\"\n" % (i + 1, i + 1))
    lines.append("D99,dike,2025-07-16T12:00Z,day,src,x\n")
    return "".join(lines).encode("ascii")


class T(unittest.TestCase):
    def test_good(self):
        raw = good()
        r = check_csv.check(raw)
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(r["ig0_minute_hour"], 8)
        self.assertEqual(r["crlf"], 0)

    def test_crlf_and_bom_fail(self):
        self.assertFalse(check_csv.check(good().replace(b"\n", b"\r\n"))["ok"])
        self.assertFalse(check_csv.check(b"\xef\xbb\xbf" + good())["ok"])

    def test_day_not_noon(self):
        r = check_csv.check(good().replace(b"T12:00Z,day", b"T01:00Z,day"))
        self.assertFalse(r["ok"])

    def test_ig0_short(self):
        self.assertFalse(check_csv.check(good(7))["ok"])

    def test_decluster(self):
        raw = (HEAD + "A,dike,2024-01-10T05:30Z,minute,s,x\nB,dike,2024-01-10T10:30Z,minute,s,x\n").encode()
        r = check_csv.check(raw)
        self.assertEqual(r["declustered_out"], 1)


if __name__ == "__main__":
    unittest.main()
