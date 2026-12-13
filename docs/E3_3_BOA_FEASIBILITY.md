# BOA Constrictor | executed CPU experiment

[Zenodo V1.2.1](https://zenodo.org/records/18481928) includes a pretrained 256-wide, one-layer CMS FP32 checkpoint and CPU range coding. We used the archived model.py and codec.py without training or modifying network parameters. No pretrained ATLAS PHYSLITE checkpoint was found. The CMS model is a transfer experiment. The CPU module loaded all checkpoint tensors with strict key checking. Decoder initialization used the exact embedded weights and no input file.

The [adapter](../benchmarks/e33/boa.py) consumes the same selected binary32 shuffle representation and original side information. Chunks are at most 1,024 bytes. Record each chunk's length, initial byte, encoded word-array extent and range-coded stream. Charge a checkpoint size prefix, the full checkpoint, MW42 framing and every checksum. The predictor is byte-oriented. It has no particle or invariant semantics. Exact decompression and typed equality passed for all 60 measured window executions.

Component | Bytes over 20 standalone windows
---|---:
Full checkpoint repeated 20 times | 93,095,700
All remaining streams and overhead | 4,677,762
Total | 97,773,462

Counting one identical checkpoint for all files instead would give a hypothetical 9,332,547 bytes before shared catalog costs. This arithmetic scenario assumes a synchronized immutable model store. Even the non-weight portion exceeded the strongest lossless candidate. Results are specific to small files, the transferred checkpoint, chunking and serialization. They cannot refute the original publication's results with different training and data.

Median CPU wall time was 670.04 seconds per full pass, including repeated model initialization. Process peak was 429.10 MiB. No CUDA execution or GPU allocation was required. GPU throughput and peak VRAM remain unmeasured. The official training route requires CUDA and its batch and sequence configuration affect memory. The 6 GB laptop GPU was not used to train or tune. The authors limit deterministic portability across hardware and software. We checked repeated complete byte digests on this machine.

Archived requirements target a CUDA stack. CPU-only PyTorch 2.15.0 and mambapy 1.2.0 were used. Constriction 0.4.1 had no matching local Python 3.14 distribution. Version 0.4.2 passed round trips. This is an execution of the archived CPU functions with these dependency differences. [Raw records](../results/e3_3/benchmarks/boa.json).
