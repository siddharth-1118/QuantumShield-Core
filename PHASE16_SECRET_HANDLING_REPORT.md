# Phase 16 — Cryptographic Secret Handling Report

Covers Phase 15 findings `KEM-01`, `DSA-01`, `SLH-01`, `RKM-01`, `SB-01`, `SB-02`, and `SB-03`.

## Fixes Implemented

1. **`KEM-01` & `RKM-01` (`vss/src/builtins.c`)**:
   - Added `vss_secure_zero()` for `sk`, `sk_hex`, `ss`, `ss_hex`, and `rnd` across success, hex-decode error, algorithm failure, and OOM exit paths in `builtin_pqc_kem_keygen`, `builtin_pqc_kem_encaps`, `builtin_pqc_kem_decaps` (also checking `vss_mlkem768_decaps` return value), `builtin_pqc_sign_keygen`, `builtin_pqc_sign`, `builtin_pqc_mlkem_*`, `builtin_pqc_mldsa_*`, `builtin_pqc_slhdsa_*`, and `builtin_pqc_hybrid_*`.
   - Added missing OOM checks on `malloc` results in `builtin_pqc_mldsa_sign`, `builtin_pqc_slhdsa_sign`, `builtin_pqc_hybrid_keygen`, and `builtin_pqc_hybrid_encaps`.
2. **`DSA-01` (`vss/src/pqc_mldsa.c`)**:
   - Zeroized secret polynomial vectors `s1`, `s2`, and `t0` on `mu_in` and `w1_buf` `malloc` OOM exit paths in `vss_mldsa_sign_internal`.
3. **`SLH-01` (`vss/src/pqc_slhdsa.c`)**:
   - Changed `slh_th`, `slh_prf`, `slh_prf_msg`, `slh_h_msg`, `wots_chain`, `wots_gen_pk`, `wots_sign`, `wots_pk_from_sig`, `xmss_node`, `xmss_sign`, `xmss_pk_from_sig`, `fors_node`, `fors_sign`, and `fors_pk_from_sig` from `void` to `bool`.
   - Checked every temporary `malloc`/`calloc`, zeroized temporary secret/hash buffers on failure and completion, and propagated OOM failures up through `vss_slhdsa_keygen`, `vss_slhdsa_sign_internal`, and `vss_slhdsa_verify`.
4. **`SB-01` & `SB-02` (`vss/src/builtins.c`, `packages/quantum_kem.vss`, `packages/quantum.vss`)**:
   - Added `__pqc_mlkem_keygen_secret`, `__pqc_mlkem_encaps_secret`, and `__pqc_mlkem_decaps_secret` builtins that store ML-KEM secret keys and shared secrets directly in `SecretBuffer` (`VSS_ValBuffer` with `is_secret = true`) without ever materializing `VSS_ValString` hex secrets.
   - Exposed `quantum_kem.generate_keypair_secret`, `quantum_kem.encapsulate_secret`, `quantum_kem.decapsulate_secret`, and `quantum.kem_*_secret` wrappers.
   - Note: Legacy hex-string APIs (`quantum_kem.generate_keypair`, `quantum_hybrid`, `quantum_signature`) remain for backward compatibility and are documented as non-`SecretBuffer` APIs.
5. **`SB-03` (`vss/src/builtins.c`)**:
   - Added `hex == NULL` validation in `builtin_secret_from_hex` and `isfinite()` + range validation in `builtin_secret_new` and `builtin_secret_random`.

## Verification

- `tests/secret_memory_test.vss`: PASS (including `SecretBuffer`-native ML-KEM-768 keygen/encaps/decaps and `secret.ct_equal`).
- `scratch/oom_test.c` (`-Wl,--wrap=calloc -Wl,--wrap=malloc`): PASS for Argon2id, ML-DSA-65, and SLH-DSA-SHAKE-128f OOM paths.
- `tests/c_quantumshield_tests.c`, `tests/c_pqc_tests.c`, `tests/c_argon2id_test.c`, and `scratch/fuzz_phase13.c` (5,000 iterations) all passed under `-fsanitize=address,undefined`.
- NIST ACVP vectors (`scratch/run_acvp_phase12.py`): 602/602 PASS, 0 FAIL.
