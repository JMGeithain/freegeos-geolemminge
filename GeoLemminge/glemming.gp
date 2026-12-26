##############################################################################
#
#  PROJEKT:   GeoLemminge 0.5.1 (Prototyp) fuer FreeGEOS
#  DATEI:     glemming.gp - Geode-Parameter fuer den GLUE-Linker
#
##############################################################################

name     glemming.app
longname "GeoLemminge"

# Kennung GLEM (GeoLemminge) mit Johannes' Hersteller-ID 16506.
# Neuer Token statt GLIX, damit 0.2 nicht mit der alten
# GeoLix-Fassung in WORLD verwechselt wird.
# Vor einer Veroeffentlichung Token-Kollisionen endgueltig pruefen.
tokenchars "GLEM"
tokenid    16506

type   appl, process, single
class  GProcessClass
appobj GApp

heapspace 16000
stack     8000

library geos
library ui
library ansic

resource AppResource  ui-object
resource Interface    ui-object
resource Content      ui-object
resource ICONRESOURCE ui-object
resource StringsUI    lmem read-only shared discardable
# BEGIN Levelressourcen (von tools/convert_lix.py erzeugt)
resource LevelBmp0A   lmem read-only shared discardable
resource LevelBmp0B   lmem read-only shared discardable
resource LevelBmp0C   lmem read-only shared discardable
resource LevelBmp0D   lmem read-only shared discardable
resource MaskRes0      lmem read-only shared discardable
resource LevelBmp1A   lmem read-only shared discardable
resource LevelBmp1B   lmem read-only shared discardable
resource LevelBmp1C   lmem read-only shared discardable
resource LevelBmp1D   lmem read-only shared discardable
resource MaskRes1      lmem read-only shared discardable
resource LevelBmp2A   lmem read-only shared discardable
resource LevelBmp2B   lmem read-only shared discardable
resource LevelBmp2C   lmem read-only shared discardable
resource LevelBmp2D   lmem read-only shared discardable
resource LevelBmp2E   lmem read-only shared discardable
resource MaskRes2      lmem read-only shared discardable
resource LevelBmp3A   lmem read-only shared discardable
resource LevelBmp3B   lmem read-only shared discardable
resource LevelBmp3C   lmem read-only shared discardable
resource LevelBmp3D   lmem read-only shared discardable
resource LevelBmp3E   lmem read-only shared discardable
resource MaskRes3      lmem read-only shared discardable
resource LevelBmp4A   lmem read-only shared discardable
resource LevelBmp4B   lmem read-only shared discardable
resource LevelBmp4C   lmem read-only shared discardable
resource LevelBmp4D   lmem read-only shared discardable
resource LevelBmp4E   lmem read-only shared discardable
resource MaskRes4      lmem read-only shared discardable
resource LevelBmp5A   lmem read-only shared discardable
resource LevelBmp5B   lmem read-only shared discardable
resource LevelBmp5C   lmem read-only shared discardable
resource LevelBmp5D   lmem read-only shared discardable
resource MaskRes5      lmem read-only shared discardable
resource LevelBmp6A   lmem read-only shared discardable
resource LevelBmp6B   lmem read-only shared discardable
resource LevelBmp6C   lmem read-only shared discardable
resource LevelBmp6D   lmem read-only shared discardable
resource LevelBmp6E   lmem read-only shared discardable
resource MaskRes6      lmem read-only shared discardable
resource LevelBmp7A   lmem read-only shared discardable
resource LevelBmp7B   lmem read-only shared discardable
resource LevelBmp7C   lmem read-only shared discardable
resource MaskRes7      lmem read-only shared discardable
resource LevelBmp8A   lmem read-only shared discardable
resource LevelBmp8B   lmem read-only shared discardable
resource LevelBmp8C   lmem read-only shared discardable
resource MaskRes8      lmem read-only shared discardable
resource LevelBmp9A   lmem read-only shared discardable
resource LevelBmp9B   lmem read-only shared discardable
resource LevelBmp9C   lmem read-only shared discardable
resource LevelBmp9D   lmem read-only shared discardable
resource MaskRes9      lmem read-only shared discardable
resource LevelBmp10A   lmem read-only shared discardable
resource LevelBmp10B   lmem read-only shared discardable
resource LevelBmp10C   lmem read-only shared discardable
resource LevelBmp10D   lmem read-only shared discardable
resource LevelBmp10E   lmem read-only shared discardable
resource MaskRes10      lmem read-only shared discardable
resource LevelBmp11A   lmem read-only shared discardable
resource LevelBmp11B   lmem read-only shared discardable
resource LevelBmp11C   lmem read-only shared discardable
resource LevelBmp11D   lmem read-only shared discardable
resource LevelBmp11E   lmem read-only shared discardable
resource MaskRes11      lmem read-only shared discardable
resource LevelBmp12A   lmem read-only shared discardable
resource LevelBmp12B   lmem read-only shared discardable
resource MaskRes12      lmem read-only shared discardable
resource LevelBmp13A   lmem read-only shared discardable
resource LevelBmp13B   lmem read-only shared discardable
resource LevelBmp13C   lmem read-only shared discardable
resource MaskRes13      lmem read-only shared discardable
resource LevelBmp14A   lmem read-only shared discardable
resource LevelBmp14B   lmem read-only shared discardable
resource LevelBmp14C   lmem read-only shared discardable
resource LevelBmp14D   lmem read-only shared discardable
resource LevelBmp14E   lmem read-only shared discardable
resource MaskRes14      lmem read-only shared discardable
resource LevelBmp15A   lmem read-only shared discardable
resource LevelBmp15B   lmem read-only shared discardable
resource LevelBmp15C   lmem read-only shared discardable
resource LevelBmp15D   lmem read-only shared discardable
resource LevelBmp15E   lmem read-only shared discardable
resource MaskRes15      lmem read-only shared discardable
resource LevelBmp16A   lmem read-only shared discardable
resource LevelBmp16B   lmem read-only shared discardable
resource LevelBmp16C   lmem read-only shared discardable
resource LevelBmp16D   lmem read-only shared discardable
resource LevelBmp16E   lmem read-only shared discardable
resource MaskRes16      lmem read-only shared discardable
resource LevelBmp17A   lmem read-only shared discardable
resource LevelBmp17B   lmem read-only shared discardable
resource LevelBmp17C   lmem read-only shared discardable
resource LevelBmp17D   lmem read-only shared discardable
resource LevelBmp17E   lmem read-only shared discardable
resource MaskRes17      lmem read-only shared discardable
resource LevelBmp18A   lmem read-only shared discardable
resource LevelBmp18B   lmem read-only shared discardable
resource LevelBmp18C   lmem read-only shared discardable
resource LevelBmp18D   lmem read-only shared discardable
resource LevelBmp18E   lmem read-only shared discardable
resource MaskRes18      lmem read-only shared discardable
resource LevelBmp19A   lmem read-only shared discardable
resource LevelBmp19B   lmem read-only shared discardable
resource LevelBmp19C   lmem read-only shared discardable
resource LevelBmp19D   lmem read-only shared discardable
resource LevelBmp19E   lmem read-only shared discardable
resource MaskRes19      lmem read-only shared discardable
resource LevelBmp20A   lmem read-only shared discardable
resource LevelBmp20B   lmem read-only shared discardable
resource LevelBmp20C   lmem read-only shared discardable
resource LevelBmp20D   lmem read-only shared discardable
resource MaskRes20      lmem read-only shared discardable
# END Levelressourcen
resource SpriteRes    lmem read-only shared discardable
resource DrawCode     code read-only shared
resource GameCode     code read-only shared

export GContentClass
export GGameClass
export GLevelListClass
