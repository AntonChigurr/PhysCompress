# E2.3.4 | Ablation at 1%

All values below are measured complete ordinary wrapped bytes. Full timing, inner costs, ratios, gains, mode counts, fallbacks and digests for each configuration are in [ablation.csv](../results/e2_3_4/ablation.csv). The screening arms are single calls. Repeated shortlist medians are in [performance](E2_3_4_PERFORMANCE.md).

| Change | Configurations in order | Bytes in order |
|---|---|---|
| Frozen scalar | Global, local, shared, hybrid | 15360, 16734, 16734, 15360 |
| Frozen tree | Uniform, greedy, default hybrid, convex hybrid | 17561, 17531, 15341, 15341 |
| PX5 event baseline | Zero origin, log energy, bounded | 12986 |
| A origins | Box, median, anchor, dyadic | 17298, 17420, 17281, 14606 |
| A scales | Box tied widths, box discrete per-axis precision | 17250, 17121 |
| B groups | Grid, radius, forest, bounded linkage, equality | 36189, 35907, 35311, 35325, 36842 |
| C energy | Linear, offset, neighbor, group with one center | 34437, 13946, 13624, 13615 |
| B + C | Radius and group prediction | 35929 |
| E precision | Weighted, discrete | 13592, 12812 |
| F actual selection | Entropy, block, whole, whole with frozen scalar | 12986, 12404, 12395, 12395 |
| G 64-event columns | Scalar, all affine, all clusters, oracle, shortlist, fast | 12623, 16480, 34731, 12619, 12623, 12623 |
| Combined 64-event shuffle | Bounded scalar, bounded fast, refined scalar, refined fast | 12395, 12395, 12340, 12340 |

A, B, C and E each use the PX5 row baseline unless indicated. Shared-width and split-precision experiments differ in allocation as well. Group prediction with one center acts like neighbor prediction with another identifier. In the actual radius grouping its extra cost is 22 bytes. Linear coding fell back on 87 whole events. No extra convex budget was spent after the diagnostic hybrid reproduced the default bytes in 33.71 seconds.

| D layout | 16 events | 64 events | 256 events |
|---|---:|---:|---:|
| Row | 12986 | 12986 | 12986 |
| Columns | 12782 | 12623 | 12587 |
| Byte shuffle | 12498 | 12395 | 12466 |
| Bit planes | 13040 | 12907 | 13004 |
| Metadata RLE | 12822 | 12670 | 12646 |

Applying only byte shuffle or bit-plane transposition to unchanged complete scalar v4 instead yielded 17,857 and 19,751 bytes. The corresponding geometric files were 17,878 and 19,741. These [reversible controls](../results/e2_3_4/transforms.csv) include an eight-byte diagnostic envelope. Grouping homogeneous fields before transposition matters.

The move from frozen scalar to PX5 rows saves 2,374 wrapped bytes jointly from lattice, packing and framing changes. Columns with shuffle save another 591 and refinement another 55. The matched control gives zero additional ordinary bytes from geometry. Removing geometric modes on stress costs 477 bytes, falling to one byte when the near category is excluded. At the same bounded precision the fast selector took .901 s versus 2.495 s for the PX5 oracle. The block comparison was nine bytes larger than whole-file selection. Fixed shuffle achieved the whole-file result without searching five layouts.

![Full ablation](../results/e2_3_4/figures/13_ablation.png)
