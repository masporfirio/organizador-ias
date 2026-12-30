"""Check layouts using the packaged translations in a disposable AppKit process."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verify(resources):
    with tempfile.TemporaryDirectory(prefix="Organizer Interface ") as tmp:
        folder = Path(tmp).resolve()
        source = folder / "main.swift"
        source.write_text((ROOT / "packaging/Desktop.swift").read_text() + "\n" +
                          (ROOT / "tests/Interface.swift").read_text())
        shutil.copyfile(resources / "Organizer.icns", folder / "Organizer.icns")
        binary = folder / "Interface"
        subprocess.run(["/usr/bin/xcrun", "swiftc", "-D", "UI_TEST", source,
                        "-o", binary], check=True)
        subprocess.run([binary, resources, folder], env={**os.environ, "HOME": str(folder)},
                       timeout=90, check=True)


if __name__ == "__main__":
    verify(Path(sys.argv[1]).resolve())
