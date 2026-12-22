# SPDX-License-Identifier: GPL-3.0-only
# MacGacha — https://github.com/deruta74/MacGacha — see LICENSE and NOTICE (additional term under GPL section 7(b)).
"""Shared reading of the committed snapshot tree. Loaded by path because scripts run with -I."""
import json
import re
from pathlib import Path

NAME = "runtime-catalog.json"


def revision_of(path):
    value = json.loads(Path(path).read_bytes())["revision"]
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        raise SystemExit(f"{path}: invalid revision")
    return value


def channel_of(path):
    """v1 serves apps up to 0.5.1, v2 every later app."""
    contract = json.loads(Path(path).read_bytes()).get("clientContract", "macgacha-runtime-v1")
    channel = {"macgacha-runtime-v1": "v1", "macgacha-runtime-v2": "v2"}.get(contract)
    if channel is None:
        raise SystemExit(f"{path}: unknown contract")
    return channel


def snapshots(root=Path(".")):
    """Return {revision: directory}, refusing any directory whose catalog names another revision."""
    found = {}
    base = Path(root) / "snapshots"
    for directory in sorted(base.iterdir()) if base.is_dir() else []:
        match = re.fullmatch(r"r([1-9][0-9]*)", directory.name)
        if not match or not directory.is_dir():
            raise SystemExit(f"unexpected entry in snapshots: {directory.name}")
        number = int(match.group(1))
        if revision_of(directory / NAME) != number:
            raise SystemExit(f"{directory.name} holds a different revision")
        found[number] = directory
    if not found:
        raise SystemExit("no snapshots")
    return found


