# LAST SNOW (最後の雪)

Die Texte im Spiel sind englisch. Version 1.0 hieß LETZTER SCHNEE und war deutsch.

[English version](README.md)

![Bambushain](bilder/bambushain.png)

Ein Schwertkampfspiel im Geist von „Street Fighter II“ für den **Amiga 1200** (AGA, 68EC020 mit 14 MHz, 2 MB Chip-RAM,
PAL, **kein Fast-RAM nötig**), komplett in Assembler. Der blinde MORI mit seinem Stockschwert trifft auf KUROGANE im Bambushain,
HEBIZO im verschneiten Fischerdorf und ONIMARU nachts vor dem Spielhaus.

Stimmung und Schauplätze lehnen sich an „Zatoichi – The Last“ (2010) an: Bambuswald, Schnee, Meer, dunkle Nächte. Figuren, Grafik,
Musik und Geräusche sind eigene Schöpfungen; niemand ist einem Darsteller nachgebildet.

**Starten:** WinUAE installieren und `start.bat` doppelklicken. Oder `LAST_SNOW.adf` in einen anderen Emulator bzw.
auf eine Diskette übertragen; sie bootet von selbst.

## Steuerung

Joystick in Port 2 oder Tastatur: **WASD**, **F** = Feuer, **G** = zweiter Knopf.
Spieler 2: Joystick in Port 1 oder **Cursortasten**, **K** / **L**.

| Eingabe (Blick nach rechts) | Aktion |
|---|---|
| Feuer | Hieb |
| vor + Feuer | schwerer Hieb |
| runter + Feuer | tiefer Hieb, wirft um |
| runter + zurück + Feuer | Stoß |
| hoch + Feuer | aufsteigender Schnitt |
| Feuer im Sprung | Luftschnitt |
| runter/vor + Feuer | Klingenwelle |
| zurück + Feuer | Wirbelschnitt |
| zurück halten | Deckung |

**ESC** = zurück zum Titel. Zwei Gewinnrunden, 60 Sekunden je Runde. Nach 30 Sekunden im Titelbild startet ein Vorführkampf.

## Was die Hardware tut

| Baustein | Einsatz |
|---|---|
| Playfields | Dual Playfield mit 4+4 Bitplanes, 32-Bit-Fetch; beide gehören ganz der Bühne |
| Sprites | Die Kämpfer sind reine Hardware-Sprites: je zwei gekoppelte Paare mit 64 Pixel Breite, also 128 Pixel und 15 Farben. Kosten: null Blitterzeit |
| Copper: Multiplexing | Alle 8 Sprites dreimal je Bild: Porträts → Kämpfer → Spiegelbilder |
| Copper: Paletten | Schaltet die Sprite-Farbbank mitten in der Zeile zwischen den Silhouetten um. So hat jeder Kämpfer eigene Farben, obwohl sich alle Sprites eine Bank teilen |
| Copper: Farben | Hintergrund und 4 Register je Zeile neu, in 24 Bit; ein Quantisierer am PC sucht sie aus. In Kampfbildern gezählt: 740 bis 1040 Farben gleichzeitig |
| Copper: Scrolling | Jede Zeile hat eine eigene Geschwindigkeit in Viertelpixeln: ziehende Wolken, Meereswellen, Berge, Häuser und Bambus 0,65-fach. Der Boden beginnt am Horizont mit genau diesem Tempo und erreicht bei den Füßen 1,0. Vordergrund 1,4-fach |
| Copper: Spiegelung | Setzt je Zeile die Sprite-Zeiger rückwärts, mit Kräuselung und eigener dunkler Palette |
| Copper: Todesschnitt | Beim K. o. übernimmt ein zweites Paar Copperlisten: Welt in Rot, Kämpfer schwarz-weiß, Schockwelle, Zeitlupe |
| Blitter | Klingenwellen und Schriftzüge; Schriftzüge auf vier Bilder verteilt |
| CPU | 56 Flocken oder Blätter, 40 Funken, Flackerschatten, Spiellogik, Copperliste |
| Titelbild | HAM8, 320 × 256, Menü aus Sprites |
| Paula | 4 Kanäle: Taiko, Koto, Erhu (Melodie), Shakuhachi; Effekte teilen sich Kanal 4 mit der Shakuhachi, die Melodie bleibt ungestört |
| Diskette | Eigener Bootblock und MFM-Trackloader, gepackte Daten, kein Betriebssystem |

## Warum Sprites statt Blitter-Objekte

Damit entfallen Löschen, Maskieren und der doppelte Bildpuffer, und alle 8 Bitplanes bleiben für die Bühne.
Die Bitplanes liegen nur einmal im Speicher; mehrfach vorhanden sind nur die Copperlisten.
Der Preis: höchstens 128 Pixel Breite je Kämpfer, und mehr als zwei Figuren gleichzeitig sind so nicht möglich.

## Auflösung und Bildtakt

Sichtbar sind **288 × 216 Pixel**. 216 Zeilen lassen 96 der 312 PAL-Zeilen ohne Bitplane-DMA; dort ändert das Spiel die Bitplanes.
Die 32 Pixel, die zur üblichen Breite von 320 fehlen, sind der Preis für Feinscrolling *und* alle 8 Sprites gleichzeitig.

Gemessen im taktgenauen Emulator (Rasterzeilen je Bild, 312 stehen zur Verfügung):

| Fall | Mittel | Höchstwert | verpasste Bilder |
|---|---|---|---|
| Bambushain, Computer gegen Computer | 165 | 208 | 0 |
| Fischerdorf | 174 | 239 | 0 |
| Nacht | 167 | 210 | 0 |
| ganze Leiter, 6 Runden mit K. o. und Schriftzügen | – | 275 | 0 |

## Selbst bauen

Nötig sind Python ab 3.10 und [vasm](http://sun.hasenbraten.de/vasm/) (`vasmm68k_mot`) in `tools/vasm`, im PATH oder über die Variable `VASM`.

```
pip install -r requirements.txt
python build.py
```

- `src/`: Assembler. `boot.s` Bootblock, `loader.i` Trackloader, `main.s` Hauptschleife, `title.i` Titel, `draw.i` Copper, Sprites und Blitter, `game.i` Spielregeln und KI, `sys.i` Interrupt, Ton und Eingabe
- `gfx/`: Python-Skripte für Grafik und Klang (nur auf dem PC). Nach Änderungen das jeweilige Skript starten, dann `build.py`
- `tools/`: Emulator-Einstellungen und Testskripte (WinUAE in `tools/winuae` oder über die Variable `WINUAE`): `t4` Bühnen und Rasterzeit, `t9` Steuerung, `t10` Leiter, `t11` Zeit/Niederlage/Zweispieler/Vorführung, `t12` Zeitspitzen, `t13` Ton, `t14` Scrolltempo je Zeile

Trackloader, Tastatur, Musikroutine und das Gerüst von Spielregeln und KI stammen aus dem Vorgängerprojekt FROSTFIST und wurden angepasst.
Grafik, Bildaufbau, Titel und Musik sind neu.

## Nicht geprüft

Echter Amiga 1200, Original-Kickstart (getestet mit dem freien AROS-ROM) und echter Joystick.
Der Ton wurde anhand der Paula-Register mit der Partitur verglichen, aber nicht angehört.

Rückmeldungen von echten A1200 sind sehr willkommen!

## Fremde Bestandteile

Die Schriftzüge im Spiel sind mit Noto Sans JP erzeugt (SIL Open Font License, siehe `gfx/fonts/OFL.txt`).
Das Projekt steht in keiner Verbindung zu den Rechteinhabern von „Street Fighter“ oder „Zatoichi“.

## Lizenz

[MIT](LICENSE). Für die Schrift in `gfx/fonts/` gilt deren eigene Lizenz, die SIL Open Font License.
