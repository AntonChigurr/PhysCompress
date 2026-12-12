# E2.3.1 direct theorem dependencies

Kernel declarations referenced directly by each proof, including generated helpers.
The full transitive axiom check runs separately for every project theorem.

```text
PhysCompress.MassiveExamples.attained PhysCompress.witness_nonnegative, PhysCompress.MassiveTree.extrema
PhysCompress.MassiveExamples.cancellation PhysCompress.RootedTree.pair_error, PhysCompress.witness_shared_edge_cancels, PhysCompress.witnessRadii._proof_1, PhysCompress.witnessRadii._proof_2, PhysCompress.witness_branch_attained
PhysCompress.MassiveExamples.every_subset PhysCompress.MassiveExamples.one_percent, PhysCompress.witness_nonnegative, PhysCompress.MassiveTree.subset_bound
PhysCompress.MassiveExamples.excessive Mathlib.Tactic.Push.not_exists._simp_1, PhysCompress.MassiveTree.robust_iff, PhysCompress.MassiveTree.reference, PhysCompress.witnessTree._proof_5, Std.le_refl._simp_1, zero_le_one._simp_1, PhysCompress.witnessTree._proof_3, PhysCompress.witnessTree._proof_2, Finset.mem_singleton._simp_1, zero_ne_one._simp_1, not_lt._simp_1, PhysCompress.witness_nonnegative, PhysCompress.witnessRadii._proof_1, PhysCompress.MassiveTree.upper_formula, PhysCompress.witnessTree._proof_4, PhysCompress.witnessTree._proof_1, PhysCompress.witnessRadii._proof_2, Finset.mem_insert._simp_1
PhysCompress.MassiveExamples.independent_rejected PhysCompress.MassiveTree.reference, PhysCompress.MassiveExamples.one_percent, PhysCompress.witnessTree._proof_5, PhysCompress.witnessTree._proof_3, PhysCompress.witnessTree._proof_2, Finset.mem_singleton._simp_1, zero_ne_one._simp_1, PhysCompress.witnessRadii._proof_1, PhysCompress.witnessTree._proof_4, PhysCompress.witnessTree._proof_1, PhysCompress.witnessRadii._proof_2, Finset.mem_insert._simp_1
PhysCompress.MassiveExamples.noncorner PhysCompress.MassiveTree.lower_formula, lt_add_iff_pos_right._simp_1, PhysCompress.ExtremaWitnesses.massive_corners_strictly_above_minimum, Std.le_refl._simp_1, OfNat.ofNat_ne_zero._simp_1, one_ne_zero._simp_1, PhysCompress.MassiveTree.shared_group, PhysCompress.ExtremaWitnesses.witness_log_two_pos, Real.exp_ne_zero._simp_1, le_add_iff_nonneg_right._simp_1, PhysCompress.ExtremaWitnesses.massive_noncorner_minimum, PhysCompress.MassiveExamples.common._proof_2, PhysCompress.MassiveExamples.mixed._proof_3, PhysCompress.MassiveExamples.common._proof_1, PhysCompress.MassiveExamples.window._proof_1, PhysCompress.ExtremaWitnesses.witness_log_four_eq, gt_iff_lt._simp_1
PhysCompress.MassiveExamples.nontrivial_shell PhysCompress.witness_cap_violation, PhysCompress.witness_admissible, PhysCompress.TreeEvent.correctedX.congr_simp, PhysCompress.MassiveExamples.physical_mixed, PhysCompress.witnessTree._proof_3, PhysCompress.witnessRadii._proof_1, PhysCompress.witnessRadii._proof_2, PhysCompress.MassiveTree.restored_shell
PhysCompress.MassiveExamples.one_percent PhysCompress.MassiveTree.reference, PhysCompress.witnessTree._proof_5, PhysCompress.witnessTree._proof_3, PhysCompress.witnessTree._proof_2, Finset.mem_singleton._simp_1, zero_ne_one._simp_1, PhysCompress.witness_nonnegative, PhysCompress.MassiveExamples.mixed._proof_3, PhysCompress.MassiveTree.sufficient, PhysCompress.witnessRadii._proof_1, PhysCompress.witnessTree._proof_4, PhysCompress.witnessTree._proof_1, PhysCompress.witnessRadii._proof_2, Finset.mem_insert._simp_1, PhysCompress.MassiveTree.loss._proof_1
PhysCompress.MassiveExamples.pair_not_subset Std.le_refl._simp_1, PhysCompress.MassiveExamples.spread._proof_1, PhysCompress.muMomentum._proof_1, PhysCompress.MassiveExamples.spread._proof_2, PhysCompress.MassiveExamples.triangle._proof_1, PhysCompress.MassiveExamples.common._proof_1, PhysCompress.MassiveExamples.spread._proof_4, PhysCompress.MassiveExamples.spread_coordinates, PhysCompress.invariantMassSq_pair, PhysCompress.MassiveExamples.spread._proof_3
PhysCompress.MassiveExamples.physical_mixed PhysCompress.muMomentum._proof_1, PhysCompress.witnessTree._proof_3, zero_ne_one._simp_1, PhysCompress.MassiveTree.source_shell
PhysCompress.MassiveExamples.shared_masses PhysCompress.MassiveTree.shared_positive, PhysCompress.MassiveTree.shared_group, Real.exp_ne_zero._simp_1, Finset.mem_singleton._simp_1, div_left_inj'._simp_1, Finset.mem_insert._simp_1
PhysCompress.MassiveExamples.spread_coordinates PhysCompress.witnessTree._proof_5, PhysCompress.MassiveExamples.spread._proof_1, PhysCompress.witnessTree._proof_3, PhysCompress.witnessTree._proof_2, Finset.mem_singleton._simp_1, PhysCompress.MassiveExamples.spread._proof_2, PhysCompress.MassiveExamples.triangle._proof_1, PhysCompress.witnessTree._proof_4, PhysCompress.witnessTree._proof_1, PhysCompress.MassiveExamples.common._proof_1, PhysCompress.MassiveExamples.spread._proof_4, PhysCompress.MassiveExamples.spread._proof_3
PhysCompress.MassiveTree.angular_convex PhysCompress.blend_const, PhysCompress.MassiveTree.tilted_square
PhysCompress.MassiveTree.backward_simulation PhysCompress.MassiveTree.pair_simulation, PhysCompress.RootedTree.axes_image
PhysCompress.MassiveTree.corner_convex PhysCompress.MassiveTree.energy_affine, PhysCompress.MassiveTree.angular_convex, PhysCompress.PreservesBlend.mul_const, PhysCompress.PreservesBlend.add, PhysCompress.MassiveTree.signs, PhysCompress.PreservesBlend.exp_convex
PhysCompress.MassiveTree.corners_exact PhysCompress.MassiveTree.upper_formula, sup_le_iff._simp_3, Bool.forall_bool._simp_1
PhysCompress.MassiveTree.cross_nonneg PhysCompress.minkowski_nonneg, PhysCompress.MassiveTree.cross._proof_1, PhysCompress.MassiveTree.source_shell
PhysCompress.MassiveTree.energy_affine
PhysCompress.MassiveTree.equal_angles PhysCompress.MassiveTree.reference, OfNat.ofNat_ne_zero._simp_1
PhysCompress.MassiveTree.exact_coordinate PhysCompress.RootedTree.coordinate_image
PhysCompress.MassiveTree.extrema PhysCompress.MassiveTree.forward_simulation, PhysCompress.massive_physical_extrema, PhysCompress.MassiveTree.backward_simulation, PhysCompress.MassiveTree.hq, PhysCompress.RootedTree.pathRadius_nonneg
PhysCompress.MassiveTree.feasible_convex PhysCompress.MassiveTree.loss_convex, PhysCompress.MassiveTree.energy_affine, PhysCompress.TreeEvent.coordinateLog_convex, PhysCompress.MassiveTree.corner_convex, _private.PhysCompress.MassiveTreeConvexity.0.PhysCompress.MassiveTree.feasible_convex._simp_1_1
PhysCompress.MassiveTree.feasible_sound PhysCompress.TreeEvent.coordinateLog_radius, PhysCompress.TreeEvent.caps_redundant, Std.le_refl._simp_1, PhysCompress.MassiveTree.sufficient, PhysCompress.TreeEvent.selectedRadius_nonneg
PhysCompress.MassiveTree.forward_simulation Std.le_refl._simp_1, PhysCompress.MassiveTree.pair_simulation, PhysCompress.RootedTree.path_image
PhysCompress.MassiveTree.loss_convex PhysCompress.MassiveTree.energy_affine, PhysCompress.PreservesBlend.mul_const, PhysCompress.PreservesBlend.add, PhysCompress.MassiveTree.path_convex, PhysCompress.MassiveTree.signs
PhysCompress.MassiveTree.loss_sufficient PhysCompress.MassiveTree.lower_formula, PhysCompress.MassiveTree.reference, PhysCompress.square_angular_loss, PhysCompress.MassiveTree.signs, PhysCompress.RootedTree.pathRadius_nonneg, PhysCompress.massive_boundary_minimum, PhysCompress.lower_massive_energy_estimate
PhysCompress.MassiveTree.lower_formula PhysCompress.MassiveTree.mass_eq
PhysCompress.MassiveTree.mass_eq PhysCompress.MassiveTree.hμ
PhysCompress.MassiveTree.massless_recovery PhysCompress.mu_null, PhysCompress.MassiveTree.hq, PhysCompress.TreeEvent.event_robust_iff
PhysCompress.MassiveTree.pair_simulation PhysCompress.RootedTree.pair_error, PhysCompress.massive_pair_identity, PhysCompress.MassiveTree.cross._proof_1, PhysCompress.mu_cross, PhysCompress.MassiveTree.restored.eq_1, PhysCompress.MassiveTree.hq, PhysCompress.reconstruct.eq_1, PhysCompress.massivePairSq.eq_1, PhysCompress.massivePairSq._proof_1, PhysCompress.MassiveTree.mass_eq, PhysCompress.MassiveTree.changed.eq_1
PhysCompress.MassiveTree.pair_total PhysCompress.MassiveTree.source_shell, PhysCompress.invariantMassSq_pair
PhysCompress.MassiveTree.path_convex PhysCompress.TreeEvent.selectedRadius_convex, _private.PhysCompress.MassiveTreeConvexity.0.PhysCompress.MassiveTree.path_convex._simp_1_1
PhysCompress.MassiveTree.reference PhysCompress.mu_cross, PhysCompress.MassiveTree.hq
PhysCompress.MassiveTree.restored_shell PhysCompress.mu_future, PhysCompress.MassiveTree.hq, PhysCompress.mu_shell, PhysCompress.MassiveTree.hμ
PhysCompress.MassiveTree.robust_iff PhysCompress.MassiveTree.extrema
PhysCompress.MassiveTree.shared_group PhysCompress.TreeEvent.correctedX.congr_simp, PhysCompress.TreeEvent.correctedY.congr_simp, OfNat.ofNat_ne_zero._simp_1, PhysCompress.MassiveTree.cross._proof_1, PhysCompress.mu_cross, PhysCompress.MassiveTree.restored.eq_1, PhysCompress.MassiveTree.hq, PhysCompress.MassiveTree.changed.eq_1
PhysCompress.MassiveTree.shared_null PhysCompress.MassiveTree.zero_cross, PhysCompress.TreeEvent.correctedX.congr_simp, PhysCompress.TreeEvent.correctedY.congr_simp, OfNat.ofNat_ne_zero._simp_1, PhysCompress.MassiveTree.cross._proof_1, PhysCompress.mu_cross, PhysCompress.MassiveTree.restored.eq_1, PhysCompress.MassiveTree.hq, PhysCompress.MassiveTree.changed.eq_1
PhysCompress.MassiveTree.shared_positive PhysCompress.MassiveTree.zero_cross, PhysCompress.MassiveTree.equal_angles, PhysCompress.MassiveTree.cross_nonneg
PhysCompress.MassiveTree.signs PhysCompress.MassiveTree.hq, PhysCompress.MassiveTree.hμ
PhysCompress.MassiveTree.source_shell PhysCompress.mu_future, PhysCompress.MassiveTree.hq, PhysCompress.mu_shell, PhysCompress.MassiveTree.hμ
PhysCompress.MassiveTree.subset_bound PhysCompress.finite_sum_mixed, PhysCompress.invariantMassSq_expansion, PhysCompress.MassiveTree.robust_iff, PhysCompress.MassiveTree.cross._proof_1, PhysCompress.MassiveTree.cross.eq_1, PhysCompress.MassiveTree.source_shell, ge_iff_le._simp_1, PhysCompress.MassiveTree.restored_shell, PhysCompress.MassiveTree.hμ, PhysCompress.MassiveTree.changed.eq_1
PhysCompress.MassiveTree.sufficient PhysCompress.MassiveTree.corners_exact, PhysCompress.MassiveTree.loss_sufficient
PhysCompress.MassiveTree.tilted_square Mathlib.Tactic.Push.not_exists._simp_1, PhysCompress.exp_sum_pos, OfNat.ofNat_ne_zero._simp_1, not_lt._simp_1, PhysCompress.finite_log_sum_exp_convex
PhysCompress.MassiveTree.universal_lower PhysCompress.MassiveTree.loss_sufficient, PhysCompress.MassiveTree.extrema
PhysCompress.MassiveTree.unordered_expansion Finset.mem_filter._simp_1, PhysCompress.invariantMassSq_expansion, _private.PhysCompress.MassiveTreeCertificate.0.PhysCompress.MassiveTree.unordered_expansion._simp_1_2, lt_or_lt_iff_ne._simp_2, Finset.mem_product._simp_1, _private.PhysCompress.MassiveTreeCertificate.0.PhysCompress.MassiveTree.unordered_expansion._simp_1_3, imp_self._simp_1, Finset.mem_union._simp_1, PhysCompress.MassiveTree.source_shell
PhysCompress.MassiveTree.upper_formula PhysCompress.MassiveTree.mass_eq
PhysCompress.MassiveTree.zero_cross PhysCompress.MassiveTree.reference, _private.PhysCompress.MassiveSharedDirections.0.PhysCompress.MassiveTree.zero_cross._simp_1_2, OfNat.ofNat_ne_zero._simp_1, PhysCompress.MassiveTree.hq, mul_eq_zero._simp_1, PhysCompress.MassiveTree.hμ, pow_eq_zero_iff._simp_1, div_eq_zero_iff._simp_1
PhysCompress.MassiveTree.zero_iff PhysCompress.MassiveTree.robust_iff, abs_nonpos_iff._simp_1
PhysCompress.RationalModel.cartesian_exact PhysCompress.muMomentum._proof_1
PhysCompress.RationalModel.compare_exact PhysCompress.RationalModel.cross_exact, Rat.cast_sub._simp_1, Rat.cast_mul._simp_1, Rat.cast_abs._simp_1, Rat.cast_le._simp_1
PhysCompress.RationalModel.cross_exact PhysCompress.mu_cross, Rat.natCast_lt_cast._simp_1, PhysCompress.RationalModel.Canonical.hq, PhysCompress.RationalModel.Canonical.real.eq_1
PhysCompress.RationalModel.subset_exact PhysCompress.RationalModel.cross_exact, PhysCompress.invariantMassSq_expansion, Rat.natCast_lt_cast._simp_1, PhysCompress.RationalModel.Canonical.hq, PhysCompress.mu_shell
PhysCompress.mu_agrees PhysCompress.muMomentum._proof_1, PhysCompress.momentum._proof_1
PhysCompress.mu_boundary PhysCompress.boundaryRay_future_massless, PhysCompress.future_shell_parametrization
PhysCompress.mu_cross PhysCompress.muMomentum._proof_1
PhysCompress.mu_energy PhysCompress.muMomentum._proof_1
PhysCompress.mu_future PhysCompress.mu_shell, PhysCompress.mu_energy
PhysCompress.mu_inverse PhysCompress.mu_agrees, PhysCompress.lightCone_inverse
PhysCompress.mu_null OfNat.ofNat_ne_zero._simp_1, PhysCompress.mu_agrees
PhysCompress.mu_shell PhysCompress.muMomentum._proof_1
```
