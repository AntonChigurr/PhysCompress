# Metadata-only feasibility review

The [ATLAS release overview](https://opendata.cern.ch/record/80020) and [research release guide](https://opendata.cern.ch/docs/atlas-open-data-for-research-release-2024) identify the proton-proton DAOD_PHYSLITE data. Only official JSON and file index metadata were used for candidate sources. No evaluation events, file headers or remote ROOT baskets were read.

Year | Record | Run keys | Files | Release events | Bytes
---|---|---:|---:|---:|---:
2015 |[80000](https://opendata.cern.ch/record/80000)|131|10,049|1,694,555,330|10,276,812,350,024
2016 |[80001](https://opendata.cern.ch/record/80001)|186|45,571|5,383,448,881|38,899,952,609,153

[File ledger](../results/e2_4_2_a/manifests/frame.csv.gz) preserves CERN order, file id, key, name, run parsed from index, bytes, availability and checksum. Question marks are unknowns. All 21 files bearing development run 296939 are excluded, including the bound file, historical pilot and Studio input. Related copies and all educational data including records 15003, 15005 and 15006 are outside the frame. The other 55,599 files are unresolved. Record-level reprocessing descriptions cannot prove per-file productionRelease, typed schema, stream, entry length, luminosity coverage or common dependence. The 316 remaining run keys are not 316 demonstrated independent clusters. No file has an approved evaluation policy.

The design targets one documented Main stream in both years. Require an official entry inventory and run/lumi map, verified policy review, source integrity, disjointness from all prior samples and documented common acquisition groups. Merge connected files sharing runs, overlapping physical luminosity groups, duplicate lineage or other known dependence. An unresolved link to an excluded group excludes the component. Resolve cross-stratum links before registration or stop. Conditional alternative to a single long file is to pool aligned complete windows across known related files within the same component. Never treat those files as independent replicates. Keep the million-event target. There is no justified smaller design or authorized draw on current evidence.
