# QuantumShield Core

**QuantumShield Core** is a zero-dependency Post-Quantum Cryptography (PQC) suite designed to replace vulnerable RSA and ECC primitives with quantum-resistant algorithms. It provides both **pure-VSS** cryptographic math (`packages/pqc_pure.vss`) and a **portable ISO C99 shared library / HTTP bridge** so any external application (Python, Node.js, Go, Rust, C/C++, Java) can adopt post-quantum security immediately.

## Cryptographic Primitives (No RSA / No ECC)

- **NIST FIPS 202:** Keccak-f[1600], SHA3-256, SHA3-512, SHAKE128, SHAKE256, HMAC-SHA3-256
- **NIST FIPS 203 (ML-KEM-768 / Kyber-768):** Quantum-resistant Key Encapsulation Mechanism ($n=256, q=3329, k=3$ NTT + Fujisaki-Okamoto implicit rejection)
- **Stateless Hash-Based PQ Signatures:** FORS + WOTS+ Hypertree over SHAKE256
- **Post-Quantum Authenticated Encryption (AEAD):** SHAKE256-CTR + constant-time HMAC-SHA3-256
- **OS CSPRNG:** `RtlGenRandom` on Windows, `/dev/urandom` on POSIX

## Repository Layout

- `packages/pqc_pure.vss` — Core FIPS 202 + FIPS 203 ML-KEM-768 math written directly in VSS (verified byte-for-byte against NIST vectors & C99).
- `packages/pqc.vss` & `packages/crypto.vss` — High-level VSS cryptography & PQC bindings.
- `c_core/` — Zero-dependency ISO C99 engine (`include/pqc.h`, `src/pqc.c`) with `build.bat` (Windows DLL) and `Makefile` (Linux/macOS `.so`).
- `bridge/` — Local HTTP/JSON microservice (`pqc_service.vss`) for language-agnostic integration (`GET /health`, `POST /kem/keygen`, `POST /kem/encaps`, `POST /kem/decaps`, `POST /sign/keygen`, `POST /sign`, `POST /verify`, `POST /encrypt`, `POST /decrypt`).
- `tests/` — C99 unit tests (`c_pqc_tests.c`), Pure-VSS NIST + C99 interop tests (`pqc_pure_test.vss`), PQC suite (`pqc_test.vss`), and Python `ctypes` + HTTP bridge integration test (`test_external_pqc.py`).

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
```sh
vss run tests/pqc_pure_test.vss
vss run tests/pqc_test.vss
```

### 3. Connect Any External App via HTTP Bridge
```sh
vss run bridge/pqc_service.vss
```
See `bridge/README.md` for endpoint payloads and examples.
