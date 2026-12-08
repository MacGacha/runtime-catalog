#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-only
# MacGacha — https://github.com/deruta74/MacGacha — see LICENSE and NOTICE (additional term under GPL section 7(b)).
# One-time import of the catalog revisions published as GitHub releases before this repository existed.
set -euo pipefail
cd "$(dirname "$0")/.."
keys=$(cat keys/runtime-catalog-public-ed-keys.txt)
for n in 1 3 4 5 6; do
  mkdir -p "snapshots/r$n"
  gh release download "runtime-catalog-v1-r$n" -R deruta74/MacGacha --pattern 'runtime-catalog.json*' --dir "snapshots/r$n" --clobber
  [[ $(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["revision"])' "snapshots/r$n/runtime-catalog.json") == "$n" ]]
  if [[ -f "snapshots/r$n/runtime-catalog.json.sig" ]]; then
    RUNTIME_CATALOG_PUBLIC_ED_KEYS="$keys" swift scripts/verify-runtime-catalog.swift "snapshots/r$n/runtime-catalog.json" "snapshots/r$n/runtime-catalog.json.sig"
    echo "r$n verified"
  else
    echo "r$n unsigned"
  fi
done
