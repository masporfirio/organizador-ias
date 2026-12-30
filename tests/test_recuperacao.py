"""Reproduz perdas somente em diretórios temporários. Uso: python3 -IB test_recuperacao.py <app>."""

import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock


def load(bundle=None):
    p = (
        bundle / "Contents/Resources/organizar.py"
        if bundle
        else Path(__file__).resolve().parents[1] / "app/organizar.py"
    )
    spec = importlib.util.spec_from_file_location("organizador_isolado", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def seed(p, data=b"conteudo inicial"):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    os.utime(p, (time.time() - 150,) * 2)


m = load()


class Recovery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="teste-recuperacao-")
        self.addCleanup(tmp.cleanup)
        self.h = Path(tmp.name).resolve()
        self.base = self.h / "base"
        self.root = self.h / "Documents/IAs"
        self.index = self.root / "01-Indice.txt"
        self.state = self.base / "estado.json"
        seed(self.index, b"")
        seed(self.state, json.dumps({"indice": m.digest("")}).encode())
        self.src = self.h / "Downloads/ChatGPT-Projeto-Chat.zip"
        self.dst = self.root / "ChatGPT/Projetos/Recebidos" / self.src.name
        seed(self.src)

    def cycle(self, new=0, recovered=0):
        with contextlib.redirect_stdout(io.StringIO()):
            m.sync(self.h, self.base)
        result = json.loads((self.base / "ultima-execucao.json").read_text())
        self.assertEqual(
            (new, recovered), (result["copias_novas"], result["copias_recuperadas"])
        )
        self.assertEqual(
            m.filehash(self.index), json.loads(self.state.read_text())["indice"]
        )

    def verify(self, src, dst):
        self.assertFalse(dst.is_symlink())
        self.assertFalse(dst.samefile(src))
        self.assertEqual(m.filehash(src), m.filehash(dst))
        self.assertIn(
            str(dst.relative_to(self.root)) + "  [local]", self.index.read_text()
        )

    def legacy(self):
        state = json.loads(self.state.read_text())
        del state["destinos"]
        self.state.write_text(json.dumps(state))

    def test_six_tools_and_local_sources(self):
        documents = self.h / "Documents"
        cases = [(self.src, self.dst)]
        for tool in m.TOOLS:
            for kind, name in [
                ("Projetos", "Projeto-Chat.zip"),
                ("Trabalhos", "Guia-para-Projetos.pdf"),
                ("Chats", "Chat-Estudo-Skills.md"),
                ("Skills", "Skill-Projeto.md"),
            ]:
                src = self.h / "Downloads" / (tool + "-" + name)
                if src != self.src:
                    cases.append(
                        (src, self.root / tool / kind / "Recebidos" / src.name)
                    )
        for src, where in [
            (documents / "Codex/2025-01-15/abc/outputs/Chat-Linux.md", "Codex/Chats"),
            (
                self.h
                / "Library/Application Support/Claude/scratch-workspaces/x/y/scratch-lab/exemplo.txt",
                "Claude/Trabalhos",
            ),
        ]:
            cases.append((src, self.root / where / "Recebidos" / src.name))
        for src, _ in cases:
            seed(src)
        self.cycle(new=26)
        for src, dst in cases:
            self.verify(src, dst)
            dst.unlink()
        self.dst.parent.rmdir()
        self.cycle(recovered=26)
        for src, dst in cases:
            self.verify(src, dst)
        # Nenhum arquivo de conteúdo precisa ser relido no ciclo estável.
        original_hash = m.filehash

        def guarded(path):
            self.assertEqual(path, self.index)
            return original_hash(path)

        with mock.patch.object(m, "filehash", guarded):
            self.cycle()
        self.assertEqual(len(list(self.root.glob("*/*/Recebidos/*"))), 26)

    def test_previous_state_missing_copy(self):
        self.cycle(new=1)
        self.legacy()
        self.dst.unlink()
        self.cycle(recovered=1)
        self.verify(self.src, self.dst)
        self.cycle()

    def test_locked_cycle_skipped_then_retried(self):
        self.cycle(new=1)
        self.dst.unlink()
        with (self.base / "lock").open("rb") as guard:
            m.fcntl.flock(guard, m.fcntl.LOCK_EX | m.fcntl.LOCK_NB)
            m.sync(self.h, self.base)
            self.assertFalse(self.dst.exists())
        self.cycle(recovered=1)
        self.verify(self.src, self.dst)

    def test_multiple_conflicts(self):
        self.cycle(new=1)
        seed(self.dst, b"primeira edicao")
        alt = self.dst.with_name(
            self.src.stem + "-" + m.filehash(self.src)[:12] + ".zip"
        )
        seed(alt, b"segunda edicao")
        self.cycle(recovered=1)
        self.assertEqual(self.dst.read_bytes(), b"primeira edicao")
        self.assertEqual(alt.read_bytes(), b"segunda edicao")
        recovered = self.dst.with_name(
            self.src.stem + "-" + m.filehash(self.src)[:24] + ".zip"
        )
        self.verify(self.src, recovered)
        self.cycle()

    def test_recover_version_and_preserve_name(self):
        self.cycle(new=1)
        seed(self.src, b"segunda")
        self.cycle(new=1)
        version = self.dst.with_name(
            self.src.stem + "-" + m.filehash(self.src)[:12] + ".zip"
        )
        version.unlink()
        self.cycle(recovered=1)
        self.verify(self.src, version)
        self.assertEqual(self.dst.read_bytes(), b"conteudo inicial")
        self.dst.unlink()
        self.legacy()
        self.cycle()
        self.assertFalse(self.dst.exists())
        version.unlink()
        self.cycle(recovered=1)
        self.verify(self.src, version)
        self.cycle()

    def test_edited_destination_not_overwritten(self):
        self.cycle(new=1)
        seed(self.dst, b"edicao pessoal")
        self.cycle(recovered=1)
        self.assertEqual(self.dst.read_bytes(), b"edicao pessoal")
        self.verify(
            self.src, next(p for p in self.dst.parent.iterdir() if p != self.dst)
        )
        self.cycle()

    def test_missing_original_never_invents_data(self):
        self.cycle(new=1)
        self.src.unlink()
        self.cycle()
        self.assertEqual(self.dst.read_bytes(), b"conteudo inicial")
        self.dst.unlink()
        self.cycle()
        self.assertFalse(self.dst.exists())

    def test_symlink_not_followed(self):
        self.cycle(new=1)
        other = self.h / "other"
        seed(other, b"privado")
        self.dst.unlink()
        self.dst.symlink_to(other)
        self.cycle(recovered=1)
        self.assertEqual(other.read_bytes(), b"privado")
        self.assertTrue(self.dst.is_symlink())
        self.verify(
            self.src, next(p for p in self.dst.parent.iterdir() if not p.is_symlink())
        )
        self.cycle()

    def test_redirected_parent(self):
        self.cycle(new=1)
        self.dst.unlink()
        self.dst.parent.rmdir()
        other = self.h / "outside"
        other.mkdir()
        self.dst.parent.symlink_to(other)
        with self.assertRaisesRegex(RuntimeError, "destino redirecionado"):
            self.cycle()
        self.assertEqual(list(other.iterdir()), [])

    def test_changed_during_copy(self):
        self.cycle(new=1)
        self.dst.unlink()
        real_run = m.subprocess.run

        def change(*args, **kwargs):
            result = real_run(*args, **kwargs)
            self.src.write_bytes(b"alterado")
            return result

        with mock.patch.object(m.subprocess, "run", change):
            self.cycle()
        self.assertFalse(self.dst.exists())
        self.cycle()  # arquivo recente
        self.assertFalse(self.dst.exists())
        seed(self.src, b"alterado")
        self.cycle(new=1)
        self.verify(self.src, self.dst)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].endswith(".app"):
        m = load(Path(sys.argv.pop(1)).resolve())
    unittest.main(verbosity=2)
