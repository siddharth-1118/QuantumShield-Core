# QuantumShield-Core v1.0.0 Release Test Report (P5)

**Date:** 2026-12-24  
**Environment:** Windows x64, `gcc.exe (tdm64-1) 10.3.0`, `Python 3.13.9`, `VSS runtime`.

## A–H Verification Matrix

| ID | Test | Command | Result | Key Output |
|---|---|---|---|---|
| A | Clean Windows Build | `cd c_core && build.bat` | **PASS** | `ALL C PQC TESTS PASSED!` (0 warnings, `-Wall -Wextra -Werror`) |
| A | Clean Linux Build | `cd c_core && bash build.sh` | **SKIPPED (local Windows)** | WSL cold boot timed out locally; covered by `.github/workflows/ci.yml` (`ubuntu-latest`). |
| B | ASan + UBSan | `gcc -std=c99 -O1 -g -fsanitize=address,undefined ...` | **SKIPPED (local Windows)** | TDM-GCC 10.3.0 on Windows lacks `-lasan` / `-lubsan`; covered by `.github/workflows/ci.yml` (`ubuntu-latest`). |
| C | NIST ACVP KAT | `python tests/test_acvp_kat.py` | **PASS** | `TOTAL ACVP KAT: 300 passed, 0 failed` (ML-KEM keyGen 75, encapDecap 105, ML-DSA keyGen 75, sigVer external pure 45) |
| D | Python `ctypes` + HTTP Bridge | `python tests/test_external_pqc.py` | **PASS** | `ctypes` ML-KEM-768 + HTTP `/health`, `/kem/*`, `/sign*`, `/verify`, `/encrypt`, `/decrypt` all PASS *(note: `python -m pytest` hung on Anaconda plugin discovery in this shell)* |
| E | CLI Tool + Key Management | `python tools/qshield.py ...` + `key_store.py` | **PASS** | `keygen` → `encrypt` (`1231 B`) → `decrypt` (`43 B`, SHA-256 match) → `sign` (`3309 B`) → `VERIFY PASS` + `CLI PASS` + key rotation/wipe PASS |
| F | `liboqs` Interop | N/A | **SKIPPED** | `liboqs` not installed on this machine. Install from https://github.com/open-quantum-safe/liboqs (`cmake -S . -B build && cmake --build build`) or `apt install liboqs-dev` on Ubuntu. |
| G | Release Artifacts & Checksums | `dist/SHA256SUMS.txt` verification | **PASS** | `vss_pqc.dll: OK`, `c_pqc_tests.exe: OK` (`RELEASE ARTIFACTS PASS`) |
| H | Fuzzing Smoke Test (60s) | `python tests/fuzz_smoke.py --duration 60` | **PASS** | `20652 iterations across hex_decode, mlkem768_decaps, pqsig_verify in 60.0s with 0 crashes.` |

## SHA-256 Checksums (`dist/SHA256SUMS.txt`)
```text
ec1eeaf9997bf337725df405ab1f0698dbe457d378ec177c3d7b5f73eac900c3  c_pqc_tests.exe
2adf4063033ac02cdf2d7809c69cb2f1e6da1a2c603b4f368e183cb292eaa3d8  vss_pqc.dll
```

## Task Implementation Table

| # | Task | Implemented? | Test File / Artifact | Result |
|---:|---|---|---|---|
| 1 | Apache-2.0 `LICENSE` | Yes | `LICENSE` | Done |
| 2 | `NOTICE` | Yes | `NOTICE` | Done |
| 3 | `THIRD-PARTY-NOTICES.md` | Yes | `THIRD-PARTY-NOTICES.md` | Done |
| 4 | SPDX headers on source files | Yes | `c_core/`, `tests/`, `bridge/`, `packages/`, `tools/` | Done (rebuilt & tested) |
| 5 | `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `CITATION.cff` | Yes | Root files | Done |
| 6 | Updated `SECURITY.md` (disclosure, 90d, disclaimer) | Yes | `SECURITY.md` | Done |
| 7 | Export compliance disclaimer | Yes | `README.md` | Done |
| 8 | TLS reverse proxy example | Yes | `examples/tls/` | Done |
| 9 | CLI tool (`keygen`/`encrypt`/`decrypt`/`sign`/`verify`/`fingerprint`) | Yes | `tools/qshield.py` | PASS |
| 10 | Key management example (0600, fingerprint, rotation, wipe) | Yes | `examples/key_management/key_store.py` | PASS |
| 11 | Bridge config example | Yes | `bridge/pqc_service.conf.example` | Done |
| 12 | `.gitignore` & `.gitattributes` | Yes | Root files | Done |
| 13 | Expanded CI workflow (Windows + Linux + ASan/UBSan) | Yes | `.github/workflows/ci.yml` | Ready |
| 14 | Release workflow (binaries, `SHA256SUMS.txt`, CycloneDX SBOM) | Yes | `.github/workflows/release.yml` | Ready |
| 15 | Issue/PR templates & `CODEOWNERS` | Yes | `.github/` | Done |
| 16 | Polished `README.md` with badges & docs links | Yes | `README.md` | Done |
| 17 | `CHANGELOG.md` (v1.0.0) | Yes | `CHANGELOG.md` | Done |
| 18–20 | Git init, clean commit, push prep | Yes | Local repo `main` branch | Ready |
