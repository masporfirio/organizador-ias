# Organizador IAs

**English** · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md)

[![Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

A Codex skill and a read-only Python tool for organizing files from six AI assistants on macOS. Find an existing project, choose where to save a new file, or check a local collection under `~/Documents/IAs`.

**First visit?** [Download the project](#5-download-from-github) and [run the sample tests](#11-run-and-interpret-an-audit). You can try the tests without Codex, personal files or a background service.

**Contents**

1. [Purpose](#1-purpose)
2. [What is included](#2-what-is-included)
3. [Supported workflows](#3-supported-workflows)
4. [Requirements](#4-requirements)
5. [Download from GitHub](#5-download-from-github)
6. [Install in Codex](#6-install-in-codex)
7. [Create the folders](#7-create-the-folders)
8. [Configure the six assistants](#8-configure-the-six-assistants)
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
| [SKILL.md](SKILL.md) · [agents](agents/openai.yaml) | Gives Codex filing rules and a sample request. The original instructions are in Portuguese. |
| [auditar.py](scripts/auditar.py) | Reads folders and compares selected entries with an existing index and saved state. |
| [Tests](tests/test_auditoria.py) | Simulate healthy and damaged collections in temporary folders. |

> **Separate local app.** The app that watches Downloads, creates the index and recovers copies is **not included**. This repository does not install a background service. The skill and tests work independently. A full audit requires records from a compatible installation.

## 3. Supported workflows

Only Codex loads this package in the workflow described here. The other five tools can follow the same naming rules through instructions or prompts. Use these exact folder names in every language.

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

| Under each assistant | What belongs here | Example |
|---|---|---|
| `Projetos/` | Ongoing work | `Projetos/Rede-Lab/` |
| `Trabalhos/` | Standalone deliverables | `Trabalhos/Guia-DNS.pdf` |
| `Chats/` | Short summaries | `Chats/Chat-DNS-2026-01-15.md` |
| `Skills/` | Personal skills or links | `Skills/revisao/` |

In Finder, create the folders in [chapter 3](#3-supported-workflows) under `Documents/IAs` and the four categories above under each assistant. Alternatively, **only for a new collection**, run this block. It stops if `IAs` exists.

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

Expect 24 category folders plus `Compartilhados`. This creates directories only. Leave index and state files to the separate app.

## 8. Configure the six assistants

1. Choose a tool from the table. Preserve a private copy of existing instructions before editing.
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

**Downloads.** Use the actual filename, including one assistant and a category. Keep the Portuguese category keywords even when the file is in English or German. With the separate app the following copies are expected. Without it, file the download manually after checking for existing versions.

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

**Example excerpt for a new tree without the app**

```json
{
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
| `pastas_de_24` / `compartilhados` | Number of accessible category folders and availability of the shared folder. |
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

3. **With the separate app**, leave the eligible original at the top level of Downloads. The reference setup waits at least 60 seconds after modification and runs about every five minutes during an active session. Check after the next eligible run. Distinct content may produce 12 or 24 hash characters and then a number such as `-2`.
4. **Without the app**, copy a verified source to an unused name in the intended category using Finder. Cancel any replacement prompt. Reopen the copy and compare hashes. The auditor cannot restore files or register a manual copy. Never edit the index or state to silence a warning.

## 13. Security and privacy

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

Move only the manually installed `organizador-ias` folder out of the skills directory. Restart Codex and check the skill list. Remove only instructions you added in chapter 8. Leave `~/Documents/IAs`, original projects and other skills intact. The separate app keeps its own schedule.

## 16. Authorship, license and contributions

Copyright 2026 [Marcelo Porfirio](https://github.com/masporfirio) · [Original repository](https://github.com/masporfirio/organizador-ias)

Developed with the assistance of AI tools. This independent project has no official affiliation with the vendors mentioned. Trademarks belong to their owners.

The skill, auditor, tests and documentation are available under the [Apache License 2.0](LICENSE), including for commercial use and modification. When redistributing, include the license, retain applicable credits from [NOTICE](NOTICE) and prominently mark changed files. See [section 4](https://www.apache.org/licenses/LICENSE-2.0) for the full conditions.

[Open an issue](https://github.com/masporfirio/organizador-ias/issues) with fictional data, reproduction steps and expected results. For a pull request, describe the change, add tests for new behavior and run the test suite. Keep all three manuals in sync.
