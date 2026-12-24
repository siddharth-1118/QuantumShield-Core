# Security Policy

> **IMPORTANT DISCLAIMER:** This library is ACVP KAT tested (`300/300` passed for FIPS 203 ML-KEM & FIPS 204 ML-DSA) but **NOT FIPS 203/204 certified** and **NOT third-party audited**. Use at your own risk.

## Supported Versions

| Version | Supported |
|---|---|
| `1.0.x` | Yes |
| `< 1.0.0` | No |

## Constant-Time & Audit Status
- **C99 Core (`c_core/src/pqc.c`, `c_core/src/pqc_mldsa.c`):**
  - `vss_ct_memeq` uses a `volatile` accumulator barrier.
  - `vss_hex_decode` uses branchless constant-time nibble conversion and bounded length checks.
  - `mlkem_compress_ct` replaces hardware division `/ MLKEM_Q` with exact Barrett reciprocal multiply-shift (`M = 1290168ULL`).
  - `vss_mlkem_decaps` selects between `K` and implicit-rejection `J` using a branchless mask (`0u - fail`).
  - Secret buffers are zeroized with `vss_secure_wipe` / `vss_secure_zero`.
- **Pure-VSS (`packages/pqc_pure.vss`):** Runs in an interpreted/bytecode VM and is **NOT constant-time**. KEM-only by design (reference/education).
- **HTTP Bridge (`bridge/pqc_service.vss`):** Localhost-only plaintext HTTP by default. **NEVER expose plain HTTP + `X-API-Key` to the internet** — terminate TLS with a reverse proxy (see `examples/tls/`).

## Responsible Disclosure
- **Email:** `security@quantumshield-core.example` *(replace with your real maintainer email before publishing)* or open a private **GitHub Security Advisory**.
- **Timeline:** Please allow up to **90 days** for coordinated investigation, patch development, and release before public disclosure.
- **Policy:** Do **not** open public GitHub issues or publish exploit proof-of-concepts prior to a patched release.
