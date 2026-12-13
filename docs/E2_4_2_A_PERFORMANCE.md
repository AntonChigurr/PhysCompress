# Strict development ablation

[Raw trials](../results/e2_4_2_a/ablation/) include one warm-up and three measured fresh Studio worker processes per row. The common 1% job covers startup, local ROOT read, strict search, full independent file readback, reporting, publication and shutdown. All files were 104,439 bytes with the same SHA-256. The parent sampled worker plus child at 25 ms. Results are sensitive to machine load and run order.

Variant | Median s | Speedup | Peak MiB | Independent audit s
---|---:|---:|---:|---:
Accepted E3.2-B |15.5195|1.000|138.57|2.573
Cache and consolidate writer checks |12.1457|1.278|139.23|3.055
Incremental event rebuild |9.2492|1.678|139.13|3.016
Native exact candidate check |7.0200|2.211|138.67|3.019
Native signed boxes added |7.0498|2.201|139.68|2.995
Combined Arb DP, 1 lane |7.3138|2.122|139.23|3.209
2 lanes |6.7586|2.296|138.70|2.985
4 lanes |6.6048|2.350|139.05|2.953
8 lanes |7.2755|2.133|138.85|3.525

![Wall times](../results/e2_4_2_a/figures/wall.png)

Use four lanes for isolated strict jobs. Use two per window for the development scheduler. The optional native signed path did not beat Arb DP here. No scaling law follows. The matched half-time target was 7.760 s. The earlier 26.662 s result remains historical. Aborted setup runs exposed a stale native dispatch object and a decoder variable collision. Rebuilt and reran affected trials after correction.

## Where time went

[Instrumented accepted run](../results/e2_4_2_a/profiling/original.json) separates nested values from exclusive hooks. Never add nested_repeat, native_nested or final counters to exclusive totals. 1,801 repeated event inspections consumed 4.919 s inclusive. Writer Fraction checks took 5.980 s exclusive across 59 batches. Other Fraction work took 7.616 s across 4,606 inspections, Arb 3.171 s and signed work 1.183 s. ROOT took 0.594 s, policy 0.100 s, conversion 0.486 s, muon access 0.011 s, mass 0.080 s, frame 0.027 s and serialization 0.0014 s. The 160 promotion log entries include retry decisions. No precision escalation was required in the optimized pilot. Timers perturb execution.

References are private to one source event, policy, original words and ordering. Cache source charts, original pair terms and vectors by precision. Never persist a floating approximation as an exact reference. A changed epsilon invalidates the whole block on first retry. Later promotions invalidate the entire affected event including all pair and subset decisions. Other events retain their six separated PX5 columns under identical bounds and deterministic event-local encoding. Reassemble the same columns and source words. Combined rebuilt 2,020 event candidates. Native exact canonical verification covers each search batch. The final Python Fraction, native decode comparison, Arb and original subset checks recompute from stored bytes and fresh inputs. Cache ablation also consolidates duplicate checks, so its timing cannot isolate caching alone.
