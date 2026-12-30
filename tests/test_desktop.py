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
