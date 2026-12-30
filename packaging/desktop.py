"""Private protocol between the macOS window and its embedded organizer."""

import contextlib
import errno
import io
import json
import os
import stat
import sys
from pathlib import Path

import manage
import organizar
from toolset import CATEGORIES, DEFAULTS, profile


def organized_count(home, names):
    """Count current visible files, including versions, without following links."""
    total = 0
    try:
        # Open each component relative to its parent, even if a directory is
        # replaced between the profile check and this read-only inventory.
        flags = os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW
        for name in names:
            for category in CATEGORIES:
                with contextlib.ExitStack() as stack:
                    fd = os.open(home, flags)
                    stack.callback(os.close, fd)
                    try:
                        for part in ("Documents", "IAs", name, category, "Recebidos"):
                            fd = os.open(part, flags, dir_fd=fd)
                            stack.callback(os.close, fd)
                    except OSError as error:
                        if error.errno in (errno.ENOENT, errno.ENOTDIR, errno.ELOOP):
                            continue
                        raise
                    for filename in os.listdir(fd):
                        if not filename.startswith((".", "~$")):
                            info = os.stat(filename, dir_fd=fd, follow_symlinks=False)
                            total += int(stat.S_ISREG(info.st_mode))
    except OSError:
        return None  # An inaccessible folder must not appear as a zero total.
    return total


def error_code(error):
    # Stable public codes keep local paths out of translated dialogs.
    if isinstance(error, FileExistsError):
        return "existing"
    message = str(error)
    for prefix, code in (
        ("Drag Organizador", "install"), ("Another installation", "existing"),
        ("Existing or incomplete", "existing"), ("A file occupies", "existing"),
        ("Another schedule", "job"), ("Job already", "job"), ("Refusing to remove", "job"),
        ("Complete the manual", "manual"), ("A cycle", "busy"),
        ("Use a regular", "account"), ("Redirected path", "redirect"),
        ("Reserved,", "names"), ("Use short ASCII", "names"), ("Select at least", "names"),
        ("índice editado", "index"),
    ):
        if message.startswith(prefix):
            return code
    return "generic"


def dispatch(home, bundle, args):
    if bundle not in (home / "Applications" / manage.APP, Path("/Applications") / manage.APP):
        raise ValueError("Drag Organizador IAs to Applications, then open the installed copy.")
    manage.check_path(bundle)
    base = home / manage.BASE
    agent = home / manage.AGENT
    for target in (base, agent, base / "tools.json", base / "estado.json",
                   base / "ultima-execucao.json", base / "estado-app.txt"):
        manage.check_path(target)
    other = home / "Applications" / manage.APP
    if other != bundle and os.path.lexists(other):
        raise ValueError("Another installation exists in ~/Applications. Keep it in place.")
    action, *options = args
    background = action == "background"
    if background:
        action = "run"
    if action == "setup":
        native, labels = options
        names = [name.strip() for name in labels.split(",")]
        manage.install(home, names, native == "yes", prebuilt=True)
    if not base.exists() and action == "status":
        return {"defaults": ", ".join(DEFAULTS)}
    if not (base / "tools.json").is_file() or not (base / "estado.json").is_file():
        raise ValueError("Existing or incomplete installation. Keep your files and review the setup guide.")
    names, native = profile(json.loads((base / "tools.json").read_text()))
    if agent.exists():
        import plistlib
        job = plistlib.loads(agent.read_bytes())
        if job.get("ProgramArguments") != [str(bundle / manage.EXEC), "--background"]:
            raise ValueError("Another schedule exists. Keep the original installation.")
    if action == "run":
        with contextlib.redirect_stdout(io.StringIO()) as output:
            organizar.run(home)
        if not output.getvalue():
            raise ValueError("A cycle is already running. Try again later.")
    elif action in ("enable", "disable"):
        manage.schedule(home, action == "enable", desktop=bundle)
    elif action not in ("setup", "status"):
        raise ValueError("Unknown action")
    if background:
        return {}
    report = base / "estado-app.txt"
    last = base / "ultima-execucao.json"
    counts = json.loads(last.read_text()) if last.is_file() else {}
    return dict(total=organized_count(home, names),
                tools=", ".join(names), scheduled=agent.exists(), native=native,
                status=report.read_text().strip() if report.is_file() else "",
                counts={k: v for k, v in counts.items() if type(v) is int})


if __name__ == "__main__":
    os.umask(0o077)
    try:
        if os.getuid() == 0:
            raise ValueError("Use a regular macOS account.")
        with contextlib.redirect_stdout(io.StringIO()):
            result = dispatch(Path.home(), Path(__file__).resolve().parents[2], sys.argv[1:])
        print(json.dumps(result))
    except Exception as error:
        print(json.dumps({"error": error_code(error)}))
        sys.exit(1)
