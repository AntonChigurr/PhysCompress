# Source coordinates and identity

See [provenance](E2_4_1_DATA_PROVENANCE.md) for the official schema and complete branch inventories. All indices start at zero. CollectionTree.EventInfoAuxDyn fields runNumber and lumiBlock are uint32 and eventNumber is uint64. AT1 also stores the file SHA-256, entry and four counts. The collection index and ordinal follow from consecutive rows within each count. Preserve all overlaps, all eight empty events and all empty collection slots.

Collection index | AuxDyn prefix | Objects | vector<float> fields
---|---|---:|---
0 | AnalysisElectrons | 54 | pt eta phi m
1 | AnalysisMuons | 80 | pt eta phi
2 | AnalysisPhotons | 937 | pt eta phi m
3 | AnalysisJets | 5638 | pt eta phi m

For example AnalysisJetsAuxDyn.m is the stored small-radius jet mass. Use the electron and photon mass words as stored. No table lookups. Energy loss on a muon cannot supply its total energy. MET_Core_AnalysisMETAuxDyn vectors mpx, mpy, sumet are float32 MeV with uint64 source and string name. Keep the soft terms verbatim in value and order, with count and length-prefixed UTF-8 names. The selected vector momentum sum excludes MET.

Educational mini uses signed int32 runNumber and eventNumber, uint32 photon_n or lep_n and matching ragged float32 vectors with suffixes _pt, _eta, _phi, _E. Each entry's vectors must agree with its count. The last field is energy in MeV. Archived counts delimit ordinals and the row hashes cover all four fields in order. Technical sign checks of E²−pt²cosh²η on those native words found 102, 47 and 37 negative results respectively for 15006, 15003 and 15005. No mass adjustment or educational compression.

Native rows are little-endian binary32 with transverse momentum and mass in MeV, pseudorapidity η from the momentum direction and azimuth φ in radians. The canonical and decoded points are separate binary64 tuples. Export gives binary64 pt (MeV), η and φ plus binary32 m. Lossless routes keep native words. Exact ROOT bytes include unselected branches, dictionaries and structure and are identified only by the file digest.
