# E3.2-B | Signed MXB1 development results

At 1% the audited strict candidate occupies **104,439 bytes**. It reduces nonempty whole-event fallback from 392 to 39 (90.05%). Both development goals were reached on the exposed prefix. The strict contract is lossy for supported coordinates. This is neither independent validation nor a lossless compression claim.

## Matched files

All variants contain the same selected source, event identities, four collections, MET and auxiliary fields. Native kinematics alone occupy 107,024 bytes (6,709 × 16 less 80 × 4). The strict file with side data is 2.42% smaller even than this unframed payload. The principal denominator is the complete strongest measured lossless control, 127,964 bytes. Use of the historical PCS1 and the new common MXB1 framing is explicit. Level 3 Zstandard, content size and checksum remain fixed. SHA-256 for the strict candidate is 6ca0db9da105e5857330a143c9b4cd0137a3e96e2d91743098e0d7e04ea7d6b3. Full Python and persistent-supported encoders produced identical bytes.

Method | Complete bytes | Whole nonempty copies | Canonical objects
---|---:|---:|---:
Remeasured PCS1 PX5 |132679|392|3434
Remeasured PCS1 native shuffle |128429|992|0
MXB1 lossless shuffled source |127964|992|0
MXB1 historical classification, dual mass |142069|392|3434
Muon policy only |142367|347|3755
Individual escapes only |147177|44|5940
Native mass elision only |117598|392|3434
Escape columns, dual mass |147200|44|5940
Escape shuffle, dual mass |146403|44|5940
Combined plain |104880|39|6036
Combined shuffle |104439|39|6036
Verified two-file portfolio |104439|39|6036

The comparison isolates mass elision with identical eligibility and raw escape order. It saved 24,471 wrapped bytes against dual storage. The muon-only and escape-only stages increased size. The column-only stage did not improve byte count. Joint compression limits unique attribution of individual lanes. The combined result saved 21.28% versus historical PX5, 18.68% versus PCS1 shuffle and **18.38%** versus the smaller MXB1 lossless control. The dual-storage control is an intentional ablation. All MXB1 variants retain the exact native mass lane. The common policy interprets muons on readback even in controls that exclude them from the canonical lane.

Tolerance | Historical PCS1 fast | Plain MXB1 | Strict portfolio | Nonempty fallback
---|---:|---:|---:|---:
0.01% |141375|121060|120423|63
0.1% |136814|112464|111888|55
0.5% |133997|107795|107240|49
1% |132679|104880|104439|39
5% |130713|100304|99864|30

Each portfolio selects the smaller of two complete verified strict candidates. The winner already identifies its layout. No decoder-side portfolio state is needed. All winners selected byte shuffling. The 1 GeV² experimental absolute test yielded 114,867 bytes with all 347 signed events copied exactly and zero absolute-only acceptances. The full-event selected test yielded 104,439 bytes with 308 selected-only, 39 exact signed and 653 universal causal certificates. Equal lengths do not imply identical scope. No weaker scope enters the strict comparison.

## Byte ledger

The principal bare body including its inner header and CRC occupies 187,264 B. It includes 36,131 coordinate and literal bytes, 9,737 PX metadata, 0 canonical mass, 26,516 original mass, 8,076 escaped coordinates, 845 bitmap, 673 reasons, 20,000 identity, 8,000 counts, 73,000 MET/auxiliary, 4,144 block and side lengths, 68 checksums, 32 policy, 32 source digest and 10 other inner format bytes. Add four outer magic bytes and a joint wrapper delta of −82,829. The schema fixes collection identifiers and source types. No duplicated full source event is needed.

## Scientific checks

Read [coverage](E3_2_B_FALLBACK_COVERAGE.md), [verification](E3_2_B_VERIFICATION.md) and [signed theory](E3_2_B_SIGNED_THEORY.md). All 6,709 object positions and 1,000 identities were accounted for with no final unresolved case. No native escape or stored mass word mismatch occurred. Export checks used the exact original mass word, including its sign. The frozen causal checks remain in force. Coverage includes 653 causal and 347 signed universal certificates.

Using the original selection thresholds, one event entered pt ≥25 GeV. No event left. No migrations were observed at |η|≥2.5, ΔR<0.4 or pair mass ≥90 GeV. The old adapter's three pt migrations and 57 undefined mass selections remain historical. The base MXB1 control uses the new source interpretation and reproduces three pt migrations. Ten first-two dilepton masses are now defined. All 26,307 pair masses were real. One negative full-collection square is recorded without a real mass. The [diagnostic errors](../results/e3_2_b/observables.csv) include signed squares, wrapped azimuths, 245 diphoton and 947 dijet combinations. The mean absolute pair-mass error was 0.1001 GeV and the maximum 6.9301 GeV. Selection stability does not follow from the invariant theorem.

[Raw measurements](../results/e3_2_b/ablation.csv) · [Figures](../results/e3_2_b/figures/) · [Performance](E3_2_B_PERFORMANCE.md) · [Limitations](E3_2_B_LIMITATIONS.md) · [Reproduce](E3_2_B_REPRODUCIBILITY.md) · [Future protocol only](E2_4_2_PROPOSED_PROTOCOL.md)
