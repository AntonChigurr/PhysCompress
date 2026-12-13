# Draft for owner review

To atlas-outreach-opendata-support@cern.ch or the [CERN Open Data forum](https://opendata-forum.cern.ch/)

Subject - Run 2 PHYSLITE provenance, schema and public access

Dear ATLAS Open Data team,

I work on [PhysCompress](https://github.com/AntonChigurr/PhysCompress), an independent study of mathematically certified error-bounded storage for selected reconstructed particle records.

In records 80000 and 80001, files from runs 283608, 266904 and 300487 report Athena-24.0.21, ROOT 6.28/10 and r13286_p4910_p6026. How does this relate to Release 22 reprocessing, derivation, any later rewriting and the original acquisition stream?

In 80000, UUID fe9bec44-a939-4844-a708-025e2d4b7772 has electron and muon container headers but lacks their AuxDyn momentum coordinates. Is this a documented persistence convention? Which tagged accessors define muon mass, signed jet mass and negative-mass guards for this release?

Could you point us to public file-level entry and luminosity inventories, run-to-fill and Good Runs List mappings, overlap information, and recommended XRootD or HTTP range access for repeated small reads?

Thank you for any guidance.

Kind regards,
PhysCompress project
