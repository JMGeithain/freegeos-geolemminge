# GeoLemminge – Testbericht 0.3 und 0.4

Stand: 19. Dezember 2026. Alle Laufzeittests in Basebox mit
FreeGEOS (800×600), mit der exakt ausgelieferten Datei.
Basebox-Screenshots vertauschen Rot und Blau; die Bilder im
Paket sind farbkorrigiert. Parallel laufende andere
Basebox-Projekte bremsten die CPU, Zeitangaben sind grob.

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
