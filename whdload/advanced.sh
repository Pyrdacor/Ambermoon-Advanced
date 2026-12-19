#!/bin/bash
# whdload/advanced.sh STEP VERSION [OUT]: the WHDLoad slave and the WHDLoad packages of Ambermoon Advanced VERSION
# (X.XX), made by build.sh of the releases releases/<language>/ambermoon_advanced_<language>_<VERSION>_extracted.lha.
# OUT: releases/whdload.
#
#   slave    OUT/slave: Ambermoon.Slave and its source (src)
#   package  OUT/Ambermoon-Advanced-X_XX-<Language>-WHDLoad.lha from OUT/slave: the drawer AmbermoonAdvanced
#   all      both
#
# See build.sh for the tools and the downloads.
set -euo pipefail

if [ $# -lt 2 ] || [[ ! "$1" =~ ^(slave|package|all)$ ]] || [[ ! "$2" =~ ^[0-9]\.[0-9]{2}$ ]]; then
  echo "Usage: whdload/advanced.sh slave|package|all X.XX [OUT]" >&2
  exit 1
fi
STEP=$1
VERSION=$2
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(dirname "$HERE")
mkdir -p "${3:-$ROOT/releases/whdload}"
OUT=$(cd "${3:-$ROOT/releases/whdload}" && pwd)
export WORK=${WORK:-$(mktemp -d)}

# the releases of the version: german and english
releases=()
for language in german english; do
  name="ambermoon_advanced_${language}_${VERSION}_extracted"
  if [ -f "$ROOT/releases/$language/$name.lha" ]; then
    rm -rf "$WORK/release/$name"
    mkdir -p "$WORK/release/$name"
    if command -v 7z >/dev/null; then
      7z x -y -bd -o"$WORK/release/$name" "$ROOT/releases/$language/$name.lha" >/dev/null
    else
      (cd "$WORK/release/$name" && lha xq "$ROOT/releases/$language/$name.lha" >/dev/null)
    fi
    releases+=("$language")
  fi
done
if [ ${#releases[@]} -eq 0 ]; then
  echo "No release of version $VERSION in $ROOT/releases/<language>" >&2
  exit 1
fi

if [ "$STEP" != package ]; then
  dirs=()
  for language in "${releases[@]}"; do
    dirs+=("$WORK/release/ambermoon_advanced_${language}_${VERSION}_extracted")
  done
  bash "$HERE/build.sh" slave "$OUT/slave" "${dirs[@]}"
fi
if [ "$STEP" != slave ]; then
  for language in "${releases[@]}"; do
    Language="$(echo "${language:0:1}" | tr '[:lower:]' '[:upper:]')${language:1}"
    bash "$HERE/build.sh" package "$OUT/slave" AmbermoonAdvanced \
      "$OUT/Ambermoon-Advanced-${VERSION/./_}-$Language-WHDLoad.lha" \
      "$WORK/release/ambermoon_advanced_${language}_${VERSION}_extracted"
  done
fi
