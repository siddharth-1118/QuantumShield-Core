<p align="center">
  <img src="assets/quantumshield-banner.svg" alt="QuantumShield-Core Animated Banner" width="100%" />
</p>

<p align="center">
  <img src="assets/typing.svg" alt="ML-KEM-768 | ML-DSA-65 | SLH-DSA | HKDF-SHA3-256 | QSHD v1 AEAD" width="820" />
</p>

<p align="center">
  <a href="https://github.com/siddharth-1118/QuantumShield-Core/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/siddharth-1118/QuantumShield-Core/ci.yml?branch=main&style=for-the-badge&label=CI" alt="CI Status" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-3B82F6?style=for-the-badge" alt="License Apache-2.0" /></a>
  <img src="https://img.shields.io/badge/PQC-FIPS%20202%20%2F%20203%20%2F%20204%20%2F%20205-00F5D4?style=for-the-badge" alt="FIPS 202 203 204 205" />
  <img src="https://img.shields.io/badge/ACVP%20KAT-300%2F300%20PASS-10B981?style=for-the-badge" alt="ACVP 300/300 PASS" />
</p>

<p align="center">
  <strong>Zero-Dependency Post-Quantum Cryptography (PQC) Engine — ISO C99 &amp; VSS</strong><br/>
  NIST-standardized ML-KEM, ML-DSA, SLH-DSA, Argon2id, HKDF-SHA3-256, opt-in Hybrid KEM, and QSHD v1 streaming AEAD.
</p>

---

## Quick Start (3 Commands)

**Windows:**
```bat
cd c_core && call build.bat
cd .. && python tools\qshield.py keygen --out my.key
python tools\qshield.py encrypt --key my.key --in hello.txt --out hello.qshd
```

**Linux / macOS:**
```sh
cd c_core && bash build.sh
cd .. && python3 tools/qshield.py keygen --out my.key
python3 tools/qshield.py encrypt --key my.key --in hello.txt --out hello.qshd
```

<p align="center">
  <img src="assets/demo.gif" alt="QuantumShield-Core CLI terminal demo" width="800" /><br/>
  <em>Try it in 3 commands</em>
</p>

## Features

| Category | Standard / Primitive | API Prefix |
|---|---|---|
| Hashes & XOF | FIPS 202 SHA3-256/512, SHAKE128/256, HMAC-SHA3-256 | `vss_sha3_*`, `vss_shake*` |
| Key Encapsulation | FIPS 203 `ML-KEM-512` / `768` (default) / `1024` | `vss_mlkem_*` |
| Opt-in Hybrid KEM | `X25519 + ML-KEM-768` (32B & 64B combiners, CNSA 2.0 transition) | `vss_hybrid_kem*` |
| Lattice Signatures | FIPS 204 `ML-DSA-44` / `65` (default) / `87` | `vss_mldsa_*`, `vss_mldsa65_*` |
| Hash-Based Signatures | FIPS 205 `SLH-DSA` (SHAKE/SHA2-128s/f) | `vss_slhdsa_*` |
| Password Hashing | RFC 9106 `Argon2id` (OWASP-aligned defaults, PHC format) | `vss_argon2id_*` |
| Key Derivation | RFC 5869 `HKDF-SHA3-256` with domain separation | `vss_hkdf_sha3_256` |
| Streaming AEAD | QSHD v1 (`SHAKE256-CTR + HMAC-SHA3-256`, chunked + `VSS_NonceCache`) | `vss_pqaead_*`, `vss_qshd_*` |
| Hardening | `vss_secure_wipe`, branchless FO mask, CT Barrett compress, CT hex | `vss_secure_wipe`, `vss_ct_memeq` |
| Legacy / Pure-VSS | Custom FORS+WOTS+ (`vss_pqsig_*`) & pure-VSS KEM (`packages/pqc_pure.vss`) | Educational / compatibility |

<p align="center">
  <img src="assets/architecture.svg" alt="QuantumShield-Core encryption pipeline architecture" width="100%" /><br/>
  <em>End-to-end encryption flow: ML-KEM-768 → HKDF-SHA3-256 → QSHD v1 chunked AEAD</em>
</p>

## Security Status
> This library is **ACVP KAT tested (`300/300` passed)** for FIPS 203 ML-KEM and FIPS 204 ML-DSA, but is **NOT FIPS 203/204/205 certified** and has **NOT undergone a formal third-party audit**. Use at your own risk.

- Releases `v1.0.0` and `v1.0.1` are deprecated — see [DEPRECATED.md](DEPRECATED.md) and download **v1.0.2 (Latest)**.
- Never expose `bridge/pqc_service.vss` plain HTTP + `X-API-Key` directly to the internet; terminate TLS behind nginx (`examples/tls/`).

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

## Documentation
- [API Reference](API.md)
- [Threat Model](THREAT_MODEL.md)
- [Benchmarks](BENCHMARKS.md)
- [Test Report](TEST_REPORT.md)
- [Deprecated Versions](DEPRECATED.md)

## Export Compliance Disclaimer
Cryptographic software may be subject to export control laws and regulations in your jurisdiction. You are solely responsible for complying with all applicable local and international export, import, and usage laws.

## Citation
```bibtex
@software{quantumshield_core_2026,
  title   = {QuantumShield-Core},
  author  = {{QuantumShield-Core Contributors}},
  version = {1.0.2},
  year    = {2026},
  license = {Apache-2.0},
  url     = {https://github.com/siddharth-1118/QuantumShield-Core}
}
```

## License
Licensed under the **Apache License, Version 2.0** — see [LICENSE](LICENSE) and [NOTICE](NOTICE).
