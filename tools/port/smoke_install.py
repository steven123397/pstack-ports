"""Exercise the local marketplace against a disposable CODEX_HOME."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import check


def main():
    exe = shutil.which("codex")
    if not exe:
        raise SystemExit("Codex CLI required")
    plugin = "pstack@pstack-ports"
    with tempfile.TemporaryDirectory(prefix="pstack-market-") as tmp:
        root = Path(tmp).resolve()
        market = root / "market"
        home = root / "home"
        home.mkdir()
        env = dict(os.environ, CODEX_HOME=str(home))

        def cli(*args):
            result = subprocess.run([exe, "plugin", *args], env=env, cwd=root,
                                    capture_output=True, encoding="utf-8", timeout=90)
            if result.returncode:
                raise SystemExit(result.stderr or result.stdout)
            return result.stdout

        def stage(revision):
            if market.exists():
                shutil.rmtree(market)
            files = check.tree_files(revision) if revision else {
                name: (check.ROOT / name).read_bytes()
                for name in check.git("ls-files", "-z", "plugins", ".agents").decode().split("\0")
                if name and (check.ROOT / name).is_file()
            }
            for name, data in files.items():
                if name.startswith(("plugins/", ".agents/")):
                    path = market / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(data)

        def install(label):
            info = json.loads(cli("add", plugin, "--json"))
            target = Path(info["installedPath"]).resolve()
            assert target.is_relative_to(home), target
            source = market / "plugins/pstack"
            for component in ("skills/make-bot-ui", "automations/benny"):
                assert (target / component).exists() == (source / component).exists(), component
            assert len(list(target.glob("skills/*/SKILL.md"))) == len(list(source.glob("skills/*/SKILL.md")))
            for file in source.rglob("*"):
                if file.is_file():
                    assert file.read_bytes() == (target / file.relative_to(source)).read_bytes(), file
            handoff = "skills/poteto-mode/scripts/checkpoint.py"
            assert (target / handoff).exists() == (source / handoff).exists()
            print(label, "OK", flush=True)
            return target

        stage("5868a0c")
        cli("marketplace", "add", str(market))
        install("clean")
        stage(None)
        target = install("upgrade")
        cli("remove", plugin)
        assert not target.exists()
        stage("5868a0c")
        target = install("rollback")
        cli("remove", plugin)
        assert not target.exists()
        cli("marketplace", "remove", "pstack-ports")
        print("uninstall OK")


if __name__ == "__main__":
    main()
