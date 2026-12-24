# Third-Party Notices

QuantumShield-Core is licensed under the **Apache License, Version 2.0** (`LICENSE`).
The C99 cryptographic core has **zero runtime third-party library dependencies**.

## Public Standards & Specifications
- **NIST FIPS 202** — SHA-3 Standard: Permutation-Based Hash and Extendable-Output Functions (U.S. Government public specification, public domain).
- **NIST FIPS 203** — Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM-512/768/1024) (public specification).
- **NIST FIPS 204** — Module-Lattice-Based Digital Signature Standard (ML-DSA-44/65/87) (public specification).
- **RFC 5869** — HKDF: HMAC-based Extract-and-Expand Key Derivation Function (IETF public specification).
- **RFC 7748** — Elliptic Curves for Security (X25519, used only in the opt-in hybrid KEM combiner) (IETF public specification).
- **NIST ACVP Test Vectors** — Official FIPS 203 & FIPS 204 validation vectors used strictly for testing (`tests/test_acvp_kat.py`).

## Upstream / Sibling Code Basis
- Core C99 implementations in `c_core/src/pqc.c` and `c_core/src/pqc_mldsa.c` were ported from the sibling `vss-language` repository (`vss/src/pqc.c`, `vss/src/pqc_mldsa.c`).
- The parent `vss-language` workspace root contains an MIT License (`Copyright (c) Microsoft Corporation. All rights reserved.`). Retain applicable attribution notices if distributing alongside files from `vss-language`.

## Optional External Tools (Not Bundled)
- **OpenSSL** (Apache-2.0) — Optional; referenced only by `examples/tls/scripts/generate_selfsigned.sh` to create local self-signed TLS certificates for the nginx reverse proxy example.
- **liboqs** (MIT) — Optional; not bundled or linked. Referenced only as an optional interoperability test target.
- **PQ-Crystals reference specifications** (CC0 / Public Domain) — Algorithm parameters follow the public NIST FIPS 203/204 standards derived from CRYSTALS-Kyber and CRYSTALS-Dilithium.
