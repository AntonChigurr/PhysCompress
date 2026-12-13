# ZFP

[ZFP's modes](https://zfp.readthedocs.io/en/latest/modes.html) operate on contiguous one-dimensional binary32 arrays in this experiment. Four-value blocks are coded across object boundaries within a field, keeping logical shapes in native headers. The actual final byte sequences include edge padding. No row is dropped. Native shape, dtype and restored event cardinality are checked. The reversible experiment recovered all words in 2,596,929 bytes.

The principal accuracy variant requested 5 MeV and 0.00005 per angle. The observed field maxima were 2.2890625 MeV, 0.0000178814 and 0.0000180006. Its 2,049,541-byte candidate had 110 physical failures and a maximum observed pair change of 15.60%. The final container used 2,052,483 bytes with 167 extra repaired rows and just three nonempty whole-event copies. Its measured maximum pair change was 0.980580%. This is substantially less repair than MXB1 by whole-event count, at a larger size.

The single-pass 20-bit-plane fixed precision and 20-bit/value requested rate modes use the same data and independent checks. Neither mode promises a specific pointwise error. See [all measured modes](E3_3_TABLES.md) and [accuracy verification](../results/e3_3/benchmarks/zfp-1.json).
