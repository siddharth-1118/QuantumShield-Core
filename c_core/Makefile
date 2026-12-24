CC = gcc
CFLAGS = -std=c99 -O2 -Wall -Wextra -Werror -Iinclude
SRCS = src/pqc.c src/pqc_mldsa.c src/pqc_slhdsa.c src/argon2id.c
HDRS = include/pqc.h include/argon2id.h

all: libvss_pqc.so c_pqc_tests c_quantumshield_tests c_argon2id_test c_concurrency_bounds_test

libvss_pqc.so: src/pqc.c src/pqc_mldsa.c include/pqc.h
	$(CC) $(CFLAGS) -DVSS_PQC_SHARED -fPIC -shared src/pqc.c src/pqc_mldsa.c -o libvss_pqc.so

c_pqc_tests: ../tests/c_pqc_tests.c src/pqc.c src/pqc_mldsa.c include/pqc.h
	$(CC) $(CFLAGS) ../tests/c_pqc_tests.c src/pqc.c src/pqc_mldsa.c -o c_pqc_tests

c_quantumshield_tests: ../tests/c_quantumshield_tests.c $(SRCS) $(HDRS)
	$(CC) $(CFLAGS) ../tests/c_quantumshield_tests.c $(SRCS) -lm -o c_quantumshield_tests

c_argon2id_test: ../tests/c_argon2id_test.c $(SRCS) $(HDRS)
	$(CC) $(CFLAGS) ../tests/c_argon2id_test.c $(SRCS) -lm -o c_argon2id_test

c_concurrency_bounds_test: ../tests/c_concurrency_bounds_test.c $(SRCS) $(HDRS)
	$(CC) $(CFLAGS) ../tests/c_concurrency_bounds_test.c $(SRCS) -lm -lpthread -o c_concurrency_bounds_test

test: c_pqc_tests c_quantumshield_tests c_argon2id_test c_concurrency_bounds_test
	./c_pqc_tests
	./c_quantumshield_tests
	./c_argon2id_test
	./c_concurrency_bounds_test

clean:
	rm -f libvss_pqc.so c_pqc_tests c_quantumshield_tests c_argon2id_test c_concurrency_bounds_test *.o
