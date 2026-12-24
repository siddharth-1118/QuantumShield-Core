# QuantumShield-Core v1.0.2 — Social Media Launch Kit

Attach **`assets/social-banner.png`** (1200×627) for LinkedIn/X and **`assets/demo.gif`** for demos.

---

## Posting Checklist & Best Times (IST)
- **Day 1 (9:00–11:00 AM IST):** LinkedIn Post + X (Twitter) Thread
- **Day 2 (8:00–10:00 PM IST):** Hacker News "Show HN" + Reddit (`r/crypto`, `r/programming`)
- **Day 3 (Anytime):** GitHub Discussion Announcement

---

## 1. LinkedIn Post (~175 words)

I built a zero-dependency post-quantum cryptography engine in pure ISO C99 and VSS: **QuantumShield-Core v1.0.2** (Apache-2.0).

Classical RSA and ECC are vulnerable to future quantum computers ("harvest now, decrypt later"). QuantumShield-Core implements modern NIST post-quantum standards with zero external runtime crypto libraries:

- **FIPS 203:** ML-KEM-512 / 768 / 1024 (with branchless implicit rejection & constant-time Barrett compression)
- **FIPS 204:** ML-DSA-44 / 65 / 87
- **FIPS 205:** SLH-DSA (stateless hash-based signatures)
- **RFC 9106:** Argon2id password hashing + **RFC 5869:** HKDF-SHA3-256
- **Opt-in Hybrid KEM:** X25519 + ML-KEM-768 (32B & 64B combiners)
- **QSHD v1:** Chunked streaming PQ-AEAD + CLI tool (`tools/qshield.py`)

Verified with **300/300 official NIST ACVP KAT vectors** passing for ML-KEM & ML-DSA, Linux + Windows CI, ASan/UBSan in CI, and a 60s fuzzing smoke test (0 crashes).

**Honest disclaimer:** This library is ACVP KAT tested, **NOT FIPS 203/204/205 certified**, and **NOT third-party audited yet**. Do not treat it as a drop-in certified HSM replacement.

I would love code reviews, cryptanalysis feedback, and contributors:
https://github.com/siddharth-1118/QuantumShield-Core

#PostQuantum #Cryptography #OpenSource

---

## 2. X (Twitter) Thread (7 Tweets, each < 280 chars)

**Tweet 1/7**
I built QuantumShield-Core v1.0.2 — a zero-dependency post-quantum crypto engine in pure ISO C99 & VSS (Apache-2.0).
ML-KEM, ML-DSA, SLH-DSA, Argon2id, HKDF-SHA3-256 & streaming AEAD.
GitHub: https://github.com/siddharth-1118/QuantumShield-Core
*(Attach `assets/social-banner.png`)*

**Tweet 2/7**
Why post-quantum now?
"Harvest now, decrypt later." Encrypted RSA/ECC traffic captured today can be decrypted once cryptographically relevant quantum computers arrive. Migrating key exchange & signatures starts now.

**Tweet 3/7**
What's inside:
• FIPS 203 ML-KEM-512/768/1024
• FIPS 204 ML-DSA-44/65/87
• FIPS 205 SLH-DSA
• Opt-in X25519+ML-KEM-768 hybrid
• RFC 9106 Argon2id + HKDF-SHA3-256
• QSHD v1 chunked AEAD + CLI

**Tweet 4/7**
Windows x64 benchmarks (`gcc -O2`, pure C99, no ASM):
• ML-KEM-768: 8,087 keygen / 7,460 encaps / 6,411 decaps ops/s
• ML-DSA-65: 2,487 keygen / 1,143 sign / 2,854 verify ops/s
• PQ-AEAD 1 KB: 28,978 ops/s
*(Attach benchmark screenshot)*

**Tweet 5/7**
Honesty matters in crypto:
300/300 official NIST ACVP KAT vectors pass, Linux+Windows CI + ASan/UBSan are green, and fuzz smoke hit 0 crashes.
It is NOT FIPS certified and NOT third-party audited yet. Use at your own risk.

**Tweet 6/7**
Try it in 3 commands:
```
cd c_core && bash build.sh
python3 tools/qshield.py keygen --out my.key
python3 tools/qshield.py encrypt --key my.key --in hello.txt --out hello.qshd
```
*(Attach `assets/demo.gif`)*

**Tweet 7/7**
If you're into PQC, C99, or security auditing, I'd love your review, bug reports, or PRs (especially constant-time & liboqs interop feedback).
https://github.com/siddharth-1118/QuantumShield-Core

---

## 3. Hacker News "Show HN" Post

**Title:** `Show HN: QuantumShield-Core – ACVP-tested ML-KEM/ML-DSA in C99`

**Body:**
Hi HN,

I built QuantumShield-Core (Apache-2.0), a zero-dependency ISO C99 post-quantum cryptography engine with VSS bindings, a small CLI (`tools/qshield.py`), and a localhost HTTP/JSON sidecar bridge:
https://github.com/siddharth-1118/QuantumShield-Core

**What is implemented:**
- FIPS 202 (SHA3-256/512, SHAKE128/256, HMAC-SHA3-256)
- FIPS 203 ML-KEM-512/768/1024 (barrett reciprocal compression instead of `/ q`, branchless FO rejection mask)
- FIPS 204 ML-DSA-44/65/87
- FIPS 205 SLH-DSA (SHAKE/SHA2-128s/f)
- RFC 9106 Argon2id + RFC 5869 HKDF-SHA3-256
- Opt-in X25519 + ML-KEM-768 hybrid combiner (32B and 64B)
- Custom QSHD v1 chunked AEAD container (`SHAKE256-CTR + HMAC-SHA3-256`)

**What is NOT / limitations:**
- **Not FIPS certified** and **not third-party audited**. ACVP KAT tests pass 300/300 for ML-KEM & ML-DSA, but that is not certification.
- The AEAD (`SHAKE256-CTR + HMAC-SHA3-256`) and `vss_pqsig_*` legacy signature are custom constructions; use ML-DSA-65 / SLH-DSA for standard signatures.
- `packages/pqc_pure.vss` (pure-VSS KEM-only reference) is NOT constant-time.
- `liboqs` interop is not yet run in CI.

**Benchmarks (Windows x64, `gcc -O2`, pure C99, via Python `ctypes`):**
- ML-KEM-768: 8,086.8 keygen / 7,459.8 encaps / 6,410.7 decaps ops/s
- ML-DSA-65: 2,486.5 keygen / 1,143.0 sign / 2,854.2 verify ops/s
- PQ-AEAD 1 KB: 28,978.0 ops/s

Looking for honest code review — especially on constant-time gaps, memory wiping, and our chunked AEAD format.

---

## 4. Reddit Posts

### `r/crypto`
**Title:** `QuantumShield-Core v1.0.2: Zero-dependency ISO C99 ML-KEM / ML-DSA / SLH-DSA (ACVP 300/300, seeking review)`
**Body:**
Sharing QuantumShield-Core (Apache-2.0), a pure ISO C99 PQC library implementing FIPS 202, FIPS 203 (ML-KEM-512/768/1024), FIPS 204 (ML-DSA-44/65/87), FIPS 205 (SLH-DSA), RFC 9106 (Argon2id), RFC 5869 (HKDF-SHA3-256), and an opt-in X25519+ML-KEM-768 hybrid combiner.

- Repo: https://github.com/siddharth-1118/QuantumShield-Core
- Threat model: `THREAT_MODEL.md` (HNDL, CCA2, stream truncation/reordering, nonce reuse, residual secret wiping, CT Barrett compression)
- ACVP KAT: 300/300 passing (ML-KEM keyGen 75, encapDecap 105, ML-DSA keyGen 75, sigVer external pure 45)
- Disclaimer: **Not FIPS certified, not third-party audited.** Custom QSHD v1 AEAD is SHAKE256-CTR + HMAC-SHA3-256; pure-VSS KEM module is explicitly non-CT.

Would genuinely appreciate critique on constant-time pitfalls, API ergonomics, and our `QSHD v1` container spec.

### `r/programming`
**Title:** `QuantumShield-Core v1.0.2 – Zero-dependency ISO C99 post-quantum crypto library (ML-KEM, ML-DSA, SLH-DSA)`
**Body:**
I put together a small, dependency-free ISO C99 PQC engine with Windows + Linux release binaries, a Python CLI (`tools/qshield.py`), and an optional localhost HTTP/JSON sidecar bridge: https://github.com/siddharth-1118/QuantumShield-Core

Includes ML-KEM-512/768/1024, ML-DSA-44/65/87, SLH-DSA, Argon2id, HKDF-SHA3-256, hybrid X25519+ML-KEM-768, and chunked AEAD. Passes 300/300 NIST ACVP vectors for ML-KEM & ML-DSA, ASan/UBSan in CI, and a 60s fuzz smoke test.

Disclaimer: Not FIPS certified and not formally audited yet — feedback and PRs welcome.

---

## 5. GitHub Discussion Announcement

**Title:** `QuantumShield-Core v1.0.2 Released`
**Body:**
QuantumShield-Core **v1.0.2** is now live (superseding `v1.0.0` and `v1.0.1`).

**Highlights:**
- Both **Windows** (`vss_pqc.dll`, `c_pqc_tests.exe`) and **Linux** (`libvss_pqc.so`, `c_pqc_tests`) binaries attached, plus `SHA256SUMS.txt` and `sbom.cdx.json`.
- Restored public `API.md`, `THREAT_MODEL.md`, `BENCHMARKS.md`, and `TEST_REPORT.md` — now documenting **SLH-DSA (FIPS 205)** and **Argon2id (RFC 9106)**.
- Upgraded README with self-hosted SVG animations, architecture flow diagram, and CLI demo GIF.

**Download:** https://github.com/siddharth-1118/QuantumShield-Core/releases/tag/v1.0.2  
**Looking for:** Cryptographic auditors, `liboqs` interop testing, and constant-time analysis contributors. Note: ACVP KAT tested (`300/300`), NOT FIPS certified or third-party audited.
