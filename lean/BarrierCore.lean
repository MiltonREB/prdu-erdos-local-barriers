import Lean
import Std

set_option maxHeartbeats 0
set_option maxRecDepth 100000

namespace LocalBarrier

abbrev Word := Nat

-- Fixed domain: the low L bits of a natural number are the plus positions.
-- All published examples have L <= 192. Count 16-bit blocks by an exact
-- lookup table constructed in Lean, by testing each bit of each block.
def table16 : Array Nat :=
  ((List.range 65536).map fun x =>
    ((List.range 16).filter fun i => x.testBit i).length).toArray

def pc16 (x : UInt64) : Nat :=
  table16[(x &&& 65535).toNat]!

def pc64 (x : UInt64) : Nat :=
  pc16 x + pc16 (x >>> 16) + pc16 (x >>> 32) + pc16 (x >>> 48)

def pop (x : Nat) : Nat :=
  pc64 (UInt64.ofNat x) +
  pc64 (UInt64.ofNat (x >>> 64)) +
  pc64 (UInt64.ofNat (x >>> 128))

def widthMask (L : Nat) : Nat := (1 <<< L) - 1

def balanced (L : Nat) (x : Word) : Prop :=
  L ≤ 192 ∧ L % 2 = 0 ∧ x ≤ widthMask L ∧ pop x = L / 2

instance (L : Nat) (x : Word) : Decidable (balanced L x) := by
  unfold balanced
  infer_instance

-- Lag indices 2(d-1), 2(d-1)+1 correspond to +d,-d.
-- Zero lag is zero for complementary sets; it adds no penalty.
def lagCount (L : Nat) (x : Word) (r : Nat) : Nat :=
  let y := widthMask L ^^^ x
  let d := r / 2 + 1
  if r % 2 = 0 then pop ((x >>> d) &&& y)
  else pop ((y >>> d) &&& x)

def lags (L : Nat) : List Nat := List.range (2 * (L - 1))

def excess (L T : Nat) (x : Word) (r : Nat) : Nat :=
  let a := lagCount L x r - T
  a * a

def penalty (L T : Nat) (x : Word) : Nat :=
  ((lags L).map (excess L T x)).sum

def energy (L : Nat) (x : Word) : Nat :=
  ((lags L).map (lagCount L x)).foldl Nat.max 0

def positives (L : Nat) (x : Word) : List Nat :=
  (List.range L).filter fun i => x.testBit i

def negatives (L : Nat) (x : Word) : List Nat :=
  (List.range L).filter fun i => !x.testBit i

def swapBits (x : Word) (i j : Nat) : Word :=
  x ^^^ (1 <<< i) ^^^ (1 <<< j)

def Edge (L : Nat) (x y : Word) : Prop :=
  ∃ i j : Nat, i ∈ positives L x ∧ j ∈ negatives L x ∧ y = swapBits x i j

-- This relation includes the penalty at BOTH endpoints.
inductive Reach (L T cap : Nat) : Word → Word → Prop where
  | refl {x} : penalty L T x ≤ cap → Reach L T cap x x
  | cons {x y z} : penalty L T x ≤ cap → Edge L x y →
      Reach L T cap y z → Reach L T cap x z

def ImprovesAt (L T cap : Nat) (x : Word) : Prop :=
  ∃ y, Reach L T cap x y ∧ penalty L T y < penalty L T x

def ExactBarrier (L T b : Nat) (x : Word) : Prop :=
  ImprovesAt L T b x ∧ ∀ c, c < b → ¬ ImprovesAt L T c x

theorem reach_start {L T c x y} (h : Reach L T c x y) :
    penalty L T x ≤ c := by
  cases h with
  | refl h => exact h
  | cons h _ _ => exact h

theorem reach_mono {L T c d x y} (h : Reach L T c x y) (hd : c ≤ d) :
    Reach L T d x y := by
  induction h with
  | refl h => exact Reach.refl (Nat.le_trans h hd)
  | cons h he _ ih => exact Reach.cons (Nat.le_trans h hd) he ih

-- Abstract closed-set certificate: reachable membership, not global optimality.
def Closed (L T c p : Nat) (S : List Word) : Prop :=
  ∀ x, x ∈ S → p ≤ penalty L T x ∧
    ∀ y, Edge L x y → penalty L T y ≤ c → y ∈ S

theorem reach_stays {L T c p S x y}
    (hc : Closed L T c p S) (h : Reach L T c x y) :
    x ∈ S → y ∈ S := by
  induction h with
  | refl _ => exact id
  | cons _ he ht ih =>
    intro hm
    exact ih ((hc _ hm).2 _ he (reach_start ht))

theorem closed_excludes {L T c S root}
    (hx : root ∈ S) (hc : Closed L T c (penalty L T root) S) :
    ¬ ImprovesAt L T c root := by
  rintro ⟨y, hp, hi⟩
  have hm := reach_stays hc hp hx
  have hf := (hc y hm).1
  omega

theorem exact_from_bounds {L T c root}
    (lo : ¬ ImprovesAt L T c root)
    (hi : ImprovesAt L T (c+1) root) :
    ExactBarrier L T (c+1) root := by
  constructor
  · exact hi
  · intro d hd
    rintro ⟨y, hy, hp⟩
    have hdc : d ≤ c := by omega
    exact lo ⟨y, reach_mono hy hdc, hp⟩

-- Short-circuit sum: a true result proves that a sum of nonnegative terms
-- is strictly above the cap. No heuristic decision can discard a neighbor.
def over (f : Nat → Nat) : Nat → List Nat → Bool
  | _, [] => false
  | cap, a::as =>
    if f a > cap then true else over f (cap - f a) as

theorem over_sound (f : Nat → Nat) (xs : List Nat) (cap : Nat)
    (h : over f cap xs = true) : cap < (xs.map f).sum := by
  induction xs generalizing cap with
  | nil => simp [over] at h
  | cons a as ih =>
    simp only [over] at h
    simp only [List.map_cons, List.sum_cons]
    split at h
    next ha => omega
    next ha =>
      have hh := ih (cap - f a) h
      omega

theorem sum_filter_le (f : Nat → Nat) (sel : Nat → Bool) (xs : List Nat) :
    ((xs.filter sel).map f).sum ≤ (xs.map f).sum := by
  induction xs with
  | nil => simp
  | cons a as ih =>
    simp only [List.filter_cons, List.map_cons, List.sum_cons]
    split <;> simp_all <;> omega

def hot (L T : Nat) (x : Word) : List Nat :=
  (lags L).filter fun r => decide (T-1 ≤ lagCount L x r)

-- Checking a subset is only an acceleration; the full set is always the
-- fallback. Membership is an ordinary Lean Std.HashSet lookup.
def neighborOK (L T c : Nat) (idx : Std.HashSet Word) (hs : List Nat)
    (y : Word) : Bool :=
  if over (excess L T y) c hs then true
  else if idx.contains y then true
  else over (excess L T y) c (lags L)

theorem neighbor_sound {L T c S x y}
    (h : neighborOK L T c (Std.HashSet.ofList S) (hot L T x) y = true)
    (hy : penalty L T y ≤ c) : y ∈ S := by
  unfold neighborOK at h
  split at h
  next hh =>
    have ha := over_sound (excess L T y) (hot L T x) c hh
    have hb := sum_filter_le (excess L T y)
      (fun r => decide (T-1 ≤ lagCount L x r)) (lags L)
    unfold hot at ha
    unfold penalty at hy
    omega
  next hh =>
    split at h
    next hm =>
      simpa using hm
    next hm =>
      have ha := over_sound (excess L T y) (lags L) c h
      unfold penalty at hy
      omega

def rowOK (L T c p : Nat) (idx : Std.HashSet Word) (x : Word) : Bool :=
  let hs := hot L T x
  decide (balanced L x ∧ p ≤ penalty L T x ∧ penalty L T x ≤ c) &&
  ((positives L x).all fun i =>
    (negatives L x).all fun j =>
      neighborOK L T c idx hs (swapBits x i j))

def closureOK (L T c p : Nat) (S : List Word) : Bool :=
  let idx := Std.HashSet.ofList S
  S.all (rowOK L T c p idx)

theorem closure_sound {L T c p S}
    (h : closureOK L T c p S = true) : Closed L T c p S := by
  intro x hx
  unfold closureOK at h
  have hr := (List.all_eq_true.mp h) x hx
  unfold rowOK at hr
  have hparts := Bool.and_eq_true_iff.mp hr
  have hscore := of_decide_eq_true hparts.1
  constructor
  · exact hscore.2.1
  · intro y he hy
    obtain ⟨i,j,hi,hj,heq⟩ := he
    subst y
    have hh := (List.all_eq_true.mp ((List.all_eq_true.mp hparts.2) i hi)) j hj
    exact neighbor_sound hh hy

abbrev Move := Nat × Nat

def endWord (x : Word) : List Move → Word
  | [] => x
  | (i,j)::ms => endWord (swapBits x i j) ms

def pathOK (L T c : Nat) (x : Word) : List Move → Bool
  | [] => decide (balanced L x ∧ penalty L T x ≤ c)
  | (i,j)::ms =>
    decide (balanced L x ∧ penalty L T x ≤ c ∧
      i ∈ positives L x ∧ j ∈ negatives L x) &&
      pathOK L T c (swapBits x i j) ms

theorem path_sound {L T c x ms} (h : pathOK L T c x ms = true) :
    Reach L T c x (endWord x ms) := by
  induction ms generalizing x with
  | nil =>
    exact Reach.refl (of_decide_eq_true h).2
  | cons a ms ih =>
    obtain ⟨i,j⟩ := a
    have hh := Bool.and_eq_true_iff.mp h
    have hv := of_decide_eq_true hh.1
    exact Reach.cons hv.2.1 ⟨i,j,hv.2.2.1,hv.2.2.2,rfl⟩ (ih hh.2)

#print axioms exact_from_bounds
#print axioms closure_sound
#print axioms path_sound

end LocalBarrier
