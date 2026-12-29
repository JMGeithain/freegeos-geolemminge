# GeoLemminge 0.5.3 (Prototyp) für FreeGEOS

GeoLemminge ist eine neu geschriebene FreeGEOS-Umsetzung des
Puzzle-Spiels **Lix** von Simon Naarmann. Grafiken, Sprites,
Tilesets und die Tutorial-Level stammen aus den CC0-Daten des
Lix-Projekts (https://github.com/JMGeithain/LixD, Fork von
Johannes Möller). Es wurde kein Upstream-Code ausgeführt; die
GEOS-Umsetzung ist neu geschrieben. DejaVu-Schrift und
nicht-CC0-Musik werden nicht verwendet.

![Treppenbauer](bilder/start.png)

## Neu in 0.5.3

- **KI-Zeile im Info-Dialog:** zusätzlich „Programmiert mit
  Hilfe von KI (Muse, ChatGPT und Claude)“. Lix-/CC0-Credit,
  Logo und Hilfe `GLEMMH.000` (nach `USERDATA\HELP`) bleiben
  unverändert; `glemming.geo` nach `WORLD` (nur eine Fassung).
  Keine Funktionsänderung.

## Neu in 0.5.2

- **F1 und ? öffnen die Hilfe:** Bis 0.5.1 rief das Spiel
  bei F1 die Hilfe selbst auf
  (`HelpSendHelpNotification` aus dem beweglichen
  Segment); das blieb wirkungslos. Jetzt fängt die
  Content-Klasse F1 ab (nur erster Druck, Alt/Strg+F1
  bleiben Menütasten) und gibt die Taste an die
  Oberfläche weiter, die die Hilfe über
  `ATTR_GEN_HELP_FILE` + Kontext `TOC` öffnet – derselbe
  Weg wie der ?-Knopf oben rechts. Hilfe
  `GLEMMH.000` (16.712 Byte, Original-Layout mit
  Rahmenlinie) gehört nach `USERDATA\HELP`,
  `glemming.geo` nach `WORLD` (nur eine Fassung).
  Mini-Icon `style = tool` unverändert.
  ![Hilfe per F1](bilder/hilfe-f1.png)

## Neu in 0.5.1

- **Mini-Icon im Express-Menü:** Das kleine Symbol (15×15)
  war als `style = icon` deklariert; das Express-Menü sucht
  aber ein Tool-Symbol (`style = tool`, wie bei GeoBounce,
  GeoSand, Metronom und Klavier) und zeigte sonst nur ein
  generisches Symbol (Johannes, 26. Dezember 2026). Jetzt
  trägt das Mini-Icon `style = tool` und erscheint farbig
  im Express-Menü und in der GeoManager-Listenansicht.
- **Alter Token-Eintrag wird ersetzt:** Die Oberfläche trägt
  ein Token nur ein, wenn es fehlt; ein alter Eintrag ohne
  Mini-Icon bliebe sonst für immer stehen. GeoLemminge
  schreibt sein Token deshalb bei jedem Start neu in die
  Token-Datenbank (`TokenDefineToken`). Sichtbar wird das
  Mini-Icon nach dem nächsten GEOS-Start, weil das
  Express-Menü beim Start aufgebaut wird: neue Fassung
  installieren, GeoLemminge einmal starten, GEOS neu
  starten. Kein Löschen der Token-Datenbank nötig.
- Übriges Verhalten unverändert: 21 Level, Leveldialog,
  Selbstmord-Lemming, kein Hilfe-Menü (Fragezeichen öffnet
  die Hilfe), Info mit JME-Logo und ESC, flackerfrei.

![Express-Menü mit Mini-Icon](bilder/express-menue.png)
![GeoManager-Listenansicht](bilder/listenansicht.png)

## Neu in 0.5

- **16 weitere echte Einzelspieler-Level** aus den Lix-Daten,
  insgesamt jetzt **21 Level**: die vier Tutorials, sechzehn
  echte Level und die Teststrecke. Alle Level, die mit den
  vorhandenen Fähigkeiten (Blocker, Treppenbauer, Basher,
  Gräber, Miner, Sprengen) und ohne Gefahren spielbar sind
  und höchstens 640×400 groß sind, sind jetzt enthalten.
- **Levelauswahl als Dialog** mit echter scrollbarer Liste
  der Oberfläche (Rollbalken, 12 Zeilen sichtbar): Spiel-Menü
  „Level wählen“, OK startet, Abbrechen oder ESC lässt das
  laufende Spiel unverändert. Taste `L` schaltet weiterhin
  zyklisch durch alle 21 Level.
- Neue Engine-Fähigkeiten für die echten Level: variable
  Levelbreite und -höhe, Torus-Level (Figuren laufen an den
  Rändern um), bis 80 Figuren und 30 Eingänge, Tile-Gruppen,
  dunkle und No-overwrite-Tiles, Hintergrundfarbe je Level.
- Echte Namen, Vorräte, Eingänge/Ausgänge und Maße aus den
  Level-Dateien. Unendliche Vorräte (Minefield: Blocker und
  Sprengen) stehen als 99 in der Leiste.
- Ausgelassen ist nur „Downward Reduction Solitaire“ mit
  150 Figuren; das sprengt den Rahmen dieser Umsetzung.

![Alle 21 Level](bilder/alle-level.png)
![About Face!](bilder/about-face.png)
![Minefield](bilder/minefield.png)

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

![Levelauswahl](bilder/levelauswahl.png)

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
`glemming.geo` aus 0.4 oder früher bzw. `geolix.geo` aus 0.1
entfernen, damit nicht mehrere Fassungen nebeneinander
liegen). Danach nur **eine** der beiden Dateien nach `WORLD`
kopieren und GEOS neu starten:

- `fertig/glemming.geo` (882.076 Byte) – normale Fassung
- `fertig/glemmiec.geo` (889.528 Byte) – EC-Testfassung, nur
  zum Prüfen

**Hilfe:** `fertig/GLEMMH.000` („GeoLemminge Hilfe“) in den
Ordner `USERDATA\HELP` kopieren. Geöffnet wird sie mit dem
Fragezeichen oben im Fenster oder mit F1; ein eigenes
Hilfe-Menü gibt es nicht, weil das Fragezeichen schon die
Hilfe öffnet.

![Hilfe](bilder/hilfe.png)

Beide Namen sind 8.3-konform. Token `GLEM`, Hersteller-ID
16506. Vor der Veröffentlichung wurde der Token auf
offensichtliche Kollisionen geprüft (pcgeos-Quellbaum und
Websuche): kein fremdes Programm mit Token `GLEM` gefunden.

SHA-256:

- glemming.geo: `ad17ef288f3483f7fc0b4e6d19895880cb28a9e9fed70ad1775504a307b4382d`
- glemmiec.geo: `863ce0489c716402ab1bd9668a81e37f863d777ab6c680a6042f6f6837d1838f`

## Spiel

21 Level (Spiel-Menü „Level wählen“ oder Taste `L`):

1. Treppenbauer (Tutorial)
2. Horizontalbohrer (Tutorial)
3. Vertikalgräber (Tutorial)
4. Hacker (Tutorial)
5. About Face! (Clam)
6. Tribute to Sliding (Clam Spammer)
7. Minimalistic Platforms (Nepster)
8. Scraping the Scripture (Simon)
9. Solitary Confinement (geoo, Torus)
10. Backslash (geoo)
11. 3 Lix 1 Miner (geoo, Torus)
12. Just Mine (geoo, Torus)
13. Welcome to Space (geoo, Torus)
14. Misaligned (geoo, Torus)
15. Overexposure (Rubix)
16. The Ice Box (Rubix, 8 Eingänge)
17. Ugly Bricks (Nepster)
18. Heed the Traffic Light (Nepster)
19. Box of Tricks (Clam, 80 Figuren)
20. Minefield (geoo, 30 Eingänge, Blocker/Sprengen unendlich)
21. Teststrecke (Testlevel, kein Originallevel)

Die echten Level behalten ihre Originaltitel, Maße, Vorräte
und Rettungsziele. Der Treppenbauer behält zusätzlich je 3
Testvorräte Blocker/Basher/Gräber/Miner wie in 0.4, die
Teststrecke Testvorräte für alle sechs Fähigkeiten.

Bedienung:

- Fähigkeit in der Leiste anklicken (oder Tasten 1–6), dann
  auf eine Figur klicken: 1 Blocker, 2 Treppenbauer,
  3 Basher, 4 Gräber, 5 Miner, 6 Sprengen (Explodierer).
- Leertaste oder Pause-Knopf: Pause. `R` oder Neustart.
- `L`: nächstes Level. Spiel-Menü „Level wählen“: Dialog
  mit Liste und Rollbalken, OK startet, ESC bricht ab.
- `F11`: Vollbild an/aus. Ansicht-Menü: 16 oder 256 Farben.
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
python3 test/check_levels.py
```

## Grenzen

- Prototyp: keine Musik/Soundeffekte, Steam-Falle nur
  Dekoration, Verlustmeldung nur host-getestet.
- Echte 640×480-Auflösung noch nicht geprüft.
- Beim F11-Umschalten kann die Oberfläche selbst noch einen
  kurzen Moment ein leeres Fenster zeigen; der sekundenlange
  Schwarz-Neuaufbau aus 0.2 ist behoben (Messung im
  Testbericht).
- Die neuen Level sind angespielt und im Host-Test geprüft,
  aber nicht alle komplett durchgespielt; ob jedes wie im
  Original lösbar ist, zeigt erst Johannes' Retest.
- In einer langen Basebox-Sitzung (alle Level, Fähigkeiten,
  Farbwechsel, F11) trat einmal KR-09 auf; frisch gestartet
  und in der Wiederholung derselben Schritte nicht wieder.
  Details im Testbericht.

## Lizenz / Attribution

Nach Lix von Simon Naarmann. Code, Sprites, Menü-Icons,
Tileset-Grafiken, Level und Soundeffekte von Lix sind laut
`doc/copying.txt` CC0 / Public Domain. GeoLemminge nutzt nur
diese CC0-Daten; DejaVu-Schrift und nicht-CC0-Musik werden
nicht verwendet. Siehe `LIZENZ.TXT`.

2026 © by Möllerjaner, Johannes Möller, Syhra.
