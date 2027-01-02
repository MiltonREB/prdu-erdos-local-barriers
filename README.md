# Local barrier certificates, PRDU-MO Serie01
Author: Milton Roberto Escobar Brunaud. Release 1.1, 2027-01-01.

The main result is exact minimax barrier 14, from the supplied N88 P4 seed to any word of smaller penalty using one balanced swap at a time. The seed, cap-13 component and attaining path are included. Three other components give lower bounds for specified seeds. See the manuscript.

From the extracted directory

    sha256sum -c SHA256SUMS
    python3 -I -O -B verify.py
    python3 -I -O -B verify.py --full
    python3 -I -O -B verify_negative.py

Python standard library, g++ supporting C++17 and OpenMP. The quick run verifies the path and three smaller components. The full run additionally checks the 170,307-state component. The original standalone closure checker is preserved. It uses complete bit correlations. The new Python wrapper checks recorded counts, and the path uses independent direct pair counting. The search engines and private optimization methods are excluded.

No claim of global M(88) or M(80) optimality follows. No claim of first historical discovery. The author approved CC BY 4.0 for author-owned article and data and MIT for author-owned verification code (see LICENSES.md). Companion preprint: https://doi.org/10.5281/zenodo.25860572. Independent third-party review and peer review remain pending.

## Lean 4.19.0

Run `bash lean/replay.sh` with elan installed. The script uses temporary copies. Allow substantial time for the serial 16-part computation. To check only the generators, use `bash lean/replay.sh --generate-only`. See lean/CERTIFICATION.md for the two original commits and the CI job links. The native and sharded directories preserve the respective generator and Lean inputs. The JSON file evidence/lean_checks.json contains selected log lines, including the native evaluation dependency Lean.ofReduceBool.

Version 1.1 adds the four Lean results, sources, replay instructions and CI evidence. The seed files and the computational verifier are unchanged. The files evidence/replay and evidence/negative record a fresh C++/Python run. The Lean evidence comes from CI.
