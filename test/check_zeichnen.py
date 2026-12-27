#!/usr/bin/env python3
"""Struktur-Test gegen Figuren-Flackern (0.1) und
Schwarz-Neuaufbau beim Umschalten (0.2).

0.1: Sprites direkt auf den Bildschirm, periodisches
Voll-Neuzeichnen. 0.2: Bei jeder Geometrieaenderung wurden
beide Puffer verworfen, die Szene komplett neu aufgebaut
(inkl. Voll-Scan der 640x320-Maske) und danach im Timer
noch einmal alles gezeichnet - solange stand das schwarze
Fenster. 0.3 muss stattdessen: Puffer als Kapazitaets-
Puffer erhalten, zweiten Szenen-Slot fuer die andere
Ansichtsgroesse nutzen, vor einem Neuaufbau sofort den
Platzhalter (letztes fertiges Bild) zeigen und nur das
geaenderte Gelaenderechteck nachmalen.
"""
import pathlib, re, sys

src = (pathlib.Path(__file__).parent.parent /
       'GeoLemminge/glemming.goc').read_text()
logic = (pathlib.Path(__file__).parent.parent /
         'GeoLemminge/glogic.goh').read_text()
fehler = []

def check(bedingung, meldung):
    print(('OK   ' if bedingung else 'FEHLER ') + meldung)
    if not bedingung:
        fehler.append(meldung)

def body(marker):
    return src.split(marker)[1].split('@method')[0]

check('GHelpMenu' not in src and 'GHelpBtn' not in src,
      'kein Hilfe-Menue und kein Hilfe-Knopf')
check('GeoLemminge' in src and '"GeoLix"' not in src,
      'Programm heisst GeoLemminge')
check('Version 0.5.2' in src, 'Version 0.5.2 im Info-Dialog')
# Regression 27.12.2026: F1 loeste die Hilfe selbst aus
# (HelpSendHelpNotification) und blieb wirkungslos. Jetzt
# reicht der Inhalt F1 nur beim ersten Druck an die
# Oberflaeche weiter (ATTR_GEN_HELP_FILE + Kontext TOC,
# derselbe Weg wie der Fragezeichen-Knopf).
code_ohne_kommentare = re.sub(r'/\*.*?\*/', '', src, flags=re.S)
check('HelpSendHelpNotification' not in code_ohne_kommentare,
      'keine Hilfe-Selbstausloesung mehr im Code')
check('ATTR_GEN_HELP_FILE = HELP_FILE;' in src and
      'ATTR_GEN_HELP_CONTEXT = "TOC";' in src,
      'Hilfe-Datei und Kontext TOC an Programm/Hauptfenster')
kbd = body('@method GContentClass, MSG_META_KBD_CHAR')
check('VC_F1' in kbd and 'CF_FIRST_PRESS' in kbd and
      'MSG_META_FUP_KBD_CHAR' in kbd and
      'SS_LALT' in kbd and 'SS_LCTRL' in kbd,
      'F1 nur erster Druck an Oberflaeche, Alt/Strg+F1 Menue')
# Regression 26.12.2026: Mini-Icon ohne style=tool fehlt
# im Express-Menue (generisches Symbol statt Figur).
icon = (pathlib.Path(__file__).parent.parent /
        'GeoLemminge/gicon.goh').read_text()
mini = icon.split('@visMoniker GMiniIconMoniker')[1]
check('style = tool;' in mini.split('gstring')[0] and
      'cachedSize = 15, 15;' in mini,
      'Mini-Icon 15x15 mit style=tool fuer Express-Menue')
check('MSG_GEN_PROCESS_OPEN_APPLICATION' in src and
      'TokenDefineToken' in src and '@GAppMonikerList' in src,
      'Token wird bei jedem Start neu definiert (kein Alt-Eintrag)')
check('@GMiniIconMoniker' in src,
      'Mini-Icon in der Moniker-Liste der Anwendung')
check('GLevelListClass GLevelList' in src and 'GenDynamicListClass' in src and
      'HINT_ITEM_GROUP_SCROLLABLE' in src and
      'MSG_GL_LEVEL_QUERY' in src and 'IC_DISMISS' in src,
      'Levelauswahl als Dialog-Liste mit echtem Rollbalken, ESC/Abbrechen')
check('GDLI_numItems = GL_NLEVEL' in src,
      'Liste zeigt alle Level (GL_NLEVEL)')
check('SK_EXPLODER' in logic and 'GlRemoveCircle' in logic,
      'Explodierer mit Krater in der Logik')
check("'6'" in src or "<= '6'" in src, 'Explodierer auf Taste 6')

tick = body('@method GGameClass, MSG_GL_TICK')
check('ComposeRegion(u.l, u.t, u.r, u.b, TRUE)' in tick,
      'Tick gibt den Schritt mit einem Blit aus dem Bildpuffer aus')
check('PaintFigures' not in tick,
      'Tick malt keine Sprites direkt auf den Bildschirm')
check(tick.count('RedrawFull') == 1,
      'RedrawFull im Tick nur bei abweichender gemalter Groesse')
check('sPaintedW != W' in tick and 'sFirstPaint' not in src,
      'kein erzwungenes Zweit-Neuzeichnen nach Umschalten')
check('frameTick % 30' not in src,
      'kein 2-Sekunden-Neuzeichnen mehr')

aufrufe = [m.start() for m in re.finditer(r'PaintFiguresIn\(', src)]
# Definition + ComposeRegion + Speichermangel-Rueckfall = 3
check(len(aufrufe) == 3,
      f'PaintFiguresIn nur Definition/ComposeRegion/Rueckfall ({len(aufrufe)})')
check('sFrmBlock' in src and 'sFrmGs' in src,
      'zweiter HugeBitmap-Puffer vorhanden')

# --- Schwarz-Neuaufbau von 0.2 darf nicht zurueckkommen ---
ensure = src.split('static Boolean EnsureBuffer(void)')[1].split('\n}\n')[0]
check('FreeBuffer' not in ensure,
      'EnsureBuffer verwirft keine Puffer mehr')
check('GrowBuffer' in ensure and '*capW >= W' in src,
      'Kapazitaets-Puffer wachsen nur bei Bedarf')
newsize = src.split('static void NewSize')[1].split('\n}\n')[0]
check('InvalidateCache' not in newsize and 'FreeBuffer' not in newsize,
      'Groessenaenderung verwirft den Szenen-Cache nicht')
check('SwapSceneSlots' in src and 'sAltSceneW == W' in src,
      'zweiter Szenen-Slot fuer die andere Ansichtsgroesse')
paint = src.split('static void PaintBuffered(void)')[1].split('\n}\n')[0]
check('PaintPlaceholder();' in paint and
      paint.index('PaintPlaceholder();') < paint.index('PaintStaticScene();'),
      'Platzhalter steht vor jedem Szenen-Neuaufbau')
check('PreRenderFullscreen' in src and 'PreComposeWindowed' in src,
      'Vollbild-/Fensterbild vor dem Umschalten vorbereitet')
check('GrApplyScale(curGs' not in src.split('PaintPlaceholder')[1].split('PaintBuffered')[0],
      'Platzhalter unskaliert (skalierter Blit blieb unsichtbar)')
check('game.changeL' in src and 'full ? GL_W' not in src,
      'kein Voll-Scan der Maske beim Neuaufbau')
check('changeL' in logic and 'g->changed = 1' in logic,
      'Logik fuehrt geaendertes Gelaenderechteck mit')

print(f'{len(fehler)} Fehler')
sys.exit(1 if fehler else 0)
