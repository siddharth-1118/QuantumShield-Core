# QuantumShield-Core Test & Audit Report

**Date:** 2026-12-24  
**Environment:** Windows x64, `gcc.exe (tdm64-1) 10.3.0`, `Python 3.13.9` (`E:\anaconda3\python.exe`), `VSS runtime` (`E:\projects\vss-language\vss\vss.exe`).

---

## 1. Executed Test Results

### A. C99 Core Build & Unit / Negative / Security Tests
Command:
```bat
cd c_core
gcc -std=c99 -O2 -Wall -Wextra -Werror -DVSS_PQC_SHARED -shared -Iinclude src\pqc.c src\pqc_mldsa.c -o vss_pqc.dll
gcc -std=c99 -O2 -Wall -Wextra -Werror -Iinclude ..\tests\c_pqc_tests.c src\pqc.c src\pqc_mldsa.c -o c_pqc_tests.exe
c_pqc_tests.exe
```
Result: **PASS** (0 warnings, 0 errors)
```text
PASS: FIPS 202 SHA3-256("") vector & CT hex_decode validation
PASS: vss_secure_wipe zeroizes secret buffer
PASS: HKDF-SHA3-256 extract/expand & domain separation
PASS: FIPS 203 ML-KEM-512/768/1024 encaps/decaps & implicit rejection
PASS: Hybrid X25519 + ML-KEM-768 KEM (32B & 64B SS)
PASS: FIPS 204 ML-DSA-65 sign/verify & tamper rejection
PASS: Legacy FORS+WOTS+ PQ-Sig sign/verify & tamper rejection
PASS: PQ-AEAD, QSHD v1 streaming chunked AEAD, & nonce reuse detection
ALL C PQC TESTS PASSED!
```

### B. Official NIST ACVP Known-Answer Tests (FIPS 203 & FIPS 204)
Command:
```bat
python tests\test_acvp_kat.py
```
Dataset: `E:\projects\vss-language\scratch\acvp\`  
Result: **PASS** (`300 passed, 0 failed`)
```text
PASS: ML-KEM keyGen (FIPS 203) -> 75 passed, 0 failed
PASS: ML-KEM encapDecap (FIPS 203) -> 105 passed, 0 failed
PASS: ML-DSA keyGen (FIPS 204) -> 75 passed, 0 failed
PASS: ML-DSA sigVer external pure (FIPS 204) -> 45 passed, 0 failed
TOTAL ACVP KAT: 300 passed, 0 failed
```

### C. VSS Runtime & Pure-VSS Interop Tests
Commands:
```bat
E:\projects\vss-language\vss\vss.exe run tests\pqc_test.vss
E:\projects\vss-language\vss\vss.exe run tests\pqc_pure_test.vss
```
Result: **PASS** (`exit=0`)
```text
PASS: Post-Quantum Cryptography (ML-KEM-768, PQ-Sig, SHA3, PQ-AEAD) verified!
PASS: Pure-VSS SHA3-256 matches NIST vector and C implementation
PASS: Pure-VSS ML-KEM-768 keygen/encaps/decaps roundtrip
PASS: Pure-VSS <-> C99 ML-KEM-768 byte-for-byte interop verified in 721.234 ms!
```

### D. External Python `ctypes` & HTTP/JSON Bridge Tests
Command:
```bat
python tests\test_external_pqc.py
```
Result: **PASS** (`exit=0`)
```text
PASS: External Python ctypes <-> vss_pqc.dll (ML-KEM-768)
PASS: External Python HTTP/JSON <-> pqc_service.vss (ML-KEM-768 + PQ-Sig + PQ-AEAD)
```

HTTP Bridge Negative / Auth / CORS Verification (`api_key=secret-token-123`):
```text
[VSS_PQC_BRIDGE] Listening on http://127.0.0.1:18443 (max_requests=5)
PASS: GET /health -> 200
PASS: OPTIONS /encrypt -> 204 + CORS
PASS: POST /kem/keygen (no key) -> 401
PASS: POST /encrypt (bad hex) -> 400
PASS: POST /nope -> 404
[VSS_PQC_BRIDGE] Stopped cleanly after 5 requests.
```

### E. Fuzzing Smoke Test (60s)
Command:
```bat
python tests\fuzz_smoke.py --seconds 60
```
Result: **PASS**
```text
PASS: Fuzz smoke test completed 27852 iterations across hex_decode, mlkem768_decaps, pqsig_verify in 60.0s with 0 crashes.
```

### F. Benchmarks
See [BENCHMARKS.md](BENCHMARKS.md) for the full table (`ML-KEM-768 keygen`: `8086.8 ops/s`, `encaps`: `7459.8 ops/s`, `decaps`: `6410.7 ops/s`, `ML-DSA-65 sign`: `1143.0 ops/s`, `verify`: `2854.2 ops/s`, `PQ-AEAD 1 KB`: `28978.0 ops/s`, `1 MB`: `39.8 ops/s`).

---

## 2. Not Run / Environment Limitations (Explicitly Disclosed)

| Check | Status | Reason & How to Run |
|---|---|---|
| AddressSanitizer + UBSan | **SKIPPED (local Windows)** | TDM-GCC 10.3.0 on Windows does not ship `-lasan` / `-lubsan` (`cannot find -lasan`, `cannot find -lubsan`). Configured in `.github/workflows/ci.yml` on `ubuntu-latest`. On Linux: `gcc -std=c99 -O1 -g -fsanitize=address,undefined -Iinclude ../tests/c_pqc_tests.c src/pqc.c src/pqc_mldsa.c -o c_pqc_tests_asan && ./c_pqc_tests_asan`. |
| Linux `libvss_pqc.so` build | **SKIPPED (local Windows)** | WSL cold boot timed out in this shell session. `c_core/build.sh` and `c_core/Makefile` are updated for Linux/macOS and configured in `.github/workflows/ci.yml`. |
| `liboqs` interop test | **SKIPPED** | `liboqs` is not installed on this machine. Install via `https://github.com/open-quantum-safe/liboqs` (`cmake -S . -B build && cmake --build build`) to cross-check `ML-KEM-768` and `ML-DSA-65`. |
| Formal 3rd-party crypto / hardware side-channel audit | **NOT PERFORMED** | Outside automated tooling scope; documented in `SECURITY.md`. |

---

## 3. Task Summary Table

| # | Task | Implemented? | Test File | Test Result |
|---:|---|---|---|---|
| 1 | `POST /encrypt` & `/decrypt` in `pqc_service.vss` | Yes | `tests/test_external_pqc.py` | PASS |
| 2 | Fix stale paths in `tests/test_external_pqc.py` | Yes | `tests/test_external_pqc.py` | PASS |
| 3 | Linux build (`Makefile` + `build.sh`) | Yes | `.github/workflows/ci.yml` | SKIPPED locally (Windows) |
| 4 | `vss_secure_wipe()` + zeroization across C core | Yes | `tests/c_pqc_tests.c` | PASS |
| 5 | Constant-time fixes (mask, Barrett div, CT hex) + doc `pqc_pure.vss` | Yes | `tests/c_pqc_tests.c`, `SECURITY.md` | PASS |
| 6 | `vss_hkdf_sha3_256()` KDF with domain separation | Yes | `tests/c_pqc_tests.c` | PASS |
| 7 | Opt-in Hybrid KEM (`X25519 + ML-KEM-768`, 32B & 64B) | Yes | `tests/c_pqc_tests.c` | PASS |
| 8 | FIPS 204 `ML-DSA-65` + ACVP KAT vectors | Yes | `tests/c_pqc_tests.c`, `tests/test_acvp_kat.py` | PASS (300/300) |
| 9 | `ML-KEM-512` and `ML-KEM-1024` parameter sets | Yes | `tests/c_pqc_tests.c`, `tests/test_acvp_kat.py` | PASS |
| 10 | `QSHD v1` container header + chunked streaming AEAD + nonce cache | Yes | `tests/c_pqc_tests.c` | PASS |
| 11 | Document Pure-VSS as KEM-only by design | Yes | `README.md`, `SECURITY.md` | PASS |
| 12 | Harden `pqc_service.vss` (limits, hex validation, CORS, `X-API-Key`) | Yes | HTTP negative/auth script | PASS |
| 13 | `/encrypt` & `/decrypt` HTTP integration tests | Yes | `tests/test_external_pqc.py` | PASS |
| 14 | Docs (`README.md`, `SECURITY.md`, `THREAT_MODEL.md`, `API.md`, `BENCHMARKS.md`) | Yes | N/A (docs) | Done |
| 15 | Benchmarks (`1 KB` / `1 MB` + KEM/DSA ops/sec) | Yes | `tests/benchmark.py` | PASS |
| 16 | CI workflow (`.github/workflows/ci.yml`) | Yes | `.github/workflows/ci.yml` | Configured |
