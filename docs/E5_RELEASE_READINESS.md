# Decision for version 1.0.0

Prepared for owner review. Hold publication until explicit approval and successful checks on the final commit. This review does not authorize distribution or manuscript submission.

The [paper](../paper/PhysCompress.pdf), [audit](E5_SCIENTIFIC_AUDIT.md) and [replication notes](E5_REPRODUCIBILITY.md) describe the frozen scientific scope. The [independent Windows job](E5_CLEAN_WINDOWS_TEST.md) exercised the exact [artifacts](../results/e5/artifacts.json). They are unsigned. Hosted offscreen testing does not substitute for interactive desktop UX review.

Use python scripts/e5_distribution_check.py from the root with the downloaded build in dist/v1. The local check verifies hashes, file count, ZIP reads, launcher, notices, inventory and screened paths and credential patterns. The 2,004 entries include 140 files in the licenses directory. An initial loose scan matched an OpenSSL key delimiter in the Qt TLS library and part of a HiGHS C++ symbol in SciPy. Neither contained a private key or credential. The check requires a key payload and a token boundary. No private dataset or credential was identified. Pattern checks are limited and are no signing or licensing assurance.

Keep [checksums](../results/e5/SHA256SUMS.txt) with both binary assets and retain review copies after CI expiry. Follow the [owner checklist](E5_RELEASE_CHECKLIST.md).
