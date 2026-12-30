# Organizador IAs

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · **Deutsch**

[![Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE) [![macOS checks](https://github.com/masporfirio/organizador-ias/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/masporfirio/organizador-ias/actions/workflows/ci.yml) [![CodeQL](https://github.com/masporfirio/organizador-ias/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/masporfirio/organizador-ias/actions/workflows/codeql.yml)

Der Skill eignet sich **für jede Art von KI, ob du eine, zwei oder mehrere nutzt**. Ordne Dateien aus Chats, lokalen Modellen, Programmierassistenten oder Mediengeneratoren. Nutze die Ablageregeln allein, starte das Prüfprogramm im Lesemodus oder kompiliere die optionale macOS-App.

**Zum ersten Mal hier?** [Projekt herunterladen](#5-download-über-github) und [Beispieltests ausführen](#11-prüfung-und-auswertung). Die Tests funktionieren ohne Codex, persönliche Dateien oder Hintergrunddienst.

[macOS-App einrichten](#optionale-macos-app) · [Nur den Skill installieren](#6-installation-in-codex) · [Sicherheit](SECURITY.md) · [Änderungen](CHANGELOG.md)

**Inhalt**

1. [Ziel](#1-ziel)
2. [Funktionsumfang](#2-funktionsumfang)
3. [Unterstützte Arbeitsweisen](#3-unterstützte-arbeitsweisen)
4. [Voraussetzungen](#4-voraussetzungen)
5. [Download über GitHub](#5-download-über-github)
6. [Installation in Codex](#6-installation-in-codex)
7. [Ordnerstruktur anlegen](#7-ordnerstruktur-anlegen)
8. [KI-Werkzeuge einrichten](#8-ki-werkzeuge-einrichten)
9. [Beispiele für den Alltag](#9-beispiele-für-den-alltag)
10. [Prompts zum Kopieren](#10-prompts-zum-kopieren)
11. [Prüfung und Auswertung](#11-prüfung-und-auswertung)
12. [Fehlende Kopien und Versionskonflikte](#12-fehlende-kopien-und-versionskonflikte)
13. [Sicherheit und Datenschutz](#13-sicherheit-und-datenschutz)
14. [Fehlerbehebung](#14-fehlerbehebung)
15. [Aktualisierung und Deinstallation](#15-aktualisierung-und-deinstallation)
16. [Urheberschaft, Lizenz und Beiträge](#16-urheberschaft-lizenz-und-beiträge)

## 1. Ziel

Ein Netzwerkkurs umfasst ein Repository, eine PDF-Datei und Gesprächsnotizen. Verwende ein einziges Arbeitsverzeichnis für das Repository. Lege PDF und Notizen so ab, dass du sie wiederfindest. Kommt ein weiterer Assistent hinzu, verweise ihn auf dasselbe Projekt.

## 2. Funktionsumfang

| Bestandteil | Aufgabe |
|---|---|
| [SKILL.md](SKILL.md) · [agents](agents/openai.yaml) | Enthält Ablageregeln und eine Beispielanfrage für Codex. |
| [auditar.py](scripts/auditar.py) | Liest Verzeichnisse und vergleicht ausgewählte Einträge mit Index und gespeichertem Zustand. |
| [Tests](tests/test_auditoria.py) | Simulieren intakte und fehlerhafte Ablagen in temporären Ordnern. |
| [macOS-App](app/) | Kopiert passende Dateien, aktualisiert den Index, stellt fehlende Kopien wieder her und bewahrt unterschiedliche Versionen. [Installation](#optionale-macos-app) |


## 3. Unterstützte Arbeitsweisen

Nutze den Skill direkt in Codex. Bei jeder anderen KI kannst du die Regeln aus Kapitel 8 als Anweisungen oder Prompt einfügen. Die native Unterstützung hängt vom jeweiligen Client ab. Die App arbeitet mit Dateinamen und braucht weder KI-Konto noch API. Die folgenden sechs Einträge sind Beispiele. Du kannst einen einzelnen oder eigene Namen wählen.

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

`Claude` und `Claude-Code` haben getrennte Ordner. `Compartilhados` ist der lokale Ordner für gemeinsame Projekte mehrerer Werkzeuge. Er vergibt keine Zugriffsrechte und veröffentlicht keine Dateien.

## 4. Voraussetzungen

- **macOS** · Finder für die manuelle Einrichtung und Terminal mit zsh für die folgenden Befehle. `~` steht für deinen Benutzerordner.
- **Codex** · Nur zum Aufrufen des Skills erforderlich. Anleitung und Prüfprogramm lassen sich auch ohne Codex nutzen.
- **Python ab 3.9** · Voraussetzung für Prüfungen und Tests. Die Standardbibliothek genügt. Prüfe die Version im Terminal. Falls nötig, installiere [Python für macOS](https://www.python.org/downloads/macos/) und öffne das Terminal erneut.

```sh
python3 --version
```

## 5. Download über GitHub

1. Öffne das [Originalrepository](https://github.com/masporfirio/organizador-ias) und wähle den Branch `main`.
2. Wähle **Code → Download ZIP** und öffne die ZIP-Datei im Finder mit einem Doppelklick. Siehe [GitHub-Anleitung](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives).
3. Öffne das Terminal, tippe `cd` mit einem Leerzeichen, ziehe den entpackten Ordner ins Terminal und drücke die Eingabetaste. Prüfe den Inhalt mit dem folgenden Befehl. Bewahre diesen Ordner für Tests und Updates auf.

```sh
ls SKILL.md agents/openai.yaml scripts/auditar.py tests/test_auditoria.py LICENSE NOTICE
```

**Alternative mit Git.** Falls Git installiert ist, führe diese Befehle einmal im gewünschten übergeordneten Ordner aus. Alle weiteren Befehle setzen das heruntergeladene Repository als Arbeitsverzeichnis voraus.

```sh
git clone https://github.com/masporfirio/organizador-ias.git &&
cd organizador-ias
```

## 6. Installation in Codex

Wähle **eine** Methode. Verwende für einen neuen [persönlichen Codex-Skill](https://developers.openai.com/codex/skills/) den Pfad `~/.agents/skills/organizador-ias/`. Erkennt Codex bereits eine Kopie in `~/.codex/skills/` oder an einem anderen Ort, behalte diesen Speicherort bei und lies den Abschnitt [Aktualisierung](#15-aktualisierung-und-deinstallation).

### Finder

1. Drücke **⌘⇧G**, gib `~` ein und bestätige. Mit **⌘⇧.** blendest du versteckte Ordner ein. Öffne oder erstelle `.agents` und darin `skills`. Akzeptiert der Finder den führenden Punkt nicht, nutze das Terminal.
2. Erstelle `organizador-ias` unter `skills`. Kopiere `SKILL.md`, `agents/`, `scripts/`, `LICENSE` und `NOTICE` mit **⌘C** und **⌘V** hinein. Brich ab, falls der Finder Dateien ersetzen möchte.

### Terminal

Führe den gesamten Block im Stammverzeichnis des Repositorys aus. Das letzte `mkdir` verlangt ein neues Ziel. Halte bei Fehlern an.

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

**Kontrolle für beide Methoden.** Öffne eine neue Codex-Sitzung, tippe `$organizador-ias` und probiere die erste Anfrage aus [Kapitel 10](#10-prompts-zum-kopieren). Falls der Skill fehlt, starte Codex neu und prüfe, ob `SKILL.md` direkt in `organizador-ias` liegt.

## 7. Ordnerstruktur anlegen

Prüfe zuerst `~/Documents/IAs` im Finder mit **⌘⇧G**. Prüfe bei bestehenden Projekten und symbolischen Links die Ziele, bevor du etwas hinzufügst. Nutze vorhandene Projekte weiter. Folge niemals Links nach `IAs/Arquivo`.

### Optionale macOS-App

#### Disk-Image für macOS 13 oder höher · Apple Silicon und Intel

**Nur als Entwurf.** Gatekeeper hat diese lokal signierte Beta abgelehnt. Der öffentliche Download wartet auf die Developer-ID-Signatur und die Notarisierung durch Apple. Lass die Schutzfunktionen von macOS aktiviert. Prüfe die Verfügbarkeit auf [GitHub Releases](https://github.com/masporfirio/organizador-ias/releases).

Für eine **Neuinstallation** mit einer geprüften Version enthält das DMG bereits Python. Du brauchst weder einen Compiler noch eine separate Python-Installation oder ein Codex-Konto.

Die lokale Vorschau der Beta 2 verwendet eine unterstützte macOS-Sprache und speichert die Auswahl im Sprachmenü. Die Ausweichsprache ist Englisch. **Organisierte Dateien** zählt sichtbare Dateien direkt in den Ordnern `Recebidos` der eingerichteten KI-Tools, einschließlich gespeicherter Versionen. Ordner und Verknüpfungen bleiben unberücksichtigt. **Letzter Lauf** zeigt nur die Änderungen dieses Laufs. Bei einem zweiten Lauf kann die Gesamtzahl gleich bleiben, auch wenn keine neuen Kopien entstehen.

1. Lade die universelle `.dmg`-Datei und die passende `.sha256`-Datei aus derselben Version herunter. Wechsle im Terminal in den Download-Ordner und führe `shasum -a 256 -c Organizador-IAs-1.1.0-beta.2-universal.dmg.sha256` aus. Fahre nur bei `OK` fort.
2. Öffne das Image, ziehe **Organizador IAs** nach **Programme**, wirf das Image aus und öffne die installierte Kopie. Falls bereits eine App oder ein Profil existiert, behalte die Installation und brich jeden Ersetzungsvorgang ab.
3. Gib eine, zwei oder mehr KIs durch Kommas getrennt ein, etwa `LocalAI, ChatGPT`. Aktiviere das Kontrollkästchen nur für zusätzliche Projekt- und Skill-Verknüpfungen und passende Kopien aus Codex und Claude. **Einrichten** legt dein Profil und die Ordner an.
4. Prüfe Downloads und klicke auf **Jetzt starten**. Erlaube nur die gewünschten Ordnerzugriffe. Prüfe das Ergebnis und `~/Documents/IAs`. Lege bei aktivem LocalAI eine Datei `LocalAI-Chat-Sample.md` in Downloads ab. Warte 60 Sekunden und starte erneut. Prüfe die Kopie in `LocalAI/Chats/Recebidos` und das Original in Downloads.
5. Nach einem `OK` startet **Zeitplan aktivieren** die Ausführung bei der Anmeldung und alle fünf Minuten. **Zeitplan deaktivieren** beendet den Zeitplan. **Fertig** schließt das Fenster. Deaktiviere den Zeitplan vor der Deinstallation. Bewahre das Profil und die Originaldateien auf.

#### Alternative für Entwickler · aus dem Quellcode kompilieren

Die folgenden Schritte gelten nur für die im Terminal kompilierte Version, die ohne Fenster im Hintergrund läuft. Verwende ein normales Konto und eine Neuinstallation. Die Anleitung für das Disk-Image findest du in [packaging](packaging/).

**1. Voraussetzungen prüfen.** Prüfe im Terminal im Stammverzeichnis des Repositorys, ob die Apple Command Line Tools Swift und `/usr/bin/python3` ab Version 3.9 enthalten. Fehlen die Werkzeuge, installiere sie mit `xcode-select --install` und prüfe erneut. Die vollständige Testsuite kompiliert eine temporäre App und simuliert die Zeitplanung mit Testdaten.

```sh
xcrun --find swiftc
/usr/bin/python3 --version
/usr/bin/python3 -IB -m unittest discover -s tests
```

**2. Genau einen Befehl wählen.** Die Installation erstellt die gewünschten Ordner, `Compartilhados` und ein lokales Profil. Die Synchronisation bleibt ausgeschaltet. Zum reinen Kompilieren verwende `/usr/bin/python3 -IB app/manage.py build`. Das erzeugt `build/Organizador IAs.app` ohne Profil.

| Auswahl | Terminal |
|---|---|
| Ein eigenes Werkzeug | `/usr/bin/python3 -IB app/manage.py install --tools LocalAI` |
| Zwei Werkzeuge | `/usr/bin/python3 -IB app/manage.py install --tools ChatGPT LocalAI` |
| Drei oder mehr | `/usr/bin/python3 -IB app/manage.py install --tools LocalAI Studio-Art Codex` |
| Sechs Standardwerkzeuge | `/usr/bin/python3 -IB app/manage.py install` |

Wähle eindeutige Kürzel aus 1–48 ASCII-Buchstaben oder Ziffern mit optionalen einzelnen Bindestrichen zwischen Gruppen. Vermeide `Arquivo`, `Compartilhados`, `IAs`, `Recebidos`, Kategorien, Dateiendungen und Varianten der Standardnamen. Verwende bei Leerzeichen ein kurzes Kürzel. Bei eigenen Werkzeugen muss der Download mit dem Kürzel und Bindestrich beginnen, z. B. `LocalAI-Chat-DNS.md`. Dateien mit mehreren erkannten Namen werden übersprungen. Die sechs Standardwerkzeuge unterstützen auch ältere Namensmuster.

**Datenschutz.** Standardmäßig prüft die App die oberste Ebene von Downloads und die ausgewählte lokale Ablage. Ergänze bei der Installation `--native` nur für Verweise auf bekannte Projekte und Skills einschließlich gemeinsamer `.agents/skills` sowie geeignete Kopien aus Codex-Ausgaben und temporären Claude-Ordnern, sofern aktiviert. Prüfe diese Quellen vorab. Filter erkennen nicht alle privaten Inhalte. Lokale Indizes können Dateinamen und Pfade offenlegen. Halte sie aus öffentlichen Repositorys fern.

**3. Einmal ausführen.** Prüfe zunächst vorhandene Downloads. Beim Öffnen kann die App passende Dateien kopieren, optional Links erstellen und den Index aktualisieren. Sie endet ohne Fenster. Erlaube nur die gewünschten Ordnerzugriffe. Prüfe danach den Status und starte die Prüfung.

```sh
open -W "$HOME/Applications/Organizador IAs.app"
cat "$HOME/Library/Application Support/OrganizadorIAs/estado-app.txt"
python3 -IB scripts/auditar.py --verificar-atalhos --verificar-copias
```

`OK` kennzeichnet einen abgeschlossenen Lauf. Bei `Partial` prüfe `ultima-execucao.json`. Bei `Failed` prüfe `ultimo-erro-app.txt` sowie Zugriff, Profil und Index. Beachte den Zeitstempel älterer Berichte. Speichere zum Test eine harmlose Textdatei mit dem ausgewählten Präfix in Downloads, warte mindestens 60 Sekunden und starte erneut. Prüfe bei `-Chat-` das Original und die Kopie in `<Tool>/Chats/Recebidos/`.

**4. Optionaler Zeitplan.** Nach einem erfolgreichen manuellen Durchlauf registriert `/usr/bin/python3 -IB app/manage.py enable` einen LaunchAgent für die Anmeldung und alle fünf Minuten. Prüfe ihn mit `launchctl print "gui/$(id -u)/local.organizador-ias"`. Beende den Zeitplan dieser Installation vor der Deinstallation mit `/usr/bin/python3 -IB app/manage.py disable`. Für den manuellen Start ist kein LaunchAgent nötig.

| Je Assistent | Verwendung | Beispiel |
|---|---|---|
| `Projetos/` | Laufende Projekte | `Projetos/Rede-Lab/` |
| `Trabalhos/` | Einzelne Ergebnisse | `Trabalhos/Guia-DNS.pdf` |
| `Chats/` | Kurze Zusammenfassungen | `Chats/Chat-DNS-2026-01-15.md` |
| `Skills/` | Eigene Skills oder Verweise | `Skills/revisao/` |

**Manuelle Einrichtung.** Überspringe diesen Block, wenn du den Installer oben verwendest. Erstelle im Finder nur die gewünschten Werkzeuge mit jeweils vier Kategorien. Für eine neue Ablage kannst du auch die Zeile `for tool in` anpassen und den ganzen Block ausführen. Er bricht ab, wenn `IAs` bereits existiert.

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

Pro Werkzeug entstehen vier Kategorien, dazu kommt `Compartilhados`. Ein Werkzeug ergibt 4 Kategorien, zwei ergeben 8 und sechs ergeben 24. Nur die App erzeugt Index und Statusdateien.

## 8. KI-Werkzeuge einrichten

1. Wähle dein Werkzeug. Die Tabelle zeigt sechs Beispiele. Für andere nutze das Anweisungsfeld oder einen Chat-Prompt. Sichere vorhandene Regeln vor dem Bearbeiten privat.
2. Ersetze `<TOOL>` an beiden Stellen durch den genauen Ordnernamen. Hänge den Text an vorhandene Anweisungen an und speichere ihn. Fehlt die Einstellung, füge ihn direkt in die Unterhaltung ein.

```text
Nutze für neue lokale Arbeiten mit Erlaubnis ~/Documents/IAs/<TOOL>/.
Verwende bestehende Projekte weiter. Wähle Projetos, Trabalhos, Chats oder Skills.
Nutze für neue Projekte mit mehreren Assistenten bevorzugt ~/Documents/IAs/Compartilhados/.
Beginne den tatsächlichen Downloadnamen mit <TOOL>- und einer Kategorie.
Bewahre Originale. Greife nie auf IAs/Arquivo zu. Bestätige nur geprüfte Schreibvorgänge.
```

| Ordner und offizielle Anleitung | Wo die Regel hinterlegt wird |
|---|---|
| [ChatGPT](https://help.openai.com/en/articles/8096356-chatgpt-custom-instructions) | Einstellungen → Personalisierung → Benutzerdefinierte Anweisungen → ChatGPT. Bei Bedarf aktivieren. |
| [Codex](https://developers.openai.com/codex/skills/) | Wie in Kapitel 6 einmal installieren und `$organizador-ias` aufrufen. Der Skill enthält die Ablageregeln bereits. |
| [Gemini](https://support.google.com/gemini/answer/16598625?hl=en&co=GENIE.Platform%3DDesktop) | Einstellungen → Persönliche Intelligenz → Anweisungen für Gemini → Hinzufügen. |
| [Antigravity](https://antigravity.google/docs/rules/) | Globale Regeln in `~/.gemini/GEMINI.md` ergänzen. Vorher prüfen, welche anderen Werkzeuge diese Datei verwenden. |
| [Claude](https://support.claude.com/en/articles/10185728-use-claude-s-personalization-features) | Einstellungen → Dein Claude → Anweisungen. In älteren Versionen unter Konto. |
| [Claude-Code](https://code.claude.com/docs/en/memory) | In der persönlichen Datei `~/.claude/CLAUDE.md` oder ihrem Gegenstück unter `CLAUDE_CONFIG_DIR` ergänzen. |

**In einem neuen Chat prüfen.** Frage nach dem Speicherort eines einzelnen DNS-Leitfadens, ohne etwas anzulegen. Für Claude Code ist `Claude-Code/Trabalhos/` zu erwarten. Anweisungen allein gewähren keinen Zugriff auf den Mac. Menüs variieren je nach Konto und Version.

## 9. Beispiele für den Alltag

**Lokale Arbeit.** Ein neues gemeinsames Labor gehört nach `Compartilhados/Rede-Lab/`. Ein vorhandenes Repository bleibt an seinem Ort. Speichere eine einzelne Anleitung mit Schreibberechtigung direkt unter `Codex/Trabalhos/Guia-DNS.md` und öffne sie zur Kontrolle erneut.

**Downloads.** Nenne im tatsächlichen Dateinamen genau einen Assistenten und eine Kategorie. Behalte die portugiesischen Kategorien auch für andere Sprachen bei. Die optionale App legt folgende Kopien an. Ohne sie kannst du die Dateien nach einem Versionsvergleich selbst ablegen.

| Download | Ziel unter `~/Documents/IAs/` |
|---|---|
| `ChatGPT-Projeto-Rede.zip` | `ChatGPT/Projetos/Recebidos/` |
| `Codex-Trabalho-DNS.pdf` | `Codex/Trabalhos/Recebidos/` |
| `Gemini-Chat-DNS-2026-01-15.md` | `Gemini/Chats/Recebidos/` |
| `Claude-Code-Skill-Revisao.zip` | `Claude-Code/Skills/Recebidos/` |

## 10. Prompts zum Kopieren

**Regeln prüfen**

```text
Nutze $organizador-ias. Nenne mir den lokalen Pfad und den Downloadnamen für eine einzelne DNS-Anleitung von Codex. Lies keine persönlichen Dateien und ändere nichts.
```

**Ein gemeinsames Projekt planen**

```text
Nutze $organizador-ias. Suche Rede-Lab nur in freigegebenen Projektordnern. Zeige bei mehreren Treffern die Pfade. Schlage einen gemeinsamen Speicherort für zwei Assistenten vor. Schreibe nichts.
```

**Vorhandene Einträge prüfen**

```text
Prüfe mit $organizador-ias Ordner, Index und letzten Durchlauf im Lesemodus. Trenne Warnungen von ausgelassenen Prüfungen. Keine Synchronisation, Reparatur oder Änderung von Berechtigungen.
```

## 11. Prüfung und Auswertung

### Tests mit Beispieldaten

Starte im heruntergeladenen Repository die acht Tests. Sie erstellen und entfernen temporäre Beispieldaten mit defekten Links und fehlenden Kopien. Erwarte `Ran 8 tests` und `OK`. Das Ergebnis gilt nur für die Testfälle.

```sh
python3 -IB tests/test_auditoria.py
```

### Lokale Prüfung

Führe für die Basisprüfung den ersten Block aus und beachte den Rückgabewert. Nutze den zweiten nur mit Erlaubnis, die Metadaten der Linkziele und den Inhalt regulärer Dateien in `Recebidos` zu lesen.

```sh
python3 -IB scripts/auditar.py
echo $?
```

```sh
python3 -IB scripts/auditar.py --verificar-atalhos --verificar-copias
```

`--home` erwartet einen freigegebenen Benutzerordner mit `Documents` und `Library`. Gib hier nicht den Ordner `IAs` selbst an. Das Programm erwartet `00-Guia.txt` und `01-Indice.txt` in `~/Documents/IAs/` sowie `estado.json` und `ultima-execucao.json` in `~/Library/Application Support/OrganizadorIAs/`.

Das Prüfprogramm liest `tools.json` im Supportordner der App. Ohne Profil nimmt es die sechs Standardwerkzeuge an. Für eine eigene Auswahl verwende `python3 -IB scripts/auditar.py --tools LocalAI Studio-Art`. Eine Teilmenge kann vom Gesamtindex abweichen. Bei sechs Werkzeugen bleibt `pastas_de_24` aus Kompatibilitätsgründen erhalten.

**Beispielauszug für sechs Werkzeuge ohne App**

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

| JSON | Bedeutung |
|---|---|
| `pastas_encontradas` / `pastas_esperadas` / `compartilhados` | Zugängliche und erwartete Kategorien sowie Verfügbarkeit des gemeinsamen Ordners. |
| `registros` / `ultimo_ciclo_local` | Ausgewählte Einträge auf der Festplatte und Zeitpunkt des letzten protokollierten Durchlaufs. |
| `atalhos` / `destinos_confirmados` | Gefundene Links und mit `--verificar-atalhos` geprüfte Ziele. |
| `arquivos_recebidos` / `hashes_confirmados` | Gefundene Dateien und Treffer nach Inode und SHA-256 im gespeicherten Zustand mit `--verificar-copias`. |

`null` bedeutet übersprungen oder nicht verfügbar. Rückgabewert `0` steht für durchgeführte Prüfungen ohne Warnung. `1` mit JSON weist auf Warnungen oder unvollständige Prüfungen hin. Im Beispiel sind die Ordner vorhanden, die App-Protokolle fehlen. Ein leeres `avisos` garantiert keine vollständige Prüfung aller Projekte und Sicherungen.

## 12. Fehlende Kopien und Versionskonflikte

1. **Beide Versionen behalten.** Suche Quelle und Ziel einschließlich Dateien mit Namenszusätzen. Sichere die Dateien vor einer Reparatur privat. Fehlt das Original, suche eine geprüfte Sicherung.
2. **Inhalt vergleichen.** Ersetze beide Beispielpfade durch die tatsächlichen Dateien. Vergleiche die vollständigen SHA-256-Werte in der ersten Spalte. Dateiname und kurzer Zusatz reichen dafür nicht aus.

```sh
shasum -a 256 "$HOME/Downloads/Codex-Trabalho-DNS.pdf" "$HOME/Documents/IAs/Codex/Trabalhos/Recebidos/Codex-Trabalho-DNS.pdf"
```

3. **Mit optionaler App** bleibt die geeignete Quelldatei direkt in Downloads. Die Referenzkonfiguration wartet nach einer Änderung mindestens 60 Sekunden und läuft bei aktiver Sitzung etwa alle fünf Minuten. Prüfe nach dem nächsten geeigneten Durchlauf erneut. Bei abweichendem Inhalt sind Zusätze mit 12 oder 24 Hashzeichen und anschließend etwa `-2` möglich.
4. **Ohne App** kopierst du eine geprüfte Quelle im Finder unter einem freien Namen in die passende Kategorie. Brich jeden Ersetzungsvorgang ab. Öffne die Kopie erneut und vergleiche die Hashwerte. Das Prüfprogramm kann weder Dateien wiederherstellen noch manuelle Kopien registrieren. Ändere Index und Statusdateien nie, um Warnungen auszublenden.

## 13. Sicherheit und Datenschutz

Die automatisierten Tests verwenden temporäre Daten. [Prüfe die Herkunft des Quellcodes](SECURITY.md#verify-the-source) oder [melde eine Sicherheitslücke vertraulich](https://github.com/masporfirio/organizador-ias/security/advisories/new). Das Test-Image wird verworfen. Das DMG bleibt ein Entwurf.

- Das Python-Programm liest lokal und sendet keine Netzwerkanfragen. Prüfe die Zugriffsrechte des Assistenten, bevor du Ergebnisse in einem Chat teilst. Entferne persönliche Pfade und veröffentliche keine Zugangsdaten, privaten Protokolle oder Chatverläufe.
- Gewähre nur die benötigten Zugriffe und vermeide Administratorrechte. Ein symbolischer Link verweist auf das Original. Bewahre eine unabhängige Sicherung auf und teste vor dem Umordnen die Wiederherstellung.
- Lies Anweisungen und Skripte vor der Aktivierung. Die lokale Ablage verschiebt keine Unterhaltungen zwischen Onlineprojekten.

## 14. Fehlerbehebung

| Symptom | Nächster Schritt |
|---|---|
| `File exists` | Anhalten, vorhandenes Ziel prüfen und Kapitel 15 lesen. |
| `can't open file` | In den entpackten Ordner wechseln und `ls` aus Kapitel 5 wiederholen. |
| `pastas_ausentes_ou_inacessiveis` | Schreibweise, Zugriffsrechte und Benutzerordner prüfen. Umgeleitete Kategorien können abgewiesen werden. |
| `atalhos_sem_destino` / `atalhos_nao_verificaveis` | Original prüfen. Ziele außerhalb des Benutzerordners oder hinter weiteren Links können abgewiesen werden. |
| `indice_diverge_do_disco` / `indice_diverge_do_estado` | Vollständigen Durchlauf abwarten und den Bestand vor einer Reparatur erneut vergleichen. |
| `hashes_ausentes_ou_divergentes` / `arquivos_sem_correspondencia` | Kapitel 12 lesen. Nach einer Wiederherstellung kann eine neue Inode-Nummer trotz identischer Bytes eine Warnung auslösen. |
| `rever_horario_do_ciclo_ou_repouso` | Uhr und Ruhezustand prüfen. Der Zeitstempel liegt über 15 Minuten zurück oder über eine Minute in der Zukunft. |
| `conflitos_pendentes` / `downloads_sem_acesso` | Rechte und laufende Schreibvorgänge prüfen. Versionen erhalten und Prüfung nach dem nächsten Durchlauf wiederholen. |

## 15. Aktualisierung und Deinstallation

**Aktualisieren**

1. Lade eine neue Kopie in einen separaten Ordner. Prüfe die [Änderungen](https://github.com/masporfirio/organizador-ias/commits/main/) und führe dort die Tests aus Kapitel 11 aus.
2. Suche die aktive Installation. Bei Links oder verwalteten Installationen nutze den ursprünglichen Installationsweg oder Quellordner. Sichere sonst den gesamten Skill außerhalb der Suchpfade. Prüfe die Sicherung und lokale Änderungen.
3. Verschiebe den manuell installierten Skill an einen privaten Ort außerhalb der Suchpfade. Wiederhole Kapitel 6 am bisherigen Installationsort. Bei abweichenden Pfaden nutze den Finder. Teste in einer neuen Sitzung. Für die Rückkehr zur alten Version verschiebe die neue Kopie zur Seite und lege den bisherigen Ordner an seinen ursprünglichen Ort zurück.

**Deinstallieren**

Verschiebe nur den manuell installierten Ordner `organizador-ias` aus dem Skill-Verzeichnis. Starte Codex neu und prüfe die Liste. Entferne nur die in Kapitel 8 ergänzten Regeln. Behalte `~/Documents/IAs`, Originalprojekte und andere Skills bei. Die optionale App läuft nach ihrem eigenen Zeitplan weiter.

**App verwalten.** Deaktiviere zuerst einen laufenden Zeitplan. Sichere `~/Library/Application Support/OrganizadorIAs`, `~/Documents/IAs` und die App. Für ein Update dieser öffentlichen Version kompiliere aus einer frischen Kopie, bewahre die alte App außerhalb des Programmordners auf und kopiere die neue nach `~/Applications/Organizador IAs.app`. Prüfe einen manuellen Lauf vor der erneuten Aktivierung. Zum Deinstallieren verschiebe die öffentliche App aus dem Programmordner. Bewahre Daten und Projekte auf. Das Entfernen des Skills allein stoppt die App nicht.

## 16. Urheberschaft, Lizenz und Beiträge

Copyright 2026 [Marcelo Porfirio](https://github.com/masporfirio) · [Originalrepository](https://github.com/masporfirio/organizador-ias)

Mit Unterstützung von KI-Werkzeugen entwickelt. Das unabhängige Projekt steht in keiner offiziellen Verbindung zu den genannten Anbietern. Marken gehören ihren jeweiligen Inhabern.

Die [Apache-Lizenz 2.0](LICENSE) erlaubt die Nutzung und Änderung von App, Skill, Prüfprogramm, Tests und Dokumentation auch für gewerbliche Zwecke. Lege bei Weitergabe die Lizenz bei, erhalte die einschlägigen Hinweise aus [NOTICE](NOTICE) und kennzeichne geänderte Dateien deutlich. Die vollständigen Bedingungen stehen in [Abschnitt 4](https://www.apache.org/licenses/LICENSE-2.0).

[Eröffne ein Issue](https://github.com/masporfirio/organizador-ias/issues) mit Beispieldaten, Schritten zur Reproduktion und dem erwarteten Ergebnis. Beschreibe im Pull Request die Änderung, ergänze Tests für neues Verhalten und führe die Testsuite aus. Halte alle drei Anleitungen auf demselben Stand.
