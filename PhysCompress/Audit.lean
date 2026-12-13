module

import all PhysCompress.Geometry
import all PhysCompress.Acceleration
import all PhysCompress.SignedGeometry
import all PhysCompress.SignedWitnesses
import all PhysCompress.Certificates
import all PhysCompress.NonVacuity
import all PhysCompress.ExactScalarExtrema
import all PhysCompress.Perturbations
import all PhysCompress.MasslessExtrema
import all PhysCompress.RobustCertificate
import all PhysCompress.ExponentialExtrema
import all PhysCompress.MassiveExtrema
public import PhysCompress.ExtremaWitnesses
import all PhysCompress.ExtremaWitnesses
import all PhysCompress.LogSumExp
import all PhysCompress.ConvexAllocation
import all PhysCompress.EventOptimization
import all PhysCompress.Existence
import all PhysCompress.BitBudget
import all PhysCompress.MassiveConvexity
import all PhysCompress.MassiveGuarantee
public import PhysCompress.ConvexityWitnesses
import all PhysCompress.ConvexityWitnesses
import all PhysCompress.StrictConvexity
import all PhysCompress.OptimizationConstraints
import all PhysCompress.UniqueOptimum
import all PhysCompress.Gradients
import all PhysCompress.MultiplierSeparation
import all PhysCompress.KKT
import all PhysCompress.Duality
import all PhysCompress.OptimalityGap
import all PhysCompress.ConicCaratheodory
import all PhysCompress.SparseCertificate
import all PhysCompress.ConstraintScreening
import all PhysCompress.Irredundancy
public import PhysCompress.OptimalityWitnesses
import all PhysCompress.OptimalityWitnesses
import all PhysCompress.TreeGeometry
import all PhysCompress.PathExtrema
import all PhysCompress.CorrelatedCertificate
import all PhysCompress.SharedDirections
import all PhysCompress.CorrelatedConvexity
import all PhysCompress.CorrelatedWitnesses
public import PhysCompress.CorrelatedWitnesses
import all PhysCompress.MassSquaredGeometry
import all PhysCompress.MassiveTreeGeometry
import all PhysCompress.MassiveTreeExtrema
import all PhysCompress.MassiveTreeCertificate
import all PhysCompress.MassiveTreeLoss
import all PhysCompress.MassiveTreeConvexity
import all PhysCompress.MassiveSharedDirections
import all PhysCompress.MassiveRationalSemantics
import all PhysCompress.MassiveTreeWitnesses
import all PhysCompress.AffineSensitivity
public import PhysCompress.AffineSensitivity
public import PhysCompress.MassiveTreeWitnesses
meta import Lean

open Lean Elab Command in
run_cmd do
  let env ← getEnv
  let root := `PhysCompress
  let owners := env.header.moduleNames
  for owner in owners do
    if root.isPrefixOf owner then
      logInfo m!"PHYS-MODULE {owner}"
  let mut entries : Array (Name × Name) := #[]
  for (name, info) in env.constants.toList do
    let owner := match env.getModuleIdxFor? name with
      | some idx => owners[idx.toNat]!
      | none => env.mainModule
    if root.isPrefixOf owner then
      if info.isAxiom then
        throwError "project-owned unproved declaration {name} in {owner}"
      if info.isTheorem then
        entries := entries.push (name, owner)
  for (name, owner) in entries.qsort (fun a b => a.1.quickLt b.1) do
    let dependencies ← collectAxioms name
    unless dependencies.all (fun n => n == `propext || n == `Classical.choice || n == `Quot.sound) do
      throwError "unexpected kernel dependency for {name}: {dependencies}"
    logInfo m!"PHYS-THEOREM {owner} {name} [{String.intercalate ", " (dependencies.toList.map Name.toString)}]"
    if owner == `PhysCompress.SignedGeometry || owner == `PhysCompress.SignedWitnesses ||
      owner == `PhysCompress.Acceleration || owner == `PhysCompress.TreeGeometry || owner == `PhysCompress.PathExtrema ||
      owner == `PhysCompress.CorrelatedCertificate || owner == `PhysCompress.SharedDirections ||
      owner == `PhysCompress.CorrelatedConvexity || owner == `PhysCompress.CorrelatedWitnesses ||
      owner == `PhysCompress.MassSquaredGeometry ||
      owner == `PhysCompress.MassiveTreeGeometry ||
      owner == `PhysCompress.MassiveTreeExtrema ||
      owner == `PhysCompress.MassiveTreeCertificate ||
      owner == `PhysCompress.MassiveTreeLoss ||
      owner == `PhysCompress.MassiveTreeConvexity ||
      owner == `PhysCompress.MassiveSharedDirections ||
      owner == `PhysCompress.MassiveRationalSemantics ||
      owner == `PhysCompress.AffineSensitivity ||
      owner == `PhysCompress.MassiveTreeWitnesses then
      if let some info := env.find? name then
        let refs := info.getUsedConstantsAsSet.toArray.filter fun n => (env.find? n).any (·.isTheorem)
        logInfo m!"PHYS-DIRECT {name} {String.intercalate ", " ((refs.qsort Name.quickLt).toList.map Name.toString)}"

#print axioms PhysCompress.minkowski_signature
#print axioms PhysCompress.lightCone_coordinates
#print axioms PhysCompress.mass_shell
#print axioms PhysCompress.massless_shell
#print axioms PhysCompress.exact_mass_preservation
#print axioms PhysCompress.momentum_futureCausal
#print axioms PhysCompress.lightCone_inverse
#print axioms PhysCompress.future_shell_parametrization
#print axioms PhysCompress.boundaryRay_future_massless
#print axioms PhysCompress.minkowski_nonneg
#print axioms PhysCompress.massive_pair_identity
#print axioms PhysCompress.massless_pair_identity
#print axioms PhysCompress.invariantMassSq_gram
#print axioms PhysCompress.gram_nonneg
#print axioms PhysCompress.invariantMassSq_expansion
#print axioms PhysCompress.invariantMassSq_pair
#print axioms PhysCompress.finite_sum_mixed
#print axioms PhysCompress.relative_error_all_subsets
#print axioms PhysCompress.massless_pair_constraints_necessary
#print axioms PhysCompress.massless_pair_constraints_iff
#print axioms PhysCompress.mixed_error_certificate
#print axioms PhysCompress.massive_cross_constraints_sufficient

#print axioms PhysCompress.NonVacuity.event_physical
#print axioms PhysCompress.NonVacuity.original_distinct
#print axioms PhysCompress.NonVacuity.original_cross_positive
#print axioms PhysCompress.NonVacuity.accepted_event_differs
#print axioms PhysCompress.NonVacuity.accepted_pairwise
#print axioms PhysCompress.NonVacuity.accepted_all_subsets
#print axioms PhysCompress.NonVacuity.rejected_pairwise
#print axioms PhysCompress.NonVacuity.rejected_subset
#print axioms PhysCompress.NonVacuity.collinear_physical
#print axioms PhysCompress.NonVacuity.collinear_zero_cross
#print axioms PhysCompress.NonVacuity.collinear_changed
#print axioms PhysCompress.NonVacuity.collinear_zero_tolerance
#print axioms PhysCompress.NonVacuity.massive_coordinates
#print axioms PhysCompress.NonVacuity.massive_shells
#print axioms PhysCompress.NonVacuity.massive_identity_values
#print axioms PhysCompress.NonVacuity.naive_individual_shells
#print axioms PhysCompress.NonVacuity.naive_pair_values
#print axioms PhysCompress.NonVacuity.naive_every_pair
#print axioms PhysCompress.NonVacuity.naive_cross_exceeds
#print axioms PhysCompress.NonVacuity.naive_triple_values
#print axioms PhysCompress.NonVacuity.naive_triple_rejected
#print axioms PhysCompress.NonVacuity.ordered_allowances
#print axioms PhysCompress.NonVacuity.ordered_budget
#print axioms PhysCompress.NonVacuity.mixed_accepts
#print axioms PhysCompress.NonVacuity.mixed_triple_error
#print axioms PhysCompress.NonVacuity.mixed_zero_budget_fails
#print axioms PhysCompress.NonVacuity.missing_shell_fails
#print axioms PhysCompress.NonVacuity.signed_budget_counterexample
#print axioms PhysCompress.NonVacuity.negative_diagonal_fails
#print axioms PhysCompress.NonVacuity.negative_tolerance_fails
#print axioms PhysCompress.NonVacuity.massive_chart_physical
#print axioms PhysCompress.NonVacuity.empty_subset
#print axioms PhysCompress.NonVacuity.singleton_massless
#print axioms PhysCompress.NonVacuity.chart_boundaries
#print axioms PhysCompress.NonVacuity.chart_inverse_example
#print axioms PhysCompress.NonVacuity.zero_chart_nonzero_mass_fails
