#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# MacGacha — https://github.com/deruta74/MacGacha — see LICENSE and NOTICE (additional term under GPL section 7(b)).
"""Print the channel, v1 or v2, that serves a catalog."""
import importlib.util
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("snapshots", Path(__file__).resolve().parent / "snapshots.py")
snapshots = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(snapshots)

print(snapshots.channel_of(sys.argv[1]))
