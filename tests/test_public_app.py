"""Public package tests. Never register a real login job or access a real home."""

import json
import os
import plistlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "app"), str(ROOT / "scripts"), str(ROOT / "tests")]
import manage  # noqa: E402
import organizar  # noqa: E402
from auditar import auditar  # noqa: E402
from test_recuperacao import seed  # noqa: E402


class PublicApp(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="AI workspace ")
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.base = self.home / manage.BASE
        self.tree = self.home / "Documents/IAs"
        self.downloads = self.home / "Downloads"
        self.downloads.mkdir()

    def install(self, names, native=False):
        with patch.object(manage, "build"):
            manage.install(self.home, names, native)

    def test_one_tool(self):
        self.install(["LocalAI"])
        seed(self.downloads / "LocalAI-Chat-Sample.md")
        seed(self.downloads / "Codex-Chat-Ignore.md")
        seed(self.downloads / "LocalAI-Codex-Ignore.pdf")
        seed(self.downloads / "other-LocalAI.txt")
        organizar.run(self.home)
        result = auditar(self.home, True, True)
        self.assertEqual(result["avisos"], {})
        self.assertEqual(result["hashes_confirmados"], 1)
        self.assertEqual(result["pastas_encontradas"], 4)
        self.assertEqual(result["pastas_esperadas"], 4)
        self.assertNotIn("pastas_de_24", result)
        self.assertFalse((self.tree / "Codex").exists())
        self.assertTrue(
            (self.tree / "LocalAI/Chats/Recebidos/LocalAI-Chat-Sample.md").is_file()
        )

    def test_two_tools_and_ambiguous_names(self):
        self.install(["LocalAI", "Cloud-Bot"])
        for f in (
            "LocalAI-Projeto-Lab.zip",
            "Cloud-Bot-Skill-Tags.md",
            "LocalAI-Cloud-Bot.pdf",
        ):
            seed(self.downloads / f)
        organizar.run(self.home)
        result = auditar(self.home, True, True)
        self.assertEqual(result["pastas_esperadas"], 8)
        self.assertEqual(result["hashes_confirmados"], 2)
        self.assertEqual(result["avisos"], {})

    def test_more_than_six(self):
        names = list(manage.DEFAULTS) + ["VisionLab", "Studio-AI"]
        self.install(names)
        for t in names:
            seed(self.downloads / f"{t}-Trabalho-Art.png")
        organizar.run(self.home)
        result = auditar(self.home, True, True)
        self.assertEqual(result["pastas_encontradas"], 32)
        self.assertEqual(result["hashes_confirmados"], 8)
        self.assertEqual(result["avisos"], {})

    def test_default_does_not_read_native_sources(self):
        self.install(["Codex", "Claude"])
        seed(self.home / "Documents/Codex/Project/a.md")
        seed(
            self.home
            / "Library/Application Support/Claude/scratch-workspaces/x/y/scratch-lab/demo.txt"
        )
        organizar.run(self.home)
        self.assertEqual(auditar(self.home)["registros"], 0)

    def test_native_scope(self):
        self.install(["Codex"], native=True)
        seed(self.home / "Documents/Codex/Project/a.md")
        seed(self.home / "Documents/ChatGPT/Other/a.md")
        seed(self.home / ".claude/skills/demo/SKILL.md")
        organizar.run(self.home)
        self.assertEqual(auditar(self.home, True, True)["destinos_confirmados"], 1)
        self.assertFalse((self.tree / "ChatGPT").exists())
        self.assertFalse((self.tree / "Claude-Code").exists())

    def test_invalid_profiles(self):
        for names in [
            [],
            [".."],
            ["bad/path"],
            ["-option"],
            ["A", "a"],
            ["Arquivo"],
            ["COMPARTILHADOS"],
            ["x" * 49],
            ["Chat-GPT"],
        ]:
            with self.assertRaises(ValueError):
                self.install(names)
        self.assertFalse(self.base.exists())
        self.install(["Codex"])
        (self.base / "tools.json").write_text('{"tools":["../bad"],"native":true}')
        with self.assertRaises(ValueError):
            organizar.run(self.home)
        self.assertIn("configuracao_invalida", auditar(self.home)["avisos"])
        self.assertFalse((self.home / "Documents/bad").exists())

    def test_preserve_existing(self):
        index = self.tree / "01-Indice.txt"
        seed(index, b"personal")
        with self.assertRaises(FileExistsError):
            self.install(["X"])
        self.assertEqual(index.read_bytes(), b"personal")
        self.assertFalse(self.base.exists())

    def test_redirected_category(self):
        self.tree.mkdir(parents=True)
        (self.tree / "LocalAI").symlink_to(self.downloads)
        with self.assertRaises(ValueError):
            self.install(["LocalAI"])
        self.assertEqual(list(self.downloads.iterdir()), [])

    def test_schedule_with_mock_launchctl(self):
        self.install(["Nova"])
        organizar.run(self.home)
        path = self.home / manage.AGENT
        with (
            patch.object(manage, "verify"),
            patch.object(manage.subprocess, "run") as call,
        ):
            call.return_value.returncode = 1
            manage.schedule(self.home, True)
            job = plistlib.loads(path.read_bytes())
            self.assertEqual(job["StartInterval"], 300)
            self.assertEqual(
                job["ProgramArguments"][-1],
                str(self.home / "Applications" / manage.APP),
            )
            self.assertEqual(call.call_args.args[0][1], "bootstrap")
            with self.assertRaises(FileExistsError):
                manage.schedule(self.home, True)
            manage.schedule(self.home, False)
            self.assertFalse(path.exists())
            self.assertEqual(call.call_args.args[0][1], "bootout")
            path.write_bytes(b"other")
            with self.assertRaises(ValueError):
                manage.schedule(self.home, False)
            self.assertEqual(path.read_bytes(), b"other")

    def test_bootstrap_failure(self):
        self.install(["Nova"])
        organizar.run(self.home)
        with (
            patch.object(manage, "verify"),
            patch.object(manage.subprocess, "run") as call,
        ):
            call.side_effect = [
                subprocess.CompletedProcess([], 1),
                subprocess.CalledProcessError(1, []),
            ]
            with self.assertRaises(subprocess.CalledProcessError):
                manage.schedule(self.home, True)
        self.assertFalse((self.home / manage.AGENT).exists())

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS Command Line Tools")
    def test_swift_bundle(self):
        env = {**os.environ, "HOME": str(self.home)}
        cmd = [
            sys.executable,
            "-IB",
            str(ROOT / "app/manage.py"),
            "install",
            "--tools",
            "Nova",
            "LocalAI",
        ]
        subprocess.run(cmd, env=env, check=True)
        self.assertNotEqual(
            subprocess.run(cmd, env=env, capture_output=True).returncode, 0
        )
        bundle = self.home / "Applications" / manage.APP
        manage.verify(bundle)
        source = self.downloads / "LocalAI-Trabalho-Report.pdf"
        seed(source)
        command = [str(bundle / manage.EXEC)]
        for run in range(2):
            subprocess.run(command, env=env, check=True)
            result = auditar(self.home, True, True)
            self.assertEqual(result["avisos"], {})
            self.assertEqual(result["hashes_confirmados"], 1)
            dest = self.tree / "LocalAI/Trabalhos/Recebidos" / source.name
            self.assertEqual(source.read_bytes(), dest.read_bytes())
            self.assertFalse(source.samefile(dest))
            if run == 0:
                dest.unlink()
        self.assertEqual(
            json.loads((self.base / "ultima-execucao.json").read_text())[
                "copias_recuperadas"
            ],
            1,
        )
        self.assertFalse((self.home / manage.AGENT).exists())
