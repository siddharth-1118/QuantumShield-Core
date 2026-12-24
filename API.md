# QuantumShield-Core API Reference

## 1. ISO C99 Library (`c_core/include/pqc.h`)

Build outputs: `c_core/vss_pqc.dll` (Windows) and `c_core/libvss_pqc.so` (Linux/macOS).

### Utilities & KDF
- `bool vss_csprng(uint8_t *out, size_t len)` — OS CSPRNG (`BCryptGenRandom` on Windows, `/dev/urandom` on POSIX).
- `void vss_secure_zero(void *ptr, size_t len)` / `void vss_secure_wipe(void *ptr, size_t len)` — non-optimizable memory zeroization.
- `bool vss_ct_memeq(const uint8_t *a, const uint8_t *b, size_t len)` — constant-time comparison.
- `void vss_hex_encode(const uint8_t *in, size_t len, char *out_hex)`
- `bool vss_hex_decode(const char *hex, uint8_t *out, size_t out_len)` — bounded length + CT nibble validation.
- `bool vss_hkdf_sha3_256(salt, salt_len, ikm, ikm_len, info, info_len, okm, okm_len)` — RFC 5869 extract-and-expand over HMAC-SHA3-256.

### FIPS 202 (SHA-3 / SHAKE)
- `vss_sha3_256`, `vss_sha3_512`, `vss_shake128`, `vss_shake256`, `vss_hmac_sha3_256`

### FIPS 203 (ML-KEM-512 / 768 / 1024)
- Generic: `vss_mlkem_keygen(level, pk, sk)`, `vss_mlkem_encaps(level, ct, ss, pk)`, `vss_mlkem_decaps(level, ss, ct, sk)` plus `_derand` variants (`level` ∈ `{512, 768, 1024}`).
- Default 768: `vss_mlkem768_keygen(pk, sk)`, `vss_mlkem768_encaps(ct, ss, pk)`, `vss_mlkem768_decaps(ss, ct, sk)` (`PK=1184, SK=2400, CT=1088, SS=32`).

### Hybrid KEM (Opt-in X25519 + ML-KEM-768)
- `vss_hybrid_kem_keygen(pk, sk)` (`PK=1216, SK=2464, CT=1120`)
- `vss_hybrid_kem_encaps(ct, ss32, pk)` / `vss_hybrid_kem_decaps(ss32, ct, sk)` (32-byte HKDF-SHA-256 combiner)
- `vss_hybrid_kem64_encaps(ct, ss64, pk)` / `vss_hybrid_kem64_decaps(ss64, ct, sk)` (64-byte HKDF-SHA3-256 combiner)

### FIPS 204 (ML-DSA-44 / 65 / 87) — Standard Signatures
- Generic: `vss_mldsa_keygen`, `vss_mldsa_keygen_derand`, `vss_mldsa_sign`, `vss_mldsa_sign_internal`, `vss_mldsa_verify`
- Convenience 65: `vss_mldsa65_keygen(pk, sk)`, `vss_mldsa65_sign(sig, &sig_len, msg, msg_len, sk)`, `vss_mldsa65_verify(sig, sig_len, msg, msg_len, pk)` (`PK=1952, SK=4032, SIG=3309`).

### Legacy Custom Signatures (FORS + WOTS+ Hypertree)
- `vss_pqsig_keygen`, `vss_pqsig_sign`, `vss_pqsig_verify` (`PK=64, SK=64, SIG=3488`)

### FIPS 205 (SLH-DSA — Stateless Hash-Based Signatures)
- Parameters: `VSS_SLHDSA_SHAKE_128S`, `VSS_SLHDSA_SHAKE_128F`, `VSS_SLHDSA_SHA2_128S`, `VSS_SLHDSA_SHA2_128F` (`PK=32, SK=64, SIG=7856/17088`).
- Functions: `vss_slhdsa_keygen_derand`, `vss_slhdsa_keygen`, `vss_slhdsa_sign_internal`, `vss_slhdsa_sign`, `vss_slhdsa_verify`.

### RFC 9106 (Argon2id Password Hashing, `c_core/include/argon2id.h`)
- Default OWASP-aligned parameters: `m_cost=19456` (19 MiB), `t_cost=2`, `p_cost=1`, `salt=16 B`, `tag=32 B`.
- `vss_argon2id_raw(pwd, pwd_len, salt, salt_len, secret, secret_len, ad, ad_len, t_cost, m_cost, p_cost, out, out_len)`
- `vss_argon2id_hash_password(password, password_len, m_cost, t_cost, p_cost, out_phc, out_phc_cap)`
- `vss_argon2id_verify_password(password, password_len, phc_hash)` — constant-time PHC verification.

### PQ-AEAD & QSHD v1 Streaming Container
- Single-shot: `vss_pqaead_encrypt`, `vss_pqaead_decrypt` (`KEY=32, NONCE=24, TAG=32`).
- Container header (`56` bytes): `magic("QSHD") | version(1) | alg_id(1) | flags(2) | key_id(16) | chunk_size(4) | base_nonce(24) | reserved(4)`.
- Streaming: `vss_qshd_encode_header`, `vss_qshd_decode_header`, `vss_pqaead_stream_encrypt`, `vss_pqaead_stream_decrypt`.
- Nonce reuse detector: `vss_nonce_cache_init`, `vss_nonce_cache_check_and_record`.

## 2. HTTP/JSON Bridge (`bridge/pqc_service.vss`)

Listens on `http://127.0.0.1:18443` (`vss run bridge/pqc_service.vss [max_requests] [api_key]`).

| Method | Path | Request JSON | Response JSON |
|---|---|---|---|
| `GET` | `/health` | — | `{"status":"ok","kem":"...","sig":"...","aead":"...","max_body_bytes":65536}` |
| `OPTIONS` | `*` | — | `204 No Content` with CORS headers |
| `POST` | `/kem/keygen` | `{}` | `{"public_key":"<2368 hex>","secret_key":"<4800 hex>"}` |
| `POST` | `/kem/encaps` | `{"public_key":"<2368 hex>"}` | `{"ciphertext":"<2176 hex>","shared_secret":"<64 hex>"}` |
| `POST` | `/kem/decaps` | `{"ciphertext":"<2176 hex>","secret_key":"<4800 hex>"}` | `{"shared_secret":"<64 hex>"}` |
| `POST` | `/sign/keygen` | `{}` | `{"public_key":"<128 hex>","secret_key":"<128 hex>"}` |
| `POST` | `/sign` | `{"message":"...","secret_key":"<128 hex>"}` | `{"signature":"<6976 hex>"}` |
| `POST` | `/verify` | `{"message":"...","signature":"<6976 hex>","public_key":"<128 hex>"}` | `{"valid":true/false}` |
| `POST` | `/encrypt` | `{"key":"<64 hex>","plaintext":"...","aad":"optional"}` | `{"nonce":"<48 hex>","ciphertext":"<hex>","tag":"<64 hex>"}` |
| `POST` | `/decrypt` | `{"key":"<64 hex>","nonce":"<48 hex>","ciphertext":"<hex>","tag":"<64 hex>","aad":"optional"}` | `{"plaintext":"..."}` |

Status codes: `200`, `204`, `400` (malformed JSON / invalid hex / auth/AEAD failure), `401` (missing/bad `X-API-Key`), `404` (unknown endpoint), `413` (body > `65536` bytes).
