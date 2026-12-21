#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-only
# MacGacha — https://github.com/deruta74/MacGacha — see LICENSE and NOTICE (additional term under GPL section 7(b)).
# Read the catalog with the source of every supported app version and show what each one gets.
set -euo pipefail
catalog=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
cd "$(dirname "$0")/.."
if [[ $(python3 -I scripts/channel.py "$catalog") != v2 ]]; then
  echo "A v1 catalog is not read by these app versions"
  exit 0
fi
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
summary=${GITHUB_STEP_SUMMARY:-/dev/null}
grep -vE '^(#|$)' supported-apps.txt | while read -r ref; do
  [[ "$ref" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]]
  git clone -q --depth 1 --branch "$ref" https://github.com/deruta74/MacGacha.git "$work/$ref" </dev/null
  MACGACHA_CATALOG=$catalog swift test --package-path "$work/$ref/Packages/LauncherKit" \
    --filter publishedCatalogServesThisAppVersion </dev/null > "$work/$ref.log" 2>&1 || { tail -40 "$work/$ref.log"; exit 1; }
  # A version without the test would pass by running nothing.
  result=$(grep -E '^catalog-r[0-9]+ ' "$work/$ref.log") || { echo "$ref did not read the catalog"; exit 1; }
  printf '### %s\n\n```\n%s\n```\n' "$ref" "$result" | tee -a "$summary"
done
