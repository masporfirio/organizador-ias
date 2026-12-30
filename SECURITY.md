# Security policy

## Report a problem privately

Use [Report a vulnerability](https://github.com/masporfirio/organizador-ias/security/advisories/new). Include the commit or version, macOS version, affected component, expected behavior and minimal steps using fictional data. Keep sensitive reports out of public issues and pull requests. Remove real paths, filenames, account details, logs, signing material and chat history. If a credential was exposed, revoke it with its provider first.

We review reports against the current main branch. There is no supported public DMG yet. Use [Issues](https://github.com/masporfirio/organizador-ias/issues) for ordinary bugs with synthetic examples.

## Local access

The auditor reads local metadata and can optionally verify links and file hashes. The organizer copies eligible downloads and maintains an index. Extra workspace scans and scheduling are opt-in. Review permissions and keep a separate backup. Filenames, paths and local state can reveal sensitive information.

## Build and release safeguards

- Pull requests run tests on temporary data with a read-only checkout. CodeQL checks Python, Swift, C and GitHub Actions. Dependabot proposes action updates for review. Review bundled CPython releases separately and update the package URL and trusted digest together.
- The [macOS workflow](.github/workflows/ci.yml) runs on standard public runners. It checks the Python installer digest and signature, verifies the test image, mounts it read-only and tests the bundled code. No DMG is uploaded. No workflow has release write permission.
- Only a successful build on the original repository's main branch can start the separate provenance job. It receives digests, has no checkout and records attestations for the source archive and that run's temporary image. A rebuild can have a different image hash. The existing draft and any later signed image require independent verification.
- Gatekeeper rejected the locally signed beta. Keep system protections enabled. Follow the [distribution checklist](packaging/README.md#distribution-status) before any publication. A maintainer must separately approve and publish a signed, notarized release.

## Verify the source

Use a clean clone and select a main-branch commit with a successful provenance job. With Git and the authenticated GitHub CLI, run these commands from the repository root in a shell with a fresh temporary directory.

```sh
dir=$(mktemp -d) &&
commit=$(git rev-parse HEAD) &&
git -c tar.umask=0000 archive --format=tar --prefix=organizador-ias/ "$commit" > "$dir/organizador-ias.tar" &&
gh attestation verify "$dir/organizador-ias.tar" \
  --repo masporfirio/organizador-ias \
  --signer-workflow masporfirio/organizador-ias/.github/workflows/ci.yml \
  --source-ref refs/heads/main --source-digest "$commit"
```

This checks the archived commit. It excludes local edits and untracked files. Stop if verification fails. An attestation establishes provenance. Apple signing and notarization are separate checks.

## Português

[Relate uma vulnerabilidade em particular](https://github.com/masporfirio/organizador-ias/security/advisories/new). Use dados fictícios e retire informações pessoais. Os comandos acima verificam o código do commit. A imagem temporária de teste é descartada. O DMG continua em rascunho até a assinatura e a notarização da Apple.

## Deutsch

[Eine Sicherheitslücke vertraulich melden](https://github.com/masporfirio/organizador-ias/security/advisories/new). Nutze fiktive Beispiele und entferne persönliche Daten. Die Befehle oben prüfen den Quellcode des Commits. Das temporäre Test-Image wird verworfen. Das DMG bleibt bis zur Signierung und Notarisierung durch Apple ein Entwurf.
