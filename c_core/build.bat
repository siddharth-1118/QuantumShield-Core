@echo off
setlocal
gcc -std=c99 -O2 -Wall -Wextra -Werror -DVSS_PQC_SHARED -shared -Iinclude src\pqc.c src\pqc_mldsa.c -o vss_pqc.dll
if errorlevel 1 exit /b 1
gcc -std=c99 -O2 -Wall -Wextra -Werror -Iinclude ..\tests\c_pqc_tests.c src\pqc.c src\pqc_mldsa.c -o c_pqc_tests.exe
if errorlevel 1 exit /b 1
c_pqc_tests.exe
if errorlevel 1 exit /b 1
c_quantumshield_tests.exe
if errorlevel 1 exit /b 1
c_argon2id_test.exe
