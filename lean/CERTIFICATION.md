# Lean 4 certificate status — 1 January 2027

Author: Milton Roberto Escobar Brunaud.

Verification supplement to *Exact local penalty barriers in the balanced-swap graph for minimum overlap*. Original public evidence is unchanged. No private search/discovery engine is included.

## Results actually executed

Lean 4.19.0; pinned source commit `ddbfda8f7b09bdf8769ee89233614043c3f181ef`.
[Native CI run](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53136267773) completed successfully for all three cases below.

| Case | Target | Closure cap | Oriented words | Directed swaps checked | Formal result | Lake time |
|---|---:|---:|---:|---:|---|---:|
| N80P1 | 31 | 9 | 158 | 1,011,200 | Improvement barrier >= 10 | 20.05 s |
| N88P5 | 34 | 13 | 260 | 2,013,440 | Improvement barrier >= 14 | 36.80 s |
| N88P4 | 34 | 13 | 1,378 | 10,671,232 | Exact improvement barrier = 14 | 141.33 s |
| N88P2 | 34 | 10 | 170,307 | 1,318,857,408 | Lean full closure pending; exact C++ replay already recorded | — |

The central theorem is `LocalBarrier.N88_P4_exact`. The path has 854 legal swaps, maximum penalty 14 and final penalty 2. The closure below 14 and strict improvement criterion together prove equality, not merely a lower bound. The three tested closed sets total 1,796 rows and 13,695,872 directed swap tests; the closure-row counts do not imply disjoint sets across cases.

## Trust and scope

`exact_from_bounds`, `closure_sound`, and `path_sound` are general Lean theorems using only standard Lean axioms (propext, Quot.sound, and in closure_sound Classical.choice). Concrete data checks use `native_decide`; their reported axioms additionally include `Lean.ofReduceBool`, reflecting trust in native evaluation. No `sorryAx` was reported by these theorem checks. The exact verifier recomputes the encoded signed cross-histograms in Lean. It does not supply a separately proved general refinement theorem from pair-count notation to the bitwise arithmetic. Connectivity and list uniqueness remain separately checked by the original computational audit and data generator. Closure of a containing set, not its exact connectedness, suffices for the lower barrier theorem. No global minimum-overlap optimum follows; the central theorem concerns a strictly improving endpoint, not a path to P=0.

Five Lean positive/negative controls passed in the native runs. The hashed original data were checked before every run. Results are reproducible by third parties, but this is not a claim of completed independent peer review.

## Reproduce

```sh
git clone https://github.com/MiltonREB/prdu-erdos-local-barriers.git
cd prdu-erdos-local-barriers
git checkout ddbfda8f7b09bdf8769ee89233614043c3f181ef
sha256sum -c SHA256SUMS
cd lean
# Install Lean 4.19.0 with elan before running.
lake build NegativeControls
python3 generate.py --data ../data --out Case.lean --case N88P4
lake build Case
```

Repeat the final two commands with `N80P1` or `N88P5`. A fourth case `N88P2` is substantially more costly and is NOT yet a completed Lean certificate. Sharded verification was tested successfully on branch `lean4-shards`: [run 53136853046](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53136853046). N80P1 was proved again by composing all four shards. For N88P2, the complete 170,307-word list was loaded and a 128-row pilot passed in 34.22 seconds, including build overhead. The pilot cannot establish full closure. The complete 16-shard workflow has now been launched on branch `lean4-full`, [run 53137019523](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53137019523); its aggregate theorem is still pending.

[Colab notebook (native Lake)](https://colab.research.google.com/github/MiltonREB/prdu-erdos-local-barriers/blob/lean4-notebook/lean/PRDU_MO_B_Lean4.ipynb).

## Recorded CI excerpts (actual completed jobs)

### Job 164543699478

[Original log](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53136267773/job/164543699478)

```text
2027-01-01T12:08:29.1447172Z info: ././././BarrierCore.lean:238:0: 'LocalBarrier.exact_from_bounds' depends on axioms: [propext, Quot.sound]
2027-01-01T12:08:29.1448436Z info: ././././BarrierCore.lean:239:0: 'LocalBarrier.closure_sound' depends on axioms: [propext, Classical.choice, Quot.sound]
2027-01-01T12:08:29.1449563Z info: ././././BarrierCore.lean:240:0: 'LocalBarrier.path_sound' depends on axioms: [propext, Quot.sound]
2027-01-01T12:08:30.3460888Z info: ././././NegativeControls.lean:18:0: 'LocalBarrier.omitted_neighbor_rejected' depends on axioms: [propext, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:30.3462648Z info: ././././NegativeControls.lean:19:0: 'LocalBarrier.unbalanced_word_rejected' depends on axioms: [propext, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:30.3464712Z info: ././././NegativeControls.lean:20:0: 'LocalBarrier.illegal_swap_rejected' depends on axioms: [propext, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:30.3466367Z info: ././././NegativeControls.lean:21:0: 'LocalBarrier.valid_swap_accepted' depends on axioms: [propext, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:30.3467866Z info: ././././NegativeControls.lean:22:0: 'LocalBarrier.false_floor_rejected' depends on axioms: [propext, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:30.3468987Z info: ././././NegativeControls.lean:23:0: "LEAN NEGATIVE AND POSITIVE CONTROLS: 5/5 PASS"
2027-01-01T12:08:30.7820535Z info: ././././BarrierCore.lean:238:0: 'LocalBarrier.exact_from_bounds' depends on axioms: [propext, Quot.sound]
2027-01-01T12:08:30.7822073Z info: ././././BarrierCore.lean:239:0: 'LocalBarrier.closure_sound' depends on axioms: [propext, Classical.choice, Quot.sound]
2027-01-01T12:08:30.7823353Z info: ././././BarrierCore.lean:240:0: 'LocalBarrier.path_sound' depends on axioms: [propext, Quot.sound]
2027-01-01T12:08:50.5017098Z info: ././././Case.lean:171:0: "ROOT AND 158 STATES LOADED: N80P1"
2027-01-01T12:08:50.5018183Z info: ././././Case.lean:178:0: 'LocalBarrier.lower_barrier' depends on axioms: [propext, Classical.choice, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:50.5019076Z info: ././././Case.lean:179:0: "CLOSED SET AND LOWER BARRIER: N80P1 >= 10 PASS"
2027-01-01T12:08:50.5185490Z 	User time (seconds): 19.75
2027-01-01T12:08:50.5186938Z 	Elapsed (wall clock) time (h:mm:ss or m:ss): 0:20.05
2027-01-01T12:08:50.5189178Z 	Maximum resident set size (kbytes): 952352
2027-01-01T12:08:50.5194421Z 	Exit status: 0
```

### Job 164543699481

[Original log](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53136267773/job/164543699481)

```text
2027-01-01T12:08:39.3812773Z info: ././././BarrierCore.lean:238:0: 'LocalBarrier.exact_from_bounds' depends on axioms: [propext, Quot.sound]
2027-01-01T12:08:39.3813469Z info: ././././BarrierCore.lean:239:0: 'LocalBarrier.closure_sound' depends on axioms: [propext, Classical.choice, Quot.sound]
2027-01-01T12:08:39.3814053Z info: ././././BarrierCore.lean:240:0: 'LocalBarrier.path_sound' depends on axioms: [propext, Quot.sound]
2027-01-01T12:08:40.2823204Z info: ././././NegativeControls.lean:18:0: 'LocalBarrier.omitted_neighbor_rejected' depends on axioms: [propext, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:40.2824260Z info: ././././NegativeControls.lean:19:0: 'LocalBarrier.unbalanced_word_rejected' depends on axioms: [propext, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:40.2825382Z info: ././././NegativeControls.lean:20:0: 'LocalBarrier.illegal_swap_rejected' depends on axioms: [propext, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:40.2826807Z info: ././././NegativeControls.lean:21:0: 'LocalBarrier.valid_swap_accepted' depends on axioms: [propext, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:40.2827844Z info: ././././NegativeControls.lean:22:0: 'LocalBarrier.false_floor_rejected' depends on axioms: [propext, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:40.2828722Z info: ././././NegativeControls.lean:23:0: "LEAN NEGATIVE AND POSITIVE CONTROLS: 5/5 PASS"
2027-01-01T12:08:40.5973991Z info: ././././BarrierCore.lean:238:0: 'LocalBarrier.exact_from_bounds' depends on axioms: [propext, Quot.sound]
2027-01-01T12:08:40.5974790Z info: ././././BarrierCore.lean:239:0: 'LocalBarrier.closure_sound' depends on axioms: [propext, Classical.choice, Quot.sound]
2027-01-01T12:09:17.1288322Z info: ././././BarrierCore.lean:240:0: 'LocalBarrier.path_sound' depends on axioms: [propext, Quot.sound]
2027-01-01T12:09:17.1292332Z info: ././././Case.lean:273:0: "ROOT AND 260 STATES LOADED: N88P5"
2027-01-01T12:09:17.1293051Z info: ././././Case.lean:280:0: 'LocalBarrier.lower_barrier' depends on axioms: [propext, Classical.choice, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:09:17.1293816Z info: ././././Case.lean:281:0: "CLOSED SET AND LOWER BARRIER: N88P5 >= 14 PASS"
2027-01-01T12:09:17.1370384Z 	User time (seconds): 36.66
2027-01-01T12:09:17.1371764Z 	Elapsed (wall clock) time (h:mm:ss or m:ss): 0:36.80
2027-01-01T12:09:17.1373732Z 	Maximum resident set size (kbytes): 955392
2027-01-01T12:09:17.1379010Z 	Exit status: 0
```

### Job 164543699184

[Original log](https://github.com/MiltonREB/prdu-erdos-local-barriers/actions/runs/53136267773/job/164543699184)

```text
2027-01-01T12:08:26.9119729Z info: ././././BarrierCore.lean:238:0: 'LocalBarrier.exact_from_bounds' depends on axioms: [propext, Quot.sound]
2027-01-01T12:08:26.9120517Z info: ././././BarrierCore.lean:239:0: 'LocalBarrier.closure_sound' depends on axioms: [propext, Classical.choice, Quot.sound]
2027-01-01T12:08:26.9121120Z info: ././././BarrierCore.lean:240:0: 'LocalBarrier.path_sound' depends on axioms: [propext, Quot.sound]
2027-01-01T12:08:27.8130030Z info: ././././NegativeControls.lean:18:0: 'LocalBarrier.omitted_neighbor_rejected' depends on axioms: [propext, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:27.8130932Z info: ././././NegativeControls.lean:19:0: 'LocalBarrier.unbalanced_word_rejected' depends on axioms: [propext, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:27.8132469Z info: ././././NegativeControls.lean:20:0: 'LocalBarrier.illegal_swap_rejected' depends on axioms: [propext, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:27.8133652Z info: ././././NegativeControls.lean:21:0: 'LocalBarrier.valid_swap_accepted' depends on axioms: [propext, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:27.8134543Z info: ././././NegativeControls.lean:22:0: 'LocalBarrier.false_floor_rejected' depends on axioms: [propext, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:08:27.8135266Z info: ././././NegativeControls.lean:23:0: "LEAN NEGATIVE AND POSITIVE CONTROLS: 5/5 PASS"
2027-01-01T12:08:28.1802065Z info: ././././BarrierCore.lean:238:0: 'LocalBarrier.exact_from_bounds' depends on axioms: [propext, Quot.sound]
2027-01-01T12:08:28.1802541Z info: ././././BarrierCore.lean:239:0: 'LocalBarrier.closure_sound' depends on axioms: [propext, Classical.choice, Quot.sound]
2027-01-01T12:08:28.1802942Z info: ././././BarrierCore.lean:240:0: 'LocalBarrier.path_sound' depends on axioms: [propext, Quot.sound]
2027-01-01T12:10:49.2115835Z info: ././././Case.lean:1395:0: "ROOT AND 1378 STATES LOADED: N88P4"
2027-01-01T12:10:49.2119640Z info: ././././Case.lean:1402:0: 'LocalBarrier.lower_barrier' depends on axioms: [propext, Classical.choice, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:10:49.2120324Z info: ././././Case.lean:1403:0: "CLOSED SET AND LOWER BARRIER: N88P4 >= 14 PASS"
2027-01-01T12:10:49.2120895Z info: ././././Case.lean:2268:0: 'LocalBarrier.N88_P4_exact' depends on axioms: [propext, Classical.choice, Lean.ofReduceBool, Quot.sound]
2027-01-01T12:10:49.2121413Z info: ././././Case.lean:2269:0: "N88 P4 EXACT BARRIER = 14 PASS"
2027-01-01T12:10:49.2320308Z 	User time (seconds): 141.35
2027-01-01T12:10:49.2321283Z 	Elapsed (wall clock) time (h:mm:ss or m:ss): 2:21.33
2027-01-01T12:10:49.2322247Z 	Maximum resident set size (kbytes): 1039856
2027-01-01T12:10:49.2324057Z 	Exit status: 0
```

