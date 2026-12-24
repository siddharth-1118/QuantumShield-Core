# SPDX-License-Identifier: Apache-2.0
"""Official NIST ACVP KAT runner for FIPS 203 (ML-KEM) and FIPS 204 (ML-DSA)."""
import ctypes
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DLL_NAME = "vss_pqc.dll" if os.name == "nt" else "libvss_pqc.so"
DLL_PATH = os.path.join(ROOT, "c_core", DLL_NAME)
ACVP_DIR = os.environ.get("ACVP_DIR", os.path.abspath(os.path.join(ROOT, "..", "scratch", "acvp")))

KEM_SIZES = {
    "ML-KEM-512": (512, 800, 1632, 768),
    "ML-KEM-768": (768, 1184, 2400, 1088),
    "ML-KEM-1024": (1024, 1568, 3168, 1568),
}
DSA_SIZES = {
    "ML-DSA-44": (44, 1312, 2560, 2420),
    "ML-DSA-65": (65, 1952, 4032, 3309),
    "ML-DSA-87": (87, 2592, 4896, 4627),
}


def load_dll():
    dll = ctypes.CDLL(DLL_PATH)
    dll.vss_mlkem_keygen_derand.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
    dll.vss_mlkem_keygen_derand.restype = ctypes.c_bool
    dll.vss_mlkem_encaps_derand.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
    dll.vss_mlkem_encaps_derand.restype = ctypes.c_bool
    dll.vss_mlkem_decaps.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
    dll.vss_mlkem_decaps.restype = ctypes.c_bool

    dll.vss_mldsa_keygen_derand.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
    dll.vss_mldsa_keygen_derand.restype = ctypes.c_bool
    dll.vss_mldsa_verify.argtypes = [
        ctypes.c_int, ctypes.c_void_p, ctypes.c_size_t,
        ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p
    ]
    dll.vss_mldsa_verify.restype = ctypes.c_bool
    return dll


def run_mlkem_keygen(dll):
    path = os.path.join(ACVP_DIR, "ML-KEM-keyGen-FIPS203.json")
    data = json.load(open(path, "r", encoding="utf-8"))
    passed = failed = 0
    for grp in data["testGroups"]:
        pset = grp["parameterSet"]
        if pset not in KEM_SIZES:
            continue
        lv, pk_len, sk_len, _ = KEM_SIZES[pset]
        for t in grp["tests"]:
            d = bytes.fromhex(t["d"])
            z = bytes.fromhex(t["z"])
            pk = ctypes.create_string_buffer(pk_len)
            sk = ctypes.create_string_buffer(sk_len)
            ok = dll.vss_mlkem_keygen_derand(lv, pk, sk, d, z)
            if ok and pk.raw == bytes.fromhex(t["ek"]) and sk.raw == bytes.fromhex(t["dk"]):
                passed += 1
            else:
                failed += 1
    return passed, failed


def run_mlkem_encapdecap(dll):
    path = os.path.join(ACVP_DIR, "ML-KEM-encapDecap-FIPS203.json")
    data = json.load(open(path, "r", encoding="utf-8"))
    passed = failed = 0
    for grp in data["testGroups"]:
        pset = grp["parameterSet"]
        if pset not in KEM_SIZES:
            continue
        lv, pk_len, sk_len, ct_len = KEM_SIZES[pset]
        fn = grp["function"]
        for t in grp["tests"]:
            if fn == "encapsulation":
                ek = bytes.fromhex(t["ek"])
                m = bytes.fromhex(t["m"])
                ct = ctypes.create_string_buffer(ct_len)
                ss = ctypes.create_string_buffer(32)
                ok = dll.vss_mlkem_encaps_derand(lv, ct, ss, ek, m)
                if ok and ct.raw == bytes.fromhex(t["c"]) and ss.raw == bytes.fromhex(t["k"]):
                    passed += 1
                else:
                    failed += 1
            elif fn == "decapsulation":
                dk = bytes.fromhex(grp["dk"]) if "dk" in grp else bytes.fromhex(t["dk"])
                c = bytes.fromhex(t["c"])
                ss = ctypes.create_string_buffer(32)
                ok = dll.vss_mlkem_decaps(lv, ss, c, dk)
                if ok and ss.raw == bytes.fromhex(t["k"]):
                    passed += 1
                else:
                    failed += 1
    return passed, failed


def run_mldsa_keygen(dll):
    path = os.path.join(ACVP_DIR, "ML-DSA-keyGen-FIPS204.json")
    data = json.load(open(path, "r", encoding="utf-8"))
    passed = failed = 0
    for grp in data["testGroups"]:
        pset = grp["parameterSet"]
        if pset not in DSA_SIZES:
            continue
        lv, pk_len, sk_len, _ = DSA_SIZES[pset]
        for t in grp["tests"]:
            xi = bytes.fromhex(t["seed"])
            pk = ctypes.create_string_buffer(pk_len)
            sk = ctypes.create_string_buffer(sk_len)
            ok = dll.vss_mldsa_keygen_derand(lv, pk, sk, xi)
            if ok and pk.raw == bytes.fromhex(t["pk"]) and sk.raw == bytes.fromhex(t["sk"]):
                passed += 1
            else:
                failed += 1
    return passed, failed


def run_mldsa_sigver(dll):
    path = os.path.join(ACVP_DIR, "ML-DSA-sigVer-FIPS204.json")
    data = json.load(open(path, "r", encoding="utf-8"))
    passed = failed = 0
    for grp in data["testGroups"]:
        pset = grp["parameterSet"]
        if pset not in DSA_SIZES:
            continue
        if grp.get("signatureInterface", "internal") != "external":
            continue
        if grp.get("preHash", "pure") != "pure":
            continue
        lv, _, _, _ = DSA_SIZES[pset]
        for t in grp["tests"]:
            pk = bytes.fromhex(t["pk"])
            msg = bytes.fromhex(t["message"])
            sig = bytes.fromhex(t["signature"])
            ctx = bytes.fromhex(t.get("context", ""))
            got = dll.vss_mldsa_verify(lv, sig, len(sig), msg, len(msg), ctx, len(ctx), pk)
            expected = bool(t["testPassed"])
            if got == expected:
                passed += 1
            else:
                failed += 1
    return passed, failed


def main():
    if not os.path.exists(ACVP_DIR):
        print(f"SKIP: ACVP directory not found: {ACVP_DIR}")
        return 0
    dll = load_dll()
    total_p = total_f = 0
    for name, fn in [
        ("ML-KEM keyGen (FIPS 203)", run_mlkem_keygen),
        ("ML-KEM encapDecap (FIPS 203)", run_mlkem_encapdecap),
        ("ML-DSA keyGen (FIPS 204)", run_mldsa_keygen),
        ("ML-DSA sigVer external pure (FIPS 204)", run_mldsa_sigver),
    ]:
        p, f = fn(dll)
        total_p += p
        total_f += f
        status = "PASS" if f == 0 else "FAIL"
        print(f"{status}: {name} -> {p} passed, {f} failed")
    print(f"TOTAL ACVP KAT: {total_p} passed, {total_f} failed")
    return 0 if total_f == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
