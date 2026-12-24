# Phase 16 — Build & Release Integrity Report

Covers Phase 15 findings `REP-01` and `REP-02`.

## Changes Implemented

1. **`build.sh` (`REP-02`)**: Added `vss/src/argon2id.c`, `vss/src/pqc_mldsa.c`, and `vss/src/pqc_slhdsa.c` to `CORE_SRCS`.
2. **`build.ps1` (`REP-02`)**: Added `vss/src/pqc_mldsa.c` and `vss/src/pqc_slhdsa.c` to `$CoreSrcs` (`vss/src/argon2id.c` was already present).
3. **`SHA256SUMS` (`REP-02`)**: Regenerated SHA-256 digests for all 18 tracked header, C source, and `.vss` package files using `sha256sum` in WSL2 Ubuntu 22.04 after final Phase 16 edits.
4. **Strict Compiler Warning Verification (Linux)**: Built `vss` and `/tmp/libvss_pqc.so` with `gcc -std=c99 -O2 -Wall -Wextra -Werror` with 0 warnings and 0 errors.

## Environment & Blocked Targets

- **`REP-01` (Stale Prebuilt Windows Binaries — `BLOCKED`)**: The Windows host (`e:\projects\vss-language`) has no C compiler (`gcc`, `clang`, `cl`, or `make`) on PATH, so `vss.exe` could not be rebuilt locally. Any pre-existing `vss.exe` on disk remains stale relative to Phase 16 C changes until built in CI (`.github/workflows/vss_ci.yml` `windows-latest` job) or on a MinGW/MSVC host.
- **WASM Build (`build.sh` / `build.ps1` — `NOT TESTED`)**: Emscripten (`emcc`) is not installed on this host, so WASM compilation and `explorer/vss_explorer.wasm` regeneration could not be executed.
- **macOS Build (`NOT TESTED`)**: No macOS host was available.
- **CI Note**: `.github/workflows/vss_ci.yml` runs `c_concurrency_bounds_test.c` on POSIX runners but omits it on the Windows MinGW job.
