# Article B · Lean 4 verification supplement

**Milton Roberto Escobar Brunaud · 1 January 2027**  
*Exact local penalty barriers in the balanced-swap graph for minimum overlap*

The fourth case, N88P2, completed full verification in [run 53137019523](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523). This updates the earlier pilot status. All four results concern the minimum peak penalty along a path from a specified balanced word to any word of strictly smaller penalty. Each move exchanges one zero and one one.

## Results

| Seed | Target | Closure cap | Rows | Directed swap tests | Improvement barrier |
|---|---:|---:|---:|---:|---:|
| [N80P1](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53136267773/job/164543699478) | 31 | 9 | 158 | 1,011,200 | ≥ 10 |
| [N88P5](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53136267773/job/164543699481) | 34 | 13 | 260 | 2,013,440 | ≥ 14 |
| [N88P4](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53136267773/job/164543699184) | 34 | 13 | 1,378 | 10,671,232 | **= 14** |
| [N88P2](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164566676357) | 34 | 10 | 170,307 | 1,318,857,408 | ≥ 11 |
| Total | | | 172,103 | 1,332,553,280 | |

Each row contributes n² directed swaps. Totals count work across cases and may include repeated words.

**Why 14 is exact.** For N88P4, every path of peak penalty at most 13 remains inside a closed set containing the seed. Its minimum penalty is 4, the seed penalty. A separate path of 854 legal swaps reaches penalty 2 with peak penalty 14. These two bounds coincide. The endpoint has overlap 35. Neither a path to penalty zero nor a global optimum for n = 80 or 88 follows.

**What was replayed.** A local C++ replay for N88P4 reproduced the recorded closure log exactly, including 1,378 reached words and 2,063 undirected edges. A Python replay checked the 854 transitions and endpoint. The Lean results below were audited from the existing CI logs. This review did not rebuild Lean locally or establish external peer review.

## Evidence and trust

[Three native cases](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53136267773) · [source](https://github.com/MiltonREB/prdu-erdos-local-barriers/tree/ddbfda8f7b09bdf8769ee89233614043c3f181ef/lean)  
[Full N88P2 run](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523) · [workflow](https://github.com/MiltonREB/prdu-erdos-local-barriers/blob/fc4aced0cebb6abfacce276263dc8aa8faa50b9d/.github/workflows/lean-full.yml) · [assembly log](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164566676357)

Lean 4.19.0 reported the following dependencies for the printed declarations. The three native jobs each passed the five positive and negative controls.

| Declaration in LocalBarrier | Reported axioms |
|---|---|
| exact_from_bounds, path_sound, closed_of_shards | propext, Quot.sound |
| closure_sound, rows_sound | propext, Classical.choice, Quot.sound |
| lower_barrier, N88_P4_exact, shard00_valid through shard15_valid, full_lower_barrier | propext, Classical.choice, Lean.ofReduceBool, Quot.sound |

The concrete checks use `native_decide` and rely on native evaluation. None of these printed dependencies includes `sorryAx`. The formal conclusions concern the encoded score. A general proof that the bitwise calculation agrees with the mathematical pair count remains outside this certificate. A closed containing set suffices for the lower bound. Connectivity and uniqueness of the listed words are separate computational checks.

## N88P2 coverage

The [generator](https://github.com/MiltonREB/prdu-erdos-local-barriers/blob/fc4aced0cebb6abfacce276263dc8aa8faa50b9d/lean/generate_shards.py) divides the list at indices floor(k × 170307 / 16). Each job reported the expected count and its shard theorem. The aggregate proved `LocalBarrier.full_lower_barrier`, excluding strict improvement at cap 10.

| Shard | Rows | Successful job |
|---|---:|---|
| 00 | 10644 | [164546079694](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079694) |
| 01 | 10644 | [164546079780](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079780) |
| 02 | 10644 | [164546079745](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079745) |
| 03 | 10644 | [164546079732](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079732) |
| 04 | 10644 | [164546079784](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079784) |
| 05 | 10645 | [164546079441](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079441) |
| 06 | 10644 | [164546079747](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079747) |
| 07 | 10644 | [164546079738](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079738) |
| 08 | 10644 | [164546079764](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079764) |
| 09 | 10644 | [164546079690](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079690) |
| 10 | 10645 | [164546079935](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079935) |
| 11 | 10644 | [164546079776](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079776) |
| 12 | 10644 | [164546079775](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079775) |
| 13 | 10644 | [164546079818](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079818) |
| 14 | 10644 | [164546079743](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079743) |
| 15 | 10645 | [164546079685](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523/job/164546079685) |

## Replay from source

Use a fresh checkout with Git, Python 3, elan and Lean 4.19.0. Run the two stages in separate worktrees because the shard generator writes the Lake configuration. The full build is computationally intensive.

```bash
set -euo pipefail
git clone https://github.com/MiltonREB/prdu-erdos-local-barriers.git
cd prdu-erdos-local-barriers
git checkout --detach ddbfda8f7b09bdf8769ee89233614043c3f181ef
git worktree add --detach ../barriers-full fc4aced0cebb6abfacce276263dc8aa8faa50b9d
sha256sum -c SHA256SUMS
cd lean
lake build NegativeControls
for seed in N80P1 N88P5 N88P4
do
  python3 generate.py --data ../data --out Case.lean --case "$seed"
  lake build Case
done
cd ../../barriers-full
sha256sum -c SHA256SUMS
cd lean
python3 generate_shards.py --data ../data --case N88P2 --parts 16
for k in {00..15}
do
  lake build "Shard$k"
done
lake env lean -o Aggregate.olean Aggregate.lean
```

Check the printed theorem dependencies and the final assembly result. The commands above describe a serial replay of the distributed run.

