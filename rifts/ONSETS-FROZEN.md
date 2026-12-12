# Rift onset list frozen (arm A5): SHA-256 2672e26afa120e34f81d0fbc83a365e32a629488dbe3a0362329f4361ed37bc4

FROZEN 2026-12-12 RIFTS ONSETS. MV2, Munim, Inc. (mv2@munimtech.com); prepared by AI agents working in his name. Text CC BY 4.0.

- File: `rifts/rift_onsets.csv` as committed in 2a042bef4d141a052b86080e0dbda797bad4e156 (2026-12-12 00:20 UTC, release v0.7.4), 5,895 bytes.
- Rows: 34 onsets (20 Krafla K01-K20, 14 Dabbahu-Manda-Hararo A00-A13). P6 n = 34 (all precisions). P7 n = 17 with a clock time (minute or hour precision): K03-K09, A01, A02, A06-A13.
- Rules: `rifts/PREREG-RIFTS.md` (FROZEN 2026-12-11 RIFTS, commit 97214bdd). Transcription and judgments: `rifts/stage1/TRANSCRIPTION.md` (FINAL) and `findings/2026-12-12-rift-onsets-final.md`.
- No tidal quantity has been computed for any row of this list. The tide-model gate RG1 (run with `--gate-only` before the list existed) passed.

## Departures (all stated before any tide is computed)

1. Tryggvason 1984 not readable (paywalled); not used.
2. The saved Grandin et al. 2010 PDF was transcribed by a browser session (dates only; cross-checked against Belachew et al. 2011 and Hamling et al. 2009).
3. Bjornsson 1985 not readable (Wiley login/purchase); not used.
4. How the hash was obtained. The pre-registration says the SHA-256 is printed by a sealed job from the public file. That job (rift-hash-v1, filed 2026-12-12 00:18 UTC) was still waiting in the compute queue at 02:30 UTC. The hash above was instead read from jsDelivr's public file index for commit 2a042bef (data.jsdelivr.com, which lists each file's SHA-256 in base64: `JnLiavoSDjT4HQ+8g6Nl4ypilIjb46A2Iyn0Nh7Te8Q=`, 5,895 bytes) and converted to hex by hand. Safeguards: (a) the list itself has been public and unchanged since 2a042bef, so this file pins nothing new; (b) the stage-2 sealed job (rift-stage2-v1, `rifts/stage2_prep.py`) first downloads the public list, computes its SHA-256 and base64 itself, and stops before any tide is computed unless the base64 equals jsDelivr's value and the hex equals the line above; `rift_tides.py` then checks the same three-way agreement again (exit 3 otherwise); (c) rift-hash-v1's printed hash will be compared with this line and reported when it runs. If any of these disagree, this file is corrected in public and the disagreement is reported; no grade is made from a mismatched hash.

## Stage 2

The sealed job rift-stage2-v1 downloads `rift_tides.py`, `test_rift_tides.py` and `fetch_deps.py` from 2a042bef (and checks that `rift_tides.py` is byte-identical to the freeze commit 97214bdd), fetches the pinned helper modules, runs the tests, and then runs `python rift_tides.py --onsets rift_onsets.csv`. Its stdout and `rift_summary.json` are committed unchanged under `results/`; the grade is the `verdict.label` line.
