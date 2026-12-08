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

found = snapshots.snapshots()
latest = max(found)
signature = found[latest] / (snapshots.NAME + ".sig")
if not signature.is_file():
    raise SystemExit(f"r{latest} has no signature")
out = Path(sys.argv[1])
if out.exists():
    shutil.rmtree(out)
v1 = out / "runtime-catalog" / "v1"
for number, directory in found.items():
    shutil.copytree(directory, v1 / f"r{number}")
shutil.copyfile(found[latest] / snapshots.NAME, v1 / snapshots.NAME)
shutil.copyfile(signature, v1 / (snapshots.NAME + ".sig"))
(out / "CNAME").write_text(DOMAIN + "\n")
(out / ".nojekyll").write_text("")
(out / "index.html").write_text(INDEX)
