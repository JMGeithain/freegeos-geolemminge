# GeoLemminge – Testbericht 0.5.3 (und 0.3/0.4/0.5/0.5.1/0.5.2)

Stand: 27. Dezember 2026. 0.5.1 steht seit
26. Dezember 2026 auf `main` in
https://github.com/JMGeithain/freegeos-geolemminge
(Head `00ce849`, von Johannes bestätigt). 0.5.2 ist
lokal gebaut und getestet, nicht hochgeladen. Am 27. Dezember 2026 wurde nur die
Hilfe aus der unveränderten Quelle `HILFE-VORSCHLAG.TXT`
im Original-Layout neu erzeugt (Überschrift mit nur
unterem Rahmenrand 2 Pt; nur ein TOC-Kontext, daher
keine klickbaren Themenzeilen mit Dreiecken):
`GLEMMH.000` jetzt 16.712 statt 16.696 Byte, Programm
0.5.1 unverändert.

## 0.5.3: KI-Zeile im Info-Dialog (28. Dezember 2026)

Info-Dialog zusätzlich „Programmiert mit Hilfe von KI
(Muse, ChatGPT und Claude)“, Lix-/CC0-Credit erhalten.
Basebox 640×480: Info geöffnet (Screenshot bilder/info.png),
ESC schließt, erneut geöffnet, OK schließt. Hilfe
GLEMMH.000 unverändert. Nichts hochgeladen.

## 0.5.2: F1/? repariert (27. Dezember 2026)

Ursache: F1 rief im Spiel selbst
`HelpSendHelpNotification` auf (bewegliches Segment,
wirkungslos). `ATTR_GEN_HELP_FILE` und Kontext `TOC`
waren bereits gesetzt. Fix wie GeoWeihnacht 1.3.1 /
GeoBounce 1.0.1: Content-Klasse fängt F1 ab, nur
erster Druck, Alt/Strg+F1 bleiben Menütasten,
Weitergabe per `MSG_META_FUP_KBD_CHAR` an die
Oberfläche; kein eigener Hilfe-Aufruf mehr im Spiel,
deutsch kommentiert. Mini-Icon `style = tool`
unverändert.

Bau: normal + EC, GOC je 0 Warnungen, 0 Fehler.
`fertig/glemming.geo` 882.196 Byte (SHA-256
`4b9e2bdb9e6a05f6c5db4e4a56aea721e56ece8c8d74db8d81fe690801c15908`)
nach `WORLD`, `fertig/glemmiec.geo` 889.700 Byte
(SHA-256
`a1f7b4dac1495af9d4c9103f26e044d5955c8b462623351fa5975c4e817adbe3`,
nur eine Fassung), `fertig/GLEMMH.000` 16.712 Byte
(SHA-256
`5967e4625fd210b14beee7820fd31b4a00eee0cf781e187388ae55cd31cb7c88`)
nach `USERDATA\HELP`. Host-Tests:
`test/check_zeichnen.py` 0 Fehler (inkl. neuer
F1-Regressionsprüfung: kein Selbstaufruf,
ATTR_GEN_HELP_FILE/TOC, FUP-Weitergabe),
`test/check_levels.py` 21 Level, 0 Fehler.

Basebox (Ensemble, Hilfe installiert): Level
Treppenbauer läuft, Figuren unterwegs; F1 im Spiel
öffnet Hilfe-TOC (Rahmenlinie, Berkeley, Umlaute),
Bild-ab scrollt; Hilfe schließen, Spiel läuft
weiter; ?-Knopf öffnet dieselbe Hilfe; L wechselt
ins nächste Level; Info „Version 0.5.2“ mit
JME-Logo, ESC schließt; Express-Menü zeigt farbiges
Mini-Icon. Screenshot farbkorrigiert:
`bilder/hilfe-f1.png`. Grenze: EC-Fassung nur
gebaut, Start in Basebox durch gespeicherten
Zustand vereitelt; Johannes' Retest steht aus.

## 0.5.1: Mini-Icon im Express-Menü

Ursache: `GMiniIconMoniker` (15×15) trug `style = icon`.
Das Express-Menü sucht mit `VMS_TOOL` ein Tool-Symbol und
fällt sonst auf das generische Symbol zurück. Schwester-
Apps mit sichtbarem Mini-Icon (GeoBounce, GeoSand,
Metronom, Klavier) deklarieren `style = tool`. Fix in
`gicon.goh` und im Konverter `tools/convert_lix.py`, damit
der Fehler bei erneuter Konvertierung nicht zurückkommt.

Token-Datenbank: Die Oberfläche trägt ein Token nur ein,
wenn es fehlt (`GenApplicationInstallToken`), und das
Express-Menü wird beim GEOS-Start aufgebaut. Deshalb
schreibt GeoLemminge sein Token bei jedem Start neu
(`TokenDefineToken` in `MSG_GEN_PROCESS_OPEN_APPLICATION`,
benannte Moniker-Liste in der Icon-Ressource). Für
Johannes heißt das: neue Fassung nach `WORLD`, einmal
starten, GEOS neu starten – dann steht das farbige
Mini-Icon im Express-Menü. Die Token-Datenbank darf nicht
gelöscht werden (getestet: ohne gemeinsame Datenbank
startet FreeGEOS mit Fehler UI-25 nicht).

Tests 0.5.1:

- Bau normale und EC-Fassung: 0 Warnungen, 0 Fehler.
  `glemming.geo` 882.184 Byte, SHA-256
  `c76657664a9be15832bb57698500e083bdf6be993bc713434d7ed1c3699c3355`;
  `glemmiec.geo` 889.636 Byte, SHA-256
  `8d2e7f9215dbc13bd017445604afc1c4e4ae33825723395bfb4ac4210fae1f04`.
- Host: 363 Prüfungen, 0 Fehler. Strukturtest 0 Fehler,
  inkl. neuer Regression: Mini-Icon 15×15 mit
  `style = tool`, in der Moniker-Liste, Token wird bei
  jedem Start neu definiert, Version 0.5.1 im Info-Dialog.
  Leveltest: 21 Level, 0 Fehler.
- Basebox/FreeGEOS 800×600, exakte Auslieferungsdatei:
  Alt-Zustand nachgestellt (alte 0.5-Fassung einmal
  gestartet, GEOS neu gestartet: generisches Symbol wie
  auf Johannes' Screenshot), dann 0.5.1 eingesetzt, einmal
  gestartet, GEOS neu gestartet: farbiges Mini-Icon im
  Express-Menü (`bilder/express-menue.png`) und in der
  GeoManager-Listenansicht (`bilder/listenansicht.png`),
  große Ansicht unverändert. Programmstart, Figuren
  laufen, Info „Version 0.5.1“ mit JME-Logo, ESC schließt,
  F11 hin und zurück, EC-Fassung startet.
- Grenzen: Mini-Icon ist die vorhandene Figur auf 15×15
  (unterer Teil auf Ziegelboden), farbig und erkennbar,
  aber klein. Kein neues Level komplett durchgespielt,
  echte 640×480 nicht geprüft, Johannes' Retest steht aus.


Stand: 19. Dezember 2026. Alle Laufzeittests in Basebox mit
FreeGEOS (800×600), mit der exakt ausgelieferten Datei
(`glemming.geo` 882.076 Byte, SHA-256
`ad17ef288f3483f7fc0b4e6d19895880cb28a9e9fed70ad1775504a307b4382d`;
EC-Fassung `glemmiec.geo` 889.528 Byte). Basebox-Screenshots
vertauschen Rot und Blau; die Bilder im Paket sind
farbkorrigiert.

## 0.5: 16 weitere echte Level, insgesamt 21

Neu: About Face!, Tribute to Sliding, Minimalistic
Platforms, Scraping the Scripture, Solitary Confinement,
Backslash, 3 Lix 1 Miner, Just Mine, Welcome to Space,
Misaligned, Overexposure, The Ice Box, Ugly Bricks, Heed
the Traffic Light, Box of Tricks, Minefield. Damit sind
alle Level enthalten, die mit den vorhandenen Fähigkeiten,
ohne Gefahren und mit höchstens 640×400 spielbar sind.
Ausgelassen: „Downward Reduction Solitaire“ (150 Figuren).

Engine: variable Levelbreite/-höhe, Torus-Umlauf X/Y,
bis 96 Figuren (Box of Tricks: 80) und 32 Eingänge
(Minefield: 30), Tile-Gruppen, dunkle und
No-overwrite-Tiles, Hintergrundfarbe je Level, unendliche
Vorräte als 99. Leveldaten gesamt rund 773 KB, je Streifen
und Maske eigene `discardable` Ressource, 4-Bit-Bilder mit
eigener 16-Farben-Palette je Level; `.geo` 882.076 Byte
(0.4: 283.538 Byte). Beim Durchwechseln aller 21 Level in
Basebox kein KR-16 und kein Speicherfehler.

Levelauswahl: Dialog mit echter scrollbarer Liste der
Oberfläche (GenDynamicList, Rollbalken, 12 Zeilen), OK
startet, Abbrechen und ESC lassen das Spiel unverändert
(ESC musste über eine eigene Listenklasse und direkte
Dialog-Knöpfe gangbar gemacht werden, in Basebox geprüft).
Taste `L` zyklisch durch alle 21 Level, Auswahl im Dialog
wird mitgeführt.

Tests 0.5:

- Host: 363 Prüfungen, 0 Fehler (alle 21 Level: Masken,
  Maße, Ein-/Ausgänge, Ziel, Spawn und 200 Schritte je
  Level; Torus X/Y; Box of Tricks 80 Figuren gespawnt;
  Minefield 30 Eingänge und Vorräte 99; Fähigkeiten,
  Explodierer, Gewinn/Verlust, Zeichenmessung 4,3 %).
- `test/check_levels.py`: 21 Level gegen die
  Lix-Quelldateien (Titel, Maße, Figuren, Ziel, Vorräte,
  Ein-/Ausgänge, keine Gefahren/fremden Fähigkeiten),
  0 Fehler.
- `test/check_zeichnen.py`: 21 Strukturprüfungen, 0 Fehler
  (kein Hilfe-Menü, Dialogliste mit Rollbalken/ESC,
  Flacker- und Schwarz-Schutz).
- Bau: 0 Warnungen, 0 Fehler, normale und EC-Fassung.
- Basebox/FreeGEOS 800×600 mit der Auslieferungsdatei:
  alle 21 Level per `L` gestartet, Figuren laufen, Status
  und Vorräte stimmen, kein KR-16; Leveldialog öffnen,
  scrollen, ESC und Abbrechen ohne Start; Basher in
  About Face! (18→15, Tunnel sichtbar), Sprengen in
  Minefield (99→98), Basher auf der Teststrecke (3→2,
  Tunnel in der Säule, 1 gerettet); Pause-Banner und
  Weiter, Neustart; Info „Version 0.5“ mit JME-Logo und
  ESC; 16 und 256 Farben; F11 hin und zurück; EC-Start
  als „EC GeoLemminge“. Screenshots angesehen und
  farbkorrigiert im Paket (`bilder/`).

Ehrliche Grenzen 0.5:

- Kein Level der neuen sechzehn wurde komplett
  durchgespielt; Lösbarkeit wie im Original muss Johannes'
  Retest zeigen. Ein Laufzeit-Gewinn wurde nicht erreicht
  (Teststrecke 1/3 gerettet, Gewinn host-getestet).
- Einmal KR-09 in einer langen Sitzung (alle Level,
  Fähigkeiten, Farbwechsel, dann F11). Frisch gestartet
  (Farbwechsel + F11) und in der Wiederholung der langen
  Sitzung trat er nicht wieder auf; Ursache nicht gefunden.
- Echte 640×480-Auflösung nicht geprüft; Dialog (12 Zeilen)
  und Info sind für kleine Bildschirme ausgelegt.
- Keine echte Hilfedatei, Steam-Falle nur Dekoration,
  Verlustmeldung nur host-getestet.

## 0.3: Schwarz-Neuaufbau beim Umschalten

Anlass, Johannes' Retest von 0.2: „Da flackert nichts mehr.
Ja, erst wird es schwarz beim Umschalten und wird dann neu
alles aufgebaut.“

Reproduktion 0.2 (Bildfolgen, Schwarzanteil der Fläche):
F11 Fenster → Vollbild: ca. fünf Schwarz-Bilder
hintereinander (84,7–84,9 % Schwarz), danach sichtbarer
Neuaufbau. F11 zurück: ca. drei Schwarz-Bilder plus
Neuaufbau Stück für Stück.

Ursache: Die View-Fläche war schwarz, solange kein fertiges
Bild ausgegeben wurde; jede Größenänderung verwarf beide
HugeBitmap-Puffer, und das erste Neuzeichnen musste die
komplette Szene inkl. Voll-Scan der 640×320-Maske
(204.800 Punkte einzeln) neu malen, bevor der erste fertige
Blit kam. Zusätzlich zeichnete der Timer danach noch einmal
voll neu, und er konnte in einen noch alten
Zeichenkontext neu aufbauen, was unsichtbar blieb.

Fix: Kapazitäts-Puffer (Inhalt bleibt bei gleicher oder
kleinerer Ansicht erhalten), zweiter Szenen-Slot für die
andere Ansichtsgröße, Vollbild-Szene wird vor dem
Maximieren vorbereitet, Fensterbild vor dem Zurückschalten
fertig komponiert, sonst sofort das letzte fertige Bild als
Platzhalter (unskaliert mittig, Ränder in Leistenfarbe).
Geländeänderungen werden als vereinigtes Rechteck seit
Levelstart geführt, kein Voll-Scan mehr. Kein
Zweit-Neuzeichnen im Timer.

Messung 0.3: F11 hin: ein Schwarz-Bild der Oberfläche,
danach Platzhalter mit sichtbarem Spiel, dann fertiges
Vollbild. F11 zurück: kurz Schwarz der Oberfläche, dann
fertiges Fenster. Kein mehrsekündiges Schwarz, kein
Stück-für-Stück-Aufbau. Das verbleibende kurze Schwarz ist
die Phase, in der die Oberfläche das neue Fenster schon
gemalt hat, GeoLemminge aber noch nicht zeichnen darf; aus
der Anwendung nicht ganz beseitigbar. Johannes' Retest auf
echter Hardware entscheidet.

Paket 0.3: `freegeos-geolemminge-0.3.zip`, 1.330.356 Byte,
46 Dateien, SHA-256
`d673e5dfea9113808c6186af31c037ff6d691dbdb2dd14b080252c9f7e9c5e07`,
`glemming.geo` 204.994 Byte. Nicht hochgeladen.

## 0.4: Drei Tutorials, Levelauswahl, Explodierer

Inhalt: Horizontalbohrer, Vertikalgräber und Hacker aus den
Lix-Daten, Levelauswahl als Liste im Spiel-Menü,
Selbstmord-Lemming (Explodierer, Taste 6) mit Countdown,
Krater und stahlfestem Gelände, Testvorrat auf der
Teststrecke. Allgemeiner Konverter: Tilesets
geoo/matt/simon/amanda, mehrere Eingänge/Ausgänge,
Levelhöhen bis 400 Pixel, echte Vorräte.

Speicher: Mit fünf Leveln als 8-Bit-Bildern stürzte zuerst
der Linker (glue) ab, danach meldete FreeGEOS KR-16
(„Conventional memory is full“). Behoben durch
16-Farben-Paletten, 4-Bit-Levelbilder und -Sprites und
`discardable` auf allen Datenressourcen. Ergebnis:
`glemming.geo` 283.538 Byte, `glemmiec.geo` 290.446 Byte,
Bau 0 Warnungen/0 Fehler.

Token `GLEM` (Hersteller-ID 16506) vor Veröffentlichung auf
offensichtliche Kollisionen geprüft: im pcgeos-Quellbaum
nur die eigenen Kopien, Websuche ohne fremdes Programm mit
diesem Token.

### Tests 0.4

- Host-Tests: 74 Prüfungen, 0 Fehler. U. a. Punktzahlen und
  Höhen aller fünf Level gegen die Konverter-Werte, echte
  Vorräte, zwei Eingänge beim Vertikalgräber (rechte Figuren
  laufen links), Explodierer: Zuweisung, Countdown 75
  Schritte, keine Doppelzuweisung, Krater, Stahl im Krater
  heil, Explodierer auch auf Blocker.
- Zeichenmessung: 886 Schritte, im Mittel 7,8 Figuren,
  geänderte Fläche im Mittel 4,3 %, höchstens 7,6 % des
  Spielfelds, genau 1 fertiger Blit je Schritt.
- Strukturtests: 0 Fehler (kein Hilfe-Menü/Knopf, Name,
  Version 0.4, ein Blit, kein Schwarz-/Neuaufbau-Muster aus
  0.2, Levelauswahl mit fünf Leveln, Taste 6).
- Laufzeit Basebox/FreeGEOS, exakte Auslieferungsdatei:
  Start mit sechs Fähigkeiten, alle fünf Level per `L` und
  über die Levelauswahl-Liste im Spiel-Menü gestartet,
  Basher im Horizontalbohrer (Vorrat 30 → 29, Säule
  durchtunnelt), Gräber im Vertikalgräber (20 → 19, Loch in
  der Holzbrücke, Figuren fallen zur unteren Ebene), Miner
  im Hacker (40 → 39, Diagonaltunnel), Explodierer auf der
  Teststrecke per Taste 6 (Countdown-Ziffer über der Figur,
  Explosion mit Krater, Vorrat 3 → 2), Pause, Info mit
  JME-Logo und „Version 0.4 (Prototyp)“, ESC schließt,
  16 und 256 Farben, F11 hin/zurück (hin: ein Schwarz-Bild
  der Oberfläche, dann Platzhalter, dann Vollbild; zurück:
  zwei Übergangsbilder, dann fertiges Fenster), EC-Start.
  Screenshots selbst angesehen und farbkorrigiert.

### Grenzen

- Keine echte Hilfedatei, Fragezeichen/F1 ohne Wirkung.
- Steam-Falle nur Dekoration, Verlustmeldung nur
  host-getestet, echte 640×480-Auflösung nicht geprüft.
- Kurzes Schwarz der Oberfläche beim F11-Umschalten bleibt
  möglich (siehe 0.3), kein sekundenlanger Neuaufbau.
- Die neuen Tutorials sind in Basebox angespielt, aber nicht
  komplett durchgespielt; ob jedes Level mit den
  Fähigkeiten wie im Original lösbar ist, muss Johannes'
  Retest zeigen.
- Maximieren/Wiederherstellen über Fensterknopf und Ziehen
  der Fenstergröße nicht gesondert gemessen; gleicher
  Geometriepfad wie F11.

### Retest-Schritte für Johannes

1. Alte `glemming.geo`/`geolix.geo` aus `WORLD` entfernen,
   `fertig/glemming.geo` (283.538 Byte) nach `WORLD`
   kopieren, GEOS neu starten. Nur eine Fassung in `WORLD`.
2. Spiel-Menü: alle fünf Level einmal öffnen.
3. Teststrecke: Taste 6, auf eine Figur klicken, Countdown
   und Krater ansehen; Stahlzaun muss heil bleiben.
4. F11 hin und zurück: kein Schwarz-Neuaufbau mehr?
5. Info im Datei-Menü, ESC schließt.
