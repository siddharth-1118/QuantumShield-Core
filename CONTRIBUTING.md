# Contributing to QuantumShield-Core

Thank you for contributing! All contributions are licensed under the **Apache License, Version 2.0**.

## Ground Rules
1. Maintain **ISO C99** compatibility (`-std=c99 -Wall -Wextra -Werror`) with zero runtime third-party crypto dependencies.
2. Keep existing public C APIs backward compatible; never rename or break existing function signatures.
3. All code touching secret keys, nonces, or decapsulation outputs must avoid secret-dependent branches/divisions and wipe buffers with `vss_secure_wipe()`.
4. Never commit private keys, API keys, `.pem`, `.key`, `.env`, or build artifacts.
5. Run all relevant tests before opening a PR:
   - Windows: `cd c_core && build.bat`
   - Linux/macOS: `cd c_core && bash build.sh`
   - Python: `python tests/test_acvp_kat.py && python tests/test_external_pqc.py`

## Pull Request Process
1. Fork the repository and create a feature branch.
2. Add or update unit/negative tests for any behavior change.
3. Open a Pull Request using `.github/PULL_REQUEST_TEMPLATE.md` and wait for CI to pass.
