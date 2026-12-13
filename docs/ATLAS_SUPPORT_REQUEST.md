# Draft for review only

Subject - Public production provenance for Run 2 DAOD_PHYSLITE records 80000 and 80001

Dear ATLAS Open Data team,

I am working on PhysCompress (https://github.com/AntonChigurr/PhysCompress), an independent project studying mathematically certified error-bounded storage of selected reconstructed particle records. I am preparing a blinded sampling frame and would appreciate guidance on the public 2015 and 2016 research release.

The records describe Release 22 reprocessing. A development file from run 296939 reports Athena-24.0.21 in FileMetaDataAux.productionRelease. Does that field identify the final derivation release, and how can we identify any subsequent rewriting? Is there a public mapping from file GUIDs or dataset names to production tags, derivation configurations and releases?

Are file-level entry counts, stream, run and luminosity ranges, fill groupings and duplicate lineage available through recommended public metadata services? Is (runNumber,eventNumber) the correct collision key across these files?

Which versioned xAOD sources define the muon mass and four-vector construction for these files? Can you confirm momentum units, the signed negative jet mass convention and the intended treatment of the negative-mass constructor guard? Is there a documented production group over which the same conventions apply?

Thank you for any public references or guidance.

Kind regards,
PhysCompress project
