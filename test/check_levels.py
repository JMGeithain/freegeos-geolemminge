#!/usr/bin/env python3
"""Prueft die 21 Level von GeoLemminge 0.5 gegen die
Lix-Quelldateien: Name, Masse, Torus, Figuren, Ziel,
Vorräte, Ein-/Ausgaenge. Ausserdem: keine Gefahren und
keine Faehigkeiten, die GeoLemminge nicht kennt.

Aufruf aus dem Paketwurzelverzeichnis:
    python3 test/check_levels.py [pfad-zum-lixd-fork]
Ohne Fork werden nur die Metadaten in sich geprueft.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
meta = json.load(open(ROOT / 'GeoLemminge' / 'gdata-meta.json'))
levels = meta['levels']
errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


check(len(levels) == 21, f'21 Level erwartet, {len(levels)} gefunden')
names = [l['display'] for l in levels]
check(names[0].startswith('Treppenbauer'), 'Level 0 Treppenbauer')
check(names[20] == 'Teststrecke', 'Level 20 Teststrecke')
check(len(set(names)) == 21, 'Levelnamen eindeutig')

for i, l in enumerate(levels):
    check(0 < l['width'] <= 640 and 0 < l['height'] <= 400,
          f'{i} {l["display"]}: Masse {l["width"]}x{l["height"]}')
    check(l['initial'] >= 1 and 1 <= l['required'] <= l['initial'],
          f'{i} {l["display"]}: Figuren/Ziel')
    check(len(l['hatches']) >= 1 and len(l['goals']) >= 1,
          f'{i} {l["display"]}: Ein-/Ausgaenge')
    check(len(l['supplies']) == 6 and all(v >= 0 for v in l['supplies']),
          f'{i} {l["display"]}: Vorraete')
    check(l['solid'] > 0, f'{i} {l["display"]}: festes Gelaende')

# Minefield: unendliche Vorraete stehen als 99 in der Tabelle.
mine = levels[19]
check(mine['display'] == 'Minefield' and len(mine['hatches']) == 30
      and mine['supplies'][0] == 99 and mine['supplies'][5] == 99,
      'Minefield: 30 Eingaenge, unendlich als 99')
box = levels[18]
check(box['display'] == 'Box of Tricks' and box['initial'] == 80,
      'Box of Tricks: 80 Figuren')

fork = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else \
    pathlib.Path.home() / 'workspace' / 'LixD-inspect'
if fork.exists():
    sys.path.insert(0, str(ROOT / 'tools'))
    import convert_lix as conv
    for i, l in enumerate(levels[:20]):
        src = fork / l['source']
        check(src.exists(), f'{i}: Quelle {l["source"]} fehlt')
        if not src.exists():
            continue
        info = conv.parse_level(src)
        check(info['english'] == l['english'],
              f'{i}: Titel {info["english"]} != {l["english"]}')
        check((info['size_x'], info['size_y']) ==
              (l['width'], l['height']), f'{i}: Masse gegen Quelle')
        check(info['initial'] == l['initial'] and
              info['required'] == l['required'],
              f'{i}: Figuren/Ziel gegen Quelle')
        if i == 0:
            # Treppenbauer behaelt die Testvorraete aus 0.1,
            # damit alle Faehigkeiten ausprobierbar sind.
            check(l['supplies'] == [3, 15, 3, 3, 3, 0],
                  'Treppenbauer: Testvorraete wie in 0.4')
        else:
            check(info['supplies'] == l['supplies'],
                  f'{i}: Vorraete {info["supplies"]} != {l["supplies"]}')
        check(len(info['hatches']) == len(l['hatches']) and
              len(info['goals']) == len(l['goals']),
              f'{i}: Ein-/Ausgaenge gegen Quelle')
        check(not info['other_skills'],
              f'{i}: fremde Faehigkeiten {info["other_skills"]}')
        hazards = [h for h in info['hazards']
                   if not h.endswith('steam_up.T')]
        check(not hazards, f'{i}: Gefahren {hazards}')
    # Bewusst ausgelassen: 150 Figuren sprengen den Rahmen.
    down = fork / 'levels/single/lemforum/Daunting' \
                  '/downward-reduction-solitaire.txt'
    if down.exists():
        info = conv.parse_level(down)
        check(info['initial'] == 150,
              'Downward Reduction Solitaire: 150 Figuren (ausgelassen)')

if errors:
    print('FEHLER:')
    for e in errors:
        print(' -', e)
    sys.exit(1)
print(f'Level-Pruefung: {len(levels)} Level, 0 Fehler')
