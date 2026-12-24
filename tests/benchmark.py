# SPDX-License-Identifier: Apache-2.0
"""Performance benchmark for QuantumShield-Core C99 library (ops/sec)."""
import ctypes
import os
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DLL_NAME = "vss_pqc.dll" if os.name == "nt" else "libvss_pqc.so"
DLL_PATH = os.path.join(ROOT, "c_core", DLL_NAME)


def bench(name, fn, iters):
    t0 = time.perf_counter()
    for _ in range(iters):
        fn()
    dt = time.perf_counter() - t0
    ops = iters / dt if dt > 0 else 0.0
    ms = (dt / iters) * 1000.0
    print(f"| {name:<28} | {iters:>6} | {dt*1000:>8.1f} ms | {ms:>7.3f} ms/op | {ops:>10.1f} ops/s |")
    return ops, ms


def main():
    dll = ctypes.CDLL(DLL_PATH)

    pk = ctypes.create_string_buffer(1184)
    sk = ctypes.create_string_buffer(2400)
    ct = ctypes.create_string_buffer(1088)
    ss = ctypes.create_string_buffer(32)
    dll.vss_mlkem768_keygen(pk, sk)
    dll.vss_mlkem768_encaps(ct, ss, pk)

    dpk = ctypes.create_string_buffer(1952)
    dsk = ctypes.create_string_buffer(4032)
    dsig = ctypes.create_string_buffer(3309)
    dsig_len = ctypes.c_size_t(0)
    msg = b"QuantumShield benchmark payload v1"
    dll.vss_mldsa65_keygen(dpk, dsk)
    dll.vss_mldsa65_sign(dsig, ctypes.byref(dsig_len), msg, len(msg), dsk)

    key = os.urandom(32)
    nonce = os.urandom(24)
    tag = ctypes.create_string_buffer(32)
    pt_1k = os.urandom(1024)
    ct_1k = ctypes.create_string_buffer(1024)
    pt_1m = os.urandom(1024 * 1024)
    ct_1m = ctypes.create_string_buffer(1024 * 1024)

    print("| Operation                    |  Iters |       Total |         Lat. |       Throughput |")
    print("|------------------------------|-------:|------------:|-------------:|-----------------:|")
    bench("ML-KEM-768 keygen", lambda: dll.vss_mlkem768_keygen(pk, sk), 500)
    bench("ML-KEM-768 encaps", lambda: dll.vss_mlkem768_encaps(ct, ss, pk), 500)
    bench("ML-KEM-768 decaps", lambda: dll.vss_mlkem768_decaps(ss, ct, sk), 500)
    bench("ML-DSA-65 keygen", lambda: dll.vss_mldsa65_keygen(dpk, dsk), 100)
    bench("ML-DSA-65 sign", lambda: dll.vss_mldsa65_sign(dsig, ctypes.byref(dsig_len), msg, len(msg), dsk), 50)
    bench("ML-DSA-65 verify", lambda: dll.vss_mldsa65_verify(dsig, dsig_len.value, msg, len(msg), dpk), 100)
    bench("PQ-AEAD encrypt (1 KB)", lambda: dll.vss_pqaead_encrypt(key, nonce, pt_1k, len(pt_1k), b"aad", 3, ct_1k, tag), 1000)
    bench("PQ-AEAD encrypt (1 MB)", lambda: dll.vss_pqaead_encrypt(key, nonce, pt_1m, len(pt_1m), b"aad", 3, ct_1m, tag), 20)


if __name__ == "__main__":
    main()
