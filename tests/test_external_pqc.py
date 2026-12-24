# SPDX-License-Identifier: Apache-2.0
import ctypes
import json
import os
import subprocess
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C_CORE_DIR = os.path.join(ROOT, "c_core")
DLL_NAME = "vss_pqc.dll" if os.name == "nt" else "libvss_pqc.so"
DLL_PATH = os.path.join(C_CORE_DIR, DLL_NAME)
BRIDGE_SCRIPT = os.path.join(ROOT, "bridge", "pqc_service.vss")
VSS_EXE = os.environ.get(
    "VSS_EXE",
    os.path.abspath(os.path.join(ROOT, "..", "vss", "vss.exe" if os.name == "nt" else "vss")),
)
BASE_URL = "http://127.0.0.1:18443"


def _post(path, obj):
    data = json.dumps(obj).encode("utf-8")
    req = urllib.request.Request(
        f"{BASE_URL}{path}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def _get(path):
    with urllib.request.urlopen(f"{BASE_URL}{path}", timeout=10) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def test_ctypes_mlkem768_roundtrip():
    assert os.path.exists(DLL_PATH), f"Shared library not found: {DLL_PATH}"
    dll = ctypes.CDLL(DLL_PATH)
    pk = ctypes.create_string_buffer(1184)
    sk = ctypes.create_string_buffer(2400)
    ct = ctypes.create_string_buffer(1088)
    ss1 = ctypes.create_string_buffer(32)
    ss2 = ctypes.create_string_buffer(32)
    assert dll.vss_mlkem768_keygen(pk, sk) == 1
    assert dll.vss_mlkem768_encaps(ct, ss1, pk) == 1
    assert dll.vss_mlkem768_decaps(ss2, ct, sk) == 1
    assert ss1.raw == ss2.raw


def test_http_bridge_roundtrip():
    assert os.path.exists(VSS_EXE), f"VSS runtime not found: {VSS_EXE}"
    proc = subprocess.Popen(
        [VSS_EXE, "run", BRIDGE_SCRIPT, "9"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        # Wait briefly for server socket to bind
        time.sleep(0.6)

        status, health = _get("/health")
        assert status == 200 and health["status"] == "ok"

        status, kp = _post("/kem/keygen", {})
        assert status == 200
        status, enc = _post("/kem/encaps", {"public_key": kp["public_key"]})
        assert status == 200
        status, dec = _post("/kem/decaps", {"ciphertext": enc["ciphertext"], "secret_key": kp["secret_key"]})
        assert status == 200
        assert enc["shared_secret"] == dec["shared_secret"]

        status, skp = _post("/sign/keygen", {})
        assert status == 200
        status, sig = _post("/sign", {"message": "external-app-payload", "secret_key": skp["secret_key"]})
        assert status == 200
        status, ver = _post(
            "/verify",
            {"message": "external-app-payload", "signature": sig["signature"], "public_key": skp["public_key"]},
        )
        assert status == 200 and ver["valid"] is True

        status, box = _post(
            "/encrypt",
            {"key": enc["shared_secret"], "plaintext": "quantum-safe secret", "aad": "vss-test"},
        )
        assert status == 200
        assert "nonce" in box and "ciphertext" in box and "tag" in box

        status, pt = _post(
            "/decrypt",
            {
                "key": dec["shared_secret"],
                "nonce": box["nonce"],
                "ciphertext": box["ciphertext"],
                "tag": box["tag"],
                "aad": "vss-test",
            },
        )
        assert status == 200 and pt["plaintext"] == "quantum-safe secret"

        out, err = proc.communicate(timeout=10)
        assert proc.returncode == 0, f"Bridge exited {proc.returncode}: {err}\n{out}"
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=5)


if __name__ == "__main__":
    test_ctypes_mlkem768_roundtrip()
    print(f"PASS: External Python ctypes <-> {DLL_NAME} (ML-KEM-768)")
    test_http_bridge_roundtrip()
    print("PASS: External Python HTTP/JSON <-> pqc_service.vss (ML-KEM-768 + PQ-Sig + PQ-AEAD)")
