#!/bin/bash
# whdload/build.sh: the WHDLoad slave of Ambermoon and its installed packages, for Ambermoon (Pyrdacor/Ambermoon, its
# workflow whdload checks out this folder) and Ambermoon Advanced (whdload/advanced.sh).
#
#   build.sh slave SLAVE RELEASE...
#       SLAVE/Ambermoon.Slave and its source SLAVE/src (ambermoon.asm and the patches of the versions of AM2_CPU of the
#       releases, found by patches.py). RELEASE: the folder of an extracted release (the loader Ambermoon and the
#       folder Amberfiles). Needs vasm (VASM, default: code_changes/vasmm68k_mot.exe of this repository).
#   build.sh package SLAVE DRAWER ARCHIVE RELEASE
#       the LHA archive ARCHIVE of an installed package: DRAWER.info and the drawer DRAWER with the slave, the icons
#       and documents of the install of Harry/Wepl, the source of the slave (src) and the release (data). Needs lha
#       (jlha-utils on Linux).
#
# Both need bash, curl, python3 (PYTHON) and 7z or lha to extract archives. Downloads (to WORK/dl, WORK: a temporary
# folder by default; the same WORK for several calls downloads once):
#   WHDLoad_dev.lha  whdload.de     whdload.i, whdmacros.i, kick13.s (the Kickstart emulation of the slave)
#   NDK3.2.lha       aminet.net     the includes of the operating system
#   Ambermoon.lha    whdload.de     the install of Harry/Wepl: icons, ReadMe, Manual, Runes, Solution
set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(dirname "$HERE")
WORK=${WORK:-$(mktemp -d)}
VASM=${VASM:-$ROOT/code_changes/vasmm68k_mot.exe}
PYTHON=${PYTHON:-python3}
mkdir -p "$WORK/dl"

usage() {
  echo "Usage: whdload/build.sh slave SLAVE RELEASE..." >&2
  echo "       whdload/build.sh package SLAVE DRAWER ARCHIVE RELEASE" >&2
  exit 1
}
fetch() {
  if [ ! -s "$WORK/dl/$1" ]; then
    curl -sSfL --retry 3 -o "$WORK/dl/$1" "$2"
    echo "$1: sha256 $(sha256sum "$WORK/dl/$1" | cut -d' ' -f1)"
  fi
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
absolute() {
  mkdir -p "$1"
  (cd "$1" && pwd)
}

[ $# -ge 1 ] || usage
case "$1" in
  slave)
    [ $# -ge 3 ] || usage
    SLAVE=$(absolute "$2")
    shift 2
    fetch WHDLoad_dev.lha https://whdload.de/whdload/WHDLoad_dev.lha
    fetch NDK3.2.lha https://aminet.net/dev/misc/NDK3.2.lha
    [ -d "$WORK/dev" ] || extract "$WORK/dl/WHDLoad_dev.lha" "$WORK/dev"
    [ -d "$WORK/ndk" ] || extract "$WORK/dl/NDK3.2.lha" "$WORK/ndk"

    # the patches of AM2_CPU (and the check that the slave knows the loader and the other programs)
    rm -rf "$SLAVE/src" "$SLAVE/Ambermoon.Slave"
    mkdir -p "$SLAVE/src"
    cp "$HERE/ambermoon.asm" "$SLAVE/src/"
    "$PYTHON" "$HERE/patches.py" "$SLAVE/src" "$@"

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

    "$VASM" -quiet -phxass -Fhunkexe -nosym -I "$SLAVE/src" -I "$INC" -I "$WORK/dev/WHDLoad/Src/sources" \
      -o "$SLAVE/Ambermoon.Slave" "$SLAVE/src/ambermoon.asm"
    echo "Ambermoon.Slave: $(wc -c < "$SLAVE/Ambermoon.Slave") bytes"
    ;;

  package)
    [ $# -eq 5 ] || usage
    SLAVE=$(absolute "$2")
    DRAWER=$3
    ARCHIVE="$(absolute "$(dirname "$4")")/$(basename "$4")"
    RELEASE=$(absolute "$5")
    fetch Ambermoon.lha https://whdload.de/games/Ambermoon.lha
    [ -d "$WORK/install" ] || extract "$WORK/dl/Ambermoon.lha" "$WORK/install"
    INSTALL="$WORK/install/Ambermoon Install"

    stage="$WORK/stage"
    rm -rf "$stage"
    mkdir -p "$stage/$DRAWER"
    cp "$INSTALL.info" "$stage/$DRAWER.info"
    cp "$INSTALL/Ambermoon.inf" "$stage/$DRAWER/$DRAWER.info"
    cp "$SLAVE/Ambermoon.Slave" "$stage/$DRAWER/"
    "$PYTHON" "$HERE/readme.py" "$INSTALL/ReadMe" "$stage/$DRAWER/ReadMe"
    for f in ReadMe.info Manual.html Manual.html.info Runes Runes.info Runes.jpg Runes.jpg.info Solution Solution.info
    do
      cp "$INSTALL/$f" "$stage/$DRAWER/"
    done
    cp -r "$SLAVE/src" "$stage/$DRAWER/src"
    cp -r "$RELEASE/." "$stage/$DRAWER/data"
    rm -f "$ARCHIVE"
    (cd "$stage" && lha aq "$ARCHIVE" "$DRAWER.info" "$DRAWER" >/dev/null)
    echo "$(basename "$ARCHIVE"): $(wc -c < "$ARCHIVE") bytes"
    ;;

  *)
    usage
    ;;
esac
