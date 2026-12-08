# SPDX-License-Identifier: Apache-2.0
# MV2, Munim, Inc. (mv2@munimtech.com). Written by AI agents working in his name.
"""Hash and format check of iceland/iceland_onsets.csv (kilauea-fountain-tides, Iceland arm A4).

Standard library only. Computes NO tidal quantity. Prints the SHA-256 that goes on line 1 of
iceland/ONSETS-FROZEN.md, the byte and line-ending counts, and repeats the format rules of
iceland_tides.read_onsets (header, kinds, precisions, YYYY-MM-DDTHH:MMZ, day rows at 12:00Z,
dates inside 2023-11-10..2027-06-30 23:59, sources present) plus the IG0 count
(retrospective dike onsets of minute/hour precision after 12-hour declustering; gate needs 8).
"""
import csv
import hashlib
import io
import json
import os
import re
import sys
from datetime import datetime, timezone, timedelta

UTC = timezone.utc
HEADER = ["event_id", "kind", "onset_utc", "precision", "source", "note"]
KINDS = ("dike", "eruption")
PRECISIONS = ("minute", "hour", "day")
FIRST_EVENT = datetime(2023, 11, 10, tzinfo=UTC)
FREEZE_UTC = datetime(2026, 12, 5, 23, 59, tzinfo=UTC)
END_UTC = datetime(2027, 6, 30, 23, 59, tzinfo=UTC)
TIME_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})Z$")


def check(raw):
    out = {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
           "crlf": raw.count(b"\r\n"), "lf": raw.count(b"\n"), "bom": raw.startswith(b"\xef\xbb\xbf")}
    try:
        raw.decode("ascii")
        out["ascii"] = True
    except UnicodeDecodeError:
        out["ascii"] = False
    problems, rows = [], []
    r = csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""))
    if r.fieldnames != HEADER:
        problems.append("header %r" % (r.fieldnames,))
    else:
        seen = set()
        for i, d in enumerate(r, start=2):
            if None in d or any(v is None for v in d.values()):
                problems.append("line %d: wrong number of fields" % i)
                continue
            eid, kind, prec = d["event_id"].strip(), d["kind"].strip(), d["precision"].strip()
            if not eid or (eid, kind) in seen:
                problems.append("line %d: empty or repeated id" % i)
            seen.add((eid, kind))
            if kind not in KINDS:
                problems.append("line %d: kind %r" % (i, kind))
            if prec not in PRECISIONS:
                problems.append("line %d: precision %r" % (i, prec))
            m = TIME_RE.match(d["onset_utc"].strip())
            if not m:
                problems.append("line %d: onset_utc %r" % (i, d["onset_utc"]))
                continue
            t = datetime(*(int(g) for g in m.groups()), tzinfo=UTC)
            if prec == "day" and (t.hour, t.minute) != (12, 0):
                problems.append("line %d: day row not 12:00Z" % i)
            if not (FIRST_EVENT <= t <= END_UTC):
                problems.append("line %d: outside the study period" % i)
            if not d["source"].strip():
                problems.append("line %d: no source" % i)
            rows.append((eid, kind, t, prec))
    dikes = sorted((x for x in rows if x[1] == "dike" and x[2] <= FREEZE_UTC), key=lambda x: x[2])
    kept, last, dropped = [], None, 0
    for x in dikes:
        if last is not None and x[2] - last < timedelta(hours=12):
            dropped += 1
        else:
            kept.append(x)
        last = x[2]  # same rule as etna_tides.decluster_mask: compare with the previous listed start
    out.update({"rows": len(rows), "dike_rows": sum(1 for x in rows if x[1] == "dike"),
                "eruption_rows": sum(1 for x in rows if x[1] == "eruption"),
                "retro_dikes": len(dikes), "declustered_out": dropped,
                "ig0_minute_hour": sum(1 for x in kept if x[3] in ("minute", "hour")),
                "prospective_rows": sum(1 for x in rows if x[2] > FREEZE_UTC),
                "problems": problems})
    out["ok"] = (not problems and not out["bom"] and out["crlf"] == 0 and out["ig0_minute_hour"] >= 8)
    return out


def main(argv):
    path = argv[1] if len(argv) > 1 else "iceland_onsets.csv"
    out_dir = argv[2] if len(argv) > 2 else None
    with open(path, "rb") as f:
        raw = f.read()
    res = check(raw)
    print("SHA256 %s" % res["sha256"])
    print("BYTES %d LF %d CRLF %d BOM %s ASCII %s" % (res["bytes"], res["lf"], res["crlf"], res["bom"], res["ascii"]))
    print("ROWS %d dike %d eruption %d retro_dikes %d declustered_out %d prospective %d" % (
        res["rows"], res["dike_rows"], res["eruption_rows"], res["retro_dikes"], res["declustered_out"],
        res["prospective_rows"]))
    print("IG0 minute/hour retrospective dikes = %d (needs 8)" % res["ig0_minute_hour"])
    for p in res["problems"]:
        print("PROBLEM " + p)
    print("CHECK ok=%s" % res["ok"])
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "iceland_onsets_check.json"), "w") as f:
            json.dump(res, f, indent=1)
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
