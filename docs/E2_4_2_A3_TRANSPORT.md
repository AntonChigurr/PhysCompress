# Historical transport test, 13 December 2026

Ubuntu WSL, Python 3.14.4, Ubuntu xrootd-client and python3-xrootd 5.9.1, isolated system-site-packages venv with Uproot 5.7.9, Awkward 2.15.1 and cernopendata-client 1.0.2. Windows scientific environment unchanged. Official instructions for the [CERN client](https://cernopendata-client.readthedocs.io/), [ROOT files](https://root.cern.ch/manual/root_files/) and [Uproot](https://uproot.readthedocs.io/). CERN get-file-locations with --protocol xrootd returned 10,049 and 45,571 lines. Both B URIs and the historical URI were matched directly. SHA-256 of the two client lists in year order

    5fd42ee6c4f0bdf1b2f5fddfbae62cab6ca6b4d21cfa5c6c16c4783f7aa3fff8
    5fc3366910e3e3adc6e64daa539ba8c9d02e27418d0177147f98f5feb008584b

All probes used the same 55,200,147-byte development file with 12,352 entries. Inspect header, schema and 1,000 identities, then request 23 selected branches for [0,1000). [Probe log](../results/e2_4_2_bounded/logs/transport.json) and [direct retest](../results/e2_4_2_bounded/logs/remote.json).

Route | Connect or response s | Transfer s | MB/s | Metadata s | Window s | Local ROOT bytes
---|---:|---:|---:|---:|---:|---:
HTTPS | 1.993 | 77.734 | 0.710 | 0.382 | 0.107 | 55200147
XRootD staged | included | 12.453 | 4.433 | 0.406 | 0.111 | 55200147
XRootD direct | 1.596 | unknown | unknown | 2.073 | 0.154 | 0
HTTP range | 1.301 | rejected | unknown | unavailable | unavailable | 0

Direct open and stat succeeded in both attempts. The first Uproot open failed because the default fsspec adapter was absent. Explicit XRootDSource succeeded on the single retest, including a second open for the tree. Both whole-file routes passed once each with matching SHA-256 and UUID. No whole-file retries. One range attempt returned 200 instead of 206. These observations cannot estimate long-term failure rates. Prefer verified cache, then xrdcp with complete digest verification. Direct reads are useful for inventory but insufficient on their own for full-file integrity.

Two complete payloads total 110,400,294 bytes. Direct Uproot logical requests totaled 433,728 bytes including 234,210 for metadata and identity. No exact wire measurement for remote buffering, rejected response, handshakes or protocol overhead. Zero new independent ROOT transfer. Separate installation traffic was 4,791 kB from apt plus approximately 20.5 MB of pip distributions and unmetered dependency metadata. WSL venv uses 106 MiB. Client list output is metadata, separate from ROOT payloads.

## Track A planning

At the single measured xrdcp rate, the A2 first-40 scenario (28.31 GB) takes about 1.77 hours and the historical 37.5 GB estimate 2.35 hours. HTTPS at the measured rate would take about 11.1 and 14.7 hours. These scenarios exclude additional files, failures and full metadata coverage. Sequential eviction addresses simultaneous capacity. Neither scenario fits this phase's 8 GiB cumulative source limit.

The [ATLAS data quality description](https://atlas-public.web.cern.ch/updates/briefing/data-quality-Run-2) describes fill-level processing and Good Runs Lists. The two official record indexes identify runs. The available file metadata supply luminosity blocks and common processing tags. A quality selection cannot establish independent fills. No verified mapping joining this release's files to fills, quality intervals, original Main stream and duplicate lineage was established. Maintain the original 20 clusters per year, conditional million-event schedule, paired 10,000-replicate bootstrap and strict one-sided 97.5% lower bounds above 2% and 50%. No Track A selection or retrieval.
