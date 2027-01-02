---
title: "Exact local penalty barriers in the balanced-swap graph for minimum overlap"
author: "Milton Roberto Escobar Brunaud"
date: "1 January 2027 — version 1.1"
geometry: margin=0.82in
papersize: a4
colorlinks: true
urlcolor: teal
header-includes: |
  \raggedbottom
  \setlength{\emergencystretch}{2em}
fontsize: 11pt
---

# Abstract

For fixed size and target in the discrete Erdős minimum-overlap problem, we study the graph of balanced words joined by a single exchange of opposite signs. For a supplied word at $n=88$, threshold 34 and initial quadratic excess penalty 4, we establish that the least possible maximum penalty along a path to any strictly improved word is exactly 14. A closed component of 1,378 oriented words certifies the lower bound. An explicit 854-swap path ending at penalty 2 attains the upper bound. We also verify three other closed components for $n=80$ and $n=88$, including a component with 170,307 words. Lean 4 verifies the four closure bounds and the matching upper bound for the main case using native evaluation. All results are relative to specified seeds, penalties and elementary moves. 

# 1. Setting

Partition $\{1,\ldots,2n\}$ into equally sized sets $A,B$. Put $h(k)=\#\{(a,b)\in A\times B:a-b=k\}$, $E=\max_k h(k)$ and, for fixed integer target $T$,
$$ P_T(w)=\sum_{k\in\mathbb Z}\max(h(k)-T,0)^2. $$
Write $M(n)$ for the minimum of $E$ over all balanced partitions. The companion finite-witness preprint [4] uses the same signed profile and supplies one verified witness for each size through $n=108$. Words encode $A$ with plus and $B$ with minus. Adjacency means exchanging exactly one plus and one minus. We count oriented words individually.

For a starting word $x$ with $P_T(x)>0$, define the improvement barrier
$$ B_T(x)=\min_{\gamma:x\leadsto y,\ P_T(y)<P_T(x)}\ \max_{z\in\gamma} P_T(z), $$
with value $+\infty$ if no improved word is reachable. Path maxima include both endpoints. This minimax statistic depends on the seed and the move graph.

# 2. Certificate criterion

Let $S$ be a finite list of balanced words, containing $x$, such that (i) every member satisfies $P_T\le c$, (ii) every member is reachable from $x$ along edges in $S$, and (iii) every balanced-swap neighbor $v$ of every member for which $P_T(v)\le c$ also belongs to $S$. Then $S$ is exactly the connected component of $x$ in the sublevel graph at height $c$. Indeed, any path leaving $S$ inside the sublevel must have a first edge violating (iii).

If no word in $S$ has penalty less than $P_T(x)$, every improving path must exceed $c$, so $B_T(x)\ge c+1$ by integrality. Conversely, a verified improving path whose peak penalty is $c+1$ establishes equality.

\newpage

# 3. Main result

**Theorem.** For the specific seed encoded in `data/N88_P4_seed.txt`, with $n=88$ and $T=34$, $B_{34}(x)=14$.

**Proof.** The full component list at cap 13 contains 1,378 distinct balanced oriented words, all reachable from the seed and none with penalty below 4. The checker evaluates all $1378\cdot88^2=10,671,232$ swaps. There are 4,126 internal directed incidences (2,063 undirected edges), and no omitted neighbor within cap. Thus $B_{34}(x)\ge14$. The recorded path from the same seed consists of 854 legal swaps, has maximum penalty 14, and ends at energy 35 and penalty 2, first improving the initial penalty at the last step. Verification recomputes every signed histogram along the path. Hence $B_{34}(x)\le14$, completing the proof relative to the supplied exact computations.

# 4. Additional component results

| $n$ | $T$ | Seed penalty | Cap | Component size | Directed swap tests |
|--:|--:|--:|--:|--:|--:|
|88|34|5|13|260|2,013,440|
|88|34|4|13|1,378|10,671,232|
|88|34|2|10|170,307|1,318,857,408|
|80|31|1|9|158|1,011,200|

In every case the component minimum equals the seed penalty. For the first row, any strictly improving path must attain penalty at least 14. For the third row, improvement from 2 to 1 or 0 requires penalty at least 11. The component contains three oriented penalty-2 words. For the last row, reaching a zero-penalty word requires penalty at least 10. For those three seeds we have only lower bounds. Together the four checks cover 1,332,553,280 directed swap evaluations, including repetitions across tests.

# 5. Verification and scope

The C++ verifier recomputes complete signed bit correlations. It rejects invalid balance, missing admissible neighbors, duplicate states and unreachable list entries. Early termination of a penalty calculation is permitted only when a partial nonnegative sum already exceeds the cap. The Python path checker separately computes ordered-pair histograms and confirms the reported peak. The accompanying receipts were freshly reproduced from the supplied Serie01 data, including a full replay on 1 January 2027. Four fault-injection controls reject a missing component member, a duplicate, an unbalanced word, and an illegal path swap.

Run `python3 -I -O -B verify.py --full` from the release directory with a C++17 compiler and OpenMP. Omit the full flag for the three smaller components and path. The search/discovery engine is intentionally not part of the release.

\newpage

# 6. Lean 4 certificates

The formal argument uses a reachability relation with a penalty cap. In Lean, `ImprovesAt` asserts that some reachable endpoint has strictly smaller penalty than the seed. The predicate `ExactBarrier` at height $b$ requires an improvement at cap $b$ and excludes improvements at every smaller cap.

For the lower bound, a closed set containing the seed suffices. By induction on the length of a path of peak penalty at most the cap, every visited word remains in this set. The minimum-penalty check then excludes a strict improvement. This implication does not require that every listed word be reachable. The C++ replay checks reachability and uniqueness separately to justify the component sizes in Section 4.

Lean checks an attaining path from the same seed. Theorem `LocalBarrier.N88_P4_exact` combines the exclusion at cap 13 with improvement at cap 14. The three smaller cases and a suite of five controls are recorded in [run 53136267773](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53136267773).

For the 170,307-word set, each of 16 jobs checked a disjoint interval of rows against the same complete membership set. This permits an edge to cross an interval boundary. The aggregate theorem `LocalBarrier.full_lower_barrier` excludes improvement from the penalty-2 seed at cap 10 [in run 53137019523](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523). The supplement lists all 16 job identifiers and their row counts.

**Trust assumptions.** The table lists dependencies printed by Lean 4.19.0. Here $P$ denotes `propext`, $Q$ denotes `Quot.sound`, $C$ denotes `Classical.choice`, and $R$ denotes `Lean.ofReduceBool`.

| Selected declarations | Dependencies |
|:-----------------------------------------------|:------------|
| `exact_from_bounds`, `path_sound`, `closed_of_shards` | $P,Q$ |
| `closure_sound`, `rows_sound` | $P,Q,C$ |
| Concrete lower bounds, shard checks and exact result | $P,Q,C,R$ |

The concrete proofs use `native_decide`, so they rely on the compiler and native evaluation. No printed dependency list for these results contains `sorryAx`. The proofs use a bitwise score. A general Lean proof equating this implementation with the ordered-pair definition in Section 1 is outside the scope of this work.

# 7. Interpretation

The path improves the quadratic penalty while leaving the maximum overlap at 35 at both endpoints. The height 14 therefore answers a local question about strict penalty improvement. It leaves open whether one can reach penalty zero from this seed at that height. The witness and lower bound in [4] and [3] give $34\le M(88)\le35$.

\newpage

# Reproducibility

The accompanying archive contains the four seed words, compressed component lists, the attaining path, the C++ and Python checkers, and the Lean sources and generators. Run the following commands from the extracted directory.

```sh
sha256sum -c SHA256SUMS
python3 -I -O -B verify.py --full
python3 -I -O -B verify_negative.py
bash lean/replay.sh
```

The last command requires elan and Lean 4.19.0. It builds all 16 parts sequentially in a temporary directory. The original distributed runs are documented in `lean/CERTIFICATION.md`. The companion evidence file `evidence/lean_checks.json` records selected output from each job. The native checks and the C++ replay use the same input files.

**Scope and disclosure.** The contribution is a collection of explicit, reproducible instances of the graph criterion. We make no claim of priority for that criterion. ChatGPT and Codex assisted with code, drafting and evidence organization. The author is responsible for the claims. External replication and peer review remain pending. The private search engine is excluded.

# References

1. E. P. White, *Erdős' minimum overlap problem*, arXiv:2201.05704 (2022). <https://arxiv.org/abs/2201.05704>.
2. T. F. Bloom, *Erdős Problems*, Problem 36. <https://www.erdosproblems.com/36>.
3. J. P. Samar, *A Certified Lower Bound of 0.38063623 for Erdős's Minimum Overlap Problem*, 7 December 2026, Lean formalization commit 6cd3294. <https://github.com/jsamar/erdos36-lower-bound-lean4>.

4. M. R. Escobar Brunaud, *Finite witnesses for Erdős’s minimum-overlap problem through n=108: exact integer and Lean 4 verification*, v1.1, Zenodo (1 January 2027). <https://doi.org/10.5281/zenodo.25860572>.
