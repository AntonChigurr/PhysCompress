## Complete-file bytes

### Zstandard

| Tolerance | E1.0-A event | Best fixed scalar | Scalar hybrid | Best fixed tree | Hybrid | Convex hybrid |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.01% | 13,220 | 9,684 | 9,561 | 8,008 | 7,685 | 7,685 |
| 0.1% | 12,506 | 7,968 | 7,751 | 6,806 | 6,510 | 6,510 |
| 0.5% | 12,059 | 5,993 | 5,859 | 6,322 | 5,734 | 5,735 |
| 1% | 11,739 | 5,722 | 5,387 | 6,138 | 5,373 | 5,373 |
| 5% | 10,102 | 4,938 | 4,871 | 6,014 | 4,836 | 4,836 |

### Bare

| Tolerance | E1.0-A event | Best fixed scalar | Scalar hybrid | Best fixed tree | Hybrid | Convex hybrid |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.01% | 13,665 | 9,870 | 9,720 | 8,716 | 7,871 | 7,871 |
| 0.1% | 12,971 | 8,806 | 7,951 | 7,617 | 6,725 | 6,725 |
| 0.5% | 12,554 | 6,973 | 6,166 | 7,150 | 5,964 | 5,963 |
| 1% | 12,256 | 5,943 | 5,674 | 6,986 | 5,591 | 5,591 |
| 5% | 10,505 | 5,184 | 5,090 | 6,867 | 5,050 | 5,050 |

## Matched compact-scale ablation

Positive byte savings favor compact scales. Complete Zstandard files include the frame.

| Tolerance | Scalar hybrid scale bytes saved | Scalar hybrid wrapped bytes saved | Hybrid scale bytes saved | Hybrid wrapped bytes saved |
| --- | ---: | ---: | ---: | ---: |
| 0.01% | -5 | 130 | 131 | 38 |
| 0.1% | 25 | 118 | 217 | 50 |
| 0.5% | -7 | 48 | 9 | 42 |
| 1% | -9 | 124 | 7 | 119 |
| 5% | -9 | 69 | -9 | 78 |

## Mode counts and paired event outcomes

Paired wins, ties and losses compare unwrapped record lengths against the compact scalar-only hybrid.

| Tolerance | Policy | Selections | Wins / ties / losses | Inner bytes saved |
| --- | --- | --- | ---: | ---: |
| 0.01% | scalar-hybrid | raw 6, scalar-global 29, scalar-local 7 | 0 / 42 / 0 | 0 |
| 0.01% | hybrid | scalar-global 28, scalar-local 7, tree-greedy 1, tree-uniform 6 | 7 / 35 / 0 | 1,849 |
| 0.01% | hybrid-convex | scalar-global 28, scalar-local 7, tree-greedy 1, tree-uniform 6 | 7 / 35 / 0 | 1,849 |
| 0.1% | scalar-hybrid | raw 1, scalar-global 30, scalar-local 11 | 0 / 42 / 0 | 0 |
| 0.1% | hybrid | scalar-global 27, scalar-local 7, tree-greedy 1, tree-uniform 7 | 8 / 34 / 0 | 1,226 |
| 0.1% | hybrid-convex | scalar-global 27, scalar-local 7, tree-greedy 1, tree-uniform 7 | 8 / 34 / 0 | 1,226 |
| 0.5% | scalar-hybrid | raw 1, scalar-global 32, scalar-local 9 | 0 / 42 / 0 | 0 |
| 0.5% | hybrid | scalar-global 30, scalar-local 5, tree-uniform 7 | 7 / 35 / 0 | 202 |
| 0.5% | hybrid-convex | scalar-global 30, scalar-local 5, tree-convex 1, tree-uniform 6 | 7 / 35 / 0 | 203 |
| 1% | scalar-hybrid | raw 1, scalar-global 33, scalar-local 8 | 0 / 42 / 0 | 0 |
| 1% | hybrid | scalar-global 31, scalar-local 6, tree-uniform 5 | 5 / 37 / 0 | 83 |
| 1% | hybrid-convex | scalar-global 31, scalar-local 6, tree-uniform 5 | 5 / 37 / 0 | 83 |
| 5% | scalar-hybrid | scalar-global 36, scalar-local 6 | 0 / 42 / 0 | 0 |
| 5% | hybrid | scalar-global 32, scalar-local 6, tree-uniform 4 | 4 / 38 / 0 | 40 |
| 5% | hybrid-convex | scalar-global 32, scalar-local 6, tree-uniform 4 | 4 / 38 / 0 | 40 |

## Median times at 1%

Seconds per development corpus for the wrapped files.

| Method | Encode | Decode | Exact verify | Optimizer |
| --- | ---: | ---: | ---: | ---: |
| event-v2 | 0.907 | 0.011 | 0.418 | 0.000 |
| scalar-hybrid | 11.995 | 0.020 | 0.528 | 0.000 |
| hybrid | 22.247 | 0.022 | 0.555 | 4.344 |
| hybrid-convex | 29.955 | 0.023 | 0.504 | 9.047 |
| scalar-global | 4.642 | 0.020 | 0.507 | 0.000 |
| scalar-local | 3.652 | 0.022 | 0.532 | 0.000 |
| scalar-shared | 3.704 | 0.026 | 0.603 | 0.000 |
| tree-uniform | 2.901 | 0.030 | 0.528 | 0.000 |
| tree-greedy | 7.294 | 0.034 | 0.547 | 4.344 |
| tree-convex | 8.273 | 0.033 | 0.517 | 4.875 |
