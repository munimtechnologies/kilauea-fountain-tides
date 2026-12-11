#!/usr/bin/env python3
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""rift_tides.py -- arm A5 of kilauea-fountain-tides: are the dike intrusions of two slowly
loaded rifting episodes (Krafla, Iceland, 1975-84; Dabbahu-Manda-Hararo, Afar, 2005-10) timed by
Earth tides?

Design: rifts/PREREG-RIFTS.md (frozen 2026-12-11, mark "FROZEN 2026-12-11 RIFTS"). This script was
written before any rift onset list existed and before any rift onset date was read for the purpose
of the test (the few Afar times seen in search snippets are disclosed in the pre-registration).

Tests
  P6  fortnightly: C = mean cos 2E over every declustered rift onset (all precisions, both
      episodes; E = Sun-Moon elongation). Primary null: EACH onset shifted by its own random
      integer number of days from the 724 shifts +-4..365 d (20000 draws). The whole-list joint
      shift used by P2/P4 is reported next to it: a list truly locked to spring tides keeps a high
      C under every shift close to a whole number of synodic half-months, so the joint shift loses
      power against strong locks (the same trap as the phase test, findings 2026-12-08/09).
      Two-sided p = min(1, 2 min(p_spring, p_neap)). Pass at 0.025. Needs n >= 15 (RG0-P6).
  P7  tidal phase: onsets with minute or hour precision, phase of the degree-2 body tide at each
      episode's site (0 at the uplift maximum, 180 at the minimum). Pass if the Schuster p AND the
      each-onset-shift p are both <= 0.025. Needs n >= 8 (RG0-P7), else report only.
  RG1 tide-model gate per episode: cos 2E at reference new/full moons > 0.95 and at a first
      quarter < -0.95; uplift extremes inside sanity bounds.

Body tide only (kilauea_tides.py 0.1.0, commit 17185d76), with TT-UTC set per calendar year.

Modes
  --selftest      synthetic checks on short grids (no onset list, no network)
  --gate-only     RG1 on the full grids of both episodes (no onset list, no network); exit 1 if
                  a gate fails. Run before stage 1 so a tide-model problem is fixed before data.
  (default)       stage 2: refuse unless the local list, the public list and the hash in the public
                  rifts/ONSETS-FROZEN.md agree and PREREG-RIFTS.md carries the freeze mark; then grade.
Standard library + numpy + pyerfa.

0.1.1 (2026-12-11, before the freeze): uplift sanity bounds of RG1 widened (the 8-month self-test
grids gave values near the 0.1.0 edges), --gate-only added. Statistics unchanged from 0.1.0.
"""
import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
_UP = os.path.dirname(HERE)
for _p in (os.path.join(_UP, "power"), os.path.join(_UP, "historical"), _UP, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

import kilauea_tides as kt  # noqa: E402
import hist_tides as ht  # noqa: E402
import power_null as pn  # noqa: E402

VERSION = "0.1.1"
KT_VERSION_REQUIRED = "0.1.0"
UTC = timezone.utc
ALPHA = 0.025
DECLUSTER_H = 12.0
P6_MIN = 15
P7_MIN = 8
N_DRAWS = 20000
SEED = 20261211
GRID_STEP_S = 600.0
SHIFT_MARGIN = timedelta(days=365, hours=13)
PRECISIONS = ("minute", "hour", "day")
PHASE_PRECISIONS = ("minute", "hour")

# Sites: centre of each episode's source reservoir (approximate; a few km do not change a body tide).
# Uplift bounds are sanity checks on the tide model (widened in 0.1.1 before the freeze).
EPISODES = {
    "krafla": {
        "name": "Krafla 1975-84", "site": (65.715, -16.780, 500.0),
        "grid": (datetime(1974, 6, 1, tzinfo=UTC), datetime(1986, 3, 1, tzinfo=UTC)),
        "first": datetime(1975, 12, 1, tzinfo=UTC), "last": datetime(1984, 12, 31, 23, 59, tzinfo=UTC),
        "uz_max": (0.06, 0.45), "uz_min": (-0.45, -0.05),
        # 1979-02-26 total solar eclipse (new moon ~16:45), first quarter 1979-03-05 16:23,
        # 1979-03-13 lunar eclipse (full moon ~21:14); public moon-phase tables, 2026-12-11.
        "refs": {"new_moon_1979-02-26T16:45Z": (datetime(1979, 2, 26, 16, 45, tzinfo=UTC), 1),
                 "full_moon_1979-03-13T21:14Z": (datetime(1979, 3, 13, 21, 14, tzinfo=UTC), 1),
                 "first_quarter_1979-03-05T16:23Z": (datetime(1979, 3, 5, 16, 23, tzinfo=UTC), -1)},
    },
    "manda_hararo": {
        "name": "Dabbahu-Manda-Hararo 2005-10", "site": (12.40, 40.60, 600.0),
        "grid": (datetime(2004, 6, 1, tzinfo=UTC), datetime(2012, 3, 1, tzinfo=UTC)),
        "first": datetime(2005, 9, 1, tzinfo=UTC), "last": datetime(2010, 12, 31, 23, 59, tzinfo=UTC),
        "uz_max": (0.12, 0.60), "uz_min": (-0.60, -0.05),
        # 2009-01-26 annular solar eclipse (new moon 07:55), 2009-02-09 penumbral lunar eclipse
        # (full moon 14:49), first quarter 2009-02-02 23:13.
        "refs": {"new_moon_2009-01-26T07:55Z": (datetime(2009, 1, 26, 7, 55, tzinfo=UTC), 1),
                 "full_moon_2009-02-09T14:49Z": (datetime(2009, 2, 9, 14, 49, tzinfo=UTC), 1),
                 "first_quarter_2009-02-02T23:13Z": (datetime(2009, 2, 2, 23, 13, tzinfo=UTC), -1)},
    },
}
EPISODE_ORDER = ("krafla", "manda_hararo")

# TT - UTC (s) = 32.184 + TAI-UTC, for the years after the historical Delta-T table of hist_tides.
TT_UTC_LATE = {2003: 64.184, 2004: 64.184, 2005: 64.184, 2006: 65.184, 2007: 65.184,
               2008: 65.184, 2009: 66.184, 2010: 66.184, 2011: 66.184, 2012: 66.184}

REPO_RAW = "https://raw.githubusercontent.com/munimtechnologies/kilauea-fountain-tides/main/"
ONSETS_REPO_PATH = "rifts/rift_onsets.csv"
FROZEN_REPO_PATH = "rifts/ONSETS-FROZEN.md"
PREREG_REPO_PATH = "rifts/PREREG-RIFTS.md"
PREREG_MARK_RE = re.compile(r"FROZEN \d{4}-\d{2}-\d{2} RIFTS")

CSV_HEADER = ["event_id", "episode", "onset_utc", "precision", "source", "note"]
_TIME_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})Z$")


# ------------------------------------------------------------------ helpers
def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%MZ")


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def frozen_hash(md_text):
    """First 64-hex token after the first 'SHA-256' (same rule as the other arms)."""
    i = (md_text or "").find("SHA-256")
    if i < 0:
        return None
    m = re.search(r"\b([0-9a-f]{64})\b", md_text[i:])
    return m.group(1) if m else None


def parse_utc(text):
    m = _TIME_RE.match((text or "").strip())
    if not m:
        return None
    y, mo, d, h, mi = (int(g) for g in m.groups())
    try:
        return datetime(y, mo, d, h, mi, tzinfo=UTC)
    except ValueError:
        return None


def tt_for_year(year):
    """TT - UTC in seconds for a calendar year (UT1 - UTC < 1 s is ignored, as in every arm)."""
    if year in TT_UTC_LATE:
        return TT_UTC_LATE[year]
    if year <= 1990:
        return ht.delta_t(year + 0.5)
    raise ValueError("no TT-UTC value for %d" % year)


# ------------------------------------------------------------------ onsets
def read_onsets(path):
    """Return (rows, problems). Each row: event_id, episode, utc, precision, source, note."""
    rows, problems = [], []
    with open(path, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        if rd.fieldnames != CSV_HEADER:
            return rows, ["header %r != %r" % (rd.fieldnames, CSV_HEADER)]
        seen = set()
        for i, d in enumerate(rd, start=2):
            eid = (d["event_id"] or "").strip()
            ep = (d["episode"] or "").strip()
            prec = (d["precision"] or "").strip()
            utc = parse_utc(d["onset_utc"])
            if not eid or eid in seen:
                problems.append("line %d: empty or repeated event_id %r" % (i, eid))
            seen.add(eid)
            if ep not in EPISODES:
                problems.append("line %d: episode %r" % (i, ep))
                continue
            if prec not in PRECISIONS:
                problems.append("line %d: precision %r" % (i, prec))
                continue
            if utc is None:
                problems.append("line %d: onset_utc %r not YYYY-MM-DDTHH:MMZ" % (i, d["onset_utc"]))
                continue
            if prec == "day" and (utc.hour, utc.minute) != (12, 0):
                problems.append("line %d: a day-precision onset must be written as 12:00Z" % i)
                continue
            e = EPISODES[ep]
            if not (e["first"] <= utc <= e["last"]):
                problems.append("line %d: %s outside %s..%s" % (i, iso(utc), iso(e["first"]), iso(e["last"])))
                continue
            g0, g1 = e["grid"]
            if not (g0 + SHIFT_MARGIN <= utc <= g1 - SHIFT_MARGIN):
                problems.append("line %d: %s too close to the grid edge" % (i, iso(utc)))
                continue
            if not (d["source"] or "").strip():
                problems.append("line %d: no source" % i)
                continue
            rows.append({"event_id": eid, "episode": ep, "utc": utc, "precision": prec,
                         "source": d["source"].strip(), "note": (d["note"] or "").strip()})
    return rows, problems


def decluster_mask(times_unix, hours=DECLUSTER_H):
    """A start less than `hours` after the previous listed start is dropped (the first is kept)."""
    t = np.asarray(times_unix, dtype=float)
    keep = np.ones(len(t), dtype=bool)
    if len(t) > 1:
        keep[1:] = np.diff(t) >= hours * 3600.0
    return keep


def select(rows, precisions=PRECISIONS, hours=DECLUSTER_H):
    """Declustered within each episode (using ALL its rows), then filtered by precision.
    Returns (rows sorted by episode order then time, number dropped by declustering)."""
    out, dropped = [], 0
    for ep in EPISODE_ORDER:
        rs = sorted((r for r in rows if r["episode"] == ep), key=lambda r: r["utc"])
        keep = decluster_mask([r["utc"].timestamp() for r in rs], hours)
        dropped += int((~keep).sum())
        out.extend(r for r, k in zip(rs, keep) if k and r["precision"] in precisions)
    return out, dropped


# ------------------------------------------------------------------- tides
def build_tide(ep_key, grid=None):
    """Body tide at the episode's site on a 10-minute grid; TT-UTC set per calendar year.
    Returns dict grid_t, W, cos2E, ext, ext_moon, uz."""
    e = EPISODES[ep_key]
    g0, g1 = grid or e["grid"]
    lat, lon, h = e["site"]
    grid_t = np.arange(g0.timestamp(), g1.timestamp(), GRID_STEP_S)
    W, Wm, c2 = [], [], []
    for y in range(g0.year, g1.year + 1):
        a = datetime(y, 1, 1, tzinfo=UTC).timestamp()
        b = datetime(y + 1, 1, 1, tzinfo=UTC).timestamp()
        m = (grid_t >= a) & (grid_t < b)
        if not m.any():
            continue
        with ht.kt_constants(lat=lat, lon=lon, h=h, tt_minus_utc=tt_for_year(y)):
            ts = kt.tide_series(grid_t[m])
        W.append(ts["W"])
        Wm.append(ts["W_moon"])
        c2.append(ts["cos2E"])
    W, Wm, c2 = np.concatenate(W), np.concatenate(Wm), np.concatenate(c2)
    return {"grid_t": grid_t, "W": W, "cos2E": c2,
            "ext": kt.find_extrema(grid_t, kt.detrend(W)),
            "ext_moon": kt.find_extrema(grid_t, kt.detrend(Wm)),
            "uz": kt.H2 * W / kt.G_SURF}


def gate(ep_key, tide, check_uz=True):
    """RG1 for one episode."""
    e = EPISODES[ep_key]
    out = {"uz_max_m": float(np.nanmax(tide["uz"])), "uz_min_m": float(np.nanmin(tide["uz"]))}
    uz_ok = (e["uz_max"][0] <= out["uz_max_m"] <= e["uz_max"][1]
             and e["uz_min"][0] <= out["uz_min_m"] <= e["uz_min"][1])
    out["uz_ok"] = bool(uz_ok)
    refs_ok = True
    for name, (dt, sign) in e["refs"].items():
        c = float(np.interp(dt.timestamp(), tide["grid_t"], tide["cos2E"]))
        out["cos2E_" + name] = c
        refs_ok = refs_ok and (sign * c > 0.95)
    out["refs_ok"] = bool(refs_ok)
    d_ext = np.diff(tide["ext"][0]) / 3600.0
    out["half_cycle_hours_min_median_max"] = [float(d_ext.min()), float(np.median(d_ext)),
                                              float(d_ext.max())]
    out["RG1_pass"] = bool(refs_ok and (uz_ok or not check_uz))
    return out


# -------------------------------------------------------------- statistics
def groups_for(rows, tides):
    """[(tide, column indices)] for power_null.phase_matrix, one group per episode present."""
    out = []
    for ep in EPISODE_ORDER:
        idx = [i for i, r in enumerate(rows) if r["episode"] == ep]
        if idx:
            out.append((tides[ep], idx))
    return out


def cos2e_matrix(T, groups):
    """cos 2E at unix times T (m, n), each column read from its episode's grid."""
    T = np.atleast_2d(np.asarray(T, dtype=float))
    out = np.full(T.shape, np.nan)
    for tide, cols in groups:
        cols = np.asarray(cols, dtype=int)
        out[:, cols] = np.interp(T[:, cols], tide["grid_t"], tide["cos2E"])
    return out


def two_sided(obs, null):
    p_spring = kt.shift_pvalue(obs, null, greater=True)
    p_neap = kt.shift_pvalue(obs, null, greater=False)
    return float(p_spring), float(p_neap), float(min(1.0, 2.0 * min(p_spring, p_neap)))


def fortnightly(t, groups, shifts, n_draws=N_DRAWS, seed=SEED):
    """P6: C, each-onset-shift null (primary) and whole-list joint-shift null (report)."""
    t = np.asarray(t, dtype=float)
    shifts = np.asarray(shifts, dtype=float)
    out = {"n": int(len(t))}
    if len(t) == 0:
        return out
    C = float(np.mean(cos2e_matrix(t[None, :], groups)[0]))
    rng = np.random.default_rng(seed)
    ind = []
    left = int(n_draws)
    while left > 0:
        m = min(pn.CHUNK, left)
        K = rng.choice(shifts, size=(m, len(t)))
        ind.append(cos2e_matrix(t[None, :] + K * 86400.0, groups).mean(axis=1))
        left -= m
    ind = np.concatenate(ind)
    whole = cos2e_matrix(t[None, :] + shifts[:, None] * 86400.0, groups).mean(axis=1)
    ps, pq, p2 = two_sided(C, ind)
    ws, wq, w2 = two_sided(C, whole)
    out.update({"C": C, "direction": "spring" if C > 0 else "neap",
                "p_spring": ps, "p_neap": pq, "p_two": p2,
                "C_null_q025": float(np.quantile(ind, 0.025)), "C_null_q975": float(np.quantile(ind, 0.975)),
                "n_independent_draws": int(n_draws),
                "report_whole_list": {"p_spring": ws, "p_neap": wq, "p_two": w2,
                                      "C_null_q025": float(np.quantile(whole, 0.025)),
                                      "C_null_q975": float(np.quantile(whole, 0.975)),
                                      "n_shifts": int(len(shifts))}})
    return out


def phase_test(t, groups, shifts, n_draws=N_DRAWS, seed=SEED):
    """P7 via power_null.run_list: Schuster, each-onset shift (primary) and whole-list shift (report)."""
    r = pn.run_list(np.asarray(t, dtype=float), groups, n_draws=n_draws, seed=seed, shifts=shifts)
    return r


def verdict(p6, p7, gates_ok):
    out = {"RG1_pass": bool(gates_ok),
           "RG0_P6": bool(p6.get("n", 0) >= P6_MIN), "RG0_P7": bool(p7.get("n", 0) >= P7_MIN)}
    out["P6_pass"] = bool(out["RG0_P6"] and p6.get("p_two", 1.0) <= ALPHA)
    out["P7_pass"] = bool(out["RG0_P7"] and p7.get("p_schuster", 1.0) <= ALPHA
                          and p7.get("p_independent_shift", 1.0) <= ALPHA)
    if not gates_ok:
        out["label"] = "TIDE MODEL CHECK FAILED: no grade"
        return out
    parts = []
    for k in ("P6", "P7"):
        if not out["RG0_" + k]:
            parts.append("%s UNDERPOWERED (report only)" % k)
        elif out[k + "_pass"]:
            parts.append("%s POSITIVE" % k)
        else:
            parts.append("%s NULL" % k)
    out["label"] = "; ".join(parts)
    return out


def median_interval_days(times):
    t = np.sort(np.asarray(times, dtype=float))
    return float(np.median(np.diff(t)) / 86400.0) if len(t) > 1 else None


def analyse(rows_all, tides, shifts=None, n_draws=N_DRAWS, seed=SEED):
    """Grade P6 and P7 and the report-only companions on already-checked rows."""
    shifts = pn.shift_set() if shifts is None else np.asarray(shifts, dtype=float)
    r6, dropped = select(rows_all, PRECISIONS)
    r7, _ = select(rows_all, PHASE_PRECISIONS)
    t6 = np.array([r["utc"].timestamp() for r in r6])
    t7 = np.array([r["utc"].timestamp() for r in r7])
    p6 = fortnightly(t6, groups_for(r6, tides), shifts, n_draws, seed)
    p7 = pn.strip_private(phase_test(t7, groups_for(r7, tides), shifts, n_draws, seed)) if len(t7) else {"n": 0}
    per = {}
    for ep in EPISODE_ORDER:
        s6 = [r for r in r6 if r["episode"] == ep]
        s7 = [r for r in r7 if r["episode"] == ep]
        d = {"n_all": len(s6), "n_phase": len(s7),
             "median_interval_days": median_interval_days([r["utc"].timestamp() for r in s6])}
        if s6:
            d["C"] = float(np.mean(cos2e_matrix(np.array([[r["utc"].timestamp() for r in s6]]),
                                                [(tides[ep], list(range(len(s6))))])[0]))
        if s7:
            ph = kt.phase_at(np.array([r["utc"].timestamp() for r in s7]), tides[ep]["ext"][0],
                             tides[ep]["ext"][1])
            fin = np.isfinite(ph)
            if fin.any():
                d["phase"] = kt.schuster(ph[fin])
        per[ep] = d
    return {"P6": p6, "P7": p7, "declustered_out": dropped, "report_per_episode": per}, r6


# ------------------------------------------------------------------ freeze check
def fetch(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url + "?t=%d" % time.time(),
                                         headers={"User-Agent": "mv2-research-job", "Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001  network trouble: retry
            last = e
            time.sleep(10 * (i + 1))
    raise RuntimeError("fetch failed %s: %s" % (url, last))


def check_frozen(local_csv, fetcher=fetch):
    with open(local_csv, "rb") as f:
        local = sha256_bytes(f.read())
    out = {"ok": False, "local_sha256": local}
    try:
        out["public_sha256"] = sha256_bytes(fetcher(REPO_RAW + ONSETS_REPO_PATH))
        out["frozen_sha256"] = frozen_hash(fetcher(REPO_RAW + FROZEN_REPO_PATH).decode("utf-8", "replace"))
        out["prereg_frozen_mark"] = bool(PREREG_MARK_RE.search(
            fetcher(REPO_RAW + PREREG_REPO_PATH).decode("utf-8", "replace")))
    except Exception as e:  # noqa: BLE001
        out["error"] = str(e)
        return out
    out["ok"] = bool(out["prereg_frozen_mark"] and out["public_sha256"] == local
                     and out["frozen_sha256"] == local)
    return out


# ------------------------------------------------------------------ self-test
def tidal_maxima_after(tide, starts):
    te, ty = tide["ext"][0], tide["ext"][1]
    tmax = te[ty == 1]
    return np.array([float(tmax[int(np.searchsorted(tmax, s))]) for s in starts])


def spring_times(tide, a, b):
    """Times of local maxima of cos 2E on the grid between unix a and b (new and full moons; the
    peak is below 1 by the Moon's ecliptic latitude, so the threshold is 0.95)."""
    g, c = tide["grid_t"], np.asarray(tide["cos2E"])
    i = np.arange(1, len(g) - 1)
    pk = i[(c[i] > c[i - 1]) & (c[i] >= c[i + 1]) & (c[i] > 0.95)]
    t = g[pk]
    return t[(t >= a) & (t <= b)]


SELFTEST_GRIDS = {
    "krafla": (datetime(1978, 11, 1, tzinfo=UTC), datetime(1979, 7, 1, tzinfo=UTC)),
    "manda_hararo": (datetime(2008, 11, 1, tzinfo=UTC), datetime(2009, 7, 1, tzinfo=UTC)),
}
SELFTEST_SHIFTS = [k for k in range(-45, 46) if abs(k) >= 4]


def run_selftest(n_draws=2000, seed=SEED):
    """Locked lists must be caught by both primary nulls; random lists are reported."""
    tides = {ep: build_tide(ep, SELFTEST_GRIDS[ep]) for ep in EPISODE_ORDER}
    out = {"gates": {ep: gate(ep, tides[ep], check_uz=False) for ep in EPISODE_ORDER}}
    rows, t = [], []
    for ep in EPISODE_ORDER:
        g0 = SELFTEST_GRIDS[ep][0]
        starts = [g0.timestamp() + (60 + 9 * i) * 86400.0 for i in range(6)]
        for x in tidal_maxima_after(tides[ep], starts):
            rows.append({"episode": ep})
            t.append(x)
    t = np.array(t)
    p7 = pn.strip_private(phase_test(t, groups_for(rows, tides), SELFTEST_SHIFTS, n_draws, seed))
    rows6, t6 = [], []
    for ep in EPISODE_ORDER:
        g0 = SELFTEST_GRIDS[ep][0]
        s = spring_times(tides[ep], g0.timestamp() + 60 * 86400.0, g0.timestamp() + 150 * 86400.0)
        rows6 += [{"episode": ep}] * len(s)
        t6.extend(s.tolist())
    t6 = np.array(t6)
    p6 = fortnightly(t6, groups_for(rows6, tides), SELFTEST_SHIFTS, n_draws, seed)
    rng = np.random.default_rng(3)
    t_r = np.array([SELFTEST_GRIDS[ep][0].timestamp() + rng.uniform(60, 150) * 86400.0
                    for ep in EPISODE_ORDER for _ in range(8)])
    rows_r = [{"episode": ep} for ep in EPISODE_ORDER for _ in range(8)]
    p7r = pn.strip_private(phase_test(t_r, groups_for(rows_r, tides), SELFTEST_SHIFTS, n_draws, seed))
    out.update({"locked_phase": p7, "locked_spring": p6, "random_phase": p7r})
    out["selftest_pass"] = bool(
        all(g["refs_ok"] for g in out["gates"].values())
        and p7.get("R", 0) > 0.9 and p7.get("p_independent_shift", 1) <= ALPHA
        and p6.get("C", 0) > 0.9 and p6.get("p_spring", 1) <= ALPHA)
    return out


# ------------------------------------------------------------------ main
def _write(out_dir, name, obj):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True, default=str)


def run_gate_only(out_dir):
    """RG1 on the full grids of both episodes, written to rift_gates.json. Returns True if all pass."""
    tides = {ep: build_tide(ep) for ep in EPISODE_ORDER}
    gates = {ep: gate(ep, tides[ep]) for ep in EPISODE_ORDER}
    for ep in EPISODE_ORDER:
        g = gates[ep]
        print("RG1 %s pass=%s refs_ok=%s uz_ok=%s uz_max_m=%.4f uz_min_m=%.4f grid=%s..%s" % (
            ep, g["RG1_pass"], g["refs_ok"], g["uz_ok"], g["uz_max_m"], g["uz_min_m"],
            iso(EPISODES[ep]["grid"][0]), iso(EPISODES[ep]["grid"][1])), flush=True)
    ok = all(g["RG1_pass"] for g in gates.values())
    _write(out_dir, "rift_gates.json", {
        "version": VERSION, "kt_version": kt.VERSION, "mode": "gate-only",
        "grids": {ep: [iso(EPISODES[ep]["grid"][0]), iso(EPISODES[ep]["grid"][1])] for ep in EPISODE_ORDER},
        "bounds": {ep: {"uz_max": EPISODES[ep]["uz_max"], "uz_min": EPISODES[ep]["uz_min"]}
                   for ep in EPISODE_ORDER},
        "RG1": gates, "all_pass": bool(ok)})
    print("GATE-ONLY pass=%s" % ok)
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--onsets", default="rift_onsets.csv")
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--gate-only", action="store_true")
    a = ap.parse_args(argv)
    if getattr(kt, "VERSION", None) != KT_VERSION_REQUIRED:
        print("REFUSED: kilauea_tides version %r, need %s" % (getattr(kt, "VERSION", None), KT_VERSION_REQUIRED))
        return 2
    if a.selftest:
        s = run_selftest()
        _write(a.out_dir, "rift_selftest.json", s)
        print("SELFTEST pass=%s locked_R=%.3f locked_p_ind=%.4g spring_C=%.3f spring_p=%.4g random_R=%.3f" % (
            s["selftest_pass"], s["locked_phase"].get("R", float("nan")),
            s["locked_phase"].get("p_independent_shift", float("nan")),
            s["locked_spring"].get("C", float("nan")), s["locked_spring"].get("p_spring", float("nan")),
            s["random_phase"].get("R", float("nan"))))
        return 0 if s["selftest_pass"] else 1
    if a.gate_only:
        return 0 if run_gate_only(a.out_dir) else 1
    summary = {"version": VERSION, "kt_version": kt.VERSION}
    fz = check_frozen(a.onsets)
    summary["frozen"] = fz
    print("FROZEN ok=%s" % fz["ok"], flush=True)
    if not fz["ok"]:
        _write(a.out_dir, "rift_summary.json", summary)
        print("REFUSED: onset list not frozen in public")
        return 3
    rows, problems = read_onsets(a.onsets)
    if problems:
        summary["problems"] = problems
        _write(a.out_dir, "rift_summary.json", summary)
        print("REFUSED: %d problem(s) in the onset list" % len(problems))
        return 4
    tides = {ep: build_tide(ep) for ep in EPISODE_ORDER}
    gates = {ep: gate(ep, tides[ep]) for ep in EPISODE_ORDER}
    summary["RG1"] = gates
    gates_ok = all(g["RG1_pass"] for g in gates.values())
    print("RG1 pass=%s" % gates_ok, flush=True)
    res, r6 = analyse(rows, tides)
    summary.update(res)
    summary["verdict"] = verdict(res["P6"], res["P7"], gates_ok)
    with open(os.path.join(a.out_dir, "rift_onset_phases.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["event_id", "episode", "onset_utc", "precision", "phase_deg", "cos2E"])
        for r in r6:
            ts = r["utc"].timestamp()
            tide = tides[r["episode"]]
            ph = float(kt.phase_at(np.array([ts]), tide["ext"][0], tide["ext"][1])[0])
            c2 = float(np.interp(ts, tide["grid_t"], tide["cos2E"]))
            w.writerow([r["event_id"], r["episode"], iso(r["utc"]), r["precision"],
                        "%.1f" % ph if r["precision"] in PHASE_PRECISIONS else "", "%.4f" % c2])
    _write(a.out_dir, "rift_summary.json", summary)
    p6, p7 = res["P6"], res["P7"]
    print("PRIMARY P6 n=%d C=%.4f p_two=%.4g (whole-list report p_two=%.4g)" % (
        p6.get("n", 0), p6.get("C", float("nan")), p6.get("p_two", float("nan")),
        p6.get("report_whole_list", {}).get("p_two", float("nan"))))
    print("PRIMARY P7 n=%d R=%.4f p_schuster=%.4g p_independent=%.4g (whole-list report p=%.4g)" % (
        p7.get("n", 0), p7.get("R", float("nan")), p7.get("p_schuster", float("nan")),
        p7.get("p_independent_shift", float("nan")), p7.get("p_whole_list_shift", float("nan"))))
    print("SUMMARY %s" % json.dumps(summary["verdict"], sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
