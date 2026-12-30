"""Test an installed copy in a fresh temporary home. No real jobs are loaded."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from auditar import auditar


def exercise(source, home, arch):
    bundle = home / "Applications" / "Organizador IAs.app"
    bundle.parent.mkdir()
    subprocess.run(["/usr/bin/ditto", source, bundle], check=True)
    subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", bundle], check=True)
    binary = bundle / "Contents/MacOS"
    engine = binary / "Engine"
    runner = binary / "OrganizadorIAs"
    downloads = home / "Downloads"
    downloads.mkdir()
    root = home / "Documents/IAs"

    def invoke(program, *args, fail=False):
        cmd = ["/usr/bin/arch", "-" + arch, program, *args]
        result = subprocess.run(cmd, cwd=home, capture_output=True, text=True, timeout=60,
                                env={"HOME": str(home), "PATH": "/usr/bin:/bin",
                                     "PYTHONPATH": str(home)})
        if bool(result.returncode) != fail or result.stderr:
            raise RuntimeError((cmd, result.returncode, result.stdout, result.stderr))
        return json.loads(result.stdout) if result.stdout else None

    (home / "organizar.py").write_text("raise Exception('unexpected module search path')")
    assert "defaults" in invoke(engine, "status")
    assert invoke(engine, "setup", "no", "Arquivo", fail=True)["error"] == "names"
    assert not root.exists()
    assert invoke(engine, "setup", "no", "LocalAI, ChatGPT")["tools"] == "LocalAI, ChatGPT"
    invoke(engine, "setup", "no", "Other", fail=True)
    original = downloads / "LocalAI-Chat-Sample.md"
    dest = root / "LocalAI/Chats/Recebidos" / original.name

    def seed(path, data):
        path.write_bytes(data)
        earlier = time.time() - 180
        os.utime(path, (earlier, earlier))

    seed(original, b"example")
    seed(downloads / "ChatGPT-Trabalho-Sample.txt", b"work")
    seed(downloads / "LocalAI-ChatGPT-ignore.txt", b"ambiguous")
    invoke(runner, "--background")
    assert original.read_bytes() == dest.read_bytes() and not dest.samefile(original)
    assert not list(root.rglob("*ignore.txt"))
    assert invoke(engine, "status")["counts"]["copias_novas"] == 2
    assert invoke(engine, "status")["total"] == 2
    repeated = invoke(engine, "run")
    assert repeated["total"] == 2 and repeated["counts"]["copias_novas"] == 0
    dest.unlink()
    assert invoke(engine, "status")["total"] == 1
    invoke(runner, "--background")
    assert invoke(engine, "status")["counts"]["copias_recuperadas"] == 1
    assert invoke(engine, "status")["total"] == 2
    assert dest.read_bytes() == original.read_bytes()
    audit = auditar(home, True, True)
    assert audit["avisos"] == {} and audit["hashes_confirmados"] == 2, audit
    seed(original, b"changed version")
    digest = hashlib.sha256(original.read_bytes()).hexdigest()
    for width in (12, 24):
        seed(dest.with_name(f"{dest.stem}-{digest[:width]}.md"), b"keep")
    result = invoke(engine, "run")
    assert result["counts"]["versoes_numeradas"] == 1, result
    assert dest.read_bytes() == b"example"
    assert any(p.read_bytes() == original.read_bytes() for p in dest.parent.iterdir())
    assert result["total"] == 5
    assert not result["scheduled"]
    assert not (home / "Library/LaunchAgents").exists()
    print(arch, "OK: setup, preservation, filtering, copy, recovery, audit, versions, schedule off")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O")
    for arch in sys.argv[2:] or [os.uname().machine]:
        with tempfile.TemporaryDirectory(prefix="AI Test ") as folder:
            exercise(Path(sys.argv[1]).resolve(), Path(folder).resolve(), arch)
