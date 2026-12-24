# Changelog

All notable changes to QuantumShield-Core are documented in this file.

## [1.0.0] - 2026-12-24

### Added
- **FIPS 203 (ML-KEM):** `ML-KEM-512`, `ML-KEM-768` (default), and `ML-KEM-1024` with deterministic `_derand` variants.
- **FIPS 204 (ML-DSA):** `ML-DSA-44`, `ML-DSA-65` (convenience wrappers `vss_mldsa65_*`), and `ML-DSA-87`.
- **Opt-in Hybrid KEM:** `X25519 + ML-KEM-768` combiners outputting 32-byte (`vss_hybrid_kem_*`) or 64-byte (`vss_hybrid_kem64_*`) shared secrets.
- **KDF:** RFC 5869 `vss_hkdf_sha3_256` with domain separation.
- **QSHD v1 Streaming AEAD:** 56-byte container header, per-chunk derived nonces, AAD-bound chunk index and finality flag, plus `VSS_NonceCache` reuse detector.
- **CLI Tool:** `tools/qshield.py` (`keygen`, `fingerprint`, `encrypt`, `decrypt`, `sign`, `verify`).
- **Production Examples:** `examples/tls/` (nginx TLS reverse proxy + self-signed script) and `examples/key_management/` (0600 storage, fingerprint, rotation, wipe).
- **Testing & CI:** NIST ACVP KAT runner (`tests/test_acvp_kat.py`, 300/300 passing), 60s Python fuzzing smoke test (`tests/fuzz_smoke.py`), benchmarks (`tests/benchmark.py`), Linux `build.sh`, GitHub Actions CI (`ci.yml`) and Release (`release.yml`) workflows.
- **Licensing & Governance:** Apache-2.0 `LICENSE`, `NOTICE`, `THIRD-PARTY-NOTICES.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `CITATION.cff`, `THREAT_MODEL.md`, `API.md`, `BENCHMARKS.md`.

### Fixed
- Added missing `POST /encrypt` and `POST /decrypt` endpoints in `bridge/pqc_service.vss`.
- Fixed `string.slice` → `string.substring` runtime bug in `bridge/pqc_service.vss`.
- Fixed stale `scratch/` paths in `tests/test_external_pqc.py`.

### Security
- Added `vss_secure_wipe()` / `vss_secure_zero()` across secret key, HMAC, HKDF, and AEAD code paths (including error paths).
- Replaced variable-time `/ MLKEM_Q` divisions with constant-time Barrett reciprocal multiply-shift (`mlkem_compress_ct`).
- Replaced conditional mask selection in ML-KEM decapsulation with branchless masking.
- Made `vss_hex_decode()` constant-time nibble-based with bounded length checking.
- Hardened `bridge/pqc_service.vss` with 64 KB body limit (`413`), strict hex validation (`400`), CORS/`OPTIONS` (`204`), configurable `max_requests`, and optional `X-API-Key` auth (`401`).
