"""Claim a Slack root report once per local repository and processing stage."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["triage", "reproduce"])
    parser.add_argument("--channel", required=True)
    parser.add_argument("--verified", action="store_true", help="preflight passed for this run")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    event = json.load(sys.stdin)
    ts = event.get("message_ts")
    if not (re.fullmatch(r"[A-Z0-9]+", args.channel)
            and args.channel == event.get("source_channel_id")
            and isinstance(ts, str) and re.fullmatch(r"[0-9]+[.][0-9]+", ts)
            and event.get("thread_ts") in (None, "", ts)):
        parser.error("Expected a root message from the configured channel")
    if args.dry_run:
        print("dry-run")
        return
    if not args.verified:
        parser.error("Missing repository and connector preflight")
    common = subprocess.check_output(["git", "rev-parse", "--path-format=absolute",
                                      "--git-common-dir"], encoding="utf-8").strip()
    root = Path(common) / "pstack" / "benny" / args.stage
    root.mkdir(parents=True, exist_ok=True)
    try:
        (root / f"{args.channel}-{ts}").touch(exist_ok=False)
    except FileExistsError:
        print("duplicate")
    else:
        print("claimed")


if __name__ == "__main__":
    main()
