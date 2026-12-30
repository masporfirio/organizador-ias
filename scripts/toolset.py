"""Shared public configuration. A tool identifier is never a path."""

import re

DEFAULTS = ("Antigravity", "ChatGPT", "Claude", "Claude-Code", "Codex", "Gemini")
CATEGORIES = ("Projetos", "Trabalhos", "Chats", "Skills")


def validate(names):
    if not isinstance(names, (list, tuple)) or not names:
        raise ValueError("Select at least one tool")
    reserved = {"arquivo", "compartilhados", "ias", "recebidos"}
    builtins = {name.lower().replace("-", ""): name for name in DEFAULTS}
    for name in names:
        if (
            not isinstance(name, str)
            or len(name) > 48
            or not re.fullmatch(r"[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*", name)
        ):
            raise ValueError("Use short ASCII identifiers separated by single hyphens")
        key = name.lower().replace("-", "")
        if key in reserved or builtins.get(key, name) != name:
            raise ValueError("Reserved, duplicate or noncanonical identifier")
        reserved.add(key)
    return tuple(names)


def profile(data):
    if (
        not isinstance(data, dict)
        or set(data) != {"tools", "native"}
        or type(data["native"]) is not bool
    ):
        raise ValueError("Expected tools and a boolean native flag")
    return validate(data["tools"]), data["native"]
