CC = gcc
CFLAGS = -std=c99 -O2 -Wall -Wextra -Werror -Iinclude
CORE_SRCS = src/pqc.c src/pqc_mldsa.c src/pqc_slhdsa.c src/argon2id.c

all: libvss_pqc.so c_pqc_tests

libvss_pqc.so: $(CORE_SRCS) include/pqc.h include/argon2id.h
	$(CC) $(CFLAGS) -DVSS_PQC_SHARED -fPIC -shared $(CORE_SRCS) -o libvss_pqc.so

c_pqc_tests: ../tests/c_pqc_tests.c $(CORE_SRCS) include/pqc.h include/argon2id.h
	$(CC) $(CFLAGS) ../tests/c_pqc_tests.c $(CORE_SRCS) -o c_pqc_tests

test: c_pqc_tests
	./c_pqc_tests

clean:
	rm -f libvss_pqc.so c_pqc_tests *.o
