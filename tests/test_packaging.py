"""Reject tampering before extracting a runtime or mounting an image."""

import hashlib
import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

PACKAGING = Path(__file__).resolve().parents[1] / "packaging"
spec = importlib.util.spec_from_file_location("dmg_builder", PACKAGING / "build.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class Integrity(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="Integrity test ")
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.pkg = self.directory / "input.pkg"
        self.pkg.write_bytes(b"fixture")

    def test_bad_runtime_digest_stops_before_external_tools(self):
        with patch.object(builder, "run") as call, self.assertRaises(ValueError):
            builder.runtime(self.pkg, self.directory, None, None)
        call.assert_not_called()

    def test_bad_runtime_signature_stops_before_extraction(self):
        digest = hashlib.sha256(self.pkg.read_bytes()).hexdigest()
        with patch.object(builder, "DIGEST", digest), patch.object(builder, "run") as call:
            call.side_effect = subprocess.CalledProcessError(1, ["pkgutil"])
            with self.assertRaises(subprocess.CalledProcessError):
                builder.runtime(self.pkg, self.directory, None, None)
            call.assert_called_once_with("/usr/sbin/pkgutil", "--check-signature", self.pkg)

    def test_invalid_images_stop_before_mount(self):
        image = self.directory / "Sample Test.dmg"
        image.write_bytes(b"example")
        digest = hashlib.sha256(image.read_bytes()).hexdigest()
        checksum = Path(str(image) + ".sha256")
        sentinel = self.directory / "invoked"
        # Catch even a premature verification attempt without invoking real disk tools.
        stub = self.directory / "hdiutil"
        stub.write_text('#!/bin/sh\ntouch "$SENTINEL"\nexit 1\n')
        stub.chmod(0o700)
        for text in ("", "f" * 64 + "  Sample Test.dmg\n", digest + "  other.dmg\n",
                     digest + "  Sample Test.dmg\nextra\n"):
            checksum.write_text(text)
            result = subprocess.run(
                ["/bin/bash", PACKAGING / "check-dmg.sh", image], capture_output=True,
                env={"PATH": str(self.directory) + ":/usr/bin:/bin", "SENTINEL": str(sentinel)}
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(sentinel.exists())
