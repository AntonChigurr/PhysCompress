# E2.4.2-A development results

**Independent readiness is incomplete.** No independent window was selected or inspected. This work uses the exposed 80001 development prefix. The [sampling audit](E2_4_2_A_SAMPLING_FRAME.md) found zero independently admitted files.

## Complete storage at 1%

Method | Historical bytes | MW42 one window | MW42 two windows
---|---:|---:|---:
Historical physical PX5 |132,679|133,019|133,586
Strict |104,439|104,776|105,281
Native rows | — |134,697|135,262
Native columns | — |132,730|133,297
Native shuffle |128,429|128,769|129,336
Matched mixed-format lossless |127,964|128,305|128,316

The historical physical method still exceeds shuffle. Original strict saves 18.38% against its matched control. MW42 saves 18.338% for one window and 17.952% for two against the minimum of the four controls. One-window strict includes 104,437 MI42 bytes and 339 outer bytes. Changing header contents changes compressed length. [Pilot records](../results/e2_4_2_a/manifests/pilot_records.json) and [split records](../results/e2_4_2_a/manifests/serial_records.json) contain all method sizes and identities. No common bytes were deducted.

## Audit outcome

All nine original-format configurations reproduced SHA-256 6ca0db9da105e5857330a143c9b4cd0137a3e96e2d91743098e0d7e04ea7d6b3. All 16 strict decoded blocks matched the accepted raw PX5 payloads, masks, identities, auxiliary and native reconstruction, points and escape codes under both window partitions and the two-file fixture. Independent checks reproduced 653 causal events and 347 signed events (167 enumerated, 141 reserve, 39 exact). There were 6,036 active and 673 escaped objects including 459 signed jets, 80 derived muons across all objects, 308 mixed events, 26,307 unordered pairs and 13,654 enumerated nontrivial masks. No lost or duplicated event, missing object, altered stored mass, failed physical claim or undefined event was observed. All eight empty events remain. Nonempty whole-event fallbacks fell from 392 to 39 (90.051%). These are development observations in one cluster.

One event migrated into the any-pt ≥25 GeV selection. Maximum absolute Δη was 0.12937 and maximum wrapped Δφ was 0.10985 rad. These diagnostics show why coordinate-specific observables require separate study. There was no migration in the other three frozen selections. The strict certificate does not imply unchanged selections.

## Engineering gates

[Performance](E2_4_2_A_PERFORMANCE.md) reached 2.350× matched wall speedup. The [benchmark logs](../results/e2_4_2_a/benchmarks/) report a single six-method run per streaming layout. One window took 39.91 s. Two windows took 69.22 s serial and 24.30 s with two processes. The latter produced identical deterministic records on resume. The related two-file fixture took 37.45 s. Concurrent build activity and varying load confound comparisons between these single runs. No parallel scaling claim is inferred.

263 Python and Studio tests passed. Seven CTest groups passed in each Windows release, Linux release and Linux sanitizer build. Lean retained 425 named theorems and 797 kernel reports. The packaged Windows application completed six jobs and nine screenshots with successful verified MXB1 publication. The [original negative results](E3_2_B_RESULTS.md) stand. See [limitations](E2_4_2_A_LIMITATIONS.md).
