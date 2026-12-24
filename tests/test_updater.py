# SPDX-License-Identifier: Apache-2.0
"""Unit tests for QuantumShield-Core verified auto-updater."""
import hashlib
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import qshield_updater as u


def test_parse_version():
    assert u.parse_version("1.0.2") == (1, 0, 2)
    assert u.parse_version("v1.2.3") == (1, 2, 3)
    assert u.parse_version("v1.0.3") > u.parse_version("1.0.2")
    try:
        u.parse_version("invalid")
        assert False, "Expected ValueError"
    except ValueError:
        pass
    print("PASS: semver parsing & comparison")


def test_parse_sha256sums():
    h = "a" * 64
    sums = u.parse_sha256sums(f"{h}  vss_pqc.dll\n{'b'*64} *libvss_pqc.so\n")
    assert sums["vss_pqc.dll"] == h
    assert sums["libvss_pqc.so"] == "b" * 64
    print("PASS: SHA256SUMS.txt parser")


def test_verified_update_and_tamper_rejection_and_rollback():
    with tempfile.TemporaryDirectory() as td:
        target = os.path.join(td, "vss_pqc.dll")
        backup = target + ".bak"
        ver_file = os.path.join(td, "VERSION")
        new_bin = os.path.join(td, "new.dll")

        old_bytes = b"old-trusted-binary-v1.0.2"
        new_bytes = b"new-verified-binary-v1.0.3"
        open(target, "wb").write(old_bytes)
        open(new_bin, "wb").write(new_bytes)
        open(ver_file, "w").write("1.0.2\n")

        # 1. Tampered checksum MUST be rejected without modifying target
        bad_hash = "0" * 64
        try:
            u.apply_verified_update(new_bin, bad_hash, target, backup, "v1.0.3", ver_file)
            assert False, "Expected ValueError on tampered hash"
        except ValueError:
            pass
        assert open(target, "rb").read() == old_bytes
        assert not os.path.exists(backup)

        # 2. Valid checksum updates atomically and writes backup + VERSION
        good_hash = hashlib.sha256(new_bytes).hexdigest()
        u.apply_verified_update(new_bin, good_hash, target, backup, "v1.0.3", ver_file)
        assert open(target, "rb").read() == new_bytes
        assert open(backup, "rb").read() == old_bytes
        assert open(ver_file, "r").read().strip() == "1.0.3"

        # 3. Rollback restores original binary
        u.rollback(target, backup)
        assert open(target, "rb").read() == old_bytes
    print("PASS: verified update, tamper rejection, backup, and rollback")


if __name__ == "__main__":
    test_parse_version()
    test_parse_sha256sums()
    test_verified_update_and_tamper_rejection_and_rollback()
    print("ALL UPDATER TESTS PASSED!")
