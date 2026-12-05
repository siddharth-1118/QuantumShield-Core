# Phase 16 — Authentication Security Report

Covers Phase 15 findings `AUTH-01`, `AUTH-02`, `AUTH-03`, and `AUTH-05` in `packages/auth.vss`.

## Fixes Implemented

1. **`AUTH-01` (Username Enumeration Timing Mitigation)**:
   - In `auth.login`, when `orm.query_params("SELECT username, password_hash FROM users WHERE username = ?", [username])` returns 0 rows, `auth.login` now executes a dummy `crypto.argon2id_verify(password, "$argon2id$v=19$m=19456,t=2,p=1$AAAAAAAAAAAAAAAAAAAAAA$AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA")` before returning `empty`.
   - **Limitation:** Statistical Welch's t-test timing verification of `auth.login` was not re-run in Phase 16; if `auth.configure` raises `auth_m_cost`/`auth_t_cost` above `19456`/`2`, the fixed dummy parameters will remain faster than stored hashes until dynamically matched. Marked `FIXED, NOT FULLY VERIFIED`.
2. **`AUTH-02` (Session Tokens Protected at Rest)**:
   - `auth.login` now hashes the 32-byte random hex token with `crypto.sha3_256(token)` before inserting into `sessions.token`, returning the raw `token` only to the caller.
   - `auth.validate_session` and `auth.logout` hash the caller-supplied `token` with `crypto.sha3_256(token)` before querying or deleting from `sessions`.
   - Note: Database compromise no longer exposes active session bearer tokens directly (though an attacker with DB read access who obtains `sessions.token` still cannot invert SHA3-256 to impersonate a user).
3. **`AUTH-03` (Login Input Length Bounds)**:
   - `auth.login` now rejects `username` > 256 bytes and `password` > 1024 bytes before querying or invoking Argon2id, matching `auth.register` and preventing CPU/memory amplification DoS via oversized login passwords.
4. **`AUTH-05` (Configuration Upper Bounds)**:
   - `auth.configure` now rejects `m_cost > 262144` (256 MiB), `t_cost > 20`, `p_cost > 16`, and `session_ttl > 86400` (24 hours).

## Verification

- `tests/auth_security_test.vss`: **PASS** (verified Argon2id unique salts, SQL injection rejection, session expiration & exact boundary rejection, legacy SHA3-256 -> Argon2id CAS migration, unknown hash rejection, `AUTH-02` hashed session storage in DB, `AUTH-03` >1024-byte login password rejection, and `AUTH-05` excessive `m_cost` rejection).
- Windows differential Argon2id test (`scratch/run_argon2_diff.py`): **9/9 PASS** byte-for-byte against OpenSSL 4.0.3 (`cryptography 50.0.2`).
