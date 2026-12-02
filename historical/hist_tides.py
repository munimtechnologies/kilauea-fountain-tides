#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
"""hist_tides.py -- stage 2 of the historical Kilauea arm
(historical/PREREG-HISTORICAL.md, frozen 2026-12-02).

Were the fountaining episodes of Kilauea Iki (1959, S1), Mauna Ulu (1969, S2) and
Pu'u 'O'o (1983-86, S3) timed by Earth tides?

This file was written on 2026-12-02, BEFORE the stage-1 onset list
(historical/hist_onsets.csv) existed, so the analysis code is fixed blind to the data.
It is bound by PREREG-HISTORICAL.md; where that document and this code differ, the
document wins and the difference is disclosed as a dated addendum.

Tide model: kilauea_tides.py v0.1.0 imported UNCHANGED (tide_series, detrend,
find_extrema, phase_at, schuster, shift_pvalue, shift_days); only its module constants
SITE_LAT / SITE_LON / SITE_H / TT_MINUS_UTC are set per sequence and per year, and
restored afterwards.

Input (stage 1, committed with its SHA-256 in historical/ONSETS-FROZEN.md before this
runs): historical/hist_onsets.csv with columns
  sequence   S1 | S2 | S3
  episode    as printed (S3 episodes 1-47 as integers)
  start_hst  YYYY-MM-DD HH:MM (minute/hour rows) or YYYY-MM-DD (day rows)
  start_utc  YYYY-MM-DD HH:MM (may be empty for day rows)
  precision  minute | hour | day
  source, source_row, note
  (optional) max_height_m  -- used only for the report-only height split

The run refuses to compute anything unless the local CSV, the public raw CSV on GitHub
and the hash written in the public ONSETS-FROZEN.md are the same (--selftest skips the
onsets entirely and only runs the model gate HG1).

Standard library + numpy + pyerfa only.
"""
import argparse
import contextlib
import csv
import hashlib
import json
import math
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.dirname(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

import kilauea_tides as kt  # noqa: E402

VERSION = "0.1.0"
KT_VERSION_REQUIRED = "0.1.0"
UTC = timezone.utc
REPO_RAW = "https://raw.githubusercontent.com/munimtechnologies/kilauea-fountain-tides/main/"
ONSETS_REPO_PATH = "historical/hist_onsets.csv"
FROZEN_REPO_PATH = "historical/ONSETS-FROZEN.md"
PREREG_REPO_PATH = "historical/PREREG-HISTORICAL.md"
PREREG_MARK = "FROZEN 2026-12-02"
HST_OFFSET_H = 10            # UTC = HST + 10 h (no daylight time in Hawaii since 1947)
DECLUSTER_H = 12.0
ALPHA = 0.025
HG0_MIN = 50
HG0_UNDERPOWERED_MIN = 30
PRECISIONS = ("minute", "hour", "day")
GRID_STEP_S = 600.0

SEQUENCES = {
    "S1": {"name": "Kilauea Iki 1959", "lat": 19.417, "lon": -155.250, "h": 1100.0,
           "grid": (datetime(1958, 10, 1, tzinfo=UTC), datetime(1961, 1, 1, tzinfo=UTC))},
    "S2": {"name": "Mauna Ulu 1969", "lat": 19.366, "lon": -155.246, "h": 980.0,
           "grid": (datetime(1968, 4, 1, tzinfo=UTC), datetime(1971, 1, 1, tzinfo=UTC))},
    "S3": {"name": "Pu'u 'O'o 1983-86", "lat": 19.388, "lon": -155.106, "h": 720.0,
           "grid": (datetime(1981, 12, 1, tzinfo=UTC), datetime(1987, 8, 1, tzinfo=UTC))},
}

# Delta-T = TT - UT1 (s) at the start of each year, from the standard historical table
# (IERS / USNO / Espenak-Meeus values). An error of a few seconds moves a semidiurnal
# phase by hundredths of a degree (PREREG-HISTORICAL.md). UT1 - UTC is ignored (< 1 s).
DELTA_T = {
    1955: 31.07, 1956: 31.35, 1957: 31.68, 1958: 32.18, 1959: 32.68, 1960: 33.15,
    1961: 33.59, 1962: 34.00, 1963: 34.47, 1964: 35.03, 1965: 35.73, 1966: 36.54,
    1967: 37.43, 1968: 38.29, 1969: 39.20, 1970: 40.18, 1971: 41.17, 1972: 42.23,
    1973: 43.37, 1974: 44.49, 1975: 45.48, 1976: 46.46, 1977: 47.52, 1978: 48.53,
    1979: 49.59, 1980: 50.54, 1981: 51.38, 1982: 52.17, 1983: 52.96, 1984: 53.79,
    1985: 54.34, 1986: 54.87, 1987: 55.32, 1988: 55.82, 1989: 56.30, 1990: 56.86,
}

# HG1 reference moments (UTC), checked against timeanddate.com on 2026-12-02:
# full moon 1959-11-15 09:41, new moon 1959-11-30 08:45, first quarter 1959-12-07 02:11.
HG1_1959 = {
    "new_moon_1959-11-30T08:46Z": (datetime(1959, 11, 30, 8, 46, tzinfo=UTC), 1),
    "full_moon_1959-11-15T09:42Z": (datetime(1959, 11, 15, 9, 42, tzinfo=UTC), 1),
    "first_quarter_1959-12-07T02:12Z": (datetime(1959, 12, 7, 2, 12, tzinfo=UTC), -1),
}
HG1_2025 = {
    "new_moon_2025-01-29T12:36Z": (datetime(2025, 1, 29, 12, 36, tzinfo=UTC), 1),
    "full_moon_2025-01-13T22:27Z": (datetime(2025, 1, 13, 22, 27, tzinfo=UTC), 1),
    "first_quarter_2025-02-05T08:02Z": (datetime(2025, 2, 5, 8, 2, tzinfo=UTC), -1),
}
GRID_2025 = (datetime(2024, 12, 1, tzinfo=UTC), datetime(2025, 3, 1, tzinfo=UTC))


# ------------------------------------------------------------------ helpers
def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%MZ")


def decimal_year(dt):
    y0 = datetime(dt.year, 1, 1, tzinfo=UTC)
    y1 = datetime(dt.year + 1, 1, 1, tzinfo=UTC)
    return dt.year + (dt - y0).total_seconds() / (y1 - y0).total_seconds()


def delta_t(year_float):
    ys = sorted(DELTA_T)
    return float(np.interp(year_float, ys, [DELTA_T[y] for y in ys]))


@contextlib.contextmanager
def kt_constants(lat=None, lon=None, h=None, tt_minus_utc=None):
    """Temporarily set kilauea_tides module constants; always restored."""
    saved = (kt.SITE_LAT, kt.SITE_LON, kt.SITE_H, kt.TT_MINUS_UTC)
    try:
        if lat is not None:
            kt.SITE_LAT = lat
        if lon is not None:
            kt.SITE_LON = lon
        if h is not None:
            kt.SITE_H = h
        if tt_minus_utc is not None:
            kt.TT_MINUS_UTC = tt_minus_utc
        yield
    finally:
        kt.SITE_LAT, kt.SITE_LON, kt.SITE_H, kt.TT_MINUS_UTC = saved


def binom_sf(k, n):
    """One-sided P(X >= k) for X ~ Binomial(n, 1/2)."""
    if n <= 0:
        return 1.0
    return sum(math.comb(n, j) for j in range(max(k, 0), n + 1)) / 2.0 ** n


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def frozen_hash(md_text):
    """First 64-hex-digit token after the first 'SHA-256' / 'SHA256' in the text."""
    text = md_text or ""
    mark = re.search(r"SHA-?256", text, re.IGNORECASE)
    if not mark:
        return None
    m = re.search(r"(?<![0-9a-fA-F])([0-9a-fA-F]{64})(?![0-9a-fA-F])", text[mark.end():])
    return m.group(1).lower() if m else None


# ------------------------------------------------------------------ onsets
def parse_local(text):
    """'1959-11-14 20:08' / '1959-11-14T20:08' / '1959-11-14' -> (naive datetime, has_time)."""
    t = (text or "").strip().replace("T", " ").rstrip("Zz").strip()
    for fmt, has_time in (("%Y-%m-%d %H:%M", True), ("%Y-%m-%d", False)):
        try:
            return datetime.strptime(t, fmt), has_time
        except ValueError:
            continue
    return None, False


def episode_int(ep):
    m = re.match(r"^\s*(\d{1,3})", ep or "")
    return int(m.group(1)) if m else None


def read_onsets(path):
    """Return (rows, problems). Each row: dict with seq, episode, ep_int, precision,
    utc (aware), height (float or None), source_row. Day rows are placed at 12:00 HST."""
    rows, problems = [], []
    with open(path, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        need = {"sequence", "episode", "start_hst", "start_utc", "precision"}
        missing = need - set(rd.fieldnames or [])
        if missing:
            return [], ["missing columns: %s" % ", ".join(sorted(missing))]
        for i, r in enumerate(rd, start=2):
            seq = (r.get("sequence") or "").strip()
            prec = (r.get("precision") or "").strip().lower()
            ep = (r.get("episode") or "").strip()
            if seq not in SEQUENCES:
                problems.append("line %d: unknown sequence %r" % (i, seq))
                continue
            if prec not in PRECISIONS:
                problems.append("line %d: unknown precision %r" % (i, prec))
                continue
            local, has_time = parse_local(r.get("start_hst"))
            if local is None:
                problems.append("line %d: start_hst not parsed: %r" % (i, r.get("start_hst")))
                continue
            if prec == "day":
                local = datetime(local.year, local.month, local.day, 12, 0)
            elif not has_time:
                problems.append("line %d: precision %s but start_hst has no clock time" % (i, prec))
                continue
            utc = (local + timedelta(hours=HST_OFFSET_H)).replace(tzinfo=UTC)
            su = (r.get("start_utc") or "").strip()
            if su and prec != "day":
                u, u_has_time = parse_local(su)
                if u is None or not u_has_time:
                    problems.append("line %d: start_utc not parsed: %r" % (i, su))
                    continue
                if abs((u.replace(tzinfo=UTC) - utc).total_seconds()) > 60:
                    problems.append("line %d: start_utc %s != start_hst + 10 h (%s)" % (
                        i, su, iso(utc)))
                    continue
            g0, g1 = SEQUENCES[seq]["grid"]
            # every +/-365-day shift must stay clear of the 12.5-h detrending edge
            margin = timedelta(days=365, hours=13)
            if not (g0 + margin <= utc <= g1 - margin):
                problems.append("line %d: onset %s outside the %s grid margin" % (i, iso(utc), seq))
                continue
            hgt = None
            try:
                if (r.get("max_height_m") or "").strip():
                    hgt = float(r["max_height_m"])
            except ValueError:
                hgt = None
            rows.append({"seq": seq, "episode": ep, "ep_int": episode_int(ep), "precision": prec,
                         "utc": utc, "height": hgt, "source_row": r.get("source_row", "")})
    return rows, problems


def decluster_mask(times_unix, hours):
    """Literal rule of the pre-registration: an onset less than `hours` after the previous
    onset of the same sequence is dropped (the first is kept). Input must be sorted."""
    t = np.asarray(times_unix, dtype=float)
    keep = np.ones(len(t), dtype=bool)
    if len(t) > 1:
        keep[1:] = np.diff(t) >= hours * 3600.0
    return keep


def select(rows, seq, hours=DECLUSTER_H, precisions=PRECISIONS, row_filter=None):
    """Declustered rows of one sequence (declustering uses ALL rows of the sequence),
    then restricted to `precisions` and `row_filter`."""
    rs = sorted((r for r in rows if r["seq"] == seq), key=lambda r: r["utc"])
    keep = decluster_mask([r["utc"].timestamp() for r in rs], hours)
    out = [r for r, k in zip(rs, keep) if k and r["precision"] in precisions]
    if row_filter is not None:
        out = [r for r in out if row_filter(r)]
    return out, int((~keep).sum())


# ------------------------------------------------------------------- tides
def build_tide(seq_key=None, grid=None, site=None, tt_fixed=None):
    """Tide model on a 10-minute grid. Delta-T is set per calendar-year chunk (mid-year
    value) unless tt_fixed is given. Returns dict with grid_t, W, cos2E, ext, ext_moon, uz."""
    if seq_key is not None:
        sq = SEQUENCES[seq_key]
        grid = grid or sq["grid"]
        site = site or (sq["lat"], sq["lon"], sq["h"])
    g0, g1 = grid
    grid_t = np.arange(g0.timestamp(), g1.timestamp(), GRID_STEP_S)
    W, Wm, c2 = [], [], []
    with kt_constants(lat=site[0], lon=site[1], h=site[2]):
        for y in range(g0.year, g1.year + 1):
            a = datetime(y, 1, 1, tzinfo=UTC).timestamp()
            b = datetime(y + 1, 1, 1, tzinfo=UTC).timestamp()
            m = (grid_t >= a) & (grid_t < b)
            if not m.any():
                continue
            tt = tt_fixed if tt_fixed is not None else delta_t(y + 0.5)
            with kt_constants(tt_minus_utc=tt):
                ts = kt.tide_series(grid_t[m])
            W.append(ts["W"])
            Wm.append(ts["W_moon"])
            c2.append(ts["cos2E"])
    W, Wm, c2 = np.concatenate(W), np.concatenate(Wm), np.concatenate(c2)
    ext = kt.find_extrema(grid_t, kt.detrend(W))
    ext_moon = kt.find_extrema(grid_t, kt.detrend(Wm))
    return {"grid_t": grid_t, "W": W, "cos2E": c2, "ext": ext, "ext_moon": ext_moon,
            "uz": kt.H2 * W / kt.G_SURF}


def gate_checks(tide, refs):
    out = {"uz_max_m": float(np.nanmax(tide["uz"])), "uz_min_m": float(np.nanmin(tide["uz"]))}
    ok = 0.12 <= out["uz_max_m"] <= 0.45 and -0.45 <= out["uz_min_m"] <= -0.05
    for name, (dt, sign) in refs.items():
        c = float(np.interp(dt.timestamp(), tide["grid_t"], tide["cos2E"]))
        out["cos2E_" + name] = c
        ok = ok and (sign * c > 0.95)
    d_ext = np.diff(tide["ext"][0]) / 3600.0
    out["half_cycle_hours_min_median_max"] = [float(d_ext.min()), float(np.median(d_ext)),
                                              float(d_ext.max())]
    out["pass"] = bool(ok)
    return out


def hg1(s1_tide):
    """HG1: model sanity on the 1959 grid plus the 2025 checks of PREREG.md, run by the
    same code on a 2025 grid with PREREG.md's site and TT - UTC."""
    c1959 = gate_checks(s1_tide, HG1_1959)
    t2025 = build_tide(grid=GRID_2025, site=(kt.SITE_LAT, kt.SITE_LON, kt.SITE_H),
                       tt_fixed=kt.TT_MINUS_UTC)
    c2025 = gate_checks(t2025, HG1_2025)
    return {"grid_1959": c1959, "grid_2025": c2025,
            "HG1_pass": bool(c1959["pass"] and c2025["pass"])}


# -------------------------------------------------------------- statistics
def make_group(tide, rows_h1, rows_h2):
    return {"tide": tide,
            "t_h1": np.array([r["utc"].timestamp() for r in rows_h1], dtype=float),
            "t_h2": np.array([r["utc"].timestamp() for r in rows_h2], dtype=float)}


def _phases(groups, key, ext_key, k_days):
    parts = [kt.phase_at(g[key] + k_days * 86400.0, *g["tide"][ext_key][:2])
             for g in groups if len(g[key])]
    return np.concatenate(parts) if parts else np.array([], dtype=float)


def _c2(groups, key, k_days):
    parts = [np.interp(g[key] + k_days * 86400.0, g["tide"]["grid_t"], g["tide"]["cos2E"])
             for g in groups if len(g[key])]
    return np.concatenate(parts) if parts else np.array([], dtype=float)


def _R(ph):
    ph = ph[np.isfinite(ph)]
    if len(ph) == 0:
        return float("nan")
    return float(abs(np.exp(1j * np.radians(ph)).sum()) / len(ph))


def analyse(groups, shifts=None):
    """Pooled H1 / H2 with the same integer-day shift applied to every sequence."""
    shifts = kt.shift_days() if shifts is None else shifts
    ph = _phases(groups, "t_h1", "ext", 0)
    phm = _phases(groups, "t_h1", "ext_moon", 0)
    c2 = _c2(groups, "t_h2", 0)
    fin = np.isfinite(ph)
    out = {"n_h1_rows": int(len(ph)), "n_h1_finite": int(fin.sum()), "n_h2": int(len(c2))}
    if fin.sum() > 0:
        s1 = kt.schuster(ph[fin])
        s1m = kt.schuster(phm[np.isfinite(phm)]) if np.isfinite(phm).any() else None
        nullR = np.array([_R(_phases(groups, "t_h1", "ext", k)) for k in shifts])
        nullRm = np.array([_R(_phases(groups, "t_h1", "ext_moon", k)) for k in shifts])
        out["H1"] = dict(s1, p_shift=kt.shift_pvalue(s1["R"], nullR),
                         R_null_q975=float(np.nanquantile(nullR, 0.975)),
                         R_null_median=float(np.nanmedian(nullR)))
        if s1m is not None:
            out["H1_moon_only"] = dict(s1m, p_shift=kt.shift_pvalue(s1m["R"], nullRm))
        out["detectable_modulation_amplitude_approx"] = 2.0 * out["H1"]["R_null_q975"]
    if len(c2) > 0:
        C = float(np.mean(c2))
        nullC = np.array([float(np.mean(_c2(groups, "t_h2", k))) for k in shifts])
        n_pos, n_neg = int((c2 > 0).sum()), int((c2 < 0).sum())
        out["H2"] = {"C": C, "p_shift": kt.shift_pvalue(C, nullC),
                     "C_null_q975": float(np.quantile(nullC, 0.975)),
                     "C_null_q025": float(np.quantile(nullC, 0.025))}
        out["dzurisin_count"] = {"n_cos2E_pos": n_pos, "n_cos2E_neg": n_neg,
                                 "binomial_p_one_sided": binom_sf(n_pos, n_pos + n_neg)}
    out["n_shifts"] = len(shifts)
    out["_phase"], out["_phase_moon"], out["_cos2E"] = ph, phm, c2
    return out


def strip_private(d):
    return {k: v for k, v in d.items() if not k.startswith("_")}


def verdict(res, hg1_pass):
    n = res.get("n_h1_finite", 0)
    h1 = res.get("H1", {})
    h2 = res.get("H2", {})
    p1 = bool(h1) and h1["p_shift"] <= ALPHA and h1["p_schuster"] <= ALPHA
    p2 = bool(h2) and h2["C"] > 0 and h2["p_shift"] <= ALPHA
    labels = []
    if not hg1_pass:
        return "untestable", p1, p2, ["model gate HG1 failed"]
    if n < HG0_UNDERPOWERED_MIN:
        return "untestable", p1, p2, ["fewer than %d pooled H1 onsets" % HG0_UNDERPOWERED_MIN]
    if n < HG0_MIN:
        return "untestable at the pre-registered sample", p1, p2, ["underpowered"]
    if p1 and p2:
        head = "tidal phase pacing and spring-tide preference"
    elif p1:
        head = "tidal phase pacing"
    elif p2:
        head = "spring-tide preference"
    else:
        head = "no detectable tidal modulation"
    return head, p1, p2, labels


def replication(h1_pass, h2_pass, other_paths):
    """'replicated' only if the same test passes here and in another arm."""
    out = {"H1": False, "H2": False, "arms_read": []}
    for p in other_paths:
        if not p or not os.path.exists(p):
            continue
        with open(p) as f:
            d = json.load(f)
        a1 = bool(d.get("P1_pass", d.get("E1_pass", False)))
        a2 = bool(d.get("P2_pass", d.get("E2_pass", False)))
        out["arms_read"].append({"path": os.path.basename(p), "test1_pass": a1, "test2_pass": a2})
        out["H1"] = out["H1"] or (h1_pass and a1)
        out["H2"] = out["H2"] or (h2_pass and a2)
    return out


# ------------------------------------------------------------------ frozen
def fetch(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "mv2-research-job"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read(), None
        except Exception as e:  # noqa: BLE001
            last = "%s: %s" % (type(e).__name__, e)
            time.sleep(10 * (i + 1))
    return None, last


def check_frozen(local_csv):
    with open(local_csv, "rb") as f:
        local = sha256_bytes(f.read())
    pub_csv, e1 = fetch(REPO_RAW + ONSETS_REPO_PATH)
    pub_md, e2 = fetch(REPO_RAW + FROZEN_REPO_PATH)
    pre, e3 = fetch(REPO_RAW + PREREG_REPO_PATH)
    out = {"local_sha256": local,
           "public_sha256": sha256_bytes(pub_csv) if pub_csv is not None else None,
           "frozen_sha256": frozen_hash(pub_md.decode("utf-8", "replace")) if pub_md else None,
           "prereg_frozen_mark": bool(pre) and PREREG_MARK in pre.decode("utf-8", "replace"),
           "fetch_errors": [e for e in (e1, e2, e3) if e]}
    out["ok"] = bool(out["prereg_frozen_mark"] and out["public_sha256"] == local
                     and out["frozen_sha256"] == local)
    return out


# -------------------------------------------------------------------- main
def run_selftest(out_dir):
    s1 = build_tide("S1")
    g = hg1(s1)
    summary = {"version": VERSION, "kilauea_tides_version": kt.VERSION, "mode": "selftest",
               "note": "model gate HG1 only; no onset was read and no onset phase computed",
               "HG1": g}
    with open(os.path.join(out_dir, "hist_selftest.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print("SELFTEST " + json.dumps({"HG1_pass": g["HG1_pass"],
                                    "uz_1959": [g["grid_1959"]["uz_max_m"], g["grid_1959"]["uz_min_m"]]}))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--onsets", default=os.path.join(HERE, "hist_onsets.csv"))
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--kft-summary", default="")
    ap.add_argument("--etna-summary", default="")
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    if kt.VERSION != KT_VERSION_REQUIRED:
        print("REFUSED: kilauea_tides.py version %s, need %s" % (kt.VERSION, KT_VERSION_REQUIRED))
        return 2
    if a.selftest:
        return run_selftest(a.out_dir)

    summary = {"version": VERSION, "kilauea_tides_version": kt.VERSION,
               "sequences": {k: {kk: (vv if kk != "grid" else [iso(vv[0]), iso(vv[1])])
                                 for kk, vv in v.items()} for k, v in SEQUENCES.items()}}
    # 0. the onset list must be frozen and public first
    fz = check_frozen(a.onsets)
    summary["frozen_check"] = fz
    print("FROZEN " + json.dumps(fz), flush=True)
    if not fz["ok"]:
        print("REFUSED: onset list not frozen/public or hash mismatch")
        with open(os.path.join(a.out_dir, "hist_summary.json"), "w") as f:
            json.dump(summary, f, indent=1)
        return 3
    rows, problems = read_onsets(a.onsets)
    summary["onset_problems"] = problems
    if problems:
        print("REFUSED: onset list problems:\n" + "\n".join(problems))
        with open(os.path.join(a.out_dir, "hist_summary.json"), "w") as f:
            json.dump(summary, f, indent=1)
        return 4

    # 1. tide models
    t0 = time.time()
    tides = {k: build_tide(k) for k in SEQUENCES}
    summary["tide_seconds"] = round(time.time() - t0, 1)
    g = hg1(tides["S1"])
    summary["HG1"] = g
    print("HG1 " + json.dumps({"pass": g["HG1_pass"]}), flush=True)

    def groups_for(hours=DECLUSTER_H, h1_prec=("minute", "hour"), h2_prec=PRECISIONS,
                   seqs=tuple(SEQUENCES), row_filter=None):
        gs, dropped = [], {}
        for s in seqs:
            r1, d = select(rows, s, hours, h1_prec, row_filter)
            r2, _ = select(rows, s, hours, h2_prec, row_filter)
            dropped[s] = d
            gs.append(make_group(tides[s], r1, r2))
        return gs, dropped

    # 2. primary
    gs, dropped = groups_for()
    res = analyse(gs)
    head, p1, p2, labels = verdict(res, g["HG1_pass"])
    summary["declustering_dropped"] = dropped
    summary["n_rows_by_sequence_precision"] = {
        s: {p: sum(1 for r in rows if r["seq"] == s and r["precision"] == p) for p in PRECISIONS}
        for s in SEQUENCES}
    summary["primary"] = strip_private(res)
    summary["HG0_pass"] = res.get("n_h1_finite", 0) >= HG0_MIN
    summary["H1_pass"], summary["H2_pass"] = bool(p1), bool(p2)
    summary["headline"], summary["labels"] = head, labels
    summary["replicated"] = replication(p1, p2, [a.kft_summary, a.etna_summary])

    # 3. report-only (no claim attached)
    ro = {}
    for s in SEQUENCES:
        r_ = analyse([gs[list(SEQUENCES).index(s)]])
        ro["sequence_" + s] = strip_private(r_)
    g4, _ = groups_for(seqs=("S3",), row_filter=lambda r: r["ep_int"] is not None and 4 <= r["ep_int"] <= 47)
    ro["S3_episodes_4_47"] = strip_private(analyse(g4))
    for hrs in (6.0, 24.0):
        gh, dh = groups_for(hours=hrs)
        ro["decluster_%gh" % hrs] = dict(strip_private(analyse(gh)), dropped=dh)
    gm, _ = groups_for(h1_prec=("minute",), h2_prec=("minute",))
    ro["minute_rows_only"] = strip_private(analyse(gm))
    if any(r["height"] is not None for r in rows):
        hi, _ = groups_for(row_filter=lambda r: r["height"] is not None and r["height"] >= 200)
        lo, _ = groups_for(row_filter=lambda r: r["height"] is not None and r["height"] < 200)
        ro["height_ge_200m"] = strip_private(analyse(hi))
        ro["height_lt_200m"] = strip_private(analyse(lo))
    else:
        ro["height_split"] = "no max_height_m column in the onset list"
    tod = []
    for s in SEQUENCES:
        for r in select(rows, s, DECLUSTER_H, ("minute", "hour"))[0]:
            hst = r["utc"] - timedelta(hours=HST_OFFSET_H)
            tod.append((hst.hour * 60 + hst.minute) / 1440.0 * 360.0)
    ro["time_of_day_HST"] = kt.schuster(np.array(tod)) if tod else None
    summary["report_only"] = ro

    # 4. files
    with open(os.path.join(a.out_dir, "hist_onset_phases.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sequence", "episode", "onset_utc", "precision", "in_H1",
                    "phase_deg", "phase_moon_deg", "cos2E"])
        for s, grp in zip(SEQUENCES, gs):
            r1, _ = select(rows, s, DECLUSTER_H, ("minute", "hour"))
            r2, _ = select(rows, s, DECLUSTER_H, PRECISIONS)
            t = grp["tide"]
            for r in r2:
                u = r["utc"].timestamp()
                in_h1 = r in r1
                ph = kt.phase_at([u], *t["ext"][:2])[0] if in_h1 else float("nan")
                pm = kt.phase_at([u], *t["ext_moon"][:2])[0] if in_h1 else float("nan")
                c = float(np.interp(u, t["grid_t"], t["cos2E"]))
                w.writerow([s, r["episode"], iso(r["utc"]), r["precision"], int(in_h1),
                            "" if not np.isfinite(ph) else "%.1f" % ph,
                            "" if not np.isfinite(pm) else "%.1f" % pm, "%.4f" % c])
    with open(os.path.join(a.out_dir, "hist_summary.json"), "w") as f:
        json.dump(summary, f, indent=1, default=str)
    h1 = res.get("H1", {})
    h2 = res.get("H2", {})
    if h1:
        print("PRIMARY H1 n=%d R=%.4f p_schuster=%.4g p_shift=%.4g mean_phase=%.1f pass=%s" % (
            res["n_h1_finite"], h1["R"], h1["p_schuster"], h1["p_shift"], h1["mean_phase_deg"], p1))
    if h2:
        print("PRIMARY H2 n=%d C=%.4f p_shift=%.4g pass=%s" % (res["n_h2"], h2["C"], h2["p_shift"], p2))
    print("SUMMARY " + json.dumps({"headline": head, "labels": labels, "HG0": summary["HG0_pass"],
                                   "HG1": g["HG1_pass"], "n_h1": res.get("n_h1_finite", 0),
                                   "n_h2": res.get("n_h2", 0), "dropped": dropped}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
