#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-only
# MacGacha — https://github.com/deruta74/MacGacha — see LICENSE and NOTICE (additional term under GPL section 7(b)).
# Read the catalog with the source of every supported app version and show what each one gets.
set -euo pipefail
catalog=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
cd "$(dirname "$0")/.."
if [[ $(python3 -I scripts/channel.py "$catalog") != v2 ]]; then
  # Still build and run the checker, so it is known to work before the first v2 revision.
  echo "A v1 catalog: these app versions read it as a whole"
fi
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
summary=${GITHUB_STEP_SUMMARY:-/dev/null}
grep -vE '^(#|$)' supported-apps.txt > "$work/refs"
while read -r ref <&3; do
  [[ "$ref" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]]
  git clone -q --depth 1 --branch "$ref" https://github.com/deruta74/MacGacha.git "$work/$ref"
  # The runner's Xcode can be older than the app's. Only the catalog code is built, and it needs no newer SDK.
  sed -i '' '1s/swift-tools-version: 6\.[3-9].*/swift-tools-version: 6.2/' "$work/$ref/Packages/LauncherKit/Package.swift"
  cp -R app-check "$work/check-$ref"
  ln -s "$work/$ref/Packages/LauncherKit" "$work/check-$ref/LauncherKit"
  result=$(swift run -q --package-path "$work/check-$ref" app-check \
    "$work/$ref/App/Resources/runtime-manifest.json" "$catalog")
  [[ -n "$result" ]]
  printf '### %s\n\n```\n%s\n```\n' "$ref" "$result" | tee -a "$summary"
done 3< "$work/refs"
