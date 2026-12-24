<p align="center">
  <img src="assets/quantumshield-banner.svg" alt="QuantumShield Core Banner" width="100%" />
</p>

<h1 align="center">QuantumShield-Core</h1>

<p align="center">
  <a href=".github/workflows/ci.yml"><img src="https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?style=for-the-badge" alt="CI" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-3B82F6?style=for-the-badge" alt="License Apache-2.0" /></a>
  <img src="https://img.shields.io/badge/PQC-FIPS%20202%20%2F%20203%20%2F%20204-00F5D4?style=for-the-badge" alt="FIPS 202 203 204" />
  <img src="https://img.shields.io/badge/ACVP%20KAT-300%2F300%20PASS-10B981?style=for-the-badge" alt="ACVP 300/300 PASS" />
</p>

<p align="center">
  <strong>Zero-Dependency Post-Quantum Cryptography (PQC) Engine — ISO C99 &amp; VSS</strong><br/>
  NIST-standardized ML-KEM, ML-DSA, HKDF-SHA3-256, opt-in Hybrid KEM, and QSHD v1 streaming AEAD.
</p>

---

## Quick Start (3 Commands)

**Windows:**
```bat
cd c_core && build.bat
cd .. && python tools\qshield.py keygen --out my.key
python tools\qshield.py encrypt --key my.key --in hello.txt --out hello.qshd
```

**Linux / macOS:**
```sh
cd c_core && bash build.sh
cd .. && python3 tools/qshield.py keygen --out my.key
python3 tools/qshield.py encrypt --key my.key --in hello.txt --out hello.qshd
```

## Features
- **NIST FIPS 202:** Keccak-f[1600], SHA3-256, SHA3-512, SHAKE128, SHAKE256, HMAC-SHA3-256
- **NIST FIPS 203 (ML-KEM):** `ML-KEM-512`, `ML-KEM-768` (default), `ML-KEM-1024` with branchless implicit rejection & constant-time Barrett compression
- **NIST FIPS 204 (ML-DSA):** `ML-DSA-44`, `ML-DSA-65` (default convenience wrappers), `ML-DSA-87`
- **Opt-In Hybrid KEM:** `X25519 + ML-KEM-768` (32B & 64B combiners, aligned with CNSA 2.0 transition guidance)
- **KDF:** RFC 5869 `vss_hkdf_sha3_256` with domain separation
- **QSHD v1 Streaming AEAD:** Chunked `SHAKE256-CTR + HMAC-SHA3-256`, per-chunk derived nonces, AAD-bound index & finality flag, and `VSS_NonceCache`
- **CLI & Production Examples:** `tools/qshield.py`, `examples/tls/` (nginx TLS reverse proxy), `examples/key_management/` (0600 key storage + rotation)
- **Pure-VSS (`packages/pqc_pure.vss`):** KEM-only by design (reference/education, **not** constant-time)

## Security Status
> This library is **ACVP KAT tested (`300/300` passed)** for FIPS 203 ML-KEM and FIPS 204 ML-DSA, but is **NOT FIPS 203/204 certified** and has **NOT undergone a formal third-party audit**. Use at your own risk.

See [SECURITY.md](SECURITY.md) and [THREAT_MODEL.md](THREAT_MODEL.md).

## Benchmarks (Windows x64, `gcc -O2`)

| Operation | Latency | Throughput |
|---|---:|---:|
| ML-KEM-768 keygen | 0.124 ms/op | 8086.8 ops/s |
| ML-KEM-768 encaps | 0.134 ms/op | 7459.8 ops/s |
| ML-KEM-768 decaps | 0.156 ms/op | 6410.7 ops/s |
| ML-DSA-65 keygen | 0.402 ms/op | 2486.5 ops/s |
| ML-DSA-65 sign | 0.875 ms/op | 1143.0 ops/s |
| ML-DSA-65 verify | 0.350 ms/op | 2854.2 ops/s |
| PQ-AEAD encrypt (1 KB) | 0.035 ms/op | 28978.0 ops/s |
| PQ-AEAD encrypt (1 MB) | 25.148 ms/op | 39.8 ops/s |

Full table: [BENCHMARKS.md](BENCHMARKS.md).

## Documentation
- [API Reference](API.md)
- [Security Policy](SECURITY.md)
- [Threat Model](THREAT_MODEL.md)
- [Benchmarks](BENCHMARKS.md)
- [TLS Proxy Guide](examples/tls/README_TLS.md)
- [Changelog](CHANGELOG.md)
- [Contributing](CONTRIBUTING.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Test Report (P0–P4)](TEST_REPORT.md) | [Release Test Report (P5)](TEST_REPORT_P5.md)

## Export Compliance Disclaimer
Cryptographic software may be subject to export control laws and regulations in your jurisdiction. You are solely responsible for complying with all applicable local and international export, import, and usage laws.

## Citation
See [CITATION.cff](CITATION.cff) or cite:
```bibtex
@software{quantumshield_core_2026,
  title   = {QuantumShield-Core},
  author  = {{QuantumShield-Core Contributors}},
  version = {1.0.0},
  year    = {2026},
  license = {Apache-2.0},
  url     = {https://github.com/siddharth-1118/QuantumShield-Core}
}
```

## License
Licensed under the **Apache License, Version 2.0** — see [LICENSE](LICENSE), [NOTICE](NOTICE), and [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
