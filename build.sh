#!/bin/sh
# GeoLemminge fuer FreeGEOS bauen (normale und EC-Fassung).
# Voraussetzung: FreeGEOS-SDK wie in den Schwesterprojekten:
#   ROOT_DIR   = pcgeos-Quellbaum mit bin/ (goc, glue, pmake, mkmf)
#   LOCAL_ROOT = $ROOT_DIR/Local
#   WATCOM     = OpenWatcom-Verzeichnis
set -eu
here=$(cd "$(dirname "$0")" && pwd)
: "${ROOT_DIR:?ROOT_DIR ist nicht gesetzt}"
: "${LOCAL_ROOT:?LOCAL_ROOT ist nicht gesetzt}"
: "${WATCOM:?WATCOM ist nicht gesetzt}"
export PATH="$ROOT_DIR/bin:$HOME/workspace/freegeos-build/wrappers:$WATCOM/binl64:$WATCOM/binl:$PATH"
export INCLUDE="$WATCOM/lh"
# Bauverzeichnis kurz halten: Mit "GeoLemminge" findet glue
# seine .gp-Datei nicht (in 0.2 gelernt).
dst="$LOCAL_ROOT/Appl/GLemming"
rm -rf "$dst"; mkdir -p "$dst" "$here/fertig"
cp "$here/GeoLemminge/"*.goc "$here/GeoLemminge/"*.gp "$here/GeoLemminge/"*.goh "$dst/"
rm -f "$dst/gdata-meta.json"
cd "$dst"
mkmf
pmake depend || true
pmake
pmake glemming.geo
# EC-Fassung heisst vom Linker glemmingec.geo; als
# 8.3-konforme glemmiec.geo ins Paket kopieren.
cp "$dst/glemmingec.geo" "$here/fertig/glemmiec.geo"
cp "$dst/glemming.geo" "$here/fertig/glemming.geo"
ls -l "$here/fertig"
