#!/usr/bin/env bash
# SPDX-FileCopyrightText: The ATHENA Project
# SPDX-License-Identifier: Apache-2.0
#
# Prepares the athena-17 branch of one of your framework forks inside a synced
# tree and lists what Yasvara and Infinity X have that LineageOS lacks, so you
# can cherry-pick what you want. Run from the root of the tree:
#
#   vendor/athena/tools/athena-port.sh frameworks/base
#   vendor/athena/tools/athena-port.sh frameworks/native
#   vendor/athena/tools/athena-port.sh packages/apps/Settings
set -euo pipefail

path=${1:?usage: $0 <project path, e.g. frameworks/base>}
lineage_name=android_${path//\//_}   # frameworks/base -> android_frameworks_base
infinity_name=${path//\//_}          # Infinity X drops the android_ prefix

cd "$path"
add() { git remote get-url "$1" >/dev/null 2>&1 || git remote add "$1" "$2"; }
add zeroone  "https://github.com/ZeroOne-OS/$lineage_name"
add lineage  "https://github.com/LineageOS/$lineage_name"
add yasvara  "https://github.com/Yasvara/$lineage_name"
# Infinity X keeps its biggest forks on Gitea, the rest on GitHub.
case "$infinity_name" in
    frameworks_base|packages_apps_Settings|packages_apps_Launcher3)
        add infinity "https://gitea.com/projectInfinity-x/$infinity_name" ;;
    *)
        add infinity "https://github.com/ProjectInfinity-X/$infinity_name" ;;
esac

git fetch zeroone zero-17
git fetch lineage lineage-24.0
git fetch yasvara yasvara-17.0 || echo "!! Yasvara has no fork of $path"
git fetch infinity 17          || echo "!! Infinity X has no fork of $path"

git checkout -B athena-17 zeroone/zero-17

echo
echo "== Yasvara: Pentas / Nada / FrameFX / Pantau commits =="
git log --oneline --no-merges -i -E --grep='pentas|nada|framefx|pantau' \
    lineage/lineage-24.0..yasvara/yasvara-17.0 2>/dev/null || true
echo
echo "== Infinity X commits not in LineageOS (newest first, first 300) =="
git log --oneline --no-merges lineage/lineage-24.0..infinity/17 2>/dev/null | head -300 || true
echo
echo "Next: git cherry-pick <sha>...; build; git push <your fork> athena-17"
