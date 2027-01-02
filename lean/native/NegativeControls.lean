import BarrierCore
set_option maxHeartbeats 0
namespace LocalBarrier
-- At width 4 and T=1, there are legal neighbors in the cap-1 sublevel.
-- Retaining just one word cannot pass a closure check.
theorem omitted_neighbor_rejected :
    closureOK 4 1 1 0 [3] = false := by native_decide
theorem unbalanced_word_rejected :
    closureOK 4 1 20 0 [1] = false := by native_decide
-- Both selected positions are plus in the first word, so this is not an edge.
theorem illegal_swap_rejected :
    pathOK 4 1 20 3 [(0,1)] = false := by native_decide
theorem valid_swap_accepted :
    pathOK 4 1 20 3 [(0,2)] = true := by native_decide
-- Require an impossible lower floor on a penalty-zero word.
theorem false_floor_rejected :
    closureOK 4 1 20 2 [9] = false := by native_decide
#print axioms omitted_neighbor_rejected
#print axioms unbalanced_word_rejected
#print axioms illegal_swap_rejected
#print axioms valid_swap_accepted
#print axioms false_floor_rejected
#eval "LEAN NEGATIVE AND POSITIVE CONTROLS: 5/5 PASS"
end LocalBarrier
