# E2.3.2 · Universal canonical codec

The supported input is a JSON object containing exactly a unit and an ordered event array. Energies use GeV, squared masses use GeV², and slopes are dimensionless. Each particle has four binary64 coordinates in the order q, x, y, μ. Example input follows.

```json
{"unit":"GeV","events":[[],[[2.0,0.25,0.0,0.0],[1.0,0.25,0.0,0.019]]]}
```

The array position is the identity. There is no sorting by mass or angle, no external identifier column and no conversion from Cartesian data. Extra object keys and particle fields are rejected. JSON floating-point numbers are parsed to binary64 once. Use round-trip literals. Integer tokens must convert without loss. q must be positive, all values finite and μ nonnegative with positive zero only. A unit change requires an explicit source transformation before encoding. PHYC v4 in this implementation always denotes the GeV profile.

## Encoding

1. [massive.py](../python/physcompress/massive.py) reads the canonical object, parses rational profile parameters, and dispatches the command. The physical tolerance is a fraction, so 1/100 means 1%. The CLI permits tightening the 101/100 energy factor and the two 1/1000 slope caps.
2. [massive_hybrid.py](../python/physcompress/massive_hybrid.py) forms a lossless fallback and applies the accepted v3 geometry writer to ordered triples. Each candidate receives a separately encoded, identical shortest mass block. The q and μ arrays retain their own slots for every particle. Scalar global uses the fixed domains. Scalar local selects power-of-two slope scales. Scalar shared and all trees can group equal slopes. Tree parents come from the existing deterministic exact-distance spanning tree.
3. The uniform ladder combines a tolerance-derived log-energy width with angular widths 10, 13, 16, 20, 25 and 32. Joint 24- and 32-bit plans can refine energy too. Width 63 escapes a field. Outside-domain fields escape at once. Failed smaller candidates can trigger up to three exact offender repair passes. A failed pair marks both endpoints' coordinates. A shared angular escape applies to the entire group. Every attempted improvement is decoded and checked, including all descendants after a reset. The search skips records that already exceed the best measured length. An equal-length packed record wins over raw.
4. The default hybrid orders scalar global, scalar local, scalar shared, tree uniform and tree greedy before raw. The optional hybrid adds tree convex immediately before raw. Scalar-only uses the first three with the same controls. Greedy and convex methods compete internally with the uniform ladder. A policy label records which search returned a winner. Stored geometry tags describe the decoding operation only. Identical serialized candidates can share an exact verdict within one event.
5. [codec_v4.py](../python/physcompress/codec_v4.py) reads and accounts for each section from bytes. Complete output passes an independent read and exact comparison. Compression through the CLI additionally verifies the file read from disk. File-local selection minimizes inner bytes. A single outer Zstandard frame can change the ranking.

## Allocation

[massive_geometry.py](../python/physcompress/massive_geometry.py) constructs every distinct pair, including coincident vertices. A vertex incidence row includes its root and the edges on its path. The absolute difference of two rows gives the connecting path. Applying those rows to independent x and y radii yields the coordinate and pair radii. The numerical model uses the [verified definitions](E2_3_1_THEORY.md) of K, B, C, U, L and the four sign corners. On each lower edge it minimizes a exp(t)+b exp(−t) by clipping (log b−log a)/2 to the interval, using the appropriate endpoint for a zero coefficient. Both lower and upper constraints are evaluated.

Greedy starts from a feasible common width by bisection on 0–32. It then tries one-bit reductions in stable scale-to-cap order, keeping feasible changes and stopping at the decrement budget or exhaustion. Convex search uses SLSQP with direct positive log-energy error radii and logarithms of positive angular radii. It minimizes the negative sum of log radii under the four upper corners, sufficient lower loss, coordinate caps and width bounds. Widths round upward, with one further refinement. Convex search is limited to 16 particles and the specified iteration count. Fixed zero caps, forced escapes, numerical range errors and infeasible boxes use verified uniform alternatives. No logarithm of zero is required for a fixed field.

The floating residuals, including rounded proposals from a solver that stopped early, are search diagnostics. An individually verified reconstruction may pass even when a sufficient box constraint fails. Neither numerical solver outcomes nor an idealized error box authorize output. See [verification](E2_3_2_VERIFICATION.md), [format](E2_3_2_FORMAT.md) and [limitations](E2_3_2_LIMITATIONS.md).
