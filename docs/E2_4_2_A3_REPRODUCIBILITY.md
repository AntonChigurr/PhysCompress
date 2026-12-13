# Reproducing the bounded record

Start with the accepted d10887eecc5a28ef69a65d371bf28ec83cf711de environment. The registration commit is 31181cd0f0de8464c96d6f1cdf65f7467595928f. All commands below run from the repository root. Keep the original records read-only and use a separate working checkout for reproduction.

## Without ROOT

Set PYTHONPATH to python and the repository root. Install the project requirements and matplotlib. Run python -m scripts.a3_report on the results checkout. The report checks SHA-256 of the plan, reads the completion and per-window records and validates all 120 output hashes. It checks entry continuity, uniqueness, object totals, pair totals and certificate classifications before regenerating summary.json, windows.csv and the figure. This step uses archived independent audit results. Fresh source verification requires the exact original files.

## Evidence and transport

Use Ubuntu packages xrootd-client python3-xrootd python3-venv. Create a separate virtual environment with --system-site-packages and install cernopendata-client==1.0.2 uproot==5.7.9 awkward==2.15.1. For each record use the command below with the matching ID and output suffix.

    cernopendata-client get-file-locations --recid 80001 --server https://opendata.cern.ch --protocol xrootd > tmp/a380001

Repeat for 80000. Use the returned URI matching the frozen manifest. scripts/a3_transport.py measures only the historical file. The initial default-adapter error is retained in transport.json. The checked-in version uses the working explicit source. The --remote flag repeats only that probe. Use XRD_CONNECTIONRETRY=1, XRD_CONNECTIONWINDOW=12 and XRD_REQUESTTIMEOUT=15 with a 600-second process ceiling.

## Controlled replay

The accepted Windows environment uses .venv, PYTHONPATH=python;. and build/windows-release/physcompress.exe. Policy regeneration via python -m scripts.a3_review requires A2 UUID.root files under tmp, original API snapshots tmp/scale/80000.json and tmp/b/record.json and source snapshots under tmp/b matching the source register. That step checks the incompatible file as well. A fresh download of changing API metadata may not match those historical digests. The registered JSON already embeds the selected evidence.

Before original execution, scripts.a3_run.historical() exercised the staging manager twice with the historical prefix. The plan was independently checked against the remote main ref. The original command python -m scripts.a3_run uses the two registered UUID.root files in tmp, a fixed wall deadline and the exact pinned executable. The expired deadline intentionally prevents a later implicit rerun. For a separately authorized replay use a fresh output location, re-register its deadline and verify the same hashes. Never reinterpret a replay as a new unseen sample.

Each directory name is SHA-256 of the canonical JSON window (sorted keys, compact UTF-8). The associated verification JSON includes source entries, run, luminosity, event, collection counts, diagnostics, byte sizes and digests. Logs store method total and included readback seconds in that order. To run regression checks use python -m pytest python/tests studio -q with Qt offscreen and ctest --test-dir build/windows-release -C Release --output-on-failure.
