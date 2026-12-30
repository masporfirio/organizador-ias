"""Teste isolado do pacote indicado. Nenhum arquivo pessoal entra na simulação."""

import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_recuperacao import load


def check(m, home):
    downloads = home / "Downloads"
    root = home / "Documents/IAs"
    base = home / "base"
    for folder in (downloads, root, base):
        folder.mkdir(parents=True)
    index = root / "01-Indice.txt"
    index.touch()
    state = base / "estado.json"
    state.write_text(json.dumps({"indice": m.digest("")}))
    expected = {}

    def seed(src, old=True):
        src.parent.mkdir(parents=True, exist_ok=True)
        src.write_text("conteúdo de teste: " + src.name)
        if old:
            stamp = time.time() - 150
            os.utime(src, (stamp, stamp))

    def accept(src, tool, category):
        seed(src)
        assert m.category(src.name) == category, src.name
        if src.parent == downloads:
            assert m.identify(src.name) == tool, src.name
        expected[root / tool / category / "Recebidos" / src.name] = src

    for tool in ("ChatGPT", "Claude", "Claude-Code", "Codex", "Antigravity", "Gemini"):
        for title, cat in [
            ("Chat-Estudo-Skills.md", "Chats"),
            ("Projeto-Chat.zip", "Projetos"),
            ("Guia-para-Projetos.pdf", "Trabalhos"),
            ("Skill-Projeto-Chat.md", "Skills"),
            ("Trabalho-Chat-Skills.pdf", "Trabalhos"),
            ("Projetos-Skills.zip", "Projetos"),
            ("Chat-Redes-2025-01-15.md", "Chats"),
            ("Projeto-Site.zip", "Projetos"),
            ("Relatorio-Linux.pdf", "Trabalhos"),
            ("Skill-Revisao.md", "Skills"),
        ]:
            accept(downloads / (tool + "-" + title), tool, cat)
    for title, tool, cat in [
        ("Claude Code_Conversa_Projetos.md", "Claude-Code", "Chats"),
        ("cLaUdE.CoDe.PROJECT.Skills.ZIP", "Claude-Code", "Projetos"),
        ("Chat GPT-Guia-Chat.pdf", "ChatGPT", "Trabalhos"),
        ("ChatGPT-Histo\u0301rico-Skills.txt", "ChatGPT", "Chats"),
        ("Claude-Exportação-Projeto.json", "Claude", "Chats"),
        ("Codex-Utilitario.skill", "Codex", "Skills"),
        ("Resumo-Gemini-Chat.md", "Gemini", "Chats"),
        ("Projeto-Portal-Antigravity.zip", "Antigravity", "Projetos"),
        ("Codex-Chat-Redes (1).md", "Codex", "Chats"),
    ]:
        accept(downloads / title, tool, cat)
    outputs = home / "Documents/Codex/2025-01-15/sessao/outputs"
    accept(outputs / "Chat-Estudo-Skills.md", "Codex", "Chats")
    accept(outputs / "Skill-Projeto-Chat.md", "Codex", "Skills")
    scratch = (
        home
        / "Library/Application Support/Claude/scratch-workspaces/org/account/scratch-x"
    )
    accept(scratch / "publicacoes.html", "Claude", "Trabalhos")

    for title in [
        "ChatGPT-Claude-Linux.pdf",
        "Claude-Code-Gemini-Chat.md",
        "Guia-Linux.pdf",
        "mecodex.md",
        "Claude-token.json",
        "Gemini-senha.txt",
        "Claude-app.dmg",
        "Codex-Setup.exe",
        "Codex-Chat-Um.part.pdf",
        "Codex-roda.txt",
    ]:
        seed(downloads / title)
    (downloads / "Codex-roda.txt").chmod(0o700)
    (downloads / "ChatGPT-vazio.txt").touch()
    (downloads / "Claude-Chat-link.md").symlink_to(downloads / "Guia-Linux.pdf")
    seed(downloads / "Codex-ainda-baixando.pdf", old=False)
    seed(downloads / "subpasta/Gemini-Chat-teste.md")
    seed(home / "Documents/ChatGPT/Curso/README.md")
    seed(home / ".claude/skills/minha/SKILL.md")

    m.sync(home, base)
    copies = set(root.glob("*/*/Recebidos/*"))
    assert copies == set(expected), copies.symmetric_difference(expected)
    for dest, src in expected.items():
        assert src.read_bytes() == dest.read_bytes() and not src.samefile(dest)
    assert (root / "ChatGPT/Projetos/Curso").is_symlink()
    assert (root / "Claude-Code/Skills/minha").is_symlink()
    assert json.loads(state.read_text())["indice"] == m.filehash(index)
    before = index.read_bytes(), state.read_bytes()
    m.sync(home, base)
    assert before == (index.read_bytes(), state.read_bytes())
    assert json.loads((base / "ultima-execucao.json").read_text())["copias_novas"] == 0

    src = downloads / "ChatGPT-Projeto-Chat.zip"
    dest = root / "ChatGPT/Projetos/Recebidos" / src.name
    initial = dest.read_bytes()
    src.write_bytes(b"versao 2")
    os.utime(src, (time.time() - 150, time.time() - 150))
    m.sync(home, base)
    version = dest.with_name(src.stem + "-" + m.filehash(src)[:12] + ".zip")
    assert dest.read_bytes() == initial and version.read_bytes() == src.read_bytes()
    index.write_text("edição manual")
    try:
        m.sync(home, base)
    except RuntimeError as err:
        assert "índice editado" in str(err)
    else:
        raise AssertionError("índice manual sem proteção")
    assert index.read_text() == "edição manual"
    print("OK:", len(copies), "cópias, filtros, atalhos, repetição, versão e índice")


class Classification(unittest.TestCase):
    def test_categories(self):
        with tempfile.TemporaryDirectory() as tmp:
            check(load(), Path(tmp).resolve())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Execute sem -O para validar os resultados.")
    app = load(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None)
    with tempfile.TemporaryDirectory(prefix="teste-categorias-") as tmp:
        check(app, Path(tmp).resolve())
