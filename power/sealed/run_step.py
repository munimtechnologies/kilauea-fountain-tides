# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""Run steps of the sealed job volc-power-null-v1 that need a little logic (no shell in the job).

  python run_step.py arms  OUT   real-list report of power/power_null.py on every graded phase
                                 file that fetch_power.py found (Kilauea always; Etna and
                                 historical when public)
  python run_step.py large OUT   the same synthetic checks as `power_null.py --checks`, with
                                 200 locked lists and 1000 random lists per cell instead of
                                 40 and 200 (supplementary, declared in addendum 4); written
                                 to OUT/power_checks_large.json
Nothing here changes a frozen rule or a graded verdict.
"""
import os
import shutil
import sys

import power_null as pn

ARM_FILES = (("--kilauea", "kft_onsets.csv"), ("--etna", "etna_onset_phases.csv"),
             ("--historical", "hist_onset_phases.csv"))


def arms(out_dir):
    args = ["--out-dir", out_dir]
    for flag, name in ARM_FILES:
        if os.path.exists(name):
            args += [flag, name]
        else:
            print("ARM_FILE_MISSING %s" % name, flush=True)
    return pn.main(args)


def large(out_dir):
    rc = pn.main(["--checks", "--reps", "200", "--lists", "1000", "--out-dir", "large"])
    if rc == 0:
        os.makedirs(out_dir, exist_ok=True)
        shutil.copyfile(os.path.join("large", "power_checks.json"),
                        os.path.join(out_dir, "power_checks_large.json"))
        print("LARGE written power_checks_large.json", flush=True)
    return rc


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2 or argv[0] not in ("arms", "large"):
        print("usage: run_step.py arms|large OUT_DIR")
        return 2
    return arms(argv[1]) if argv[0] == "arms" else large(argv[1])


if __name__ == "__main__":
    sys.exit(main())
