"""Save and retrieve local task handoffs shared by linked Git worktrees."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


def git(*args):
    return subprocess.check_output(["git", *args], encoding="utf-8").strip()


def write(path, data):
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(f.name, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    save = commands.add_parser("save")
    save.add_argument("task")
    for field in ("goal", "verified", "blocked", "next"):
        save.add_argument("--" + field, required=True)
    save.add_argument("--thread", default=os.getenv("CODEX_THREAD_ID"))
    commands.add_parser("show").add_argument("task", nargs="?")
    commands.add_parser("list")
    args = parser.parse_args()
    try:
        root = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir")) / "pstack" / "handoffs"
        if args.action == "list":
            for path in sorted(root.glob("task-*.json")):
                entry = json.loads(path.read_text(encoding="utf-8"))
                print(entry["task"], entry["updated"], entry["goal"])
            return
        index = root / "latest.json"
        task = args.task or json.loads(index.read_text(encoding="utf-8"))["task"]
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", task):
            parser.error("Use a lowercase task slug (a-z, digits, hyphen, underscore)")
        path = root / f"task-{task}.json"
        if args.action == "show":
            print(path.read_text(encoding="utf-8"))
            return
        entry = dict(task=task, goal=args.goal, verified=args.verified, blocked=args.blocked,
                     next=args.next, thread=args.thread, updated=datetime.now(timezone.utc).isoformat(),
                     worktree=git("rev-parse", "--show-toplevel"), branch=git("branch", "--show-current") or None,
                     sha=git("rev-parse", "--verify", "HEAD"), status=git("status", "--short"))
        root.mkdir(parents=True, exist_ok=True)
        write(path, entry)
        write(index, {"task": task})
        print(path)
    except (OSError, subprocess.CalledProcessError, KeyError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
