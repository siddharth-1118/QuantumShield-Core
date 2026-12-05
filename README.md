<p align="center">
  <img src="assets/quantumshield-banner.svg" alt="QuantumShield Core Animated Banner" width="100%" />
</p>

<h1 align="center">QuantumShield Core</h1>

<p align="center">
  <a href="https://github.com/siddharth-1118/vss-language"><img src="https://img.shields.io/badge/Language-VSS-8B5CF6?style=for-the-badge" alt="Built with VSS Language" /></a>
  <img src="https://img.shields.io/badge/PQC-FIPS%20202%20%26%20203%20ML--KEM--768-00F5D4?style=for-the-badge" alt="FIPS 202 and 203 ML-KEM-768" />
  <img src="https://img.shields.io/badge/Security-Zero%20RSA%20%2F%20ECC-10B981?style=for-the-badge" alt="Zero RSA or ECC" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-3B82F6?style=for-the-badge" alt="MIT License" /></a>
</p>

<p align="center">
  <strong>Zero-Dependency Post-Quantum Cryptography (PQC) Engine — Written in VSS &amp; ISO C99</strong><br/>
  Replace vulnerable RSA &amp; ECC with NIST-standardized quantum-resistant cryptography.
</p>

---

## Architecture Animation: VSS Language + QuantumShield Core

<p align="center">
  <img src="assets/vss-pqc-flow.svg" alt="VSS Language and QuantumShield Core Animated Pipeline" width="100%" />
</p>

## About the VSS Language

**QuantumShield Core** is powered by **[VSS](https://github.com/siddharth-1118/vss-language)** — a modern, human-readable programming language built on a fast, zero-dependency ISO C99 bytecode VM with native concurrency, FFI, and post-quantum security built in.

Unlike traditional languages that wrap third-party OpenSSL bindings for cryptography, **the core FIPS 202 and FIPS 203 ML-KEM-768 mathematics are implemented directly in VSS itself** (`packages/pqc_pure.vss`) and verified byte-for-byte against our portable ISO C99 engine (`c_core/src/pqc.c`):

```vss
grab pqc_pure
grab pqc

note Generate ML-KEM-768 keys and encapsulate in pure VSS
make kp becomes pqc_pure.kem_keygen()
make enc becomes pqc_pure.kem_encaps(kp.public_key)

note Byte-for-byte interoperable with the C99 engine
make shared becomes pqc.kem_decaps(enc.ciphertext, kp.secret_key)
when shared not_same_as enc.shared_secret
    say "Mismatch!"
finish
```

---

## Cryptographic Primitives (No RSA / No ECC)

- **NIST FIPS 202:** Keccak-f[1600], SHA3-256, SHA3-512, SHAKE128, SHAKE256, HMAC-SHA3-256
- **NIST FIPS 203 (ML-KEM-768 / Kyber-768):** Quantum-resistant Key Encapsulation Mechanism ($n=256, q=3329, k=3$ NTT + Fujisaki-Okamoto implicit rejection)
- **Stateless Hash-Based PQ Signatures:** FORS + WOTS+ Hypertree over SHAKE256
- **Post-Quantum Authenticated Encryption (AEAD):** SHAKE256-CTR + constant-time HMAC-SHA3-256
- **OS CSPRNG:** `RtlGenRandom` on Windows, `/dev/urandom` on POSIX

---

## Repository Layout

- `assets/` — Animated SVG banners & architecture diagrams (`quantumshield-banner.svg`, `vss-pqc-flow.svg`).
- `packages/pqc_pure.vss` — Core FIPS 202 + FIPS 203 ML-KEM-768 math written directly in VSS (verified byte-for-byte against NIST vectors & C99).
- `packages/pqc.vss` & `packages/crypto.vss` — High-level VSS cryptography & PQC bindings.
- `c_core/` — Zero-dependency ISO C99 engine (`include/pqc.h`, `src/pqc.c`) with `build.bat` (Windows DLL) and `Makefile` (Linux/macOS `.so`).
- `bridge/` — Local HTTP/JSON microservice (`pqc_service.vss`) for language-agnostic integration (`GET /health`, `POST /kem/keygen`, `POST /kem/encaps`, `POST /kem/decaps`, `POST /sign/keygen`, `POST /sign`, `POST /verify`, `POST /encrypt`, `POST /decrypt`).
- `tests/` — C99 unit tests (`c_pqc_tests.c`), Pure-VSS NIST + C99 interop tests (`pqc_pure_test.vss`), PQC suite (`pqc_test.vss`), and Python `ctypes` + HTTP bridge integration test (`test_external_pqc.py`).

---

## Quick Start

### 1. Build & Test the C99 Core (`vss_pqc.dll` / `libvss_pqc.so`)

**Windows (GCC):**
```bat
cd c_core
build.bat
```

**Linux / macOS:**
```sh
cd c_core
make test
```

### 2. Run Pure-VSS PQC Math & Interop Tests (with VSS runtime)
Requires the VSS runtime ([siddharth-1118/vss-language](https://github.com/siddharth-1118/vss-language)):
```sh
vss run tests/pqc_pure_test.vss
vss run tests/pqc_test.vss
```

### 3. Connect Any External App via HTTP Bridge
Requires the VSS runtime ([siddharth-1118/vss-language](https://github.com/siddharth-1118/vss-language)):
```sh
vss run bridge/pqc_service.vss
```
See [bridge/README.md](bridge/README.md) for endpoint payloads and examples.

---

## Security & Audit Status

QuantumShield Core is verified against NIST FIPS 202 test vectors, ML-KEM-768 roundtrip/tamper-rejection tests, and byte-for-byte Pure-VSS <-> C99 interoperability tests. However, it has **not yet undergone a formal third-party cryptographic or side-channel audit**. See [SECURITY.md](SECURITY.md) for full details and vulnerability reporting.

## License

Licensed under the [MIT License](LICENSE).
