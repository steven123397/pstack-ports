"""Read-only inventory and migration checks for the standalone Codex tree."""
import argparse
import json
import posixpath
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
BASE = "7575efffeea66f14f78fcb09c07c2675882cb0a4"
TREE = "e70f0fc4e6e6af4f38ddfbb72c8419eee018dbe2"
SOURCE = "8981a0b5638d2122e0bfa1d5e5e9d63b08d15130:pstack-zh"

# One entry per exception. Identity mappings are implicit, including fixture files.
# source -> (destination, reason); None marks an explicitly unsupported file.
MOVES = {".cursor-plugin/plugin.json": ("plugins/pstack/.codex-plugin/plugin.json", "Codex manifest")}
for role in ("poteto-agent", "comment-sicko"):
    MOVES[f"agents/{role}.md"] = (f"plugins/pstack/agents/{role}.toml", "native agent template")
PACKAGED = ("skills/", "assets/", "agents/", "automations/", "docs/guide/", "docs/harness/")
PACKAGE = "plugins/pstack/"


def destination(src):
    if src.startswith(("skills/make-bot-ui/", "automations/benny/")):
        return None, "Excluded from the Codex distribution"
    if src in MOVES:
        return MOVES[src]
    if src.startswith(PACKAGED) or src in {"README.md", "plugin.json"}:
        return PACKAGE + src, "plugin package"
    return src, ""



GENERATED = {".gitattributes": "standalone script LF rules"}
MAINTENANCE = {"docs/codex-adaptation-plan.md", "docs/codex-platform-notes.md"}
PATTERNS = {
    "dispatch": r'\b(?:Task|Project)\s*\(|\b(?:cloud_base_branch|subagent_type|run_in_background)\b|\benvironment\s*["\x27]?\s*[:=]\s*["\x27]?cloud\b',
    "path": r'\.cursor(?:-plugin)?[/\\]|agent-transcripts/|\.mdc\b',
    "model": r'\b(?:claude|gemini|composer|gpt)-[\w.-]+',
    "rule": r'\b(?:disable-model-invocation|alwaysApply)\b',
    "tool": r'cursor-(?:team-kit|subscriptions|app-control)|/(?:loop|deslop|in-cloud)\b|(?:Task|Project)\x60?\s*(?:工具|子代理|worker)|cursor[.:]Task',
}
RULES = {key: re.compile(expr, re.I) for key, expr in PATTERNS.items()}
LINK = re.compile(r'\]\(\s*(?:<([^>]+)>|([^)\s]+))')
ENTRY = re.compile(r'(?:\x60|<skill dir>/|\s)((?:\.\./)*(?:scripts|playbooks|references|assets)/[\w./-]+)(?=[\x60\s])')
URI = re.compile(r'skill://([\w-]+)(/[\w./-]+)?')


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def baseline():
    if git("rev-parse", BASE + "^{tree}").decode().strip() != TREE:
        raise ValueError("Codex baseline tree mismatch")
    # The Chinese history is optional in a standalone clone.
    result = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", "--quiet", SOURCE],
                            capture_output=True)
    if result.returncode == 0 and result.stdout.decode().strip() != TREE:
        raise ValueError("Chinese source tree mismatch")
    return tree_files(BASE)


def tree_files(revision):
    records = git("ls-tree", "-rz", revision).split(b"\0")[:-1]
    blobs = {}
    for record in records:
        meta, path = record.split(b"\t", 1)
        blobs[path.decode()] = meta.split()[-1]
    raw = subprocess.check_output(["git", "-C", str(ROOT), "cat-file", "--batch"],
                                  input=b"\n".join(blobs.values()) + b"\n")
    files = {}
    offset = 0
    for path in blobs:
        end = raw.index(b"\n", offset)
        size = int(raw[offset:end].split()[-1])
        files[path] = raw[end + 1:end + 1 + size]
        offset = end + size + 2
    return files


def group(path):
    path = path.removeprefix(PACKAGE)
    if path.startswith("automations/benny/"):
        return "benny"
    if path.startswith("agents/"):
        return "agent"
    if path.startswith("skills/") and path.endswith("/SKILL.md"):
        return "principle" if path.startswith("skills/principle-") else "skill"
    if path.startswith("skills/poteto-mode/playbooks/"):
        return "playbook"
    if path.startswith("docs/") or path == "README.md":
        return "guide"
    if "/scripts/" in path:
        return "script"
    return "other"


def anchors(data):
    result = set()
    fence = None
    for line in data.decode("utf-8-sig").splitlines():
        if line.startswith(("```", "~~~")):
            if not fence or line.startswith(fence):
                fence = None if fence else line[:3]
            continue
        if not fence and re.match(r"^#{1,6}\s", line):
            title = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", line.lstrip("#").strip())
            base = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            slug = base
            i = 0
            while slug in result:
                i += 1
                slug = f"{base}-{i}"
            result.add(slug)
    return result


def upstream_changes(old, new, current):
    for src in sorted(old.keys() | new.keys()):
        if old.get(src) == new.get(src):
            continue
        target, _ = destination(src)
        state = "added" if src not in old else "removed" if src not in new else "changed"
        local = current.get(target)
        normalize = lambda data: data.replace(b"\r\n", b"\n") if data else data
        review = (normalize(local) != normalize(old.get(src)) and
                  normalize(local) != normalize(new.get(src)))
        yield dict(source=src, target=target, change=state, review=review)


def findings(files):
    dirs = set()
    for path in files:
        parent = posixpath.dirname(path)
        while parent:
            dirs.add(parent)
            parent = posixpath.dirname(parent)
    for path, data in files.items():
        if not path.endswith((".md", ".ts", ".mjs", ".sh", ".json", ".yaml", ".toml", ".mdc", "/statechart", "/watch-pr")):
            continue
        folder = posixpath.dirname(path)
        skill = folder
        while skill and skill + "/SKILL.md" not in files:
            skill = posixpath.dirname(skill)
        scope = "guide" if group(path) == "guide" else "runtime"
        for no, line in enumerate(data.decode("utf-8-sig").splitlines(), 1):
            for key, rule in RULES.items():
                if path not in MAINTENANCE and rule.search(line):
                    yield path, no, scope, key, line.strip()
            if not path.endswith(".md"):
                continue
            refs = [(folder, a or b) for a, b in LINK.findall(line)]
            for ref in ENTRY.findall(line):
                if scope == "guide" and ref == "scripts/generate-pstack-harness-trees.mjs":
                    yield path, no, scope, "upstream-script", ref
                    continue
                base = folder if ref.startswith("../") else (skill or folder)
                refs.append((base, ref))
            for name, tail in URI.findall(line):
                prefix = posixpath.dirname(skill) if skill else "skills"
                refs.append((prefix, name + (tail or "/SKILL.md")))
            for base, ref in refs:
                target = unquote(re.split(r"[?#]", ref)[0])
                fragment = unquote(ref.partition("#")[2])
                if fragment and not re.match(r"^(?:[\w+.-]+:|/|~|\$|<)", target):
                    linked = posixpath.normpath(posixpath.join(base, target)) if target else path
                    if linked.endswith(".md") and linked in files and fragment not in anchors(files[linked]):
                        yield path, no, scope, "anchor", ref
                if not target or re.match(r"^(?:[\w+.-]+:|/|~|\$|<)", target):
                    continue
                dest = posixpath.normpath(posixpath.join(base, target))
                if dest not in files and dest not in dirs:
                    yield path, no, scope, "broken", ref


def audit(old, current):
    inventory, issues = [], []
    targets = {}
    for src, data in old.items():
        dest, reason = destination(src)
        if dest is None:
            state = "unsupported"
        elif dest not in current:
            state = "missing"
            issues.append((dest, 1, "inventory", "missing", src))
        else:
            changed = current[dest].replace(b"\r\n", b"\n") != data.replace(b"\r\n", b"\n")
            state = "rewrite" if changed else "keep"
            if src != dest:
                state = "move+" + state
        if dest is not None:
            if dest in targets:
                raise ValueError(f"Duplicate destination: {dest}")
            targets[dest] = src
        inventory.append((group(src), state, src, dest, reason))
    for dest in sorted(current.keys() - targets.keys()):
        if dest.startswith(PACKAGE + "skills/") and dest.endswith("/agents/openai.yaml"):
            reason = "tools/port/policies.py"
        else:
            reason = GENERATED.get(dest, "")
        inventory.append((group(dest), "generated" if reason else "added", None, dest, reason))

    known = Counter((path, key, text) for path, _, _, key, text in findings(old))
    inherited = []
    for item in findings(current):
        path, _, _, key, text = item
        signature = targets.get(path, path), key, text
        # A terminology-only edit does not introduce a new platform reference.
        if not known[signature] and signature[0] == "docs/harness/claude-code.md":
            signature = signature[0], key, text.replace(" worker ", "工人")
        if known[signature]:
            known[signature] -= 1
            inherited.append(item)
        else:
            issues.append(item)
    return inventory, issues, inherited


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", action="store_true", help="emit all paths as JSON")
    parser.add_argument("--all", action="store_true", help="also list inherited findings")
    parser.add_argument("--compare", metavar="REV:PATH", help="compare a Chinese Git tree read-only")
    args = parser.parse_args()
    paths = git("ls-files", "-z", "--cached", "--others", "--exclude-standard").decode().split("\0")
    current = {p: (ROOT / p).read_bytes() for p in paths
               if p and (p == "tools/port/README.md" or not p.startswith("tools/")) and (ROOT / p).is_file()}
    old = baseline()
    if args.compare:
        tree = git("rev-parse", "--verify", "--end-of-options", args.compare).decode().strip()
        if git("cat-file", "-t", tree).strip() != b"tree":
            parser.error("Expected a Git tree such as main:pstack-zh")
        print(json.dumps(list(upstream_changes(old, tree_files(tree), current)), ensure_ascii=False, indent=2))
        return 0
    inventory, issues, inherited = audit(old, current)
    if args.inventory:
        keys = ("group", "state", "source", "target", "reason")
        print(json.dumps([dict(zip(keys, row)) for row in inventory], ensure_ascii=False, indent=2))
    else:
        print("Source:", dict(Counter(row[0] for row in inventory if row[2])))
        print("Inventory:", dict(Counter(row[1] for row in inventory)))
        print("Inherited:", dict(Counter(item[2] + "/" + item[3] for item in inherited)))
        for label, items in (("baseline", inherited if args.all else []), ("new", issues)):
            for path, no, scope, key, text in items:
                print(f"{path}:{no}: {label} {scope}/{key} {text[:160]}")
        print(f"New findings: {len(issues)}")
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
