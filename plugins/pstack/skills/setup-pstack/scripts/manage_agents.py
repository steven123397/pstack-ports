"""Register the bundled Codex roles. Python 3.11+, no third-party packages."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import tomllib

ROLES = ("poteto-agent", "comment-sicko", "poteto-worker")
TEMPLATES = Path(__file__).resolve().parents[3] / "agents"


def header(body):
    return b"# pstack v1 sha256=" + hashlib.sha256(body).hexdigest().encode()


def render(role, model=None, effort=None):
    body = (TEMPLATES / f"{role}.toml").read_text(encoding="utf-8").rstrip() + "\n"
    for key, value in (("model", model), ("model_reasoning_effort", effort)):
        if value:
            body += f"{key} = {json.dumps(value, ensure_ascii=False)}\n"
    data = tomllib.loads(body)
    if data["name"] != role or not data["developer_instructions"].strip():
        raise ValueError(f"invalid template: {role}")
    raw = body.encode()
    return header(raw) + b"\n" + raw


def inspect(path):
    if path.is_symlink():
        return "conflict", None
    if not path.exists():
        return "missing", None
    if not path.is_file():
        return "conflict", None
    raw = path.read_bytes()
    mark, _, body = raw.partition(b"\n")
    if mark != header(body):
        return "modified" if mark.startswith(b"# pstack v1 ") else "conflict", raw
    config = tomllib.loads(body.decode())
    return ("managed" if config["name"] == path.stem else "conflict"), raw


def save(path, old, new):
    if old is None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(new)
        return
    if new is None:
        if inspect(path) != ("managed", old):
            raise ValueError(f"changed during removal: {path}")
        path.unlink()
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
    try:
        temp.write_bytes(new)
        if inspect(path) != ("managed", old):
            raise ValueError(f"changed during upgrade: {path}")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("status", "install", "remove"))
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--project", type=Path, metavar="ROOT")
    scope.add_argument("--user", action="store_true")
    parser.add_argument("--role", choices=ROLES)
    parser.add_argument("--model", help="explicit model ID, or inherit to clear overrides")
    parser.add_argument("--tiered", action="store_true",
                        help="install all roles with GPT-6.2 Sol high for routine work only")
    parser.add_argument("--effort")
    parser.add_argument("--available", action="append", default=[], metavar="MODEL[:EFFORT]")
    args = parser.parse_args(argv)
    if args.tiered and (args.action != "install" or args.role or args.model or args.effort):
        parser.error("--tiered requires install without individual role overrides")
    if args.project and not args.project.is_dir():
        parser.error("project root must exist")
    if args.model is not None or args.effort is not None:
        if args.action != "install" or not args.role or not args.model:
            parser.error("overrides require install --role and --model")
        if args.model == "inherit" and args.effort:
            parser.error("inherit clears both model and effort")

    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    base = args.project.resolve() / ".codex" if args.project else home.resolve()
    folder = base / "agents"
    for directory in (base, folder):
        if directory.resolve() != directory:
            parser.error(f"refusing redirected directory: {directory}")
    roles = (args.role,) if args.role else ROLES
    duplicates = set()
    for other in folder.glob("*.toml"):
        if other.is_symlink() or not other.is_file():
            continue
        try:
            name = tomllib.loads(other.read_text(encoding="utf-8")).get("name")
        except ValueError:
            continue
        if name in roles and other.stem != name:
            duplicates.add(name)
            print("duplicate", name, other)

    blocked = False
    pending = []
    for role in roles:
        path = folder / f"{role}.toml"
        state, old = inspect(path)
        if state in ("modified", "conflict") or role in duplicates:
            print("preserve", state, path)
            blocked = True
            continue
        config = tomllib.loads(old.decode()) if old else {}
        model, effort = config.get("model"), config.get("model_reasoning_effort")
        if args.action == "status":
            print(state, path, model or "inherit", effort or "default")
            continue
        if args.action == "remove":
            new = None
        else:
            if args.tiered and role == "poteto-worker":
                model, effort = "gpt-6.2-sol", "high"
            elif args.model:
                model = None if args.model == "inherit" else args.model
                effort = args.effort
            if model and (model + (f":{effort}" if effort else "")) not in args.available:
                parser.error(f"unconfirmed model/effort for {role}: {model} {effort or ''}")
            new = render(role, model, effort)
        if old == new:
            print("unchanged", path)
        else:
            pending.append((path, old, new))
    for path, old, new in pending:
        save(path, old, new)
        print("removed" if new is None else "installed", path)
    return 1 if blocked else 0


if __name__ == "__main__":
    raise SystemExit(main())
