"""Organizador local. Não executa conteúdo das pastas monitoradas."""

import datetime
import fcntl
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import time
import unicodedata
from functools import lru_cache
from pathlib import Path

# Build copies this shared module alongside the entry point.
here = Path(__file__).resolve().parent
sys.path.insert(
    0, str(here if (here / "toolset.py").is_file() else here.parent / "scripts")
)
from toolset import CATEGORIES as CATS  # noqa: E402
from toolset import DEFAULTS as TOOLS  # noqa: E402
from toolset import profile  # noqa: E402

OK = set(
    "txt md markdown rtf doc docx odt pdf epub ppt pptx odp xls xlsx ods csv tsv json jsonl html htm png jpg jpeg webp svg avif gif heic tiff mov mp4 webm mp3 m4a wav ogg flac zip skill ipynb".split()
)


@lru_cache(maxsize=8)
def matcher(tools):
    # Include inactive built-ins to reject mixed sources and distinguish Claude Code.
    names = sorted(set(TOOLS).union(tools), key=lambda t: (-len(t), t))
    variants = {"ChatGPT": r"chat[ _.-]*gpt", "Claude-Code": r"claude[ _.-]*code"}
    expressions = [variants.get(t, re.escape(t)) for t in names]
    return re.compile(r"(?<![^\W_])(" + "|".join(expressions) + r")(?![^\W_])", re.I)


def identify(name, tools=TOOLS):
    tags = {re.sub("[ _.-]", "", m.casefold()) for m in matcher(tools).findall(name)}
    if len(tags) != 1:
        return None
    for tool in tools:
        if tool.lower().replace("-", "") in tags:
            if tool in TOOLS or name.casefold().startswith(tool.lower() + "-"):
                return tool
    return None


# A ordem só resolve conflitos em nomes antigos sem prefixo de ferramenta.
CATEGORY_WORDS = {
    "Skills": {"skill", "skills"},
    "Chats": set(
        "chat chats conversa conversas conversation conversations transcript history historico histórico export exportacao exportação".split()
    ),
    "Projetos": {"projeto", "projetos", "project", "projects"},
    "Trabalhos": {"trabalho", "trabalhos"},
}
BY_WORD = {word: cat for cat, words in CATEGORY_WORDS.items() for word in words}


def category(name, tools=TOOLS):
    """O assunto pode mencionar outras categorias sem mudar o destino."""
    path = Path(name)
    stem = unicodedata.normalize("NFC", path.stem).casefold()
    skill_file = path.suffix.casefold() == ".skill"
    prefix = matcher(tools).match(stem)
    if prefix:
        # RX consome o nome inteiro, inclusive Claude-Code e Chat GPT.
        first = re.search(r"[^\W_]+", stem[prefix.end() :])
        if first and first.group() in BY_WORD:
            return BY_WORD[first.group()]
        return "Skills" if skill_file else "Trabalhos"

    # Entregas locais do Codex dispensam o nome da ferramenta.
    if stem.startswith("chat-"):
        return "Chats"
    if stem.startswith("skill-"):
        return "Skills"
    tokens = set(re.findall(r"[^\W_]+", stem))
    if skill_file:
        tokens.add("skill")
    return next(
        (cat for cat, words in CATEGORY_WORDS.items() if tokens & words), "Trabalhos"
    )


def safe_file(p):
    return (
        not p.is_symlink()
        and p.is_file()
        and p.suffix.lower()[1:] in OK
        and not re.search(
            r"(?i)secret|token|keychain|password|credential|credencial|senha|api[ _-]?key|cookie|oauth|auth\.json|\.env\b|\.part\b|\.crdownload\b",
            p.name,
        )
    )


def direct(p):
    # Do not resolve a link to inspect its target.
    if not p.is_absolute() or ".." in p.parts:
        return False
    if any(
        n.lower() == "ias" and m.lower() == "arquivo"
        for n, m in zip(p.parts, p.parts[1:])
    ):
        return False
    return not any(parent.is_symlink() for parent in (*reversed(p.parents), p))


def plain(p):
    return direct(p) and p.is_dir()


def entries(p):
    if not plain(p):
        return []
    return sorted(
        x
        for x in p.iterdir()
        if not x.name.startswith((".", "~$")) and not any(ord(c) < 32 for c in x.name)
    )


def filehash(p):
    s = hashlib.sha256()
    with os.fdopen(os.open(p, os.O_RDONLY | os.O_NOFOLLOW), "rb") as f:
        for piece in iter(lambda: f.read(1048576), b""):
            s.update(piece)
    return s.hexdigest()


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def stamp(info):
    return [info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns]


def regular_stamp(path):
    """Não siga atalhos nem confunda uma pasta com a cópia esperada."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    return stamp(info) if stat.S_ISREG(info.st_mode) else None


def version_path(parent, src, sha, slot):
    """Preserve os três nomes históricos e numere a partir de <hash24>-2."""
    width, number = slot
    if not width:
        return parent / src.name
    extra = f"-{number}" if number else ""
    return parent / f"{src.stem[:45]}-{sha[:width]}{extra}{src.suffix}"


def version_slots(parent, src, sha, preferred):
    """Inclua versões existentes mesmo depois de lacunas na numeração."""
    if preferred is not None:
        yield preferred
    for slot in ((0, 0), (12, 0), (24, 0)):
        if slot != preferred:
            yield slot

    stem = version_path(parent, src, sha, (24, 0)).stem
    pattern = re.compile(
        re.escape(stem) + r"-([1-9][0-9]*)" + re.escape(src.suffix), re.I
    )
    numbers = set()
    for entry in parent.iterdir():
        match = pattern.fullmatch(entry.name)
        if match and int(match[1]) >= 2:
            numbers.add(int(match[1]))
    first_free = 2
    for number in sorted(numbers):
        if number == first_free:
            first_free += 1
        if (24, number) != preferred:
            yield (24, number)
    if (24, first_free) != preferred:
        yield (24, first_free)


def choose_version(parent, src, sha, current, preferred):
    # Uma cópia idêntica tem preferência sobre qualquer nome livre.
    free = None
    for slot in version_slots(parent, src, sha, preferred):
        dst = version_path(parent, src, sha, slot)
        if not os.path.lexists(dst):
            if free is None:
                free = slot
            continue
        mark = regular_stamp(dst)
        if not mark or mark[0] == current[0] or mark[1] != current[1]:
            continue
        try:
            if filehash(dst) == sha and regular_stamp(dst) == mark:
                return slot, mark
        except (FileNotFoundError, IsADirectoryError, PermissionError):
            # Uma entrada inacessível ou em alteração continua reservada.
            continue
    return free, None


def put(path, data):
    if not direct(path) or (path.exists() and not path.is_file()):
        raise RuntimeError("caminho inesperado")
    if path.is_file() and path.read_text() == data:
        return
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as t:
        t.write(data)
    os.replace(t.name, path)


def sync(h, base, require_config=False):
    if not plain(base) or not plain(h / "Documents/IAs"):
        raise RuntimeError("raiz inacessível")
    previous_mask = os.umask(0o077)
    try:
        guard = base / "lock"
        if guard.is_symlink() or (guard.exists() and not guard.is_file()):
            raise RuntimeError("invalid lock")
        with os.fdopen(
            os.open(guard, os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600), "a"
        ) as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return
            return _sync_locked(h, base, require_config)
    finally:
        os.umask(previous_mask)


def _sync_locked(h, base, require_config):
    documents = h / "Documents"
    root = documents / "IAs"
    codex = documents / "Codex"
    state = base / "estado.json"
    config = base / "tools.json"
    tools, native = TOOLS, True
    if require_config or os.path.lexists(config):
        if not regular_stamp(config):
            raise RuntimeError("invalid configuration")
        tools, native = profile(json.loads(config.read_text()))
    if not regular_stamp(state):
        raise RuntimeError("invalid state")
    data = json.loads(state.read_text())
    file = root / "01-Indice.txt"
    if not regular_stamp(file):
        raise RuntimeError("índice editado, revisão necessária")
    seen = data.setdefault("copias", {})
    destinations = data.setdefault("destinos", {})
    known = set()
    counts = {
        "atalhos_novos": 0,
        "copias_novas": 0,
        "copias_recuperadas": 0,
        "versoes_numeradas": 0,
        "conflitos_pendentes": 0,
    }

    def folder(p):
        p.relative_to(root)
        if not direct(p):
            raise RuntimeError("destino redirecionado")
        p.mkdir(exist_ok=True, parents=True)
        if not plain(p):
            raise RuntimeError("destino inválido")
        return p

    for t in tools:
        for cat in CATS:
            folder(root / t / cat)
    folder(root / "Compartilhados")

    def inventory():
        result = []

        def scan(top, directory, depth):
            for p in entries(directory):
                rel = str(p.relative_to(root))
                if p.is_symlink():
                    src = Path(os.readlink(p))
                    if not src.is_absolute():
                        src = p.parent / src
                    known.add((top, src))
                    result.append(
                        rel + "  ->  " + str(src).replace(str(h) + "/", "~/", 1)
                    )
                    continue
                if depth == 0 or directory.name == "Recebidos":
                    result.append(rel + "  [local]")
                if (
                    depth == 0
                    or (
                        depth == 1
                        and (
                            directory.name == "Skills"
                            if top == "Compartilhados"
                            else p.name == "Recebidos"
                        )
                    )
                ) and p.is_dir():
                    scan(top, p, depth + 1)

        for t in tools:
            for cat in CATS:
                scan(t, root / t / cat, 0)
        scan("Compartilhados", root / "Compartilhados", 0)
        return sorted(result)

    initial_rows = inventory()
    if filehash(file) != data["indice"] and file.read_text() != "".join(
        x + "\n" for x in initial_rows
    ):
        raise RuntimeError("índice editado, revisão necessária")

    def link(top, cat, name, src):
        if (top, src) in known or not plain(src):
            return
        parent = folder(root / top / cat)
        clean = re.sub(r"[^\w.-]+", "-", name).strip(".-")[:80] or "Material"
        while len(clean.encode()) > 180:
            clean = clean[:-1]
        p = parent / clean
        if os.path.lexists(p):
            p = parent / (clean + "-" + digest(str(src))[:10])
        if os.path.lexists(p):
            return
        p.symlink_to(src)
        known.add((top, src))
        counts["atalhos_novos"] += 1

    def receive(top, src):
        if not direct(src) or not safe_file(src):
            return
        s = src.stat()
        if s.st_size == 0 or s.st_mode & 0o111 or time.time() - s.st_mtime < 60:
            return
        key = digest(str(src))
        current = stamp(s)
        unchanged = seen.get(key) == current
        parent = folder(root / top / category(src.name, tools) / "Recebidos")
        # O estado não fornece caminhos. Reconstitua apenas nomes seguros em Recebidos.
        previous = destinations.get(key)
        preferred = None
        if unchanged and previous:
            old_sha = previous.get("sha256", "")
            old_width = previous.get("sufixo")
            number = previous.get("numero", 0)
            if (
                type(old_width) is int
                and old_width in (0, 12, 24)
                and type(number) is int
                and (number == 0 or (old_width == 24 and number >= 2))
                and isinstance(old_sha, str)
                and re.fullmatch("[0-9a-f]{64}", old_sha)
            ):
                preferred = (old_width, number)
                dst = version_path(parent, src, old_sha, preferred)
                saved = regular_stamp(dst)
                if saved and saved == previous.get("marca") and saved[0] != s.st_ino:
                    return

        sha = filehash(src)
        if regular_stamp(src) != current:
            return

        def remember(slot, mark):
            width, number = slot
            seen[key] = current
            destinations[key] = {"sha256": sha, "sufixo": width, "marca": mark}
            if number:
                destinations[key]["numero"] = number

        slot, mark = choose_version(parent, src, sha, current, preferred)
        if mark:
            remember(slot, mark)
            return
        with tempfile.TemporaryDirectory(dir=parent, prefix=".entrada-") as tmp:
            q = Path(tmp) / "arquivo"
            subprocess.run(
                ["/bin/cp", "-cpP", str(src), str(q)],
                check=True,
                stderr=subprocess.DEVNULL,
            )
            staged = regular_stamp(q)
            if not staged or filehash(q) != sha:
                return
            # O nome pode ser ocupado entre a consulta e a criação atômica.
            # Limite apenas as disputas simultâneas, não o número de versões.
            for attempt in range(3):
                if not plain(parent):
                    raise RuntimeError("destino redirecionado")
                if attempt:
                    slot, mark = choose_version(parent, src, sha, current, preferred)
                    if mark:
                        remember(slot, mark)
                        return
                if slot is None:
                    continue
                if regular_stamp(src) != current:
                    return
                dst = version_path(parent, src, sha, slot)
                try:
                    os.link(q, dst)
                    break
                except FileExistsError:
                    continue
            else:
                counts["conflitos_pendentes"] += 1
                return
        # A remoção do link temporário altera o ctime. Confira os outros
        # campos para não registrar um arquivo substituído por outro processo.
        mark = regular_stamp(dst)
        if not mark or mark[:3] != staged[:3]:
            counts["conflitos_pendentes"] += 1
            return
        remember(slot, mark)
        if slot[1]:
            counts["versoes_numeradas"] += 1
        counts["copias_recuperadas" if unchanged else "copias_novas"] += 1

    for top, path in [
        ("ChatGPT", documents / "ChatGPT"),
        ("Codex", codex),
        ("Antigravity", h / ".gemini/antigravity/scratch"),
    ] + [
        (a, documents / a) for a in ("Gemini", "Claude", "Claude-Code", "Antigravity")
    ]:
        if not native or top not in tools:
            continue
        for p in entries(path):
            if p.is_symlink():
                continue
            if top == "Codex" and re.fullmatch(r"\d{4}-\d{2}-\d{2}", p.name):
                for session in entries(p):
                    if not plain(session):
                        continue
                    for sub in (
                        "outputs",
                        "output",
                        "Chats",
                        "Skills",
                        "Projetos",
                        "Trabalhos",
                    ):
                        src = session / sub
                        if not plain(src):
                            continue
                        items = [
                            f
                            for f in entries(src)
                            if not f.is_symlink()
                            and f.name
                            not in (
                                "work",
                                "node_modules",
                                "tmp",
                                "venv",
                                "__pycache__",
                            )
                        ]
                        if not items:
                            continue
                        for item in items:
                            if (
                                sub in ("outputs", "output")
                                and item.is_file()
                                and item.name.lower().startswith(("chat-", "skill-"))
                            ):
                                receive(top, item)
                        if sub in ("output", "outputs") and (
                            (top, src) in known
                            or any(a == top and src in b.parents for a, b in known)
                        ):
                            continue
                        if sub in CATS:
                            for f in items:
                                if plain(f):
                                    link(top, sub, f.name, f)
                                elif f.is_file():
                                    receive(top, f)
                        else:
                            title = next((x for x in items if x.is_file()), items[0])
                            link(top, "Trabalhos", title.stem + "-" + p.name, src)
                continue
            if not plain(p):
                continue
            if p.name in (
                "node_modules",
                "tmp",
                "work",
                "__pycache__",
                "venv",
                "00-IAs",
            ):
                continue
            if any(a == top and p in b.parents for a, b in known):
                continue
            link(top, "Projetos", p.name, p)
    for top, skill_root in [
        ("Codex", ".codex/skills"),
        ("Gemini", ".gemini/skills"),
        ("Antigravity", ".gemini/config/skills"),
        ("Antigravity", ".gemini/antigravity/skills"),
        ("Claude-Code", ".claude/skills"),
        ("Compartilhados", ".agents/skills"),
    ]:
        if not native or top not in tools + ("Compartilhados",):
            continue
        for p in entries(h / skill_root):
            if plain(p) and regular_stamp(p / "SKILL.md"):
                link(top, "Skills", p.name, p)
    projects = set()
    for top in tools + ("Compartilhados",):
        if not native:
            continue
        for p in entries(
            root / top / "Projetos" if top != "Compartilhados" else root / top
        ):
            if p.is_symlink() and (top, Path(os.readlink(p))) in known:
                projects.add(Path(os.readlink(p)))
            elif plain(p):
                projects.add(p)
    for p in sorted(projects):
        if not (
            documents in p.parents or h / ".gemini/antigravity/scratch" in p.parents
        ) or not plain(p):
            continue
        for prefix, top in [
            (".claude", "Claude-Code"),
            (".codex", "Codex"),
            (".gemini", "Gemini"),
            (".agents", "Compartilhados"),
        ]:
            if top not in tools + ("Compartilhados",):
                continue
            src = p / prefix / "skills"
            if plain(src) and any(
                regular_stamp(x / "SKILL.md") for x in entries(src) if plain(x)
            ):
                link(top, "Skills", p.name, src)
    try:
        if not plain(h / "Downloads"):
            raise PermissionError
        incoming = entries(h / "Downloads")
    except PermissionError:
        incoming = []
        counts["downloads_sem_acesso"] = 1
    for p in incoming:
        tool = identify(p.name, tools)
        if tool:
            receive(tool, p)
    scratch = h / "Library/Application Support/Claude/scratch-workspaces"
    try:
        orgs = entries(scratch) if native and "Claude" in tools else []
    except PermissionError:
        orgs = []
        counts["claude_temporario_sem_acesso"] = 1
    for org in orgs:
        for account in entries(org):
            for session in entries(account):
                if session.name.startswith("scratch-"):
                    for p in entries(session):
                        receive("Claude", p)
    rows = inventory()
    body = "".join(x + "\n" for x in rows)
    file = root / "01-Indice.txt"
    if not regular_stamp(file) or filehash(file) != data["indice"]:
        if not (regular_stamp(file) and file.read_text() == body):
            raise RuntimeError("índice editado, revisão necessária")
    put(file, body)
    data["indice"] = digest(body)
    put(state, json.dumps(data, sort_keys=True))
    counts.update(
        {
            "registros": len(rows),
            "hora": datetime.datetime.now().isoformat(timespec="seconds"),
        }
    )
    put(base / "ultima-execucao.json", json.dumps(counts))
    print(json.dumps(counts))
    return counts


def run(home):
    base = home / "Library/Application Support/OrganizadorIAs"
    if not plain(base) or not regular_stamp(base / "tools.json"):
        raise RuntimeError("Use the installer first")

    def report(message):
        put(
            base / "estado-app.txt",
            datetime.datetime.now().isoformat(timespec="seconds")
            + " "
            + message
            + "\n",
        )

    try:
        counts = sync(home, base, require_config=True)
        if counts is None:
            return
        flag = any(
            counts.get(k)
            for k in (
                "downloads_sem_acesso",
                "claude_temporario_sem_acesso",
                "conflitos_pendentes",
            )
        )
        report("Partial" if flag else "OK")
    except Exception as exc:
        # Keep local paths and filenames out of error reports.
        put(base / "ultimo-erro-app.txt", type(exc).__name__ + "\n")
        report("Failed")
        raise


if __name__ == "__main__":
    try:
        run(Path.home())
    except Exception as exc:
        sys.exit("Organizer failed: " + type(exc).__name__)
