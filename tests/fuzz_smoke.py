# SPDX-License-Identifier: Apache-2.0
"""60-second (configurable) fuzzing smoke test for QuantumShield-Core C99 library."""
import argparse
import ctypes
import os
import random
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DLL_NAME = "vss_pqc.dll" if os.name == "nt" else "libvss_pqc.so"
DLL_PATH = os.path.join(ROOT, "c_core", DLL_NAME)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", "--duration", dest="seconds", type=float, default=60.0)
    args = parser.parse_args()

    dll = ctypes.CDLL(DLL_PATH)
    dll.vss_hex_decode.argtypes = [ctypes.c_char_p, ctypes.c_void_p, ctypes.c_size_t]
    dll.vss_hex_decode.restype = ctypes.c_bool
    dll.vss_mlkem768_keygen.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    dll.vss_mlkem768_keygen.restype = ctypes.c_bool
    dll.vss_mlkem768_decaps.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
    dll.vss_mlkem768_decaps.restype = ctypes.c_bool
    dll.vss_pqsig_keygen.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    dll.vss_pqsig_keygen.restype = ctypes.c_bool
    dll.vss_pqsig_verify.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]
    dll.vss_pqsig_verify.restype = ctypes.c_bool

    pk = ctypes.create_string_buffer(1184)
    sk = ctypes.create_string_buffer(2400)
    ss = ctypes.create_string_buffer(32)
    assert dll.vss_mlkem768_keygen(pk, sk)

    spk = ctypes.create_string_buffer(64)
    ssk = ctypes.create_string_buffer(64)
    assert dll.vss_pqsig_keygen(spk, ssk)

    rng = random.Random(20261224)
    alphabet = b"0123456789abcdefABCDEFxyzXYZ!@# \t\r\n"
    out_buf = ctypes.create_string_buffer(128)
    iters = 0
    deadline = time.monotonic() + args.seconds
    t0 = time.monotonic()
    while time.monotonic() < deadline:
        # 1. Fuzz vss_hex_decode
        n = rng.randint(0, 128)
        s = bytes(rng.choice(alphabet) for _ in range(n))
        dll.vss_hex_decode(s, out_buf, rng.randint(0, 64))

        # 2. Fuzz vss_mlkem768_decaps (random ciphertext)
        ct = os.urandom(1088)
        dll.vss_mlkem768_decaps(ss, ct, sk)

        # 3. Fuzz vss_pqsig_verify (random signature & message)
        sig = os.urandom(3488)
        mlen = rng.randint(0, 256)
        msg = os.urandom(mlen)
        assert not dll.vss_pqsig_verify(sig, msg, mlen, spk)

        iters += 1

    dt = time.monotonic() - t0
    print(f"PASS: Fuzz smoke test completed {iters} iterations across hex_decode, mlkem768_decaps, pqsig_verify in {dt:.1f}s with 0 crashes.")


if __name__ == "__main__":
    main()
