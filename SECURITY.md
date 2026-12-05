# Security Policy

## Security & Audit Status

QuantumShield Core implements standard NIST post-quantum cryptographic algorithms (**FIPS 202** Keccak/SHA3/SHAKE and **FIPS 203** ML-KEM-768) along with stateless hash-based signatures (FORS + WOTS+ over SHAKE256) and PQ-AEAD (SHAKE256-CTR + constant-time HMAC-SHA3-256).

- **Verified:** Passes NIST SHA3-256 test vectors, ML-KEM-768 encapsulation/decapsulation & tamper-rejection tests, C99 unit tests, and byte-for-byte interoperability tests between the pure-VSS implementation (`packages/pqc_pure.vss`) and the C99 implementation (`c_core/src/pqc.c`).
- **Audit Status:** This project has **not yet undergone a formal third-party cryptographic or side-channel (timing/power) audit**. While the C99 AEAD tag verification and ML-KEM-768 implicit rejection follow constant-time patterns, the pure-VSS implementation (`packages/pqc_pure.vss`) runs inside an interpreted/VM runtime and is intended for reference, education, and VSS-native tooling rather than side-channel-hardened hardware/enclave use.

## Reporting a Vulnerability

If you discover a security vulnerability in QuantumShield Core, please report it responsibly:

1. **Do not** open a public GitHub issue with exploit details.
2. Open a GitHub Security Advisory on the repository or contact the maintainer (`siddharth-1118`) directly with:
   - A description of the vulnerability and affected component (`c_core`, `packages/pqc_pure.vss`, or `bridge`).
   - Steps or a minimal proof-of-concept to reproduce the issue.
