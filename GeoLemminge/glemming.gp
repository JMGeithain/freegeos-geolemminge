##############################################################################
#
#  PROJEKT:   GeoLemminge 0.4 (Prototyp) fuer FreeGEOS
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
# Levelbilder in Streifen, damit keine Ressource zu gross wird.
resource LevelBmp0A   lmem read-only shared discardable
resource LevelBmp0B   lmem read-only shared discardable
resource LevelBmp0C   lmem read-only shared discardable
resource LevelBmp0D   lmem read-only shared discardable
resource LevelBmp1A   lmem read-only shared discardable
resource LevelBmp1B   lmem read-only shared discardable
resource LevelBmp1C   lmem read-only shared discardable
resource LevelBmp1D   lmem read-only shared discardable
resource LevelBmp2A   lmem read-only shared discardable
resource LevelBmp2B   lmem read-only shared discardable
resource LevelBmp2C   lmem read-only shared discardable
resource LevelBmp2D   lmem read-only shared discardable
resource LevelBmp2E   lmem read-only shared discardable
resource LevelBmp3A   lmem read-only shared discardable
resource LevelBmp3B   lmem read-only shared discardable
resource LevelBmp3C   lmem read-only shared discardable
resource LevelBmp3D   lmem read-only shared discardable
resource LevelBmp3E   lmem read-only shared discardable
resource LevelBmp4A   lmem read-only shared discardable
resource LevelBmp4B   lmem read-only shared discardable
resource LevelBmp4C   lmem read-only shared discardable
resource LevelBmp4D   lmem read-only shared discardable
resource SpriteRes    lmem read-only shared discardable
resource MaskRes      lmem read-only shared discardable
resource DrawCode     code read-only shared
resource GameCode     code read-only shared

export GContentClass
export GGameClass
