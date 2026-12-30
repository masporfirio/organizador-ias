#!/usr/bin/env python3
"""Auditoria local do Organizador IAs. Não escreve nem executa o sincronizador."""

import argparse
import datetime as dt
import hashlib
import json
import os
import stat
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from toolset import CATEGORIES as CATEGORIAS
from toolset import DEFAULTS as FERRAMENTAS
from toolset import profile, validate


def metadados(home, caminho):
    """Recuse redirecionamentos e a área reservada antes de consultar o destino."""
    if (
        not caminho.is_relative_to(home)
        or ".." in caminho.parts
        or any(p.casefold().rstrip() == "arquivo" for p in caminho.parts)
    ):
        raise ValueError("destino fora do escopo")
    atual = Path(home.anchor)
    info = atual.lstat()
    for parte in caminho.parts[1:]:
        atual = atual / parte
        info = atual.lstat()
        if stat.S_ISLNK(info.st_mode):
            raise ValueError("caminho redirecionado")
    return info


def arquivo(home, caminho, resumo=False):
    info = metadados(home, caminho)
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("arquivo irregular")
    with os.fdopen(os.open(caminho, os.O_RDONLY | os.O_NOFOLLOW), "rb") as f:
        if not os.path.samestat(info, os.fstat(f.fileno())):
            raise ValueError("arquivo trocado")
        if not resumo:
            return f.read()
        h = hashlib.sha256()
        for bloco in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloco)
        return h.hexdigest()


def auditar(home, atalhos=False, copias=False, tools=None):
    raiz = home / "Documents/IAs"
    base = home / "Library/Application Support/OrganizadorIAs"
    try:
        if tools is not None:
            active = validate(tools)
        else:
            try:
                raw = arquivo(home, base / "tools.json")
            except FileNotFoundError:
                active = FERRAMENTAS
            else:
                active, _ = profile(json.loads(raw))
    except (OSError, ValueError):
        return {"avisos": {"configuracao_invalida": 1}}
    avisos = Counter()
    linhas, recebidos = [], []
    total_links = conferidos = pastas = 0

    def listar(pasta):
        try:
            if not stat.S_ISDIR(metadados(home, pasta).st_mode):
                raise ValueError("pasta inválida")
            return list(pasta.iterdir())
        except (OSError, ValueError):
            avisos["pastas_ausentes_ou_inacessiveis"] += 1
            return None

    def visitar(pasta, nivel, comum):
        nonlocal total_links, conferidos
        itens = listar(pasta)
        if itens is None:
            return False
        for item in itens:
            if item.name.startswith((".", "~$")) or any(ord(c) < 32 for c in item.name):
                continue
            relativo = str(item.relative_to(raiz))
            try:
                modo = item.lstat().st_mode
                if stat.S_ISLNK(modo):
                    total_links += 1
                    alvo = item.parent / os.readlink(item)
                    linhas.append(
                        relativo
                        + "  ->  "
                        + str(alvo).replace(str(home) + "/", "~/", 1)
                    )
                    if atalhos:
                        try:
                            metadados(home, alvo)
                            conferidos += 1
                        except FileNotFoundError:
                            avisos["atalhos_sem_destino"] += 1
                        except (OSError, ValueError):
                            avisos["atalhos_nao_verificaveis"] += 1
                    continue
                if nivel == 0 or pasta.name == "Recebidos":
                    linhas.append(relativo + "  [local]")
                if pasta.name == "Recebidos" and stat.S_ISREG(modo):
                    recebidos.append(item)
                if stat.S_ISDIR(modo):
                    # O índice lista a raiz dos projetos e apenas seus atalhos imediatos.
                    descer = nivel == 0 or (
                        nivel == 1
                        and (
                            pasta.name == "Skills"
                            if comum
                            else item.name == "Recebidos"
                        )
                    )
                    if descer:
                        visitar(item, nivel + 1, comum)
            except OSError:
                avisos["entradas_inacessiveis"] += 1
        return True

    for ferramenta in active:
        for categoria in CATEGORIAS:
            pastas += int(visitar(raiz / ferramenta / categoria, 0, False))
    compartilhados = visitar(raiz / "Compartilhados", 0, True)
    resultado = dict(
        pastas_encontradas=pastas,
        pastas_esperadas=len(active) * len(CATEGORIAS),
        compartilhados=compartilhados,
        registros=len(linhas),
        atalhos=total_links,
        destinos_confirmados=conferidos if atalhos else None,
        arquivos_recebidos=len(recebidos),
        hashes_confirmados=None,
    )
    if len(active) == 6:
        resultado["pastas_de_24"] = pastas
    try:
        arquivo(home, raiz / "00-Guia.txt")
        indice = arquivo(home, raiz / "01-Indice.txt")
        estado = json.loads(arquivo(home, base / "estado.json"))
        if hashlib.sha256(indice).hexdigest() != estado["indice"]:
            avisos["indice_diverge_do_estado"] += 1
        if sorted(linhas) != indice.decode("utf-8").splitlines():
            avisos["indice_diverge_do_disco"] += 1
        if copias:
            # A marca do destino inclui o inode local. Verifique a identidade
            # além do conteúdo para não aceitar uma cópia em outro arquivo.
            esperados = Counter(
                (d["marca"][0], d["sha256"]) for d in estado["destinos"].values()
            )
            lidos = Counter()
            for item in recebidos:
                try:
                    lidos[(item.lstat().st_ino, arquivo(home, item, resumo=True))] += 1
                except (ValueError, OSError):
                    avisos["copias_ilegiveis_ou_inacessiveis"] += 1
            resultado["hashes_confirmados"] = sum((esperados & lidos).values())
            if esperados - lidos:
                avisos["hashes_ausentes_ou_divergentes"] = sum(
                    (esperados - lidos).values()
                )
            if lidos - esperados:
                avisos["arquivos_sem_correspondencia"] = sum(
                    (lidos - esperados).values()
                )
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError):
        avisos["guia_indice_ou_estado_nao_verificavel"] += 1
    try:
        ciclo = json.loads(arquivo(home, base / "ultima-execucao.json"))
        hora = dt.datetime.fromisoformat(ciclo["hora"])
        resultado["ultimo_ciclo_local"] = hora.isoformat()
        idade = (dt.datetime.now(hora.tzinfo) - hora).total_seconds()
        if not -60 <= idade <= 900:
            avisos["rever_horario_do_ciclo_ou_repouso"] += 1
        if ciclo["registros"] != len(linhas):
            avisos["contagem_do_ciclo_divergente"] += 1
        if ciclo["conflitos_pendentes"]:
            avisos["conflitos_pendentes"] = int(ciclo["conflitos_pendentes"])
        for campo in ("downloads_sem_acesso", "claude_temporario_sem_acesso"):
            if ciclo.get(campo):
                avisos[campo] += 1
    except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError):
        avisos["ultimo_ciclo_nao_verificavel"] += 1
    resultado["avisos"] = dict(avisos)
    return resultado


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--home", type=Path, default=Path.home(), help="Pasta pessoal autorizada"
    )
    cli.add_argument(
        "--verificar-atalhos",
        action="store_true",
        help="Conferir metadados dos destinos",
    )
    cli.add_argument(
        "--verificar-copias",
        action="store_true",
        help="Ler Recebidos para calcular SHA-256",
    )
    cli.add_argument(
        "--tools", nargs="+", help="Override tool IDs for this read-only check"
    )
    args = cli.parse_args()
    relatorio = auditar(
        args.home.absolute(), args.verificar_atalhos, args.verificar_copias, args.tools
    )
    print(json.dumps(relatorio, indent=2, ensure_ascii=False))
    raise SystemExit(int(bool(relatorio["avisos"])))
