# Threat Model — QuantumShield-Core

## Assets
- ML-KEM / Hybrid KEM private decapsulation keys (`sk`) and shared secrets (`ss`)
- ML-DSA-65 / legacy FORS+WOTS+ signing keys (`sk`)
- PQ-AEAD symmetric keys and per-message nonces
- Plaintext payloads and authenticated associated data (AAD)

## Adversary Capabilities
1. **Harvest Now, Decrypt Later (HNDL):** Passive eavesdropper storing ciphertext today to break RSA/ECC later with a cryptographically relevant quantum computer (CRQC).
2. **Active Chosen-Ciphertext Attacker (IND-CCA2):** Alters ML-KEM ciphertexts, AEAD tags, AAD, chunk order, or truncates streams.
3. **Malformed Input / API Abuse:** Sends odd-length hex, invalid characters, oversized HTTP bodies, missing/invalid `X-API-Key`, or wrong endpoints to `pqc_service.vss`.
4. **Local Timing / Memory Inspection:** Attempts to infer secret keys via branch/division timing or residual stack/heap buffers.

## Mitigations
| Threat | Mitigation |
|---|---|
| HNDL / CRQC | FIPS 203 ML-KEM-512/768/1024, FIPS 204 ML-DSA-65, FIPS 202 SHA-3/SHAKE, optional X25519 + ML-KEM-768 hybrid (CNSA 2.0 defense-in-depth). |
| CCA2 ciphertext tampering | Fujisaki-Okamoto implicit rejection in ML-KEM with branchless selection mask (`vss_ct_memeq`). |
| AEAD / Stream tampering | Encrypt-then-MAC (SHAKE256-CTR + HMAC-SHA3-256), per-chunk derived nonce `base_nonce XOR LE64(idx)`, chunk index + `is_final` bound into AAD. |
| Nonce reuse | `VSS_NonceCache` fixed-size in-memory detector (note: callers must enforce persistence/uniqueness across restarts). |
| Residual secrets | `vss_secure_wipe` / `vss_secure_zero` (`SecureZeroMemory` on Windows, `volatile` byte loop elsewhere) across keygen, encaps, decaps, HMAC, HKDF, and AEAD paths. |
| Secret-dependent division | `mlkem_compress_ct` uses constant-time Barrett reciprocal multiply-shift (`M = 1290168ULL`) instead of `/ MLKEM_Q`. |
| Malformed hex / oversized API input | Bounded `vss_hex_decode` with constant-time nibble conversion; HTTP bridge enforces `max_body_bytes=65536`, strict hex length/charset checks, CORS, and optional `X-API-Key`. |

## Out of Scope / Residual Risks
- **Hardware side channels** (DPA/EM/power/fault injection) are not mitigated in software-only C99 or the VSS VM.
- **Pure-VSS (`packages/pqc_pure.vss`)** runs in an interpreted/bytecode VM and is **not constant-time**; use `c_core` for production secret operations.
- **HTTP Bridge (`pqc_service.vss`)** binds to `127.0.0.1` plaintext HTTP for local sidecar use; expose externally only behind a TLS reverse proxy.
- **Legacy `vss_pqsig_*`** is a custom FORS+WOTS+ construction retained for backward compatibility; prefer **FIPS 204 ML-DSA-65** for new deployments.
