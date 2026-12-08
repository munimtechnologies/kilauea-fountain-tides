#!/usr/bin/env python3
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""pooled_fortnightly.py -- test P4 of kilauea-fountain-tides: the pooled fortnightly (spring/neap)
test across all four arms, exactly as defined in iceland/PREREG-ICELAND.md section 5 (frozen
2026-12-05, before any Etna or historical number was read).

  Lists   Kilauea 2024-26 P2 list (results/kft-v1/kft_onsets.csv, set = retrospective),
          Etna E2 list (results/etna-tides-v2/out/etna_onset_phases.csv, every row),
          historical Kilauea H2 list (results/hist-tides-v1/out/hist_onset_phases.csv, every row),
          Iceland retrospective dike list (iceland/iceland_onsets.csv, selected by the frozen
          iceland_tides.select(rows, "dike", all precisions, prospective=False)).
  Statistic  C_pool = mean of cos 2E over all onsets, one weight per onset (E = Sun-Moon
          elongation; cos 2E = +1 at new and full moon, -1 at the quarters; it does not depend
          on the site, see kilauea_tides.tide_series).
  Null    the SAME integer-day shift k applied to every list at once, k over the 724 shifts of
          kilauea_tides.shift_days() (+-4..365 d).
  p       p_two = min(1, 2 * min(p_spring, p_neap)), each one-sided p = (1 + k) / (1 + N).
  Pass    p_two <= 0.025.
  Report only  equal weight per arm (mean of the four arm means, same joint shifts), and C per
          arm next to its median interval between listed onsets (the loading-rate covariate).

cos 2E is evaluated exactly at every onset time and every shifted time with the pinned model
kilauea_tides.py 0.1.0 (commit 17185d76); the arms interpolated a 10-minute grid of the same
function, so a per-arm reproduction check compares the recomputed unshifted C with each arm's
graded C (tolerance 0.001) and the per-onset values with the cos2E column of each arm's file.

Modes
  --check-arms   per-arm reproduction only (Kilauea, Etna, historical). No pooled statistic and no
                 null distribution are computed, so P4 stays ungraded until the Iceland list is frozen.
  (default)      grade P4. Refuses (exit 3) unless iceland_onsets.csv matches the SHA-256 on line 1
                 of ONSETS-FROZEN.md, and (exit 4) if any reproduction check fails.
Standard library + numpy + pyerfa (through kilauea_tides.py).
"""
import argparse
import csv
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), "etna"),
           os.path.join(os.path.dirname(HERE), "iceland")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

VERSION = "0.1.0"
UTC = timezone.utc
ALPHA = 0.025
DAY = 86400.0
C_TOL = 0.001          # recomputed vs graded arm C
ROW_TOL = 0.002        # recomputed vs file cos2E per onset (file values are rounded to 4 decimals)

# Graded values of the three finished arms (results/three-arm-summary.json); n and C must reproduce.
GRADED = {
    "kilauea_2024_26": {"n": 57, "C": 0.004},
    "etna_2020_22": {"n": 60, "C": -0.0531},
    "kilauea_1959_86": {"n": 75, "C": 0.0751},
}
ARM_ORDER = ("kilauea_2024_26", "etna_2020_22", "kilauea_1959_86", "iceland_2023_25")


def parse_iso(text):
    return datetime.strptime(text.strip(), "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC)


def read_phase_file(path, keep):
    """Rows of a graded arm file: list of (unix time, cos2E from the file or nan)."""
    out = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not keep(r):
                continue
            c = (r.get("cos2E") or "").strip()
            out.append((parse_iso(r["onset_utc"]).timestamp(), float(c) if c else float("nan")))
    out.sort()
    return out


ARM_KEEP = {
    "kilauea_2024_26": lambda r: (r.get("set") or "").strip() == "retrospective",
    "etna_2020_22": lambda r: True,
    "kilauea_1959_86": lambda r: True,
}


def iceland_rows(onsets_csv):
    """Iceland retrospective dike list for P2/P4, by the frozen iceland_tides rules."""
    import iceland_tides as ic
    rows, problems = ic.read_onsets(onsets_csv)
    if problems:
        return None, problems
    sel, dropped = ic.select(rows, "dike", ic.PRECISIONS, False)
    return [(r["utc"].timestamp(), float("nan")) for r in sel], {"declustered_out": dropped}


def frozen_ok(onsets_csv, frozen_md):
    """Local check: SHA-256 of the list equals the first 64-hex token after 'SHA-256' in the md."""
    import re
    with open(onsets_csv, "rb") as f:
        h = hashlib.sha256(f.read()).hexdigest()
    with open(frozen_md, encoding="utf-8") as f:
        text = f.read()
    i = text.find("SHA-256")
    m = re.search(r"\b([0-9a-f]{64})\b", text[i:]) if i >= 0 else None
    return {"local_sha256": h, "frozen_sha256": m.group(1) if m else None,
            "ok": bool(m and m.group(1) == h)}


def default_cos2e(times):
    import kilauea_tides as kt
    return np.asarray(kt.tide_series(np.asarray(times, dtype=float))["cos2E"], dtype=float)


def default_shifts():
    import kilauea_tides as kt
    return kt.shift_days()


def one_sided(obs, null, greater=True):
    """(1 + k) / (1 + N), k = null values at least as extreme (same rule as kilauea_tides)."""
    null = np.asarray(null, dtype=float)
    null = null[np.isfinite(null)]
    k = int(np.sum(null >= obs)) if greater else int(np.sum(null <= obs))
    return (1 + k) / (1 + len(null))


def shifted_matrix(times, shifts, cos2e):
    """(len(shifts), n) matrix of cos 2E at t_i + k days."""
    t = np.asarray(times, dtype=float)
    k = np.asarray(shifts, dtype=float)
    T = t[None, :] + k[:, None] * DAY
    return cos2e(T.ravel()).reshape(T.shape)


def pooled_test(arm_times, shifts, cos2e):
    """arm_times: dict arm -> array of unix times. Returns the P4 block and per-arm details."""
    names = [a for a in ARM_ORDER if a in arm_times]
    per = {}
    sums, counts, means_null = 0.0, 0, []
    null_sum = np.zeros(len(shifts))
    for a in names:
        t = np.asarray(arm_times[a], dtype=float)
        c0 = cos2e(t)
        M = shifted_matrix(t, shifts, cos2e)
        per[a] = {"n": int(len(t)), "C": float(np.mean(c0)),
                  "C_null_q025": float(np.quantile(M.mean(axis=1), 0.025)),
                  "C_null_q975": float(np.quantile(M.mean(axis=1), 0.975))}
        sums += float(np.sum(c0))
        counts += len(t)
        null_sum += M.sum(axis=1)
        means_null.append(M.mean(axis=1))
    C = sums / counts
    nullC = null_sum / counts
    p_spring = one_sided(C, nullC, True)
    p_neap = one_sided(C, nullC, False)
    p_two = min(1.0, 2.0 * min(p_spring, p_neap))
    eq = float(np.mean([per[a]["C"] for a in names]))
    eq_null = np.mean(np.vstack(means_null), axis=0)
    eq_ps, eq_pn = one_sided(eq, eq_null, True), one_sided(eq, eq_null, False)
    P4 = {"n": counts, "arms": names, "C_pool": C, "p_spring": p_spring, "p_neap": p_neap,
          "p_two": p_two, "pass": bool(p_two <= ALPHA), "direction": "spring" if C > 0 else "neap",
          "C_null_q025": float(np.quantile(nullC, 0.025)), "C_null_q975": float(np.quantile(nullC, 0.975)),
          "n_shifts": len(shifts)}
    report = {"equal_weight_per_arm": {"C": eq, "p_two": min(1.0, 2.0 * min(eq_ps, eq_pn))},
              "per_arm": per}
    return P4, report


def median_interval_days(times):
    t = np.sort(np.asarray(times, dtype=float))
    return float(np.median(np.diff(t)) / DAY) if len(t) > 1 else None


def reproduce(arm, rows, cos2e):
    """Recomputed n and C against the graded values, and per-row against the file's cos2E."""
    t = np.array([r[0] for r in rows], dtype=float)
    fc = np.array([r[1] for r in rows], dtype=float)
    c = cos2e(t)
    both = np.isfinite(fc)
    d = float(np.max(np.abs(c[both] - fc[both]))) if both.any() else None
    g = GRADED.get(arm)
    out = {"n": int(len(t)), "C": float(np.mean(c)), "max_row_diff": d,
           "rows_ok": bool(d is None or d <= ROW_TOL)}
    if g:
        out["graded_n"], out["graded_C"] = g["n"], g["C"]
        out["ok"] = bool(out["rows_ok"] and g["n"] == len(t) and abs(g["C"] - out["C"]) <= C_TOL)
    else:
        out["ok"] = out["rows_ok"]
    return out, t


def main(argv=None, cos2e=None, shifts=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--kilauea", default="kft_onsets.csv")
    ap.add_argument("--etna", default="etna_onset_phases.csv")
    ap.add_argument("--historical", default="hist_onset_phases.csv")
    ap.add_argument("--iceland", default="iceland_onsets.csv")
    ap.add_argument("--frozen", default="ONSETS-FROZEN.md")
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--check-arms", action="store_true")
    a = ap.parse_args(argv)
    cos2e = cos2e or default_cos2e
    os.makedirs(a.out_dir, exist_ok=True)
    files = {"kilauea_2024_26": a.kilauea, "etna_2020_22": a.etna, "kilauea_1959_86": a.historical}
    checks, times = {}, {}
    for arm, path in files.items():
        checks[arm], times[arm] = reproduce(arm, read_phase_file(path, ARM_KEEP[arm]), cos2e)
        print("ARM %s %s" % (arm, json.dumps(checks[arm], sort_keys=True)), flush=True)
    all_ok = all(c["ok"] for c in checks.values())
    summary = {"version": VERSION, "reproduction": checks, "reproduction_ok": all_ok}
    if a.check_arms:
        summary["mode"] = "check-arms (no pooled statistic, no null computed)"
        _write(a.out_dir, summary)
        print("CHECK_ARMS ok=%s" % all_ok)
        return 0 if all_ok else 4
    fz = frozen_ok(a.iceland, a.frozen)
    summary["iceland_frozen"] = fz
    if not fz["ok"]:
        _write(a.out_dir, summary)
        print("REFUSED: Iceland list not frozen (hash mismatch)")
        return 3
    ice, info = iceland_rows(a.iceland)
    if ice is None:
        summary["iceland_problems"] = info
        _write(a.out_dir, summary)
        print("REFUSED: Iceland list problems %d" % len(info))
        return 4
    checks["iceland_2023_25"], times["iceland_2023_25"] = reproduce("iceland_2023_25", ice, cos2e)
    summary["iceland_selection"] = info
    if not all_ok:
        _write(a.out_dir, summary)
        print("REFUSED: an arm did not reproduce")
        return 4
    shifts = shifts if shifts is not None else default_shifts()
    P4, report = pooled_test(times, shifts, cos2e)
    for arm in report["per_arm"]:
        report["per_arm"][arm]["median_interval_days"] = median_interval_days(times[arm])
    summary["P4"], summary["report_only"] = P4, report
    _write(a.out_dir, summary)
    print("PRIMARY P4 n=%d C_pool=%.4f p_spring=%.4g p_neap=%.4g p_two=%.4g pass=%s" % (
        P4["n"], P4["C_pool"], P4["p_spring"], P4["p_neap"], P4["p_two"], P4["pass"]))
    print("REPORT equal_weight C=%.4f p_two=%.4g" % (report["equal_weight_per_arm"]["C"],
                                                    report["equal_weight_per_arm"]["p_two"]))
    return 0


def _write(out_dir, obj):
    with open(os.path.join(out_dir, "pooled_fortnightly_summary.json"), "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True)


if __name__ == "__main__":
    sys.exit(main())
