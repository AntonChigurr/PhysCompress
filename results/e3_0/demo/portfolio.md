# PhysCompress Studio 0.1.0-alpha | Current session

Observed measurements follow. Exact pair and coordinate constraints apply to checked canonical events only. Source-relative coverage requires the external audit. Lossless fallback carries no physical certificate. Failed jobs are recorded separately. Historical comparisons excluded.

## Observed results

File  C:\Research\PhysCompress\tmp\portfolio.pcs

Method  shuffle · Lossless · tolerance 1%

Measure | Value
---|---
Events | 12
Objects | 78
Selected input bytes | 1244
Complete bytes | 2217
Verification | Losslessly preserved
Physical checks | 0 events
Lossless only | 12 events
Checked pairs | 0

## Configuration and audit details

```json
{
  "version": "0.1.0-alpha",
  "observed": {
    "accounting": {
      "auxiliary": 876,
      "collections": 192,
      "envelope": 237,
      "headers_crc": 228,
      "identity": 240,
      "inner": 2780,
      "native": 1244,
      "wrapped": 2217
    },
    "artifact": "C:\\Research\\PhysCompress\\tmp\\portfolio.pcs",
    "artifact_sha256": "db77a558ef059660a50d6c66664c386c863baa7bed422160afa2dff6f5a7ef72",
    "bytes": 2217,
    "collection_counts": [
      0,
      1,
      8,
      69
    ],
    "decode_s": 0.00061450000066543,
    "errors": {},
    "events": 12,
    "format": "PCS1 / shuffle",
    "lossless": 12,
    "method": "shuffle",
    "migration": {
      "close04": {
        "both": 2,
        "neither": 10
      },
      "eta25": {
        "both": 11,
        "neither": 1
      },
      "mass90": {
        "both": 10,
        "undefined": 2
      },
      "pt25": {
        "both": 7,
        "neither": 5
      }
    },
    "objects": 78,
    "original": 1244,
    "pairs": 0,
    "physical": 0,
    "provenance": {
      "doi": "10.7483/OPENDATA.ATLAS.4ZES.DJHA",
      "sha256": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
      "source": "C:\\Research\\PhysCompress\\tmp\\e241\\80001_data16_13TeV_Run_00296939_file_index.json_0.root",
      "source_bytes": 55200147,
      "url": "https://opendata.cern.ch/record/80001/files/data16_13TeV_Run_00296939_file_index.json_0"
    },
    "representation": "Lossless",
    "scope": {
      "block": 5,
      "count": 12,
      "factor": "1.01",
      "groups": "1111",
      "slope": "0.001",
      "start": 10,
      "tol": "1"
    },
    "source_hash": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
    "status": "Losslessly preserved",
    "unsupported": {},
    "verify_s": 0.00019329999486217275
  },
  "session": {
    "compress": {
      "accounting": {
        "auxiliary": 876,
        "collections": 192,
        "envelope": 237,
        "headers_crc": 228,
        "identity": 240,
        "inner": 2780,
        "native": 1244,
        "wrapped": 2217
      },
      "artifact": "C:\\Research\\PhysCompress\\tmp\\portfolio.pcs",
      "artifact_sha256": "db77a558ef059660a50d6c66664c386c863baa7bed422160afa2dff6f5a7ef72",
      "bits_object": 227.3846153846154,
      "bytes": 2217,
      "collection_counts": null,
      "decode_s": 0.0005846000058227219,
      "encode_s": 0.5727643999998691,
      "errors": {},
      "events": 12,
      "events_s": 20.951022794019224,
      "format": "PCS1 / shuffle",
      "lossless": 12,
      "method": "shuffle",
      "migration": {},
      "objects": 78,
      "original": 1244,
      "pairs": 0,
      "peak_MiB": 168.94140625,
      "physical": 0,
      "provenance": {
        "doi": "10.7483/OPENDATA.ATLAS.4ZES.DJHA",
        "sha256": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
        "source": "C:\\Research\\PhysCompress\\tmp\\e241\\80001_data16_13TeV_Run_00296939_file_index.json_0.root",
        "source_bytes": 55200147,
        "url": "https://opendata.cern.ch/record/80001/files/data16_13TeV_Run_00296939_file_index.json_0"
      },
      "ratio": 0.5611186287776274,
      "repetitions": 1,
      "representation": "Lossless",
      "requested": "auto",
      "saving_pct": 0.0,
      "scope": {
        "block": 5,
        "count": 12,
        "factor": "1.01",
        "groups": "1111",
        "slope": "0.001",
        "start": 10,
        "tol": "1"
      },
      "source_hash": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
      "status": "Losslessly preserved",
      "unsupported": {},
      "verify_s": 0.00014840000221738592
    },
    "analysis": {
      "accounting": {
        "auxiliary": 876,
        "collections": 192,
        "envelope": 237,
        "headers_crc": 228,
        "identity": 240,
        "inner": 2780,
        "native": 1244,
        "wrapped": 2217
      },
      "artifact": "C:\\Research\\PhysCompress\\tmp\\portfolio.pcs",
      "artifact_sha256": "db77a558ef059660a50d6c66664c386c863baa7bed422160afa2dff6f5a7ef72",
      "bytes": 2217,
      "collection_counts": [
        0,
        1,
        8,
        69
      ],
      "decode_s": 0.00061450000066543,
      "errors": {},
      "events": 12,
      "format": "PCS1 / shuffle",
      "lossless": 12,
      "method": "shuffle",
      "migration": {
        "close04": {
          "both": 2,
          "neither": 10
        },
        "eta25": {
          "both": 11,
          "neither": 1
        },
        "mass90": {
          "both": 10,
          "undefined": 2
        },
        "pt25": {
          "both": 7,
          "neither": 5
        }
      },
      "objects": 78,
      "original": 1244,
      "pairs": 0,
      "physical": 0,
      "provenance": {
        "doi": "10.7483/OPENDATA.ATLAS.4ZES.DJHA",
        "sha256": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
        "source": "C:\\Research\\PhysCompress\\tmp\\e241\\80001_data16_13TeV_Run_00296939_file_index.json_0.root",
        "source_bytes": 55200147,
        "url": "https://opendata.cern.ch/record/80001/files/data16_13TeV_Run_00296939_file_index.json_0"
      },
      "representation": "Lossless",
      "scope": {
        "block": 5,
        "count": 12,
        "factor": "1.01",
        "groups": "1111",
        "slope": "0.001",
        "start": 10,
        "tol": "1"
      },
      "source_hash": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
      "status": "Losslessly preserved",
      "unsupported": {},
      "verify_s": 0.00019329999486217275
    }
  },
  "benchmarks": []
}
```
