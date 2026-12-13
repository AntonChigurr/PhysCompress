# Binary compatibility

## Readers

PX5 accepts row, columns, eighth-stride shuffle, bit planes, run-length metadata and per-block choice. It decodes all ten source-origin IDs, grouped indices, both compact and extended precision, five prediction IDs, dense/common/implicit masses, exact literal masks and raw events. Bit fields use MSB-first order and zero padding. The writer emits only the selected fast or scalar discrete profile (layout 2, predictor 0, independent widths, 64-event blocks). It compares whole record costs in Python order with strict improvement, including raw first, and checks the complete output.

PHYC v4 uses its fixed header, MSB-first geometry and LSB-first dictionary/bitmap fields. Local offsets accumulate as rationals in validated ancestor order before rounding. Literal angles replace the absolute vertex value. v4 writing remains Python-only. Pre-v4 and transform-only diagnostic streams are outside the native contract. See the [original wire profile](E2_3_2_FORMAT.md).

AT1 reading preserves source hash, event metadata, counts, auxiliary bytes, native fallbacks and the decoded canonical portion. The native writer accepts one block of selected native rows, columns or byte shuffle. For lossy AT1 the Python adapter frames native PX5 blocks and retains whole-event fallback. PCS1 reading validates frame lengths and matching methods and returns ordered canonical words and side data. Python writes its JSON scope and ordered frames. No new fields are inserted into accepted formats. Bare section sums plus signed wrapper delta and PCS1 envelope give complete length. No independent attribution of jointly compressed fields.

## Floating contract

Energy codes use nearest-even log2 quantization. Reconstruction forms the dyadic index by scaling, adds the base, then uses pow(2, exponent) as in the reference. Linear codes use ldexp. v4 uses exp of a rounded rational. C++ disables contraction and fast math. A rejection-only floating feasibility test precedes exact acceptance. Python math.dist versus C++ hypot and transcendental implementations can differ around boundaries. Use the same host math runtime for parity. Golden and differential tests compare every decoded bit including signed zero. Studio rejects disagreements. This does not establish bit identity on arbitrary future libraries or all possible legacy streams. Raw alternatives handle unrepresentable search intermediates. No tolerance is enlarged to absorb a ULP.

A wrapped stream also depends on compressor version and settings. Complete-file equality on the tested inputs implies bare identity, identical serialized choices and matching decoded event structure. It does not establish equality of all rejected candidate traces or global optimality.
