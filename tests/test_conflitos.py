"""Teste isolado de conflitos. Uso: python3 -IB test_conflitos.py <app>."""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_recuperacao import load, seed

m = load()


class Conflicts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="teste-conflitos-")
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.ias = self.home / "Documents/IAs"
        self.base = self.home / "base"
        self.index = self.ias / "01-Indice.txt"
        self.state = self.base / "estado.json"
        seed(self.index, b"")
        seed(self.state, json.dumps({"indice": m.digest("")}).encode())
        self.src = self.home / "Downloads/Codex-Trabalho-Aula.pdf"
        self.later = self.home / "Downloads/Gemini-Guia.pdf"
        self.later_dst = self.ias / "Gemini/Trabalhos/Recebidos" / self.later.name
        self.dst = self.ias / "Codex/Trabalhos/Recebidos" / self.src.name
        seed(self.src, b"original")
        seed(self.later, b"outro trabalho")
        self.sha = m.filehash(self.src)
        self.old = [self.dst] + [
            self.dst.with_name(f"{self.src.stem}-{self.sha[:width]}.pdf")
            for width in (12, 24)
        ]
        for i, path in enumerate(self.old):
            seed(path, f"editado{i}".encode())

    def numbered(self, n):
        return self.dst.with_name(f"{self.src.stem}-{self.sha[:24]}-{n}.pdf")

    def cycle(self, new=0, recovered=0, numbered=0, pending=0):
        with contextlib.redirect_stdout(io.StringIO()):
            m.sync(self.home, self.base)
        log = json.loads((self.base / "ultima-execucao.json").read_text())
        self.assertEqual(
            (new, recovered, numbered, pending),
            tuple(
                log[k]
                for k in (
                    "copias_novas",
                    "copias_recuperadas",
                    "versoes_numeradas",
                    "conflitos_pendentes",
                )
            ),
        )
        self.assertEqual(
            m.filehash(self.index), json.loads(self.state.read_text())["indice"]
        )
        self.assertEqual(self.later_dst.read_bytes(), self.later.read_bytes())
        self.assertEqual(m.filehash(self.src), self.sha)
        self.assertFalse(list(self.ias.rglob(".entrada-*")))

    def test_three_collisions_do_not_block_following_file(self):
        self.cycle(new=2, numbered=1)
        target = self.numbered(2)
        self.assertEqual(m.filehash(target), self.sha)
        self.assertFalse(target.samefile(self.src))
        self.assertIn(target.name, self.index.read_text())
        for i, path in enumerate(self.old):
            self.assertEqual(path.read_bytes(), f"editado{i}".encode())
        before = self.state.read_bytes(), self.index.read_bytes()
        self.cycle()
        self.assertEqual(before, (self.state.read_bytes(), self.index.read_bytes()))

    def test_recover_exact_number_even_if_earlier_name_becomes_free(self):
        self.cycle(new=2, numbered=1)
        seed(self.numbered(2), b"minha versao")
        self.cycle(recovered=1, numbered=1)
        self.assertEqual(self.numbered(2).read_bytes(), b"minha versao")
        self.numbered(3).unlink()
        self.dst.unlink()
        self.cycle(recovered=1, numbered=1)
        self.assertFalse(self.dst.exists())
        self.assertEqual(m.filehash(self.numbered(3)), self.sha)
        self.cycle()

    def test_long_sequence(self):
        for n in range(2, 102):
            seed(self.numbered(n), b"reservado")
        self.cycle(new=2, numbered=1)
        self.assertEqual(m.filehash(self.numbered(102)), self.sha)
        self.assertTrue(
            all(self.numbered(n).read_bytes() == b"reservado" for n in range(2, 102))
        )
        self.cycle()

    def test_deduplicate_after_gap_without_saved_state(self):
        seed(self.numbered(19), self.src.read_bytes())
        self.cycle(new=1)
        self.assertFalse(self.numbered(2).exists())
        row = json.loads(self.state.read_text())["destinos"][m.digest(str(self.src))]
        self.assertEqual(row["numero"], 19)
        self.cycle()

    def test_reuse_first_free_number(self):
        seed(self.numbered(2), b"2")
        seed(self.numbered(4), b"4")
        self.cycle(new=2, numbered=1)
        self.assertEqual(m.filehash(self.numbered(3)), self.sha)

    def test_skip_links_and_directories(self):
        self.numbered(2).symlink_to(self.src)
        self.numbered(3).mkdir()
        self.cycle(new=2, numbered=1)
        self.assertTrue(self.numbered(2).is_symlink())
        self.assertTrue(self.numbered(3).is_dir())
        self.assertEqual(m.filehash(self.numbered(4)), self.sha)

    def test_atomic_race(self):
        link = os.link

        def reserve(src, dst):
            if dst == self.numbered(2):
                dst.write_bytes(b"outro processo")
            link(src, dst)

        with mock.patch.object(m.os, "link", reserve):
            self.cycle(new=2, numbered=1)
        self.assertEqual(self.numbered(2).read_bytes(), b"outro processo")
        self.assertEqual(m.filehash(self.numbered(3)), self.sha)

    def test_external_replacement_after_link(self):
        link = os.link

        def replace(src, dst):
            link(src, dst)
            if dst == self.numbered(2):
                dst.unlink()
                dst.write_bytes(b"alterado")

        with mock.patch.object(m.os, "link", replace):
            self.cycle(new=1, pending=1)
        self.assertNotIn(
            m.digest(str(self.src)), json.loads(self.state.read_text())["copias"]
        )
        self.cycle(new=1, numbered=1)
        self.assertEqual(self.numbered(2).read_bytes(), b"alterado")
        self.assertEqual(m.filehash(self.numbered(3)), self.sha)

    def test_conflicts_in_all_categories_and_tools(self):
        pairs = []
        for tool in m.TOOLS:
            for category, label in [
                ("Projetos", "Projeto"),
                ("Trabalhos", "Trabalho"),
                ("Skills", "Skill"),
                ("Chats", "Chat"),
            ]:
                src = self.home / "Downloads" / f"{tool}-{label}-Redes (1).md"
                seed(src, src.name.encode())
                sha = m.filehash(src)
                folder = self.ias / tool / category / "Recebidos"
                for suffix in ("", "-" + sha[:12], "-" + sha[:24]):
                    seed(folder / (src.stem + suffix + ".md"), b"reservado")
                pairs.append((src, folder / (src.stem + "-" + sha[:24] + "-2.md")))
        self.cycle(new=26, numbered=25)
        for src, dst in pairs:
            self.assertEqual(m.filehash(src), m.filehash(dst))
            dst.unlink()
        self.cycle(recovered=24, numbered=24)
        for src, dst in pairs:
            self.assertEqual(m.filehash(src), m.filehash(dst))
        self.cycle()

    def test_identical_concurrent_copy(self):
        link = os.link

        def reserve(src, dst):
            if dst == self.numbered(2):
                dst.write_bytes(self.src.read_bytes())
            link(src, dst)

        with mock.patch.object(m.os, "link", reserve):
            self.cycle(new=1)
        self.assertFalse(self.numbered(3).exists())
        self.cycle()

    def test_repeated_race_defers_only_one_file(self):
        link = os.link

        def reserve(src, dst):
            if dst.parent == self.dst.parent:
                dst.write_bytes(b"ocupado")
            link(src, dst)

        with mock.patch.object(m.os, "link", reserve):
            self.cycle(new=1, pending=1)
        self.assertNotIn(
            m.digest(str(self.src)), json.loads(self.state.read_text())["copias"]
        )
        self.cycle(new=1, numbered=1)
        self.assertEqual(m.filehash(self.numbered(5)), self.sha)
        self.cycle()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].endswith(".app"):
        m = load(Path(sys.argv.pop(1)).resolve())
    unittest.main(verbosity=2)
