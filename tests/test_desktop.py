"""Exercise the desktop protocol without installing or registering a login item."""

import plistlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "packaging"), str(ROOT / "app")]
import desktop
import manage


class Desktop(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.app = self.home / "Applications" / manage.APP
        self.app.mkdir(parents=True)
        (self.home / "Downloads").mkdir()

    def command(self, *args):
        return desktop.dispatch(self.home, self.app, args)

    def test_requires_installed_bundle(self):
        with self.assertRaises(ValueError):
            desktop.dispatch(self.home, self.home / manage.APP, ["setup", "no", "LocalAI"])
        self.assertFalse((self.home / manage.BASE).exists())

    def test_private_installation(self):
        base = self.home / manage.BASE
        base.mkdir(parents=True)
        state = base / "estado.json"
        state.write_bytes(b"existing")
        with self.assertRaises(ValueError):
            self.command("run")
        with self.assertRaises(FileExistsError):
            self.command("setup", "no", "Example")
        self.assertEqual(state.read_bytes(), b"existing")

    def test_one_tool_native(self):
        state = self.command("setup", "yes", "LocalAI")
        self.assertTrue(state["native"])
        self.assertFalse(state["scheduled"])
        self.assertEqual(state["tools"], "LocalAI")
        self.assertEqual(state["counts"], {})

    def test_schedule(self):
        self.command("setup", "no", "ChatGPT, LocalAI, Codex")
        path = self.home / manage.AGENT
        with patch.object(manage, "verify"), patch.object(manage.subprocess, "run") as call:
            call.return_value.returncode = 1
            with self.assertRaises(ValueError):
                self.command("enable")
            self.assertTrue(self.command("run")["status"].endswith(" OK"))
            self.assertTrue(self.command("enable")["scheduled"])
            job = plistlib.loads(path.read_bytes())
            self.assertEqual(job["ProgramArguments"], [str(self.app / manage.EXEC), "--background"])
            self.assertEqual(job["StartInterval"], 300)
            self.assertTrue(job["RunAtLoad"])
            self.assertFalse(self.command("disable")["scheduled"])
            self.assertFalse(path.exists())
            job["ProgramArguments"] = ["other"]
            path.write_bytes(plistlib.dumps(job))
            with self.assertRaises(ValueError):
                self.command("disable")
            self.assertEqual(path.read_bytes(), plistlib.dumps(job))

    def test_total_is_a_live_inventory(self):
        import os
        import time

        self.assertEqual(self.command("setup", "no", "LocalAI, Claude-Code")["total"], 0)
        source = self.home / "Downloads/LocalAI-Chat-Sample.md"

        def seed(text):
            source.write_text(text)
            os.utime(source, (time.time() - 150,) * 2)

        seed("original")
        first = self.command("run")
        self.assertEqual(first["total"], 1)
        self.assertNotEqual(first["counts"]["registros"], 1)
        repeat = self.command("run")
        self.assertEqual((repeat["total"], repeat["counts"]["copias_novas"]), (1, 0))
        dest = self.home / "Documents/IAs/LocalAI/Chats/Recebidos" / source.name
        dest.unlink()
        self.assertEqual(self.command("status")["total"], 0)
        restored = self.command("run")
        self.assertEqual((restored["total"], restored["counts"]["copias_recuperadas"]), (1, 1))
        seed("new version")
        self.assertEqual(self.command("run")["total"], 2)
        self.assertEqual(dest.read_text(), "original")
        source.unlink()
        self.assertEqual(self.command("status")["total"], 2)

    def test_total_ignores_links_folders_and_unconfigured_tools(self):
        self.command("setup", "no", "Alpha, Beta")
        root = self.home / "Documents/IAs"
        for tool in ("Alpha", "Beta", "Gamma"):
            folder = root / tool / "Trabalhos/Recebidos"
            folder.mkdir(parents=True)
            (folder / "sample.txt").write_text("ok")
            (folder / ".hidden").touch()
            (folder / "sub").mkdir()
            (folder / "sub/nested.txt").touch()
            (folder / "link").symlink_to(folder / "sample.txt")
        (root / "Alpha/Chats/Recebidos").symlink_to(folder)
        self.assertEqual(self.command("status")["total"], 2)
        with patch.object(desktop.os, "listdir", side_effect=PermissionError()):
            self.assertIsNone(self.command("status")["total"])

    def test_background_skips_visual_inventory(self):
        self.command("setup", "no", "Demo")
        with patch.object(desktop, "organized_count") as count:
            self.assertEqual(self.command("background"), {})
            count.assert_not_called()
        self.assertTrue(self.command("status")["status"].endswith(" OK"))

    def test_localizations(self):
        import re
        for filename in ("Localizable.strings", "InfoPlist.strings"):
            keys = None
            for lang in ("en", "pt-BR", "de"):
                path = ROOT / "packaging" / (lang + ".lproj") / filename
                lines = path.read_text().splitlines()
                current = set()
                for line in lines:
                    item = re.fullmatch(r'"([^"]+)" = "([^"]+)";', line)
                    self.assertIsNotNone(item, line)
                    self.assertNotIn(item[1], current)
                    current.add(item[1])
                if keys is None:
                    keys = current
                self.assertEqual(current, keys)
        self.assertEqual(desktop.error_code(ValueError("Reserved, duplicate")), "names")
        self.assertEqual(desktop.error_code(OSError("private name")), "generic")
