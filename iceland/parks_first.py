#!/usr/bin/env python3
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""Report-only "Parks-first" variant of the Iceland arm (A4), declared in
findings/2026-12-08-iceland-list-built.md section 3 before any Iceland tide was computed.

D01-D09 take the start times printed in Parks et al. 2025 Table 1 (EPSL 658, 119324; minute precision;
the table states no time zone and Iceland keeps UTC all year). D10 and D11 stay as in iceland_onsets.csv.
Same site, tide, selection rules, statistics and shifts as iceland_tides.py; nothing here changes a frozen
rule or a verdict. It shows how much P1 (phase clustering) and P2 (fortnightly) depend on which source
defines "onset". Refuses to run unless the frozen list checks out in public, so it cannot run before stage 2.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import iceland_tides as ic  # noqa: E402

VERSION = "0.1.0"
SOURCE = "Parks et al. 2025 EPSL 658 119324 Table 1"

# Table 1 "Start time" rows 1-9, as copied word for word on 2026-12-08 (findings/2026-12-08-iceland-list-built.md).
PARKS = {
    "D01": "2023-11-10T16:55Z",
    "D02": "2023-12-18T20:47Z",
    "D03": "2024-01-14T02:55Z",
    "D04": "2024-02-08T05:07Z",
    "D05": "2024-03-02T14:37Z",
    "D06": "2024-03-16T19:29Z",
    "D07": "2024-05-29T10:42Z",
    "D08": "2024-08-22T20:48Z",
    "D09": "2024-11-20T22:20Z",
}


def substitute(rows):
    """Copy of rows with D01-D09 dike onsets replaced by the Parks times (minute precision).
    Returns (new rows, list of (event_id, Parks minus original in minutes))."""
    out, changed = [], []
    for r in rows:
        r2 = dict(r)
        if r["kind"] == "dike" and r["event_id"] in PARKS:
            new = ic.parse_utc(PARKS[r["event_id"]])
            changed.append((r["event_id"], (new - r["utc"]).total_seconds() / 60.0))
            r2["utc"], r2["precision"], r2["source"] = new, "minute", SOURCE
            r2["prospective"] = new > ic.FREEZE_UTC
        out.append(r2)
    return out, changed


def run(rows, tide):
    """P1 and P2 of the retrospective dike list, by the frozen rules, plus each P1 onset's phase."""
    p1, dropped = ic.select(rows, "dike", ("minute", "hour"), False)
    p2, _ = ic.select(rows, "dike", ic.PRECISIONS, False)
    res = ic.analyse(tide, [r["utc"].timestamp() for r in p1], [r["utc"].timestamp() for r in p2])
    block = ic.et.strip_private(res)
    block["declustered_out"] = dropped
    block["phases_deg"] = {r["event_id"]: float(ph) for r, ph in zip(p1, res["_phase"])}
    block["onsets_p1"] = [[r["event_id"], ic.iso(r["utc"]), r["precision"]] for r in p1]
    block["verdict_by_frozen_rules_report_only"] = ic.verdict(res, True)
    return block


def circ_diff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--onsets", default=os.path.join(HERE, "iceland_onsets.csv"))
    ap.add_argument("--out-dir", default="out")
    a = ap.parse_args(argv)
    if getattr(ic.kt, "VERSION", None) != ic.KT_VERSION_REQUIRED:
        print("WRONG kilauea_tides VERSION %r" % getattr(ic.kt, "VERSION", None))
        return 2
    fz = ic.check_frozen(a.onsets)
    print("FROZEN ok=%s" % fz["ok"])
    if not fz["ok"]:
        print("REFUSED: onset list not frozen in public")
        return 3
    rows, problems = ic.read_onsets(a.onsets)
    if problems:
        print("PROBLEMS %d" % len(problems))
        return 4
    tide = ic.build_tide()
    imo = run(rows, tide)
    prows, changed = substitute(rows)
    parks = run(prows, tide)
    both = sorted(set(imo["phases_deg"]) & set(parks["phases_deg"]))
    diffs = {e: circ_diff(parks["phases_deg"][e], imo["phases_deg"][e]) for e in both}
    summary = {"version": VERSION, "report_only": True, "frozen": fz, "parks_times": PARKS,
               "minutes_parks_minus_list": changed, "imo_first_as_frozen": imo, "parks_first": parks,
               "phase_diff_deg": diffs,
               "max_abs_phase_diff_deg": float(max(diffs.values())) if diffs else None}
    os.makedirs(a.out_dir, exist_ok=True)
    with open(os.path.join(a.out_dir, "parks_first_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1, sort_keys=True, default=str)
    for name, b in (("IMO-FIRST", imo), ("PARKS-FIRST", parks)):
        e1, p2 = b.get("E1", {}), b.get("P2", {})
        print("PF %s n1=%d R=%.4f p_schuster=%.4g p_shift=%.4g mean_phase=%.1f n2=%d C=%.4f p_two=%.4g" % (
            name, b.get("n_e1_finite", 0), e1.get("R", float("nan")), e1.get("p_schuster", float("nan")),
            e1.get("p_shift", float("nan")), e1.get("mean_phase_deg", float("nan")), p2.get("n", 0),
            p2.get("C", float("nan")), p2.get("p_two", float("nan"))))
    print("PF DIFF events=%d max_abs_phase_diff_deg=%s minutes=%s" % (
        len(both), summary["max_abs_phase_diff_deg"], json.dumps([[e, m] for e, m in changed])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
