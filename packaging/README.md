# Building the macOS disk image

The DMG is a first-install option for macOS 13 or later. A user who installs it needs no Python installation, Command Line Tools, GitHub account or AI subscription. The desktop interface supports English, Brazilian Portuguese and German. The language menu remembers your choice. English is the fallback. See the [installation guide](../README.md#optional-macos-application).

## Maintainer build

1. On a Mac with Apple Command Line Tools and Python 3.9+, download the [official CPython 3.14.11 universal2 installer](https://www.python.org/downloads/release/python-31411/). Leave it unopened. The builder checks the pinned SHA-256 and package signature, then extracts the files in temporary storage. It never runs the installer.
2. From the repository root, use a fresh output directory and run the following commands.

```sh
/usr/bin/python3 -IB -m unittest discover -s tests
/usr/bin/python3 -IB packaging/build.py ~/Downloads/python-3.14.11-macos11.pkg build/dmg
cd build/dmg && shasum -a 256 -c *.sha256
hdiutil verify *.dmg
```

3. Open the image read-only in Finder. Back at the repository root, run the checks below against the mounted app. The smoke test copies the app into a temporary home. It creates and recovers synthetic files and never loads a login job. Use both architecture arguments on Apple silicon with Rosetta. Omit both to test just the host architecture.

```sh
app="/Volumes/Organizador IAs/Organizador IAs.app"
codesign --verify --deep --strict "$app"
/usr/bin/python3 -IB packaging/smoke.py "$app" arm64 x86_64
/usr/bin/python3 -IB tests/test_classificacao.py "$app"
/usr/bin/python3 -IB tests/test_recuperacao.py "$app"
/usr/bin/python3 -IB tests/test_conflitos.py "$app"
spctl --assess --type execute --verbose=4 "$app"
```

## Distribution status

The builder produces a **locally signed test build**. Gatekeeper rejected this build. Keep the release in draft. Do not disable system protections. Before a public release, sign nested executables and the app with Developer ID Application and hardened runtime, rebuild and sign the disk image, submit for [Apple notarization](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution), staple and verify the ticket. Regenerate checksums, test a fresh browser download on a separate Mac, check the Finder flow and schedule, and replace the test assets. Confirm the release tag targets the matching source before publishing.

The embedded interpreter uses an isolated search path. The image contains the project license and NOTICE, Python license, incorporated software notices and a description of runtime changes. The source-only workflow remains in [app/manage.py](../app/manage.py).
