"""Build the ad-hoc Universal 2 image from a pinned python.org installer on macOS."""

import hashlib
import os
import plistlib
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "Organizador IAs"
RELEASE = "1.1.0-beta.2"
DIGEST = "ce89b7aaf6567e80fb08ff2e99626c5779ebf40cba81bcae477060a4b7eefbf9"
MODULES = """
_bisect _blake2 _bz2 _datetime _heapq _json _lzma _md5 _posixsubprocess _random
_sha1 _sha2 _sha3 _struct binascii fcntl grp math pyexpat select unicodedata zlib
_scproxy _socket array _queue _pickle _decimal _csv
""".split()


def run(*cmd):
    subprocess.run(cmd, check=True)


def sign(binary):
    run("/usr/bin/codesign", "--force", "--sign", "-", binary)


def runtime(pkg, temp, res, libs):
    if hashlib.sha256(pkg.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected the official CPython 3.14.11 macOS universal2 package")
    run("/usr/sbin/pkgutil", "--check-signature", pkg)
    run("/usr/sbin/pkgutil", "--expand-full", pkg, temp / "expanded")
    py = temp / "expanded/Python_Framework.pkg/Payload/Versions/3.14"
    std = py / "lib/python3.14"
    shutil.copyfile(std / "LICENSE.txt", res / "Python-LICENSE.txt")
    docs = temp / "expanded/Python_Documentation.pkg/Payload/license.html"
    # Retain all bundled third-party attribution, without external assets or scripts.
    body = docs.read_text().split('<section id="history-and-license">', 1)[1]
    body = body[:body.rindex("</section>")]
    if "<script" in body or "expat" not in body:
        raise ValueError("Check third-party notices")
    (res / "Python-Notices.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>Python notices</title>' + body
    )
    (res / "Runtime.txt").write_text(
        "CPython 3.14.11 from python.org. Bundled subset with relocated library, "
        "isolated module paths, zipped Python sources and local signatures. "
        "See Python-LICENSE.txt, Python-Notices.html and https://docs.python.org/3.14/license.html\n"
    )
    with zipfile.ZipFile(res / "python314.zip", "x") as archive:
        for path in sorted(std.rglob("*.py")):
            rel = path.relative_to(std)
            if set(rel.parts) & {"test", "tests", "site-packages", "ensurepip",
                                 "idlelib", "tkinter", "turtledemo", "venv"}:
                continue
            archive.write(path, str(rel))
    dylib = libs / "libpython3.14.dylib"
    shutil.copyfile(py / "Python", dylib)
    run("/usr/bin/install_name_tool", "-id", "@rpath/" + dylib.name, dylib)
    sign(dylib)
    for module in MODULES:
        files = list((std / "lib-dynload").glob(module + ".*.so"))
        if not files and module == "_datetime":  # built into this interpreter
            continue
        source, = files
        dest = libs / source.name
        shutil.copyfile(source, dest)
        sign(dest)
    return py / "include/python3.14"


def build(pkg, temp, image):
    stage = temp / "image"
    bundle = stage / (NAME + ".app")
    contents = bundle / "Contents"
    res = contents / "Resources"
    libs = contents / "Frameworks"
    binaries = contents / "MacOS"
    for folder in (res, libs, binaries):
        folder.mkdir(parents=True)
    include = runtime(pkg, temp, res, libs)
    for item in ("app/organizar.py", "app/manage.py", "scripts/toolset.py",
                 "packaging/desktop.py", "LICENSE", "NOTICE"):
        shutil.copyfile(ROOT / item, res / Path(item).name)
    for locale in ("en", "pt-BR", "de"):
        folder = locale + ".lproj"
        (res / folder).mkdir()
        for filename in ("Localizable.strings", "InfoPlist.strings"):
            shutil.copyfile(ROOT / "packaging" / folder / filename, res / folder / filename)
    icons = temp / "Organizer.iconset"
    icons.mkdir()
    run("/usr/bin/xcrun", "swift", "-module-cache-path", temp / "modules",
        ROOT / "packaging/Icon.swift", icons)
    run("/usr/bin/iconutil", "-c", "icns", icons, "-o", res / "Organizer.icns")
    info = dict(CFBundleIconFile="Organizer.icns", CFBundleName=NAME, CFBundleDisplayName=NAME,
                CFBundleIdentifier="local.organizador-ias.public",
                CFBundlePackageType="APPL", CFBundleExecutable="OrganizadorIAs",
                CFBundleShortVersionString=RELEASE.split("-")[0], CFBundleVersion="3",
                CFBundleDevelopmentRegion="en", CFBundleLocalizations=["en", "pt-BR", "de"],
                LSMinimumSystemVersion="13.0", LSUIElement=True,
                NSDocumentsFolderUsageDescription="Organize selected files in Documents/IAs.",
                NSDownloadsFolderUsageDescription="Copy matching downloads and keep originals.")
    (contents / "Info.plist").write_bytes(plistlib.dumps(info))
    engine = binaries / "Engine"
    run("/usr/bin/xcrun", "clang", "-Os", "-arch", "arm64", "-arch", "x86_64",
        "-mmacosx-version-min=13.0", "-I", include, ROOT / "packaging/engine.c",
        "-L", libs, "-lpython3.14", "-Wl,-rpath,@executable_path/../Frameworks", "-o", engine)
    sign(engine)
    slices = []
    for arch in ("arm64", "x86_64"):
        slices.append(temp / arch)
        run("/usr/bin/xcrun", "swiftc", "-O", "-target", arch + "-apple-macosx13.0",
            "-module-cache-path", temp / "modules", "-file-prefix-map", str(ROOT) + "=.",
            ROOT / "packaging/Desktop.swift", "-o", slices[-1])
    run("/usr/bin/lipo", "-create", *slices, "-output", binaries / "OrganizadorIAs")
    sign(bundle)
    run("/usr/bin/codesign", "--verify", "--deep", "--strict", bundle)
    (stage / "Applications").symlink_to("/Applications")
    shutil.copyfile(ROOT / "packaging/Start Here.txt", stage / "Start Here.txt")
    run("/usr/bin/hdiutil", "create", "-volname", NAME, "-srcfolder", stage,
        "-fs", "HFS+", "-format", "UDZO", temp / "release.dmg")
    run("/usr/bin/hdiutil", "verify", temp / "release.dmg")
    with (temp / "release.dmg").open("rb") as source, image.open("xb") as dest:
        shutil.copyfileobj(source, dest)
    digest = hashlib.sha256(image.read_bytes()).hexdigest()
    with Path(str(image) + ".sha256").open("x") as checksum:
        checksum.write(f"{digest}  {image.name}\n")
    print(image, digest)


if __name__ == "__main__":
    package, output = map(lambda arg: Path(arg).resolve(), sys.argv[1:])
    output.mkdir(parents=True, exist_ok=True)
    target = output / f"Organizador-IAs-{RELEASE}-universal.dmg"
    if any(os.path.lexists(str(target) + ext) for ext in ("", ".sha256")):
        sys.exit("Choose an empty output directory.")
    with tempfile.TemporaryDirectory(prefix="organizer-") as work:
        build(package, Path(work).resolve(), target)
