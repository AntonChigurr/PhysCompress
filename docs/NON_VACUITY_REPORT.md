# M7.1-A non-vacuity report

[NonVacuity.lean](../PhysCompress/NonVacuity.lean) supplies the witnesses. Their statements appear in the [elaborated declaration export](THEOREM_STATEMENTS.txt). The [dependency and status table](PROOF_DEPENDENCIES.md#witnesses) inventories every witness.

| Case | Machine-checked result |
| --- | --- |
| A | The event `(1,1,0,0), (1,−1,0,0), (1,0,1,0)` has three distinct positive-energy null momenta and positive doubled Gram values for all distinct indices. |
| B | Scaling the first momentum by `21/20` changes the event and keeps it physical. Every distinct pair meets `ε=1/10`. Applying the production massless equivalence proves the bound for every subset. |
| C | Scaling by `2` fails the `ε=1/10` constraint on the first and second particles. The same subset violates the squared invariant-mass bound. |
| D | The two momenta have positive distinct energies and lie on the same null ray. Changing energies from `(1,2)` to `(3,2)` changes the event and keeps every Gram entry zero. The production relative certificate gives exact subset equality at zero tolerance. |
| E | `(3/2,1,0,1/2)` reconstructs to `(3/2,0,1,1/2)`, and the second vector is `(5/2,0,0,−3/2)`. The vectors are future-causal, with squared masses `1,1,4` respectively. The production massive identity gives doubled Gram value `9` before and after the change. |
| F | The unit-rest-mass event and its three orthogonal-axis reconstructions are causal with all squared masses equal to `1`. Every two-element subset changes from `4` to `41/8`, exactly the `9/32` relative tolerance. The triple changes from `9` to `99/8`, giving relative error `3/8`. The underlying cross-entry criterion also demonstrably fails at `9/32`. |
| G | Scaling the first particle by `2` fails purely relative certification at `ε=1/10`. The two orientations of `{0,1}` each get `9/5`, of `{0,2}` each get `9/10`, and of `{1,2}` each get zero. Their exact total is `27/5`. The production mixed certificate gives `ε M² + 27/5` for every subset, and the actual triple error is `6`. Setting the budget to zero fails. |
| H | The nonzero null boundary ray has `q=0` and differs from the zero chart vector. The positive chart inverts on a concrete massive vector. Setting `q=0` with a nonzero input mass fails the desired massive shell equation. Empty and singleton subsets, zero Gram entries, and zero tolerance are checked explicitly. |

## Further negative tests

- **Missing shell preservation.** A massless singleton reconstructed as unit rest mass has an empty cross-pair set and violates its subset guarantee.
- **Signed allowances.** A physical massless event has unchanged individual shells, valid ordered-entry bounds, and an allowance sum of zero over the full event. Negative allowances on unchanged pairs outside a selected subset cancel positive allowances in the global sum. The selected pair still violates its zero-budget bound.
- **Negative diagonal or tolerance.** An unchanged spacelike singleton invalidates the relative right-hand side at positive tolerance. An unchanged positive-mass singleton invalidates it at negative tolerance. Both examples have empty cross-pair sets.
