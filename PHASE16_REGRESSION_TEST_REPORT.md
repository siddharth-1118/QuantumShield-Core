# Phase 16 — Regression Test Report

All Linux/WSL2 tests were run in `/tmp/vss_p16` (WSL2 Ubuntu 22.04, GCC `-std=c99`) after the final Phase 16 code edit. Windows Python differential testing was run on the Windows host (`E:\local forge\.venv\Scripts\python.exe`).

## Test Results

| Suite / Check | Command / Harness | Result | Notes |
| :--- | :--- | :--- | :--- |
| **Strict C99 `-Werror` Build** | `make -j4 CFLAGS="-std=c99 -O2 -Wall -Wextra -Werror -Iinclude"` | **PASS** | All 22 `.c` files compiled with 0 warnings/errors. |
| **Core & PQC VSS Suite (16 tests)** | `./vss/vss run <test>` (CI set + `portion_and_rear_test.vss`, `comprehension_membership_test.vss`) | **16/16 PASS** | Includes `auth_security_test.vss`, `secret_memory_test.vss`, `quantumshield_test.vss`, `pqc_test.vss`, `pqc_pure_test.vss`. |
| **Full `vss test` on Linux** | `./vss/vss test` | **29/40 PASS, 11 FAIL** | 11 failures are Windows/GUI/WebView2/FFI-ABI tests (`browser_app_test.vss`, `ui_test.vss`, `test_webview2_version.vss`, `ffi_abi_test.vss`, etc.) executed in `/tmp/vss_p16` without GUI/DLL targets. |
| **`SRC-03` Forged DB Handle** | `/tmp/repro_src03.vss` | **PASS** | Pre-fix: `SIGSEGV` (exit 139). Post-fix: exit 0 (`SRC-03 handled cleanly: no`). |
| **`SRC-06` NaN Index** | `/tmp/repro_src06.vss` (`__math_sqrt(-1)`) | **PASS** | Caught cleanly at runtime via `attempt/rescue`. |
| **`SRC-07` Deep JSON** | `/tmp/repro_src07.vss` (400 nested `[`) | **PASS** | Rejected cleanly at `VSS_JSON_MAX_DEPTH` (256). |
| **Memory & GC C Tests (ASan+UBSan)** | `tests/c_memory_tests.c` | **PASS** | Closure refcounts, cycle GC, env hash table. |
| **Legacy PQC C Tests (ASan+UBSan)** | `tests/c_pqc_tests.c` | **PASS** | SHA3-256, ML-KEM-768, PQ-Sig, PQ-AEAD. |
| **QuantumShield C99 Tests (ASan+UBSan)** | `tests/c_quantumshield_tests.c` | **PASS** | SHA-2/3, HKDF, X25519, Hybrid, ML-KEM-512/768/1024, ML-DSA-44/65/87, SLH-DSA, 500-iter fuzz. |
| **Argon2id C Tests (ASan+UBSan)** | `tests/c_argon2id_test.c` | **PASS** | RFC 9106 Sec 5.3 vector + PHC + bounds. |
| **Concurrency & Bounds (ASan+UBSan)** | `tests/c_concurrency_bounds_test.c` | **PASS** | 8-thread CSPRNG + Argon2id + bounds. |
| **OOM Allocation-Failure Test** | `scratch/oom_test.c` (`-Wl,--wrap=calloc,malloc`) | **PASS** | Argon2id, ML-DSA-65, SLH-DSA-SHAKE-128f OOM paths handled without crash/leak. |
| **Adversarial Fuzz Harness (ASan+UBSan)** | `scratch/fuzz_phase13.c 5000` | **PASS** | `total_execs=5000 crashes=0 hangs=0`. |
| **NIST ACVP Vectors** | `python3 scratch/run_acvp_phase12.py` against `/tmp/libvss_pqc.so` | **602 PASS, 0 FAIL** | ML-KEM keyGen (75), encapDecap (165); ML-DSA keyGen (75), sigGen (90, 270 skipped preHash/internal), sigVer (45, 135 skipped); SLH-DSA 128s/f keyGen (40, 80 skipped 192/256), sigGen (56, 568 skipped), sigVer (56, 448 skipped). |
| **Argon2id Differential (OpenSSL 4.0.3)** | `scratch/run_argon2_diff.py` (`cryptography 50.0.2`) | **9/9 PASS** | Byte-for-byte match across 0B–450B passwords, 8B–64B salts, m=32KiB–19456KiB, p=1–4. |
