#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Verified auto-updater for QuantumShield-Core binaries.

Downloads the latest GitHub Release for the current OS, verifies SHA-256
against SHA256SUMS.txt (and optional detached ML-DSA-65 signature when
--pubkey is supplied), backs up the previous binary, and replaces atomically.
"""
import argparse
import ctypes
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get("QSHIELD_REPO", "siddharth-1118/QuantumShield-Core")
API_LATEST = f"https://api.github.com/repos/{REPO}/releases/latest"
ASSET_NAME = "vss_pqc.dll" if os.name == "nt" else "libvss_pqc.so"
VERSION_FILE = os.path.join(ROOT, "VERSION")
TARGET_BIN = os.path.join(ROOT, "c_core", ASSET_NAME)
BACKUP_BIN = TARGET_BIN + ".bak"


def parse_version(tag: str):
    m = re.match(r"^v?(\d+)\.(\d+)\.(\d+)$", tag.strip())
    if not m:
        raise ValueError(f"Unsupported version format: {tag!r}")
    return tuple(int(g) for g in m.groups())


def read_local_version(path: str = VERSION_FILE) -> str:
    if not os.path.exists(path):
        return "0.0.0"
    return open(path, "r", encoding="utf-8").read().strip()


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def parse_sha256sums(text: str) -> dict:
    sums = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) >= 2 and re.match(r"^[0-9a-fA-F]{64}$", parts[0]):
            name = parts[1].lstrip("*")
            sums[name] = parts[0].lower()
    return sums


def verify_sha256(file_path: str, expected_hex: str) -> bool:
    actual = sha256_file(file_path)
    return hashlib.sha256(actual.encode()).digest() == hashlib.sha256(expected_hex.lower().encode()).digest()


def verify_mldsa65_sig(dll_path: str, data_path: str, sig_path: str, pk_path: str) -> bool:
    lib = ctypes.CDLL(dll_path)
    lib.vss_mldsa65_verify.argtypes = [
        ctypes.c_void_p, ctypes.c_size_t,
        ctypes.c_void_p, ctypes.c_size_t,
        ctypes.c_void_p,
    ]
    lib.vss_mldsa65_verify.restype = ctypes.c_bool
    data = open(data_path, "rb").read()
    sig = open(sig_path, "rb").read()
    pk = bytes.fromhex(open(pk_path, "r", encoding="utf-8").read().strip())
    if len(pk) != 1952:
        return False
    return bool(lib.vss_mldsa65_verify(sig, len(sig), data, len(data), pk))


def fetch_latest_release(url: str = API_LATEST) -> dict:
    if not url.startswith("https://"):
        raise ValueError("Refusing non-HTTPS update URL")
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "QuantumShield-Core-Updater/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


def download_file(url: str, dst: str) -> None:
    if not url.startswith("https://"):
        raise ValueError("Refusing non-HTTPS download URL")
    req = urllib.request.Request(url, headers={"User-Agent": "QuantumShield-Core-Updater/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r, open(dst, "wb") as f:
        shutil.copyfileobj(r, f)


def apply_verified_update(
    new_bin_path: str,
    expected_sha256: str,
    target_bin: str = TARGET_BIN,
    backup_bin: str = BACKUP_BIN,
    new_version: str | None = None,
    version_file: str = VERSION_FILE,
) -> None:
    if not verify_sha256(new_bin_path, expected_sha256):
        raise ValueError("SHA-256 verification failed! Aborting update.")
    if os.path.exists(target_bin):
        shutil.copy2(target_bin, backup_bin)
    os.makedirs(os.path.dirname(target_bin), exist_ok=True)
    staged = target_bin + ".new"
    shutil.copy2(new_bin_path, staged)
    os.replace(staged, target_bin)
    if new_version:
        with open(version_file, "w", encoding="utf-8") as f:
            f.write(new_version.lstrip("v") + "\n")


def rollback(target_bin: str = TARGET_BIN, backup_bin: str = BACKUP_BIN) -> None:
    if not os.path.exists(backup_bin):
        raise FileNotFoundError(f"No backup found at {backup_bin}")
    os.replace(backup_bin, target_bin)


def main():
    p = argparse.ArgumentParser(prog="qshield_updater", description="Verified auto-updater for QuantumShield-Core")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true", help="Check if a newer release is available")
    group.add_argument("--update", action="store_true", help="Download, verify SHA-256, and install latest release")
    group.add_argument("--rollback", action="store_true", help="Restore the previous backed-up binary")
    p.add_argument("--pubkey", help="Optional path to ML-DSA-65 public key hex file to verify SHA256SUMS.txt.sig")
    args = p.parse_args()

    if args.rollback:
        rollback()
        print(f"Rolled back {TARGET_BIN} from {BACKUP_BIN}")
        return

    local_ver = read_local_version()
    rel = fetch_latest_release()
    latest_tag = rel.get("tag_name", "")
    print(f"Current version : v{local_ver}")
    print(f"Latest release  : {latest_tag}")
    print(f"Release URL     : {rel.get('html_url', '')}")

    if parse_version(latest_tag) <= parse_version(local_ver):
        print("UP TO DATE: No update required.")
        return

    print(f"UPDATE AVAILABLE: v{local_ver} -> {latest_tag}")
    if args.check:
        return

    assets = {a["name"]: a["browser_download_url"] for a in rel.get("assets", [])}
    if ASSET_NAME not in assets or "SHA256SUMS.txt" not in assets:
        raise SystemExit(f"Release {latest_tag} is missing {ASSET_NAME} or SHA256SUMS.txt")

    with tempfile.TemporaryDirectory() as td:
        sums_path = os.path.join(td, "SHA256SUMS.txt")
        bin_path = os.path.join(td, ASSET_NAME)
        download_file(assets["SHA256SUMS.txt"], sums_path)
        download_file(assets[ASSET_NAME], bin_path)

        if args.pubkey:
            sig_name = "SHA256SUMS.txt.sig"
            if sig_name not in assets:
                raise SystemExit(f"Release {latest_tag} is missing {sig_name} required by --pubkey")
            sig_path = os.path.join(td, sig_name)
            download_file(assets[sig_name], sig_path)
            if not verify_mldsa65_sig(TARGET_BIN, sums_path, sig_path, args.pubkey):
                raise SystemExit("ML-DSA-65 signature verification FAILED! Aborting update.")
            print("PASS: ML-DSA-65 signature verified on SHA256SUMS.txt")

        sums = parse_sha256sums(open(sums_path, "r", encoding="utf-8").read())
        if ASSET_NAME not in sums:
            raise SystemExit(f"{ASSET_NAME} not listed in SHA256SUMS.txt")

        apply_verified_update(bin_path, sums[ASSET_NAME], new_version=latest_tag)
        print(f"UPDATED: {TARGET_BIN} -> {latest_tag} (SHA-256 verified, backup at {BACKUP_BIN})")


if __name__ == "__main__":
    main()
