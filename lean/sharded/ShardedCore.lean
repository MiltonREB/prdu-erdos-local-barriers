import BarrierCore
namespace LocalBarrier
set_option maxHeartbeats 0
set_option maxRecDepth 100000

def RowsValid (L T c p : Nat) (all rows : List Word) : Prop :=
  ∀ x ∈ rows, p ≤ penalty L T x ∧
    ∀ y, Edge L x y → penalty L T y ≤ c → y ∈ all

def rowsOK (L T c p : Nat) (all rows : List Word) : Bool :=
  let idx := Std.HashSet.ofList all
  rows.all (rowOK L T c p idx)

theorem rows_sound {L T c p all rows}
    (h : rowsOK L T c p all rows = true) :
    RowsValid L T c p all rows := by
  intro x hx
  unfold rowsOK at h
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

theorem closed_of_shards {L T c p} {parts : List (List Word)}
    (h : ∀ rows ∈ parts, RowsValid L T c p parts.flatten rows) :
    Closed L T c p parts.flatten := by
  intro x hx
  obtain ⟨rows, hr, hm⟩ := List.mem_flatten.mp hx
  exact h rows hr x hm

#print axioms rows_sound
#print axioms closed_of_shards
end LocalBarrier
