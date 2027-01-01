import Lake
open Lake DSL
package «local_barrier» where
  precompileModules := true
  moreLeancArgs := #["-O3", "-march=native"]
lean_lib BarrierCore
lean_lib Case
lean_lib NegativeControls
