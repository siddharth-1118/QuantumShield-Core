CC = gcc
CFLAGS = -std=c99 -O2 -Wall -Wextra -Werror -Iinclude

all: libvss_pqc.so c_pqc_tests

libvss_pqc.so: src/pqc.c src/pqc_mldsa.c include/pqc.h
	$(CC) $(CFLAGS) -DVSS_PQC_SHARED -fPIC -shared src/pqc.c src/pqc_mldsa.c -o libvss_pqc.so

c_pqc_tests: ../tests/c_pqc_tests.c src/pqc.c src/pqc_mldsa.c include/pqc.h
	$(CC) $(CFLAGS) ../tests/c_pqc_tests.c src/pqc.c src/pqc_mldsa.c -o c_pqc_tests

test: c_pqc_tests
	./c_pqc_tests

clean:
	rm -f libvss_pqc.so c_pqc_tests *.o
