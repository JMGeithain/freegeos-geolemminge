# GeoLemminge 0.4 (Prototyp) für FreeGEOS

GeoLemminge ist eine neu geschriebene FreeGEOS-Umsetzung des
Puzzle-Spiels **Lix** von Simon Naarmann. Grafiken, Sprites,
Tilesets und die Tutorial-Level stammen aus den CC0-Daten des
Lix-Projekts (https://github.com/JMGeithain/LixD, Fork von
Johannes Möller). Es wurde kein Upstream-Code ausgeführt; die
GEOS-Umsetzung ist neu geschrieben. DejaVu-Schrift und
nicht-CC0-Musik werden nicht verwendet.

![Treppenbauer](bilder/start.png)

## Neu in 0.4

- **Drei neue Tutorial-Level** aus den Lix-Daten:
  Horizontalbohrer, Vertikalgräber (zwei Eingänge, 400 Pixel
  hoch) und Hacker (368 Pixel hoch), mit den echten
  Fähigkeits-Vorräten aus den Level-Dateien (30 Basher,
  20 Gräber, 40 Miner).
- **Levelauswahl als Liste** im Spiel-Menü: Treppenbauer,
  Horizontalbohrer, Vertikalgräber, Hacker, Teststrecke.
  Die Taste `L` schaltet weiterhin zyklisch weiter.
- **Selbstmord-Lemming (Explodierer)** als sechste Fähigkeit
  in der Leiste („Sprengen“, Taste 6): Countdown über der
  Figur (5 Sekunden), dann Explosion mit Krater im
  zerstörbaren Gelände; Stahl bleibt heil. Auf der
  Teststrecke stehen 3 als Testvorrat bereit.
- Allgemeiner Level-Konverter (`tools/convert_lix.py`):
  Tilesets geoo/matt/simon/amanda, mehrere Eingänge und
  Ausgänge, Levelhöhen bis 400 Pixel, echte Vorräte.
- Levelbilder und Sprites liegen jetzt als 4-Bit-Paletten-
  Bitmaps vor und alle Datenressourcen sind `discardable`,
  damit die fünf Level in den konventionellen Speicher
  passen (sonst KR-16 „Speicher voll“).

![Horizontalbohrer](bilder/horizontalbohrer.png)
![Vertikalgräber](bilder/vertikalgraeber.png)
![Hacker](bilder/hacker.png)
![Levelauswahl](bilder/levelauswahl.png)
![Explodierer-Countdown](bilder/explodierer-countdown.png)
![Explodierer-Krater](bilder/explodierer-krater.png)

## Neu in 0.3

Johannes' Retest von 0.2 am 19. Dezember 2026: „Da flackert
nichts mehr. Ja, erst wird es schwarz beim Umschalten und
wird dann neu alles aufgebaut.“

- **Kein Schwarz-Neuaufbau mehr beim Umschalten** Fenster ↔
  Vollbild (F11): Die Szenen-Puffer werden über den
  Geometriewechsel hinweg erhalten (Kapazitäts-Puffer plus
  zweiter Szenen-Slot für die andere Ansichtsgröße), die
  Vollbild-Szene wird schon vor dem Maximieren vorbereitet,
  das Fensterbild vor dem Zurückschalten fertig komponiert,
  und falls doch neu aufgebaut werden muss, steht sofort das
  letzte fertige Bild als Platzhalter auf dem Bildschirm
  statt der schwarzen View-Fläche. Details und Messung in
  `TESTBERICHT.md`.

## Neu in 0.2

- Das Programm heißt **GeoLemminge**.
- **Kein Hilfe-Menü** – oben im Fenster ist bereits das
  Fragezeichen der Oberfläche. Info steht im Datei-Menü.
- **Johannes' JME-Logo im Info-Dialog.**
- **Figuren flackern nicht:** Jeder Bildschritt wird im
  zweiten HugeBitmap-Puffer komplett zusammengesetzt und mit
  einem einzigen Blit am Stück ausgegeben.

![Info-Dialog](bilder/info.png)

## Installation

**Wichtig:** Die alte Fassung in `WORLD` ersetzen (alte
`glemming.geo` aus 0.2/0.3 bzw. `geolix.geo` aus 0.1
entfernen, damit nicht mehrere Fassungen nebeneinander
liegen). Danach nur **eine** der beiden Dateien nach `WORLD`
kopieren und GEOS neu starten:

- `fertig/glemming.geo` (283.538 Byte) – normale Fassung
- `fertig/glemmiec.geo` (290.446 Byte) – EC-Testfassung, nur
  zum Prüfen

Beide Namen sind 8.3-konform. Token `GLEM`, Hersteller-ID
16506. Vor der Veröffentlichung wurde der Token auf
offensichtliche Kollisionen geprüft (pcgeos-Quellbaum und
Websuche): kein fremdes Programm mit Token `GLEM` gefunden.

SHA-256:

- glemming.geo: `51114af027f41e99aecd4f8c676896bf158654edede1e6c2b32bb253e59ca47e`
- glemmiec.geo: `d42c73b604d3e4cd71b4165f9bad48f20d9be9aab92393829f69411ec66734e9`

## Spiel

Fünf Level (Spiel-Menü oder Taste `L`):

1. **Treppenbauer (Tutorial)** – Original-Level „Builders“
   (640×320, 10 Figuren, 1 muss gerettet werden, 15
   Treppenbauer plus je 3 Testvorräte Blocker/Basher/
   Gräber/Miner).
2. **Horizontalbohrer (Tutorial)** – Original-Level
   „Bashers“ (5 Figuren, alle retten, 30 Basher).
3. **Vertikalgräber (Tutorial)** – Original-Level
   „Diggers“ (640×400, zwei Eingänge, 20 Figuren, 10
   retten, 20 Gräber).
4. **Hacker (Tutorial)** – Original-Level „Miners“
   (640×368, 5 Figuren, alle retten, 40 Miner).
5. **Teststrecke** – Testlevel aus denselben Lix-Tiles
   (kein Originallevel): 5 Figuren, 3 retten, zerstörbare
   Säule, Stahlzaun und Testvorräte für alle sechs
   Fähigkeiten inkl. 3 Sprengen.

Bedienung:

- Fähigkeit in der Leiste anklicken (oder Tasten 1–6), dann
  auf eine Figur klicken: 1 Blocker, 2 Treppenbauer,
  3 Basher, 4 Gräber, 5 Miner, 6 Sprengen (Explodierer).
- Leertaste oder Pause-Knopf: Pause. `R` oder Neustart.
- `L`: nächstes Level. `F11`: Vollbild an/aus.
- Ansicht-Menü: 16 oder 256 Farben.
- Datei-Menü: Info über GeoLemminge (ESC schließt).

## Bauen und Testen

Voraussetzung: FreeGEOS-SDK wie in den Schwesterprojekten
(`ROOT_DIR`, `LOCAL_ROOT`, `WATCOM`), dazu die Lix-Daten in
`~/workspace/LixD-inspect` für den Konverter.

```sh
python3 tools/convert_lix.py   # Level/Sprites erzeugen
ROOT_DIR=... LOCAL_ROOT=... WATCOM=... sh build.sh
gcc -O2 -o /tmp/gltest test/main.c && /tmp/gltest
python3 test/check_zeichnen.py
```

## Grenzen

- Prototyp: keine echte Hilfedatei (Fragezeichen/F1 zeigen
  noch nichts), keine Musik/Soundeffekte, Steam-Falle nur
  Dekoration, Verlustmeldung nur host-getestet.
- Echte 640×480-Auflösung noch nicht geprüft.
- Beim F11-Umschalten kann die Oberfläche selbst noch einen
  kurzen Moment ein leeres Fenster zeigen; der sekundenlange
  Schwarz-Neuaufbau aus 0.2 ist behoben (Messung im
  Testbericht), Johannes' Retest auf echter Hardware steht
  aus.

## Lizenz / Attribution

Nach Lix von Simon Naarmann. Code, Sprites, Menü-Icons,
Tileset-Grafiken, Level und Soundeffekte von Lix sind laut
`doc/copying.txt` CC0 / Public Domain. GeoLemminge nutzt nur
diese CC0-Daten; DejaVu-Schrift und nicht-CC0-Musik werden
nicht verwendet. Siehe `LIZENZ.TXT`.

2026 © by Möllerjaner, Johannes Möller, Syhra.
