#!/bin/bash
# whdload/build.sh STEP VERSION [OUT]: the WHDLoad slave and the WHDLoad packages of Ambermoon Advanced VERSION (X.XX),
# made of the releases releases/<language>/ambermoon_advanced_<language>_<VERSION>_extracted.lha. OUT: releases/whdload.
#
#   slave    OUT/slave: Ambermoon.Slave and its source (src: ambermoon.asm and the patches of AM2_CPU of the version,
#            found by patches.py). Needs vasm (VASM, default: code_changes/vasmm68k_mot.exe of this repository).
#   package  OUT/Ambermoon-Advanced-X_XX-<Language>-WHDLoad.lha from OUT/slave: the package is installed already (no
#            install script): the drawer AmbermoonAdvanced with the slave, the icons and documents of the install of
#            Harry/Wepl, the source of the slave (src) and the release (data). Needs lha (jlha-utils on Linux).
#   all      both
#
# Both need bash, curl, python3 (PYTHON) and 7z or lha to extract archives. Downloads (to WORK/dl, WORK: a temporary
# folder by default):
#   WHDLoad_dev.lha  whdload.de     whdload.i, whdmacros.i, kick13.s (the Kickstart emulation of the slave)
#   NDK3.2.lha       aminet.net     the includes of the operating system
#   Ambermoon.lha    whdload.de     the install of Harry/Wepl: icons, ReadMe, Manual, Runes, Solution
set -euo pipefail

if [ $# -lt 2 ] || [[ ! "$1" =~ ^(slave|package|all)$ ]] || [[ ! "$2" =~ ^[1-9]\.[0-9]{2}$ ]]; then
  echo "Usage: whdload/build.sh slave|package|all X.XX [OUT]" >&2
  exit 1
fi
STEP=$1
VERSION=$2
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(dirname "$HERE")
mkdir -p "${3:-$ROOT/releases/whdload}"
OUT=$(cd "${3:-$ROOT/releases/whdload}" && pwd)
WORK=${WORK:-$(mktemp -d)}
VASM=${VASM:-$ROOT/code_changes/vasmm68k_mot.exe}
PYTHON=${PYTHON:-python3}
mkdir -p "$WORK/dl"

fetch() {
  [ -s "$WORK/dl/$1" ] || curl -sSfL --retry 3 -o "$WORK/dl/$1" "$2"
  echo "$1: sha256 $(sha256sum "$WORK/dl/$1" | cut -d' ' -f1)"
}
# extract ARCHIVE DIR
extract() {
  rm -rf "$2"
  mkdir -p "$2"
  if command -v 7z >/dev/null; then
    7z x -y -bd -o"$2" "$1" >/dev/null
  else
    (cd "$2" && lha xq "$1" >/dev/null)
  fi
}

# the releases of the version: german and english
releases=()
for language in german english; do
  archive="$ROOT/releases/$language/ambermoon_advanced_${language}_${VERSION}_extracted.lha"
  if [ -f "$archive" ]; then
    extract "$archive" "$WORK/release/$language"
    releases+=("$language")
  fi
done
if [ ${#releases[@]} -eq 0 ]; then
  echo "No release of version $VERSION in $ROOT/releases/<language>" >&2
  exit 1
fi

if [ "$STEP" != package ]; then
  fetch WHDLoad_dev.lha https://whdload.de/whdload/WHDLoad_dev.lha
  fetch NDK3.2.lha https://aminet.net/dev/misc/NDK3.2.lha
  extract "$WORK/dl/WHDLoad_dev.lha" "$WORK/dev"
  extract "$WORK/dl/NDK3.2.lha" "$WORK/ndk"

  # the patches of AM2_CPU (and the check that the slave knows the loader and the other programs)
  rm -rf "$OUT/slave"
  mkdir -p "$OUT/slave/src"
  cp "$HERE/ambermoon.asm" "$OUT/slave/src/"
  "$PYTHON" "$HERE/patches.py" "$OUT/slave/src" "${releases[@]/#/$WORK/release/}"

  # the includes: whdload.i etc. of WHDLoad_dev; the NDK 3.2 has lvo/<library>_lib.i where the sources of WHDLoad
  # include lvo/<library>.i
  INC="$WORK/include"
  rm -rf "$INC"
  mkdir -p "$INC"
  cp -r "$WORK/ndk/Include_I/." "$INC/"
  cp "$WORK/dev/WHDLoad/Include/"*.i "$INC/"
  for f in "$INC/lvo/"*_lib.i; do
    name=$(basename "$f" _lib.i)
    guard="LVO_$(echo "$name" | tr '[:lower:]' '[:upper:]')_I"
    printf '\tIFND\t%s\n%s\tSET\t1\n\tINCLUDE\tlvo/%s_lib.i\n\tENDC\n' "$guard" "$guard" "$name" > "$INC/lvo/$name.i"
  done

  "$VASM" -quiet -phxass -Fhunkexe -nosym -I "$OUT/slave/src" -I "$INC" -I "$WORK/dev/WHDLoad/Src/sources" \
    -o "$OUT/slave/Ambermoon.Slave" "$OUT/slave/src/ambermoon.asm"
  echo "Ambermoon.Slave: $(wc -c < "$OUT/slave/Ambermoon.Slave") bytes"
fi

if [ "$STEP" != slave ]; then
  fetch Ambermoon.lha https://whdload.de/games/Ambermoon.lha
  extract "$WORK/dl/Ambermoon.lha" "$WORK/install"
  INSTALL="$WORK/install/Ambermoon Install"
  for language in "${releases[@]}"; do
    Language="$(echo "${language:0:1}" | tr '[:lower:]' '[:upper:]')${language:1}"
    stage="$WORK/stage/$language"
    drawer="$stage/AmbermoonAdvanced"
    rm -rf "$stage"
    mkdir -p "$drawer"
    cp "$INSTALL.info" "$stage/AmbermoonAdvanced.info"
    cp "$INSTALL/Ambermoon.inf" "$drawer/AmbermoonAdvanced.info"
    cp "$OUT/slave/Ambermoon.Slave" "$drawer/"
    "$PYTHON" "$HERE/readme.py" "$INSTALL/ReadMe" "$drawer/ReadMe"
    for f in ReadMe.info Manual.html Manual.html.info Runes Runes.info Runes.jpg Runes.jpg.info Solution Solution.info
    do
      cp "$INSTALL/$f" "$drawer/"
    done
    cp -r "$OUT/slave/src" "$drawer/src"
    cp -r "$WORK/release/$language" "$drawer/data"
    archive="$OUT/Ambermoon-Advanced-${VERSION/./_}-$Language-WHDLoad.lha"
    rm -f "$archive"
    (cd "$stage" && lha aq "$archive" AmbermoonAdvanced.info AmbermoonAdvanced >/dev/null)
    echo "$(basename "$archive"): $(wc -c < "$archive") bytes"
  done
fi
