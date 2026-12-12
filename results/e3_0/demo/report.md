# PhysCompress Studio 0.1.0-alpha | Current session

Observed measurements follow. Exact pair and coordinate constraints apply to checked canonical events only. Source-relative coverage requires the external audit. Lossless fallback carries no physical certificate. Failed jobs are recorded separately. Historical comparisons excluded.

## Observed results

File  C:\Research\PhysCompress\tmp\pkg2\px5.pcs

Method  px_fast · Bounded lossy · tolerance 1%

Measure | Value
---|---
Events | 64
Objects | 472
Selected input bytes | 7528
Complete bytes | 9452
Verification | External + canonical verified
Physical checks | 28 events
Lossless only | 36 events
Checked pairs | 491

## Configuration and audit details

```json
{
  "version": "0.1.0-alpha",
  "observed": {
    "accounting": {
      "auxiliary": 4672,
      "block_headers": 11,
      "codec_metadata": 272,
      "collections": 1024,
      "coordinates": 854,
      "envelope": 229,
      "fallback": 5048,
      "headers_crc": 386,
      "identity": 1280,
      "inner": 14779,
      "mass": 1232,
      "wrapped": 9452
    },
    "artifact": "C:\\Research\\PhysCompress\\tmp\\pkg2\\px5.pcs",
    "artifact_sha256": "1439f387c3de37dd3e41800de9d6782da5409567b2efcf231a6f13b23ac969ca",
    "bytes": 9452,
    "collection_counts": [
      5,
      6,
      59,
      402
    ],
    "decode_s": 0.0016734999953769147,
    "errors": {
      "compression_mu": 0.0,
      "compression_pair_abs": 7904.68921769639,
      "compression_pair_rel": 0.009983943996371668,
      "compression_q": 0.005301815395574063,
      "compression_slope": 0.0009745460955734586,
      "conversion_mu": 1.752050593495369e-14,
      "conversion_pair_abs": 4.209502663837885e-10,
      "conversion_pair_rel": 5.31415741079955e-16,
      "conversion_q": 1.063513619386945e-16,
      "conversion_slope": 5.953940994338345e-15,
      "export_mu": 1.752050593495369e-14,
      "export_pair_abs": 1.2908526188244291e-09,
      "export_pair_rel": 1.2457582284141313e-15,
      "export_q": 4.436671311866714e-16,
      "export_slope": 3.284089993404129e-14,
      "total_mu": 0.0,
      "total_pair_abs": 7904.6892176961355,
      "total_pair_rel": 0.009983943996371458,
      "total_q": 0.00530181539557399,
      "total_slope": 0.0009745460955741712
    },
    "events": 64,
    "format": "PCS1 / px_fast",
    "lossless": 36,
    "method": "px_fast",
    "migration": {
      "close04": {
        "both": 20,
        "neither": 44
      },
      "eta25": {
        "both": 60,
        "neither": 4
      },
      "mass90": {
        "both": 54,
        "neither": 4,
        "undefined": 6
      },
      "pt25": {
        "both": 40,
        "neither": 24
      }
    },
    "objects": 472,
    "original": 7528,
    "pairs": 491,
    "physical": 28,
    "provenance": {
      "doi": "10.7483/OPENDATA.ATLAS.4ZES.DJHA",
      "sha256": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
      "source": "C:\\Research\\PhysCompress\\tmp\\e241\\80001_data16_13TeV_Run_00296939_file_index.json_0.root",
      "source_bytes": 55200147,
      "url": "https://opendata.cern.ch/record/80001/files/data16_13TeV_Run_00296939_file_index.json_0"
    },
    "representation": "Bounded lossy",
    "scope": {
      "block": 64,
      "count": 64,
      "factor": "1.01",
      "groups": "1111",
      "slope": "0.001",
      "start": 0,
      "tol": "1"
    },
    "source_hash": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
    "status": "External + canonical verified",
    "unsupported": {
      "missing_total_energy_and_mass": 6,
      "negative_m": 42
    },
    "verify_s": 0.04608520003966987
  },
  "session": {
    "benchmark": {
      "accounting": {
        "auxiliary": 4672,
        "collections": 1024,
        "envelope": 229,
        "headers_crc": 376,
        "identity": 1280,
        "inner": 14880,
        "native": 7528,
        "wrapped": 8969
      },
      "bits_object": 152.01694915254237,
      "bytes": 8969,
      "collection_counts": null,
      "decode_s": 0.0011359999989508651,
      "encode_s": 0.523948649999511,
      "errors": {},
      "events": 64,
      "events_s": 125.63287135011367,
      "format": "PCS1 / shuffle",
      "lossless": 64,
      "method": "shuffle",
      "migration": {},
      "objects": 472,
      "original": 7528,
      "pairs": 0,
      "peak_MiB": 198.1015625,
      "physical": 0,
      "provenance": {
        "doi": "10.7483/OPENDATA.ATLAS.4ZES.DJHA",
        "sha256": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
        "source": "C:\\Research\\PhysCompress\\tmp\\e241\\80001_data16_13TeV_Run_00296939_file_index.json_0.root",
        "source_bytes": 55200147,
        "url": "https://opendata.cern.ch/record/80001/files/data16_13TeV_Run_00296939_file_index.json_0"
      },
      "ratio": 0.8393354889062326,
      "repetitions": 2,
      "representation": "Lossless",
      "requested": [
        "shuffle",
        "px_fast"
      ],
      "saving_pct": 0.0,
      "scope": {
        "block": 64,
        "count": 64,
        "factor": "1.01",
        "groups": "1111",
        "slope": "0.001",
        "start": 0,
        "tol": "1"
      },
      "source_hash": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
      "status": "Losslessly preserved",
      "unsupported": {},
      "verify_s": 0.0009071499916899484
    },
    "compress": {
      "accounting": {
        "auxiliary": 4672,
        "block_headers": 11,
        "codec_metadata": 272,
        "collections": 1024,
        "coordinates": 854,
        "envelope": 229,
        "fallback": 5048,
        "headers_crc": 386,
        "identity": 1280,
        "inner": 14779,
        "mass": 1232,
        "wrapped": 9452
      },
      "artifact": "C:\\Research\\PhysCompress\\tmp\\pkg2\\px5.pcs",
      "artifact_sha256": "1439f387c3de37dd3e41800de9d6782da5409567b2efcf231a6f13b23ac969ca",
      "bits_object": 160.20338983050848,
      "bytes": 9452,
      "collection_counts": null,
      "decode_s": 0.001381900001433678,
      "encode_s": 0.3662758999998914,
      "errors": {
        "compression_mu": 0.0,
        "compression_pair_abs": 7904.68921769639,
        "compression_pair_rel": 0.009983943996371668,
        "compression_q": 0.005301815395574063,
        "compression_slope": 0.0009745460955734586,
        "conversion_mu": 1.752050593495369e-14,
        "conversion_pair_abs": 4.209502663837885e-10,
        "conversion_pair_rel": 5.31415741079955e-16,
        "conversion_q": 1.063513619386945e-16,
        "conversion_slope": 5.953940994338345e-15,
        "export_mu": 1.752050593495369e-14,
        "export_pair_abs": 1.2908526188244291e-09,
        "export_pair_rel": 1.2457582284141313e-15,
        "export_q": 4.436671311866714e-16,
        "export_slope": 3.284089993404129e-14,
        "total_mu": 0.0,
        "total_pair_abs": 7904.6892176961355,
        "total_pair_rel": 0.009983943996371458,
        "total_q": 0.00530181539557399,
        "total_slope": 0.0009745460955741712
      },
      "events": 64,
      "events_s": 174.73167085254306,
      "format": "PCS1 / px_fast",
      "lossless": 36,
      "method": "px_fast",
      "migration": {},
      "objects": 472,
      "original": 7528,
      "pairs": 491,
      "peak_MiB": 163.53125,
      "physical": 28,
      "provenance": {
        "doi": "10.7483/OPENDATA.ATLAS.4ZES.DJHA",
        "sha256": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
        "source": "C:\\Research\\PhysCompress\\tmp\\e241\\80001_data16_13TeV_Run_00296939_file_index.json_0.root",
        "source_bytes": 55200147,
        "url": "https://opendata.cern.ch/record/80001/files/data16_13TeV_Run_00296939_file_index.json_0"
      },
      "ratio": 0.7964451967837495,
      "repetitions": 1,
      "representation": "Bounded lossy",
      "requested": "px_fast",
      "saving_pct": 0.0,
      "scope": {
        "block": 64,
        "count": 64,
        "factor": "1.01",
        "groups": "1111",
        "slope": "0.001",
        "start": 0,
        "tol": "1"
      },
      "source_hash": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
      "status": "External + canonical verified",
      "unsupported": {
        "missing_total_energy_and_mass": 6,
        "negative_m": 42
      },
      "verify_s": 0.035438599974440876
    },
    "analysis": {
      "accounting": {
        "auxiliary": 4672,
        "block_headers": 11,
        "codec_metadata": 272,
        "collections": 1024,
        "coordinates": 854,
        "envelope": 229,
        "fallback": 5048,
        "headers_crc": 386,
        "identity": 1280,
        "inner": 14779,
        "mass": 1232,
        "wrapped": 9452
      },
      "artifact": "C:\\Research\\PhysCompress\\tmp\\pkg2\\px5.pcs",
      "artifact_sha256": "1439f387c3de37dd3e41800de9d6782da5409567b2efcf231a6f13b23ac969ca",
      "bytes": 9452,
      "collection_counts": [
        5,
        6,
        59,
        402
      ],
      "decode_s": 0.0016734999953769147,
      "errors": {
        "compression_mu": 0.0,
        "compression_pair_abs": 7904.68921769639,
        "compression_pair_rel": 0.009983943996371668,
        "compression_q": 0.005301815395574063,
        "compression_slope": 0.0009745460955734586,
        "conversion_mu": 1.752050593495369e-14,
        "conversion_pair_abs": 4.209502663837885e-10,
        "conversion_pair_rel": 5.31415741079955e-16,
        "conversion_q": 1.063513619386945e-16,
        "conversion_slope": 5.953940994338345e-15,
        "export_mu": 1.752050593495369e-14,
        "export_pair_abs": 1.2908526188244291e-09,
        "export_pair_rel": 1.2457582284141313e-15,
        "export_q": 4.436671311866714e-16,
        "export_slope": 3.284089993404129e-14,
        "total_mu": 0.0,
        "total_pair_abs": 7904.6892176961355,
        "total_pair_rel": 0.009983943996371458,
        "total_q": 0.00530181539557399,
        "total_slope": 0.0009745460955741712
      },
      "events": 64,
      "format": "PCS1 / px_fast",
      "lossless": 36,
      "method": "px_fast",
      "migration": {
        "close04": {
          "both": 20,
          "neither": 44
        },
        "eta25": {
          "both": 60,
          "neither": 4
        },
        "mass90": {
          "both": 54,
          "neither": 4,
          "undefined": 6
        },
        "pt25": {
          "both": 40,
          "neither": 24
        }
      },
      "objects": 472,
      "original": 7528,
      "pairs": 491,
      "physical": 28,
      "provenance": {
        "doi": "10.7483/OPENDATA.ATLAS.4ZES.DJHA",
        "sha256": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
        "source": "C:\\Research\\PhysCompress\\tmp\\e241\\80001_data16_13TeV_Run_00296939_file_index.json_0.root",
        "source_bytes": 55200147,
        "url": "https://opendata.cern.ch/record/80001/files/data16_13TeV_Run_00296939_file_index.json_0"
      },
      "representation": "Bounded lossy",
      "scope": {
        "block": 64,
        "count": 64,
        "factor": "1.01",
        "groups": "1111",
        "slope": "0.001",
        "start": 0,
        "tol": "1"
      },
      "source_hash": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
      "status": "External + canonical verified",
      "unsupported": {
        "missing_total_energy_and_mass": 6,
        "negative_m": 42
      },
      "verify_s": 0.04608520003966987
    }
  },
  "benchmarks": [
    {
      "accounting": {
        "auxiliary": 4672,
        "collections": 1024,
        "envelope": 229,
        "headers_crc": 376,
        "identity": 1280,
        "inner": 14880,
        "native": 7528,
        "wrapped": 8969
      },
      "bits_object": 152.01694915254237,
      "bytes": 8969,
      "collection_counts": null,
      "decode_s": 0.0011359999989508651,
      "encode_s": 0.523948649999511,
      "errors": {},
      "events": 64,
      "events_s": 125.63287135011367,
      "format": "PCS1 / shuffle",
      "lossless": 64,
      "method": "shuffle",
      "migration": {},
      "objects": 472,
      "original": 7528,
      "pairs": 0,
      "peak_MiB": 198.1015625,
      "physical": 0,
      "ratio": 0.8393354889062326,
      "records": [],
      "representation": "Lossless",
      "saving_pct": 0.0,
      "scope": {
        "block": 64,
        "count": 64,
        "factor": "1.01",
        "groups": "1111",
        "slope": "0.001",
        "start": 0,
        "tol": "1"
      },
      "series": {},
      "source_hash": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
      "status": "Losslessly preserved",
      "unsupported": {},
      "verify_s": 0.0009071499916899484
    },
    {
      "accounting": {
        "auxiliary": 4672,
        "block_headers": 11,
        "codec_metadata": 272,
        "collections": 1024,
        "coordinates": 854,
        "envelope": 229,
        "fallback": 5048,
        "headers_crc": 386,
        "identity": 1280,
        "inner": 14779,
        "mass": 1232,
        "wrapped": 9452
      },
      "bits_object": 160.20338983050848,
      "bytes": 9452,
      "collection_counts": null,
      "decode_s": 0.0026897499956248794,
      "encode_s": 0.6644058499987295,
      "errors": {
        "compression_mu": 0.0,
        "compression_pair_abs": 7904.68921769639,
        "compression_pair_rel": 0.009983943996371668,
        "compression_q": 0.005301815395574063,
        "compression_slope": 0.0009745460955734586,
        "conversion_mu": 1.752050593495369e-14,
        "conversion_pair_abs": 4.209502663837885e-10,
        "conversion_pair_rel": 5.31415741079955e-16,
        "conversion_q": 1.063513619386945e-16,
        "conversion_slope": 5.953940994338345e-15,
        "export_mu": 1.752050593495369e-14,
        "export_pair_abs": 1.2908526188244291e-09,
        "export_pair_rel": 1.2457582284141313e-15,
        "export_q": 4.436671311866714e-16,
        "export_slope": 3.284089993404129e-14,
        "total_mu": 0.0,
        "total_pair_abs": 7904.6892176961355,
        "total_pair_rel": 0.009983943996371458,
        "total_q": 0.00530181539557399,
        "total_slope": 0.0009745460955741712
      },
      "events": 64,
      "events_s": 96.76872787047783,
      "format": "PCS1 / px_fast",
      "lossless": 36,
      "method": "px_fast",
      "migration": {},
      "objects": 472,
      "original": 7528,
      "pairs": 491,
      "peak_MiB": 198.1015625,
      "physical": 28,
      "ratio": 0.7964451967837495,
      "records": [],
      "representation": "Bounded lossy",
      "saving_pct": -5.385215743115168,
      "scope": {
        "block": 64,
        "count": 64,
        "factor": "1.01",
        "groups": "1111",
        "slope": "0.001",
        "start": 0,
        "tol": "1"
      },
      "series": {},
      "source_hash": "62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9",
      "status": "External + canonical verified",
      "unsupported": {
        "missing_total_energy_and_mass": 6,
        "negative_m": 42
      },
      "verify_s": 0.07089175000510295
    }
  ]
}
```
