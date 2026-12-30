# Organizador IAs

**English** · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md)

[![Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE) [![macOS checks](https://github.com/masporfirio/organizador-ias/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/masporfirio/organizador-ias/actions/workflows/ci.yml) [![CodeQL](https://github.com/masporfirio/organizador-ias/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/masporfirio/organizador-ias/actions/workflows/codeql.yml)

Use the skill with **any kind of AI, whether you use one, two or many**. Organize files from chat assistants, local models, coding agents or media generators. You can use the filing rules on their own, run the read-only auditor or build the optional macOS app.

**First visit?** [Download the project](#5-download-from-github) and [run the sample tests](#11-run-and-interpret-an-audit). You can try the tests without Codex, personal files or a background service.

[Set up the macOS app](#optional-macos-application) · [Install only the skill](#6-install-in-codex) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)

**Contents**

1. [Purpose](#1-purpose)
2. [What is included](#2-what-is-included)
3. [Supported workflows](#3-supported-workflows)
4. [Requirements](#4-requirements)
5. [Download from GitHub](#5-download-from-github)
6. [Install in Codex](#6-install-in-codex)
7. [Create the folders](#7-create-the-folders)
8. [Configure your AI tools](#8-configure-your-ai-tools)
9. [Everyday examples](#9-everyday-examples)
10. [Prompts to copy](#10-prompts-to-copy)
11. [Run and interpret an audit](#11-run-and-interpret-an-audit)
12. [Missing copies and version conflicts](#12-missing-copies-and-version-conflicts)
13. [Security and privacy](#13-security-and-privacy)
14. [Troubleshooting](#14-troubleshooting)
15. [Update or uninstall](#15-update-or-uninstall)
16. [Authorship, license and contributions](#16-authorship-license-and-contributions)

## 1. Purpose

Imagine a networking course with a repository, a PDF and notes from a chat. Keep one working copy of the repository. Save the PDF and notes where you can find them again. If another assistant joins later, point it to the same project.

## 2. What is included

| Component | What it does |
|---|---|
| [SKILL.md](SKILL.md) · [agents](agents/openai.yaml) | Gives Codex filing rules and a sample request. |
| [auditar.py](scripts/auditar.py) | Reads folders and compares selected entries with an existing index and saved state. |
| [Tests](tests/test_auditoria.py) | Simulate healthy and damaged collections in temporary folders. |
| [macOS app](app/) | Copies matching files, maintains the index, recovers missing copies and keeps different versions. [Installation](#optional-macos-application) |


## 3. Supported workflows

Use the native skill in Codex. With any other AI, paste the rules in chapter 8 as instructions or a prompt. Native skill support depends on the client. The app works with filenames and needs no AI account or API. The following six defaults are examples. You may select just one or choose your own labels.

```text
~/Documents/IAs/
├── Antigravity/
├── ChatGPT/
├── Claude/
├── Claude-Code/
├── Codex/
├── Gemini/
└── Compartilhados/
```

`Claude` and `Claude-Code` have separate folders. `Compartilhados` is a local convention for work involving several tools. It grants no permissions and shares nothing online.

## 4. Requirements

- **macOS** · Finder for manual setup and Terminal with zsh for the commands below. `~` means your home folder.
- **Codex** · Only needed to invoke the skill. Reading the guide and running the auditor do not require a Codex session.
- **Python 3.9+** · Required for audits and tests. Only the standard library is used. Check the version in Terminal. If missing, install [Python for macOS](https://www.python.org/downloads/macos/) and reopen Terminal.

```sh
python3 --version
```

## 5. Download from GitHub

1. Open the [original repository](https://github.com/masporfirio/organizador-ias) and select the `main` branch.
2. Select **Code → Download ZIP** and double-click the archive in Finder. See [GitHub’s guide](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives).
3. Open Terminal, type `cd` followed by a space, drag the extracted folder into Terminal and press Return. Run the check below. Keep this folder for tests and updates.

```sh
ls SKILL.md agents/openai.yaml scripts/auditar.py tests/test_auditoria.py LICENSE NOTICE
```

**Git alternative.** From a parent directory of your choice, run this once if Git is installed. All later commands assume you are inside the downloaded repository.

```sh
git clone https://github.com/masporfirio/organizador-ias.git &&
cd organizador-ias
```

## 6. Install in Codex

Choose **one** method. For a new [personal Codex skill](https://developers.openai.com/codex/skills/), use `~/.agents/skills/organizador-ias/`. If Codex already finds a copy in `~/.codex/skills/` or another location, keep it there and go to [updates](#15-update-or-uninstall).

### Finder

1. Press **⌘⇧G**, enter `~` and press Return. Use **⌘⇧.** to show hidden folders. Open or create `.agents` and then `skills` inside it. If Finder refuses a dot-prefixed name, use Terminal below.
2. Create `organizador-ias` inside `skills`. Copy `SKILL.md`, `agents/`, `scripts/`, `LICENSE` and `NOTICE` into it using **⌘C** and **⌘V**. Cancel any replacement prompt.

### Terminal

Run the whole block from the repository root. The final `mkdir` requires a new destination. Stop on any error.

```sh
dest="$HOME/.agents/skills/organizador-ias"
ls SKILL.md agents/openai.yaml scripts/auditar.py LICENSE NOTICE &&
mkdir -p "$HOME/.agents/skills" &&
mkdir "$dest" &&
cp -R SKILL.md agents scripts LICENSE NOTICE "$dest/" &&
cmp SKILL.md "$dest/SKILL.md" &&
cmp scripts/auditar.py "$dest/scripts/auditar.py" &&
echo OK
```

**Verify your installation.** Start a new Codex session, type `$organizador-ias` and try the first prompt in [chapter 10](#10-prompts-to-copy). If it is missing, restart Codex and check that `SKILL.md` is directly inside `organizador-ias`.

## 7. Create the folders

First check `~/Documents/IAs` with **⌘⇧G** in Finder. If it already contains projects or symbolic links, review their locations before adding anything. Reuse existing work. Never follow links into `IAs/Arquivo`.

### Optional macOS application

#### Disk image for macOS 13+ · Apple silicon and Intel

**Draft only.** Gatekeeper rejected this locally signed beta. Public downloads are on hold pending Developer ID signing and Apple notarization. Keep macOS protections enabled. Check [GitHub Releases](https://github.com/masporfirio/organizador-ias/releases) for availability.

For a **new installation** from a verified release, the disk image includes Python. You need no compiler, separate runtime or Codex account.

The local beta 2 preview picks a supported macOS language and remembers changes made in the language menu. English is the fallback. **Organized files** counts visible files directly in the configured tools’ `Recebidos` folders, including saved versions. It excludes folders and links. **Last run** shows changes in that run only. A second run can show zero new copies while the total stays the same.

1. Download the universal `.dmg` and its matching `.sha256` file from the same release. In Terminal, go to the download folder and run `shasum -a 256 -c Organizador-IAs-1.1.0-beta.2-universal.dmg.sha256`. Continue only if it reports `OK`.
2. Open the image, drag **Organizador IAs** to **Applications**, eject the image and open the installed copy. If the app or a profile already exists, stop and keep it. Cancel any replacement prompt.
3. Enter one, two or more comma-separated AI names, such as `LocalAI, ChatGPT`. Leave the workspace checkbox off unless you want extra project and skill links and eligible Codex and Claude copies. **Set Up** creates the profile and folders in your account.
4. Review Downloads, then click **Run Now**. Allow only the intended folder access. Check the last result and `~/Documents/IAs`. Try a file named `LocalAI-Chat-Sample.md` with that label enabled. Wait 60 seconds and run again. Check the copy under `LocalAI/Chats/Recebidos` and the original in Downloads.
5. After an `OK` result, **Enable Schedule** starts runs at login and every five minutes. **Disable Schedule** stops them. **Done** closes the window. Disable scheduling before removing the app. Preserve the profile and original files.

#### Alternative for developers · build from source

The following steps apply only to the source build, which runs in the background without a window. Use a standard account and a fresh installation. See [packaging](packaging/) to rebuild the disk image.

**1. Check requirements.** In Terminal at the repository root, verify that Apple Command Line Tools include Swift and `/usr/bin/python3` version 3.9 or later. If the tools are missing, install them with `xcode-select --install` and repeat the checks. The full test suite compiles a temporary app and simulates scheduling. It uses synthetic files only.

```sh
xcrun --find swiftc
/usr/bin/python3 --version
/usr/bin/python3 -IB -m unittest discover -s tests
```

**2. Pick exactly one command.** The installer creates the selected folders, `Compartilhados` and a local profile. It does not start synchronization. To compile only, run `/usr/bin/python3 -IB app/manage.py build` instead. This writes `build/Organizador IAs.app` without creating a profile.

| Selection | Terminal |
|---|---|
| One custom tool | `/usr/bin/python3 -IB app/manage.py install --tools LocalAI` |
| Two tools | `/usr/bin/python3 -IB app/manage.py install --tools ChatGPT LocalAI` |
| Three or more | `/usr/bin/python3 -IB app/manage.py install --tools LocalAI Studio-Art Codex` |
| Six defaults | `/usr/bin/python3 -IB app/manage.py install` |

Choose distinct labels with 1–48 ASCII letters or digits and optional single hyphens between groups. Avoid `Arquivo`, `Compartilhados`, `IAs`, `Recebidos`, category words, extensions and variants of built-in names. Choose a short alias for a name with spaces. For custom tools the download must start with the label and a hyphen, e.g. `LocalAI-Chat-DNS.md`. Mixed recognized labels are skipped. The six built-ins also accept older naming patterns.

**Privacy choice.** The default scans top-level Downloads and the selected local tree. Append `--native` at installation only if you also want links to known project and skill folders, including shared `.agents/skills`, and eligible copies from enabled Codex output and Claude scratch folders. Review those sources first. File filters cannot detect all private content. Local indexes can reveal filenames and paths. Keep them out of public repositories.

**3. Run once.** Review existing downloads first. Opening the app may copy eligible files, create links if enabled and update the index. It exits without a window. Grant only the requested folder access you intend. Inspect the status after it finishes, then run the auditor.

```sh
open -W "$HOME/Applications/Organizador IAs.app"
cat "$HOME/Library/Application Support/OrganizadorIAs/estado-app.txt"
python3 -IB scripts/auditar.py --verificar-atalhos --verificar-copias
```

`OK` indicates a completed cycle. For `Partial` check `ultima-execucao.json`. For `Failed` inspect `ultimo-erro-app.txt` and check access, profile and index integrity. Check the timestamp before relying on an old report. To test a copy, save a harmless text file with your enabled prefix in Downloads, wait at least 60 seconds and run again. Check both the original and the copy in `<Tool>/Chats/Recebidos/` for a `-Chat-` example.

**4. Optional schedule.** After a successful manual run, `/usr/bin/python3 -IB app/manage.py enable` registers a per-user LaunchAgent at login and every five minutes. Check `launchctl print "gui/$(id -u)/local.organizador-ias"`. Stop this installation’s schedule with `/usr/bin/python3 -IB app/manage.py disable` before uninstalling. A manual run needs no LaunchAgent.

| Under each assistant | What belongs here | Example |
|---|---|---|
| `Projetos/` | Ongoing work | `Projetos/Rede-Lab/` |
| `Trabalhos/` | Standalone deliverables | `Trabalhos/Guia-DNS.pdf` |
| `Chats/` | Short summaries | `Chats/Chat-DNS-2026-01-15.md` |
| `Skills/` | Personal skills or links | `Skills/revisao/` |

**Manual setup only.** Skip this block if you use the installer above. In Finder, create just your chosen tools and four categories per tool. For a new tree, you can instead edit the `for tool in` line below and run the entire block. It stops if `IAs` exists.

```sh
(
  set -e
  umask 077
  root="$HOME/Documents/IAs"
  mkdir "$root"
  mkdir "$root/Compartilhados"
  for tool in Antigravity ChatGPT Claude Claude-Code Codex Gemini
  do
    mkdir "$root/$tool"
    for category in Projetos Trabalhos Chats Skills
    do
      mkdir "$root/$tool/$category"
    done
  done
  echo OK
)
```

Expect four categories per tool plus `Compartilhados`. One tool gives 4 categories, two give 8 and six give 24. Only the app generates index and state files.

## 8. Configure your AI tools

1. Pick your tool. The table gives six examples. For others, use the client's instruction field or a chat prompt. Keep a private backup of existing rules before editing.
2. Replace `<TOOL>` in both places with the exact folder name. Append the text to existing instructions and save. If a setting is unavailable, paste it into the current conversation.

```text
Use ~/Documents/IAs/<TOOL>/ for new local work when authorized.
Reuse existing projects. Choose Projetos, Trabalhos, Chats or Skills.
For a new multi-tool project prefer ~/Documents/IAs/Compartilhados/.
For downloads, start the actual filename with <TOOL>- and a category.
Keep originals. Avoid IAs/Arquivo. Report only writes you verified.
```

| Folder and official guide | Where to apply the rule |
|---|---|
| [ChatGPT](https://help.openai.com/en/articles/8096356-chatgpt-custom-instructions) | Settings → Personalization → Custom instructions → ChatGPT. Enable if prompted. |
| [Codex](https://developers.openai.com/codex/skills/) | Install once using chapter 6 and invoke `$organizador-ias`. The skill already contains the routing rules. |
| [Gemini](https://support.google.com/gemini/answer/16598625?hl=en&co=GENIE.Platform%3DDesktop) | Settings → Personal Intelligence → Instructions for Gemini → Add. |
| [Antigravity](https://antigravity.google/docs/rules/) | For global rules, append to `~/.gemini/GEMINI.md`. Review other tools using that file before editing. |
| [Claude](https://support.claude.com/en/articles/10185728-use-claude-s-personalization-features) | Settings → Your Claude → Instructions. Older layouts use Account. |
| [Claude-Code](https://code.claude.com/docs/en/memory) | Append to the user file `~/.claude/CLAUDE.md` or its equivalent under `CLAUDE_CONFIG_DIR`. |

**Verify in a new chat.** Ask where a standalone DNS guide would go without creating anything. For Claude Code, expect `Claude-Code/Trabalhos/`. Instructions alone grant no access to the Mac. Menu labels may vary by account and version.

## 9. Everyday examples

**Local work.** A new shared lab goes in `Compartilhados/Rede-Lab/`. If an existing repository lives elsewhere, keep its location. For a one-off file with write permission, save directly to `Codex/Trabalhos/Guia-DNS.md` and reopen it to check the contents.

**Downloads.** Use the actual filename, including one assistant and a category. Keep the Portuguese category keywords even when the file is in English or German. With the optional app the following copies are expected. Without it, file the download manually after checking for existing versions.

| Download | Destination under `~/Documents/IAs/` |
|---|---|
| `ChatGPT-Projeto-Rede.zip` | `ChatGPT/Projetos/Recebidos/` |
| `Codex-Trabalho-DNS.pdf` | `Codex/Trabalhos/Recebidos/` |
| `Gemini-Chat-DNS-2026-01-15.md` | `Gemini/Chats/Recebidos/` |
| `Claude-Code-Skill-Revisao.zip` | `Claude-Code/Skills/Recebidos/` |

## 10. Prompts to copy

**Check the rules**

```text
Use $organizador-ias. Without inspecting my personal files or making changes, give the local path and download filename for a standalone DNS guide by Codex.
```

**Plan a shared project**

```text
Use $organizador-ias. Look for Rede-Lab only in authorized project folders. If there are multiple matches, show the paths. Suggest one location for two assistants. Do not write anything.
```

**Audit existing records**

```text
Use $organizador-ias to check folders, the index and the latest cycle in read-only mode. Separate warnings from skipped checks. Do not sync, repair or change permissions.
```

## 11. Run and interpret an audit

### Sample tests

From the downloaded repository, run the eight tests. They create and clean up temporary folders, including broken links and missing copies. Expect `Ran 8 tests` and `OK`. That result covers the test cases only.

```sh
python3 -IB tests/test_auditoria.py
```

### Local audit

For a basic check run the first command and immediately display its exit status. Use the second block only with permission to read the link targets’ metadata and the contents of regular files in `Recebidos`.

```sh
python3 -IB scripts/auditar.py
echo $?
```

```sh
python3 -IB scripts/auditar.py --verificar-atalhos --verificar-copias
```

`--home` takes an authorized home directory containing `Documents` and `Library`. Do not pass `IAs` itself. The auditor expects `00-Guia.txt` and `01-Indice.txt` in `~/Documents/IAs/` plus `estado.json` and `ultima-execucao.json` in `~/Library/Application Support/OrganizadorIAs/`.

The auditor reads `tools.json` from the app’s support folder. Without a profile it assumes the six defaults. To check a custom tree use `python3 -IB scripts/auditar.py --tools LocalAI Studio-Art`. A subset may differ from the full index. The six-tool report retains `pastas_de_24` for compatibility.

**Example excerpt for a new six-tool tree without the app**

```json
{
  "pastas_encontradas": 24,
  "pastas_esperadas": 24,
  "pastas_de_24": 24,
  "compartilhados": true,
  "destinos_confirmados": null,
  "hashes_confirmados": null,
  "avisos": {
    "guia_indice_ou_estado_nao_verificavel": 1,
    "ultimo_ciclo_nao_verificavel": 1
  }
}
```

| JSON | Interpretation |
|---|---|
| `pastas_encontradas` / `pastas_esperadas` / `compartilhados` | Accessible and expected category counts and shared folder availability. |
| `registros` / `ultimo_ciclo_local` | Selected entries on disk and time of the last recorded run. |
| `atalhos` / `destinos_confirmados` | Links seen and targets verified with `--verificar-atalhos`. |
| `arquivos_recebidos` / `hashes_confirmados` | Files seen and matches by inode and SHA-256 against saved state with `--verificar-copias`. |

`null` means skipped or unavailable. Exit `0` means no warnings in the checks performed. Exit `1` with JSON means warnings or incomplete checks. In the example the folders are present, but no app records are available. An empty `avisos` does not certify every project or backup.

## 12. Missing copies and version conflicts

1. **Keep both versions.** Locate the source and destination, including filenames with suffixes. Back up the files privately before any repair. If the original is gone, look for a verified backup.
2. **Compare contents.** Replace both example paths with actual files. Matching first columns indicate matching SHA-256 hashes. A filename or a short suffix alone cannot establish identity.

```sh
shasum -a 256 "$HOME/Downloads/Codex-Trabalho-DNS.pdf" "$HOME/Documents/IAs/Codex/Trabalhos/Recebidos/Codex-Trabalho-DNS.pdf"
```

3. **With the optional app**, leave the eligible original at the top level of Downloads. The reference setup waits at least 60 seconds after modification and runs about every five minutes during an active session. Check after the next eligible run. Distinct content may produce 12 or 24 hash characters and then a number such as `-2`.
4. **Without the app**, copy a verified source to an unused name in the intended category using Finder. Cancel any replacement prompt. Reopen the copy and compare hashes. The auditor cannot restore files or register a manual copy. Never edit the index or state to silence a warning.

## 13. Security and privacy

Automated tests use temporary data. [Verify the source](SECURITY.md#verify-the-source) or [report a vulnerability privately](https://github.com/masporfirio/organizador-ias/security/advisories/new). The test image is discarded. The DMG remains a draft.

- The Python auditor reads locally and makes no network requests. Check what your assistant can access before sharing a report in a chat. Redact personal paths and never post credentials, private logs or conversation histories.
- Grant only the access needed for the requested check. Avoid administrator privileges. A symbolic link points to the original. Keep an independent backup and test restoration before reorganizing files.
- Review instructions and scripts before enabling them. File organization does not move conversations between online projects.

## 14. Troubleshooting

| Symptom | Next check |
|---|---|
| `File exists` | Stop. Check the existing destination and follow chapter 15. |
| `can't open file` | Return to the extracted folder and repeat the `ls` check in chapter 5. |
| `pastas_ausentes_ou_inacessiveis` | Check spelling, folder access and the home directory. Redirected categories may be refused. |
| `atalhos_sem_destino` / `atalhos_nao_verificaveis` | Check whether the original exists. Targets outside the home folder or behind other links can be skipped. |
| `indice_diverge_do_disco` / `indice_diverge_do_estado` | Wait for a complete app cycle. Compare the inventory again before any repair. |
| `hashes_ausentes_ou_divergentes` / `arquivos_sem_correspondencia` | Follow chapter 12. A new inode after a restore can cause a warning even with identical bytes. |
| `rever_horario_do_ciclo_ou_repouso` | Check the clock and sleep history. The recorded cycle is older than 15 minutes or more than one minute ahead. |
| `conflitos_pendentes` / `downloads_sem_acesso` | Check permissions and active writes. Leave competing versions intact. Retry the audit after the next cycle. |

## 15. Update or uninstall

**Update**

1. Download a fresh copy into a separate folder. Review the [changes](https://github.com/masporfirio/organizador-ias/commits/main/) and run chapter 11’s tests there.
2. Locate the active skill. If it is a link or a managed installation, use the original installer or source location. Otherwise back up the entire skill outside discovery folders. Verify the copy and review local edits.
3. For a manual installation, move the old skill to a private location outside the search path and repeat chapter 6 at the same installation path. If your path differs from the example, use Finder. Test in a new session. To roll back, set the new copy aside and return the previous folder to its original location.

**Uninstall**

Move only the manually installed `organizador-ias` folder out of the skills directory. Restart Codex and check the skill list. Remove only instructions you added in chapter 8. Leave `~/Documents/IAs`, original projects and other skills intact. The optional app keeps its own schedule.

**App lifecycle.** If scheduling is enabled, disable it first. Back up `~/Library/Application Support/OrganizadorIAs`, `~/Documents/IAs` and the app. For an update of this public version, build from a fresh checkout, keep the old bundle outside Applications and copy the new bundle to `~/Applications/Organizador IAs.app`. Run once and verify before rescheduling. To uninstall, move the public app out of Applications. Keep the data and original projects. Removing the skill alone does not stop the app.

## 16. Authorship, license and contributions

Copyright 2026 [Marcelo Porfirio](https://github.com/masporfirio) · [Original repository](https://github.com/masporfirio/organizador-ias)

Developed with the assistance of AI tools. This independent project has no official affiliation with the vendors mentioned. Trademarks belong to their owners.

The app, skill, auditor, tests and documentation are available under the [Apache License 2.0](LICENSE), including for commercial use and modification. When redistributing, include the license, retain applicable credits from [NOTICE](NOTICE) and prominently mark changed files. See [section 4](https://www.apache.org/licenses/LICENSE-2.0) for the full conditions.

[Open an issue](https://github.com/masporfirio/organizador-ias/issues) with fictional data, reproduction steps and expected results. For a pull request, describe the change, add tests for new behavior and run the test suite. Keep all three manuals in sync.
