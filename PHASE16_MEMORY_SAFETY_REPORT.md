# Phase 16 — Runtime Memory Safety Report

Covers Phase 15 findings `SRC-01` through `SRC-08`.

## Fixes Implemented

1. **`SRC-01` (`vss/src/builtins.c`, `mock_db_execute`)**: Replaced unbounded `sprintf(val_buf, ...)` and `char val_buf[...]` assumptions with bounded `char val_buf[256]`, `char num_buf[32]`, and `snprintf` truncation.
2. **`SRC-02` (`vss/src/builtins.c`, `mock_load_state`)**: Eliminated invalid pointer cast `(VSS_Env*)db_state.as.map` passed to `vss_env_define_const`; replaced with direct `VSS_ValMapEntry` initialization.
3. **`SRC-03` (`vss/src/builtins.c`, `vss_db_register` / `vss_db_lookup` / `builtin_db_open` / `builtin_db_close`)**:
   - **Pre-fix Reproduction:** Running `set db item 2 becomes 3735928559` followed by `database.close(db)` in the unmodified tree crashed with `Segmentation fault (core dumped)` (exit code 139).
   - **Fix:** Replaced raw `VssDatabase *` pointer storage inside `db_handle` with an opaque index + generation handle table (`g_db_table[256]`, `g_db_gen[256]`).
   - **Verification:** Re-running `/tmp/repro_src03.vss` exited cleanly (`0`) and printed `SRC-03 handled cleanly: no`.
4. **`SRC-04` (`vss/src/builtins.c`)**: Added `ftell(f) < 0` validation before `malloc`/`fread` in `mock_db_execute`, `mock_db_query`, `mock_load_state`, and `builtin_read`.
5. **`SRC-05` (`vss/src/value.c`, `vss/src/builtins.c`)**: Added `NULL` checks after allocations in `vss_value_new_buffer` and cryptographic builtin hex/ciphertext/signature allocations.
6. **`SRC-06` (`vss/src/vm.c`, `vss/src/json.c`, `vss/src/builtins.c`)**: Added `isfinite()` and `[-9007199254740991.0, 9007199254740991.0]` range guards before `(long long)` casts in `OP_GET_ITEM`, `OP_SET_ITEM`, `OP_REAR`, `OP_PORTION`, `serialize_value_helper`, `bind_sqlite_params`, `__secret_new`, and `__secret_random`. Verified with `__math_sqrt(-1)` (`NaN`) indexing in `/tmp/repro_src06.vss` (caught cleanly at runtime).
7. **`SRC-07` (`vss/src/json.c`, `vss/src/value.c`)**: Added `VSS_JSON_MAX_DEPTH` (`256`) to `parse_json_value` and `serialize_value_helper`, and `max_depth = 256` to `vss_value_same_as_depth`. Verified with 400-deep nested JSON array in `/tmp/repro_src07.vss` (rejected cleanly).
8. **`SRC-08` (`vss/src/builtins.c`)**: Validated `db_state.type == VSS_VAL_MAP` and `tables_map != NULL` before accessing database tables.

## Verification

- Built with `gcc -std=c99 -O2 -Wall -Wextra -Werror` (0 warnings, 0 errors).
- `tests/c_memory_tests.c` passed under `-fsanitize=address,undefined`.
- `tests/portion_and_rear_test.vss` and `tests/comprehension_membership_test.vss` passed.
