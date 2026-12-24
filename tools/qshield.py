#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""QuantumShield-Core CLI (ML-KEM-768 + HKDF-SHA3-256 + QSHD v1 AEAD + ML-DSA-65)."""
import argparse
import ctypes
import json
import os
import stat
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DLL_NAME = "vss_pqc.dll" if os.name == "nt" else "libvss_pqc.so"
DLL_PATH = os.path.join(ROOT, "c_core", DLL_NAME)

MLKEM768_PK = 1184
MLKEM768_SK = 2400
MLKEM768_CT = 1088
MLDSA65_PK = 1952
MLDSA65_SK = 4032
MLDSA65_SIG = 3309
HEADER_LEN = 56
NONCE_LEN = 24
TAG_LEN = 32
DEFAULT_CHUNK = 65536


def load_lib():
    if not os.path.exists(DLL_PATH):
        raise SystemExit(f"Shared library not found: {DLL_PATH} (build c_core first)")
    lib = ctypes.CDLL(DLL_PATH)
    lib.vss_sha3_256.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]
    lib.vss_csprng.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    lib.vss_csprng.restype = ctypes.c_bool
    lib.vss_secure_wipe.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    lib.vss_hkdf_sha3_256.argtypes = [
        ctypes.c_void_p, ctypes.c_size_t,
        ctypes.c_void_p, ctypes.c_size_t,
        ctypes.c_void_p, ctypes.c_size_t,
        ctypes.c_void_p, ctypes.c_size_t,
    ]
    lib.vss_hkdf_sha3_256.restype = ctypes.c_bool
    lib.vss_mlkem768_keygen.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    lib.vss_mlkem768_keygen.restype = ctypes.c_bool
    lib.vss_mlkem768_encaps.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
    lib.vss_mlkem768_encaps.restype = ctypes.c_bool
    lib.vss_mlkem768_decaps.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
    lib.vss_mlkem768_decaps.restype = ctypes.c_bool
    lib.vss_mldsa65_keygen.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    lib.vss_mldsa65_keygen.restype = ctypes.c_bool
    lib.vss_mldsa65_sign.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_size_t), ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]
    lib.vss_mldsa65_sign.restype = ctypes.c_bool
    lib.vss_mldsa65_verify.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]
    lib.vss_mldsa65_verify.restype = ctypes.c_bool
    lib.vss_pqaead_stream_encrypt.argtypes = [
        ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t,
        ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t),
    ]
    lib.vss_pqaead_stream_encrypt.restype = ctypes.c_bool
    lib.vss_pqaead_stream_decrypt.argtypes = [
        ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p,
        ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t),
    ]
    lib.vss_pqaead_stream_decrypt.restype = ctypes.c_bool
    return lib


class QshdHeader(ctypes.Structure):
    _fields_ = [
        ("version", ctypes.c_uint8),
        ("alg_id", ctypes.c_uint8),
        ("flags", ctypes.c_uint16),
        ("key_id", ctypes.c_uint8 * 16),
        ("chunk_size", ctypes.c_uint32),
        ("base_nonce", ctypes.c_uint8 * NONCE_LEN),
    ]


def sha3_256(lib, data: bytes) -> bytes:
    out = ctypes.create_string_buffer(32)
    lib.vss_sha3_256(data, len(data), out)
    return out.raw


def derive_file_key(lib, ss: bytes) -> bytes:
    okm = ctypes.create_string_buffer(32)
    info = b"qshield-file-enc-v1"
    if not lib.vss_hkdf_sha3_256(None, 0, ss, len(ss), info, len(info), okm, 32):
        raise RuntimeError("HKDF-SHA3-256 failed")
    return okm.raw


def set_owner_only(path: str):
    try:
        os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass


def cmd_keygen(args):
    lib = load_lib()
    pk = ctypes.create_string_buffer(MLKEM768_PK)
    sk = ctypes.create_string_buffer(MLKEM768_SK)
    dpk = ctypes.create_string_buffer(MLDSA65_PK)
    dsk = ctypes.create_string_buffer(MLDSA65_SK)
    if not lib.vss_mlkem768_keygen(pk, sk) or not lib.vss_mldsa65_keygen(dpk, dsk):
        raise SystemExit("keygen failed")
    kem_fp = sha3_256(lib, pk.raw).hex()
    dsa_fp = sha3_256(lib, dpk.raw).hex()
    bundle = {
        "format": "qshield-key-v1",
        "kem": {"alg": "ML-KEM-768", "pk": pk.raw.hex(), "sk": sk.raw.hex(), "fingerprint": kem_fp},
        "sig": {"alg": "ML-DSA-65", "pk": dpk.raw.hex(), "sk": dsk.raw.hex(), "fingerprint": dsa_fp},
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(bundle, f, indent=2)
    set_owner_only(args.out)
    lib.vss_secure_wipe(sk, MLKEM768_SK)
    lib.vss_secure_wipe(dsk, MLDSA65_SK)
    print(f"Wrote key bundle: {args.out}")
    print(f"ML-KEM-768 PK SHA3-256 fingerprint: {kem_fp}")
    print(f"ML-DSA-65  PK SHA3-256 fingerprint: {dsa_fp}")


def cmd_fingerprint(args):
    lib = load_lib()
    bundle = json.load(open(args.key, "r", encoding="utf-8"))
    print("ML-KEM-768:", sha3_256(lib, bytes.fromhex(bundle["kem"]["pk"])).hex())
    print("ML-DSA-65 :", sha3_256(lib, bytes.fromhex(bundle["sig"]["pk"])).hex())


def cmd_encrypt(args):
    lib = load_lib()
    bundle = json.load(open(args.key, "r", encoding="utf-8"))
    pk = bytes.fromhex(bundle["kem"]["pk"])
    pt = open(args.input, "rb").read()
    ct_kem = ctypes.create_string_buffer(MLKEM768_CT)
    ss = ctypes.create_string_buffer(32)
    if not lib.vss_mlkem768_encaps(ct_kem, ss, pk):
        raise SystemExit("ML-KEM-768 encaps failed")
    fkey = derive_file_key(lib, ss.raw)
    lib.vss_secure_wipe(ss, 32)

    hdr = QshdHeader()
    hdr.version = 1
    hdr.alg_id = 1
    hdr.flags = 0
    hdr.chunk_size = DEFAULT_CHUNK
    fp = sha3_256(lib, pk)[:16]
    ctypes.memmove(hdr.key_id, fp, 16)
    nonce = ctypes.create_string_buffer(NONCE_LEN)
    if not lib.vss_csprng(nonce, NONCE_LEN):
        raise SystemExit("CSPRNG failed")
    ctypes.memmove(hdr.base_nonce, nonce.raw, NONCE_LEN)

    num_chunks = 1 if len(pt) == 0 else (len(pt) + DEFAULT_CHUNK - 1) // DEFAULT_CHUNK
    out_cap = HEADER_LEN + num_chunks * (4 + TAG_LEN) + len(pt)
    out_buf = ctypes.create_string_buffer(out_cap)
    out_len = ctypes.c_size_t(0)
    if not lib.vss_pqaead_stream_encrypt(fkey, ctypes.byref(hdr), pt, len(pt), out_buf, out_cap, ctypes.byref(out_len)):
        raise SystemExit("stream encrypt failed")

    # Envelope: b"QSE1" + u32_le(kem_ct_len) + kem_ct + qshd_stream
    env = b"QSE1" + struct.pack("<I", MLKEM768_CT) + ct_kem.raw + out_buf.raw[:out_len.value]
    with open(args.out, "wb") as f:
        f.write(env)
    print(f"Encrypted {args.input} -> {args.out} ({len(env)} bytes)")


def cmd_decrypt(args):
    lib = load_lib()
    bundle = json.load(open(args.key, "r", encoding="utf-8"))
    sk = bytes.fromhex(bundle["kem"]["sk"])
    env = open(args.input, "rb").read()
    if len(env) < 8 + MLKEM768_CT + HEADER_LEN or env[:4] != b"QSE1":
        raise SystemExit("Invalid QSE1 envelope")
    ct_len = struct.unpack("<I", env[4:8])[0]
    if ct_len != MLKEM768_CT:
        raise SystemExit("Unsupported KEM ciphertext size")
    ct_kem = env[8:8 + ct_len]
    stream = env[8 + ct_len:]

    ss = ctypes.create_string_buffer(32)
    if not lib.vss_mlkem768_decaps(ss, ct_kem, sk):
        raise SystemExit("ML-KEM-768 decaps failed")
    fkey = derive_file_key(lib, ss.raw)
    lib.vss_secure_wipe(ss, 32)

    hdr_out = QshdHeader()
    pt_buf = ctypes.create_string_buffer(max(1, len(stream)))
    pt_len = ctypes.c_size_t(0)
    if not lib.vss_pqaead_stream_decrypt(fkey, stream, len(stream), ctypes.byref(hdr_out), pt_buf, len(stream), ctypes.byref(pt_len)):
        raise SystemExit("Decryption/authentication failed")
    with open(args.out, "wb") as f:
        f.write(pt_buf.raw[:pt_len.value])
    print(f"Decrypted {args.input} -> {args.out} ({pt_len.value} bytes)")


def cmd_sign(args):
    lib = load_lib()
    bundle = json.load(open(args.key, "r", encoding="utf-8"))
    sk = bytes.fromhex(bundle["sig"]["sk"])
    msg = open(args.input, "rb").read()
    sig = ctypes.create_string_buffer(MLDSA65_SIG)
    sig_len = ctypes.c_size_t(0)
    if not lib.vss_mldsa65_sign(sig, ctypes.byref(sig_len), msg, len(msg), sk):
        raise SystemExit("ML-DSA-65 sign failed")
    with open(args.out, "wb") as f:
        f.write(sig.raw[:sig_len.value])
    print(f"Signed {args.input} -> {args.out} ({sig_len.value} bytes)")


def cmd_verify(args):
    lib = load_lib()
    bundle = json.load(open(args.key, "r", encoding="utf-8"))
    pk = bytes.fromhex(bundle["sig"]["pk"])
    msg = open(args.input, "rb").read()
    sig = open(args.sig, "rb").read()
    ok = lib.vss_mldsa65_verify(sig, len(sig), msg, len(msg), pk)
    print("VERIFY PASS" if ok else "VERIFY FAIL")
    sys.exit(0 if ok else 1)


def main():
    p = argparse.ArgumentParser(prog="qshield", description="QuantumShield-Core PQC CLI (v1.0.0)")
    sub = p.add_subparsers(dest="cmd", required=True)

    pk = sub.add_parser("keygen", help="Generate ML-KEM-768 + ML-DSA-65 key bundle")
    pk.add_argument("--out", required=True)
    pk.set_defaults(func=cmd_keygen)

    pf = sub.add_parser("fingerprint", help="Print SHA3-256 public key fingerprints")
    pf.add_argument("--key", required=True)
    pf.set_defaults(func=cmd_fingerprint)

    pe = sub.add_parser("encrypt", help="Encrypt file using ML-KEM-768 + HKDF + QSHD v1 AEAD")
    pe.add_argument("--key", required=True)
    pe.add_argument("--in", dest="input", required=True)
    pe.add_argument("--out", required=True)
    pe.set_defaults(func=cmd_encrypt)

    pd = sub.add_parser("decrypt", help="Decrypt QSE1/QSHD v1 encrypted file")
    pd.add_argument("--key", required=True)
    pd.add_argument("--in", dest="input", required=True)
    pd.add_argument("--out", required=True)
    pd.set_defaults(func=cmd_decrypt)

    ps = sub.add_parser("sign", help="Sign file with FIPS 204 ML-DSA-65")
    ps.add_argument("--key", required=True)
    ps.add_argument("--in", dest="input", required=True)
    ps.add_argument("--out", required=True)
    ps.set_defaults(func=cmd_sign)

    pv = sub.add_parser("verify", help="Verify ML-DSA-65 detached signature")
    pv.add_argument("--key", required=True)
    pv.add_argument("--in", dest="input", required=True)
    pv.add_argument("--sig", required=True)
    pv.set_defaults(func=cmd_verify)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
