#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# MacGacha — https://github.com/deruta74/MacGacha — see LICENSE and NOTICE (additional term under GPL section 7(b)).
"""Copy a validated catalog into snapshots/r<N>/. Prints new or existing. Never changes a committed snapshot."""
import shutil
import sys
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("snapshots", Path(__file__).resolve().parent / "snapshots.py")
snapshots = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(snapshots)

source = Path(sys.argv[1])
target = Path("snapshots") / f"r{snapshots.revision_of(source)}" / snapshots.NAME
if target.exists():
    if target.read_bytes() != source.read_bytes():
        raise SystemExit(f"{target.parent.name} was already published with different bytes")
    print("existing")
else:
    target.parent.mkdir(parents=True)
    shutil.copyfile(source, target)
    print("new")
