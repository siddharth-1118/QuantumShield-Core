@echo off
setlocal
set SRCS=src\pqc.c src\pqc_mldsa.c src\pqc_slhdsa.c src\argon2id.c
gcc -std=c99 -O2 -Wall -Wextra -Werror -shared -Iinclude %SRCS% -lm -o vss_pqc.dll
if errorlevel 1 exit /b 1
gcc -std=c99 -O2 -Wall -Wextra -Werror -Iinclude ..\tests\c_pqc_tests.c %SRCS% -lm -o c_pqc_tests.exe
if errorlevel 1 exit /b 1
gcc -std=c99 -O2 -Wall -Wextra -Werror -Iinclude ..\tests\c_quantumshield_tests.c %SRCS% -lm -o c_quantumshield_tests.exe
if errorlevel 1 exit /b 1
gcc -std=c99 -O2 -Wall -Wextra -Werror -Iinclude ..\tests\c_argon2id_test.c %SRCS% -lm -o c_argon2id_test.exe
if errorlevel 1 exit /b 1
c_pqc_tests.exe
if errorlevel 1 exit /b 1
c_quantumshield_tests.exe
if errorlevel 1 exit /b 1
c_argon2id_test.exe
