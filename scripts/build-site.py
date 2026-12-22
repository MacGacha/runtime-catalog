#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# MacGacha — https://github.com/deruta74/MacGacha — see LICENSE and NOTICE (additional term under GPL section 7(b)).
"""Build the Pages site from committed snapshots only."""
import shutil
import sys
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("snapshots", Path(__file__).resolve().parent / "snapshots.py")
snapshots = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(snapshots)

DOMAIN = "macgacha.lo7ted.com"
INDEX = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>MacGacha runtime catalog</title></head>
<body><p>Signed runtime catalog for MacGacha. Source: <a href="https://github.com/MacGacha/runtime-catalog">github.com/MacGacha/runtime-catalog</a></p></body></html>
"""

channels = {}
for number, directory in snapshots.snapshots().items():
    channels.setdefault(snapshots.channel_of(directory / snapshots.NAME), {})[number] = directory
if "v2" in channels and "v1" in channels and max(channels["v1"]) > min(channels["v2"]):
    raise SystemExit("v1 cannot continue after v2")
out = Path(sys.argv[1])
if out.exists():
    shutil.rmtree(out)
for channel, found in channels.items():
    latest = max(found)
    signature = found[latest] / (snapshots.NAME + ".sig")
    if not signature.is_file():
        raise SystemExit(f"r{latest} has no signature")
    base = out / "runtime-catalog" / channel
    for number, directory in found.items():
        shutil.copytree(directory, base / f"r{number}")
    shutil.copyfile(found[latest] / snapshots.NAME, base / snapshots.NAME)
    shutil.copyfile(signature, base / (snapshots.NAME + ".sig"))
(out / "CNAME").write_text(DOMAIN + "\n")
(out / ".nojekyll").write_text("")
(out / "index.html").write_text(INDEX)
