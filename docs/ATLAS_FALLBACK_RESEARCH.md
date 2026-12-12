# ATLAS fallback investigation | bounded to the E2.4.1 prefix

The [80001 source manifest](../results/e2_4_1/manifests/80001.json) identifies the exact file. Uproot reports ROOT 6.28/10 and MetaData → FileMetaDataAux./FileMetaDataAux.productionRelease reports Athena-24.0.21. These identify the producer release and file writer. They do not establish every upstream calibration step.

## Muons

The [Athena 24.0.21 Muon_v1 implementation](https://gitlab.cern.ch/atlas/athena/-/blob/release/24.0.21/Event/xAOD/xAODMuon/Root/Muon_v1.cxx#L62) returns 105.6583715 MeV for m(). Both p4 and genvecP4 use the three stored coordinates and this fixed mass. Thus total momentum and energy are reconstructible under this versioned xAOD convention. In MeV the energy is √((pt cosh η)² + 105.6583715²). A future adapter should bind the release and convention ID to the payload, audit the double constant against the matching xAOD reference, retain native coordinates on uncertainty and distinguish derived μ from a source mass word. Alpha keeps the accepted four-field conversion policy. The original 80 muons in 77 affected events remain on the lossless route.

## Jets

[Jet_v1](https://gitlab.cern.ch/atlas/athena/-/blob/release/24.0.21/Event/xAOD/xAODJet/Root/Jet_v1.cxx#L59) reads the momentum accessor and delegates energy to jetP4. [JetTypes.h](https://gitlab.cern.ch/atlas/athena/-/blob/release/24.0.21/Event/xAOD/xAODJet/xAODJet/JetTypes.h#L16) defines JetFourMom_t with [ROOT 6.28/10 PtEtaPhiM4D](https://github.com/root-project/root/blob/v6-28-10/math/genvector/inc/Math/GenVector/PtEtaPhiM4D.h#L205). Negative m encodes negative M² = −m². The constructor guards against |m| exceeding spatial momentum. Across 459 negative words in 347 events, extrema were −0.0910860 and −0.000233544 MeV. Maximum |m|/(pt cosh η) was 3.22e−8. None reached that guard. The sign has a spacelike interpretation. The small magnitude alone cannot establish a reconstruction artifact or sentinel. No clipping, magnitude substitution or retrospective recertification.

Recheck using the repository environment from the root

```python
from pathlib import Path
import uproot, numpy as np
from physcompress.atlas.ingest import research
path=next(Path('tmp/e241').glob('800*.root'))
with uproot.open(path) as f:
    print(f.file.root_version,f['MetaData']['FileMetaDataAux./FileMetaDataAux.productionRelease'].array())
a=np.vstack([e.groups[3] for e in research(path)]).astype(float)
a=a[a[:,3]<0]
print(len(a),min(a[:,3]),max(a[:,3]),max(abs(a[:,3])/(a[:,0]*np.cosh(a[:,1]))))
```

## Per-object escape design only

Use a versioned bitmap in original collection order plus exact native rows, reason codes and offsets. Keep event identities, counts, ordinal positions and MET. Verify supported-supported pairs normally. For two escaped objects retain bytes and distinguish defined from undefined physics. A mixed pair changes when the supported partner moves. Where defined, compute both signed Minkowski products from original and exported words using enclosures. Require a separately specified signed absolute bound, including zero references. Escalate to whole-event fallback if undefined or ambiguous whenever a full-event guarantee is requested. Report certified domains explicitly. Spacelike terms can cancel positive terms, so the causal relative pair-to-subset result cannot be used for arbitrary mixed subsets. A future absolute subset claim would need an independent proof summing absolute pair and diagonal errors. No escape optimization was enabled.
