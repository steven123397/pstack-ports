"""Prepare detached local workers from one immutable Git tree. No dispatch or cleanup."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def git(repo, *args, index=None, data=None):
    env = os.environ.copy()
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
        env.pop(key, None)
    if index:
        env["GIT_INDEX_FILE"] = str(index)
    return subprocess.run(["git", "-C", str(repo), "--literal-pathspecs", *args],
                          input=data, stdout=subprocess.PIPE, env=env, check=True).stdout


def value(repo, *args, **kwargs):
    return git(repo, *args, **kwargs).decode().rstrip("\r\n")


def snapshot(repo, sha, paths, include):
    """Capture tracked changes once. Never stage anything in the source index."""
    if value(repo, "rev-parse", "HEAD") != sha or git(repo, "ls-files", "-u"):
        raise ValueError("snapshot requires current HEAD and no unmerged entries")
    patch = git(repo, "diff", "--binary", "--no-ext-diff", "--no-textconv",
                "--no-renames", "--ignore-submodules=none", sha, "--", *paths)
    with tempfile.TemporaryDirectory() as tmp:
        index = Path(tmp) / "index"
        git(repo, "read-tree", sha, index=index)
        if patch:
            git(repo, "apply", "--cached", "--whitespace=nowarn", "-", data=patch, index=index)
        for name in include:
            untracked = git(repo, "ls-files", "-z", "--others", "--exclude-standard", "--", name)
            if untracked != os.fsencode(name) + b"\0" or not (repo / name).is_file():
                raise ValueError(f"expected one unignored untracked file: {name}")
            git(repo, "add", "--", name, index=index)
        return value(repo, "write-tree", index=index)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("count", type=int)
    parser.add_argument("--base", default="HEAD")
    parser.add_argument("--parent", type=Path, default=Path(tempfile.gettempdir()))
    parser.add_argument("--expect-tree", help="reject changed inputs before creating a follow-up batch")
    parser.add_argument("--snapshot", action="store_true")
    parser.add_argument("--path", action="append", default=[], help="tracked scope relative to repo root")
    parser.add_argument("--include", action="append", default=[], help="one untracked file, repo relative")
    args = parser.parse_args()
    if args.count < 1 or ((args.path or args.include) and not args.snapshot):
        parser.error("positive count required; --path and --include require --snapshot")
    repo = Path(value(".", "rev-parse", "--show-toplevel")).resolve()
    parent = args.parent.resolve(strict=True)
    if not parent.is_dir() or parent.is_relative_to(repo):
        parser.error("choose a writable parent outside the source tree")
    sha = value(repo, "rev-parse", "--verify", "--end-of-options", args.base + "^{commit}")
    tree = (snapshot(repo, sha, args.path, args.include) if args.snapshot
            else value(repo, "rev-parse", sha + "^{tree}"))
    if args.expect_tree and args.expect_tree != tree:
        parser.error(f"input tree changed: {tree}")
    root = Path(tempfile.mkdtemp(prefix="pstack-", dir=parent))
    print(f"Worktrees retained for review: {root}", file=sys.stderr)
    workers = []
    for i in range(args.count):
        path = root / f"worker-{i + 1}"
        git(repo, "worktree", "add", "--quiet", "--detach", str(path), sha)
        actual = Path(value(path, "rev-parse", "--show-toplevel")).resolve()
        if actual != path or value(path, "rev-parse", "HEAD") != sha:
            raise ValueError(f"wrong root or HEAD: {path}")
        if git(path, "status", "--porcelain", "--untracked-files=all"):
            raise ValueError(f"unexpected changes after checkout: {path}")
        if args.snapshot:
            git(path, "read-tree", "-u", "-m", "HEAD", tree)
        if value(path, "write-tree") != tree or git(path, "diff", "--name-only"):
            raise ValueError(f"tree mismatch: {path}")
        workers.append(str(path))
    print(json.dumps(dict(sha=sha, tree=tree, workers=workers)))


if __name__ == "__main__":
    main()
