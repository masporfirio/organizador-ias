"""Private protocol between the macOS window and its embedded organizer."""

import contextlib
import io
import json
import os
import sys
from pathlib import Path

import manage
import organizar
from toolset import DEFAULTS, profile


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
    report = base / "estado-app.txt"
    last = base / "ultima-execucao.json"
    counts = json.loads(last.read_text()) if last.is_file() else {}
    return dict(tools=", ".join(names), scheduled=agent.exists(), native=native,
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
    except (ValueError, FileExistsError) as error:
        print(json.dumps({"error": str(error)}))
        sys.exit(1)
    except Exception as error:
        print(json.dumps({"error": type(error).__name__ +
                          ". Check folder access, the index and your existing installation."}))
        sys.exit(1)
