#!/usr/bin/env bash
set -euo pipefail

CC="${CC:-gcc}"
CFLAGS="-std=c99 -O2 -Wall -Wextra -Werror -Iinclude"

echo "[build.sh] Building libvss_pqc.so ..."
"$CC" $CFLAGS -DVSS_PQC_SHARED -fPIC -shared src/pqc.c src/pqc_mldsa.c -o libvss_pqc.so

echo "[build.sh] Building c_pqc_tests ..."
"$CC" $CFLAGS ../tests/c_pqc_tests.c src/pqc.c src/pqc_mldsa.c -o c_pqc_tests

echo "[build.sh] Running c_pqc_tests ..."
./c_pqc_tests
