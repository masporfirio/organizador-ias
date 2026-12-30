"""Build, install or schedule the optional per-user macOS app."""

import argparse
import hashlib
import json
import os
import plistlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from toolset import CATEGORIES, DEFAULTS, validate  # noqa: E402

APP = "Organizador IAs.app"
LABEL = "local.organizador-ias"
BASE = "Library/Application Support/OrganizadorIAs"
AGENT = f"Library/LaunchAgents/{LABEL}.plist"
EXEC = "Contents/MacOS/OrganizadorIAs"


def check_path(path, new=False):
    for item in (*reversed(path.parents), path):
        if item.is_symlink() or item.name == "..":
            raise ValueError(f"Redirected path refused: {item.name}")
    if new and path.exists():
        raise FileExistsError(
            f"Already present: {path.name}. Existing installation preserved."
        )


def build(bundle):
    check_path(bundle, new=True)
    subprocess.run(
        [
            "/usr/bin/python3",
            "-IB",
            "-c",
            "import sys; sys.exit(sys.version_info < (3,9))",
        ],
        check=True,
    )
    bundle.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=bundle.parent) as temp:
        stage = Path(temp) / APP
        res = stage / "Contents/Resources"
        res.mkdir(parents=True)
        (stage / EXEC).parent.mkdir()
        info = dict(
            CFBundleName="Organizador IAs",
            CFBundleDisplayName="Organizador IAs",
            CFBundleIdentifier="local.organizador-ias.public",
            CFBundlePackageType="APPL",
            CFBundleExecutable="OrganizadorIAs",
            CFBundleShortVersionString="1.0.0",
            CFBundleVersion="1",
            LSUIElement=True,
            NSDocumentsFolderUsageDescription="Organize selected files and shortcuts in Documents/IAs.",
            NSDownloadsFolderUsageDescription="Copy matching downloads without removing originals.",
        )
        (stage / "Contents/Info.plist").write_bytes(plistlib.dumps(info))
        for name in ("app/organizar.py", "scripts/toolset.py", "LICENSE", "NOTICE"):
            shutil.copyfile(ROOT / name, res / Path(name).name)
        subprocess.run(
            [
                "/usr/bin/xcrun",
                "swiftc",
                "-O",
                "-module-cache-path",
                str(Path(temp) / "modules"),
                str(ROOT / "app/Organizer.swift"),
                "-o",
                str(stage / EXEC),
            ],
            check=True,
        )
        subprocess.run(
            ["/usr/bin/codesign", "--force", "--sign", "-", str(stage)], check=True
        )
        verify(stage)
        check_path(bundle, new=True)
        stage.rename(bundle)


def verify(bundle):
    check_path(bundle)
    subprocess.run(
        ["/usr/bin/codesign", "--verify", "--strict", "--deep", str(bundle)], check=True
    )
    if (
        plistlib.loads((bundle / "Contents/Info.plist").read_bytes())[
            "CFBundleIdentifier"
        ]
        != "local.organizador-ias.public"
    ):
        raise ValueError("This is not the public app")


def install(home, names, native, *, prebuilt=False):
    tools = validate(names)
    root = home / "Documents/IAs"
    base = home / BASE
    bundle = home / "Applications" / APP
    if not prebuilt:
        check_path(bundle, new=True)
    for target in (
        base,
        home / AGENT,
        root / "00-Guia.txt",
        root / "01-Indice.txt",
    ):
        check_path(target, new=True)
    folders = [root / tool / cat for tool in tools for cat in CATEGORIES] + [
        root / "Compartilhados"
    ]
    for folder in folders:
        check_path(folder)
        for part in (root, folder.parent, folder):
            if part.exists() and not part.is_dir():
                raise ValueError("A file occupies a required directory")
    if not prebuilt:
        build(bundle)
    base.mkdir(parents=True)
    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)
    files = {
        root / "00-Guia.txt": "Organizador IAs\n"
        + ", ".join(tools)
        + "\n"
        + " / ".join(CATEGORIES)
        + "\nCompartilhados = shared local work. Symbolic links point to originals.\n"
        "Keep backups. The app maintains 01-Indice.txt automatically.\n",
        root / "01-Indice.txt": "",
        base / "estado.json": json.dumps({"indice": hashlib.sha256(b"").hexdigest()}),
        base / "tools.json": json.dumps({"tools": tools, "native": native}, indent=2)
        + "\n",
    }
    for path, data in files.items():
        with path.open("x", encoding="utf-8") as out:
            out.write(data)
    print("Installed. Open the app for one cycle. Scheduling remains off.")


def schedule(home, enable, *, desktop=None):
    path = home / AGENT
    app = desktop or home / "Applications" / APP
    check_path(path, new=enable)
    payload = plistlib.dumps(
        dict(
            Label=LABEL,
            ProcessType="Background",
            RunAtLoad=True,
            StartInterval=300,
            ProgramArguments=([str(app / EXEC), "--background"] if desktop
                              else ["/usr/bin/open", "-g", "-W", str(app)]),
        )
    )
    domain = f"gui/{os.getuid()}"
    if enable:
        verify(app)
        for filename in ("tools.json", "ultima-execucao.json"):
            file = home / BASE / filename
            check_path(file)
            if not file.is_file():
                raise ValueError("Complete the manual run before scheduling")
        if (
            subprocess.run(
                ["/bin/launchctl", "print", domain + "/" + LABEL],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            ).returncode
            == 0
        ):
            raise ValueError("Job already registered")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as out:
            out.write(payload)
        try:
            subprocess.run(
                ["/bin/launchctl", "bootstrap", domain, str(path)], check=True
            )
        except (OSError, subprocess.CalledProcessError):
            if not path.is_symlink() and path.read_bytes() == payload:
                path.unlink()
            raise
    else:
        check_path(home / BASE / "tools.json")
        if not (home / BASE / "tools.json").is_file() or path.read_bytes() != payload:
            raise ValueError("Refusing to remove an unrelated schedule")
        subprocess.run(["/bin/launchctl", "bootout", domain, str(path)], check=True)
        if not path.is_symlink() and path.read_bytes() == payload:
            path.unlink()
    print("Schedule enabled" if enable else "Schedule disabled")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser(
        "build", help="Compile a local bundle under build/ without installing"
    )
    first = sub.add_parser(
        "install", help="Create a new installation without starting it"
    )
    first.add_argument(
        "--tools", nargs="+", default=DEFAULTS, help="One or more tool labels"
    )
    first.add_argument(
        "--native", action="store_true", help="Also scan known native locations"
    )
    sub.add_parser("enable", help="Start a user LaunchAgent every five minutes")
    sub.add_parser("disable", help="Stop and remove this app's matching LaunchAgent")
    args = parser.parse_args()
    if sys.platform != "darwin" or os.getuid() == 0:
        parser.error("Use a regular macOS account")
    os.umask(0o077)
    home = Path.home()
    if args.action == "build":
        build(ROOT / "build" / APP)
    elif args.action == "install":
        install(home, args.tools, args.native)
    else:
        schedule(home, args.action == "enable")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as err:
        sys.exit(str(err))
