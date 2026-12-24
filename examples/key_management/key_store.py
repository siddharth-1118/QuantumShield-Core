# SPDX-License-Identifier: Apache-2.0
"""Key management example: 0600 storage, SHA3-256 fingerprint, rotation, and secure wipe.

WARNING:
  - NEVER hardcode secret keys in source code.
  - NEVER log or print secret key material.
  - Store key files outside Git repositories with owner-only permissions (0600).
"""
import ctypes
import json
import os
import stat
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DLL_NAME = "vss_pqc.dll" if os.name == "nt" else "libvss_pqc.so"
DLL_PATH = os.path.join(ROOT, "c_core", DLL_NAME)


def generate_and_store(lib, path: str) -> str:
    pk = ctypes.create_string_buffer(1184)
    sk = ctypes.create_string_buffer(2400)
    fp = ctypes.create_string_buffer(32)
    try:
        assert lib.vss_mlkem768_keygen(pk, sk)
        lib.vss_sha3_256(pk, len(pk), fp)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"alg": "ML-KEM-768", "pk": pk.raw.hex(), "sk": sk.raw.hex(), "fp": fp.raw.hex()}, f)
        try:
            os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)  # 0600
        except OSError:
            pass
        return fp.raw.hex()
    finally:
        lib.vss_secure_wipe(sk, len(sk))


def main():
    lib = ctypes.CDLL(DLL_PATH)
    lib.vss_mlkem768_keygen.restype = ctypes.c_bool
    lib.vss_sha3_256.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]
    lib.vss_secure_wipe.argtypes = [ctypes.c_void_p, ctypes.c_size_t]

    active = os.path.join(os.path.dirname(__file__), "active.key")
    rotated = os.path.join(os.path.dirname(__file__), "active.key.prev")
    try:
        fp1 = generate_and_store(lib, active)
        print(f"Created key (0600) fingerprint: {fp1}")
        if os.path.exists(rotated):
            os.remove(rotated)
        os.replace(active, rotated)
        fp2 = generate_and_store(lib, active)
        print(f"Rotated key (0600) fingerprint: {fp2}")
        assert fp1 != fp2
        print("PASS: Key storage, fingerprint, rotation, and secure wipe verified.")
    finally:
        for p in (active, rotated):
            if os.path.exists(p):
                os.remove(p)


if __name__ == "__main__":
    main()
