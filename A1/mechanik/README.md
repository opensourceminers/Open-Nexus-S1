# A1.1 · Einbau und Mechanik

[Baugruppenmodell als STEP](Bauraum-A1.1.step) · [Koordinaten aller Körper in mm](Bauraum.csv) · [Prüfskript](bauraum.py) · [Leiterplatte aus KiCad](Open-Nexus-S1-A1.step) · [Kontur](Kontur-A1.dxf)

Das Modell zeigt die Nennlage aller 160 Bestückungspositionen als vereinfachte Körper, dazu Display, Reglerkühler und den Raum für den ASIC-Kühler.

## Orientierung

Der Ursprung liegt an der gedachten linken oberen Ecke mit LAN links. In der CSV läuft X nach rechts und Y nach unten. Im STEP entspricht das der negativen Y-Richtung. Z = 0 liegt an der Oberseite des Trägers, Z = −1,60 an der Unterseite. Der exportierte KiCad-Körper ist 1,51 mm hoch und im Zusammenbau mittig zwischen den Nennebenen angeordnet.

## Einbaumaße

| Bereich | Maße | Hinweis für den Einbau |
|---|---|---|
| Reglerkühler | 68 × 12 mm, von X 6 bis 74 und Y 37,90 bis 49,90. U101 und U102 liegen vollständig darunter. | 0,50 mm Abstand zu C68 und C301, 1,45 mm zu L1 und L2 |
| Kontaktflächen | Der Kühler beginnt 3 mm über der Leiterplatte. Zwei 6,4 × 4,4 mm große Kontaktbereiche liegen über den Reglern. Die Rippen enden bei Z = 16 mm. | Der Zwischenraum nimmt das Wärmeleitpad samt Isolation auf. F2 und die Passivteile unter dem Kühler bleiben frei. |
| Display | 12 Kontakte je Reihe, 2,54 mm Raster, 22,86 mm Reihenabstand. Abgleich mit dem [LILYGO-Modell](https://github.com/Xinyuan-LilyGO/T-Display-S3/blob/39f2468b4c49f47cde5cfdf060696c8564103a01/dimensions/t-display-s3-full.stp), größter Versatz im CAD 0,0004 mm. | Gilt für das T-Display-S3 ohne Touch |
| Aufstecken | Steckhöhe 8,51 + 2,54 mm, über U2 bleiben 5,95 mm. Die USB-Buchse ragt rechts ca. 0,79 mm über die Kontur. | Platz zum Abziehen des Moduls und für das USB-Kabel vorsehen |
| Rückseite | C63 reicht bis Z = −4,70 mm und liegt wie U37 unter dem ASIC-Kühler. | Gegenplatte und Halter mit Aussparung für C63 und U37 |
| ASIC-Kühler | Kühlerbasis 68 × 65 mm ab Z = 4 mm. U21 sitzt bei X 45 und Y 115,5 mm. | Gleichmäßig anziehen, Kühler elektrisch isoliert montieren |

## Grundlagen

- Der [Panasonic EEEFP1E221AP](https://na.industrial.panasonic.com/products/capacitors/aluminum-electrolytic-capacitors/series/88954/model/89349) für C66/C67 ist mit 8 mm Durchmesser und 10,2 mm Länge angesetzt. Für C68/C301 sind es 8 mm und 11,9 mm nach [Panasonic 6SVP470M](https://na.industrial.panasonic.com/products/capacitors/lineup/polymer-capacitors/series/91069/model/91161).
- U101/U102 verwenden 5 × 7 mm mit einer Höhe von 1,52 mm nach dem [TI-Gehäuse RVF](https://www.ti.com/lit/ds/symlink/tps546d24a.pdf#page=176). Bei M1 bis M3 sind 10,2 mm Breite und 10 mm Höhe nach der [Molex-Zeichnung 47053-1000](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/470/47053/470531000_sd.pdf) angesetzt.
- Die übrigen Körper beruhen auf den Gehäusezeichnungen und der Höhentabelle im Skript. Das Skript sucht nach Überschneidungen der Quader. Insgesamt ergeben sich 192 Volumenkörper.

## Wiederholen

Ab dem Projektstamm prüft der erste Befehl die Maße und die CSV mit Python 3.12 ohne Zusatzpakete. Für den STEP-Export und die Messung der 24 Bohrungsachsen ist Open CASCADE erforderlich. Die oben verlinkte Datei dazu als t-display-s3-full.stp neben dem Projektordner ablegen.

~~~sh
python A1/mechanik/bauraum.py
python -m pip install cadquery-ocp-novtk==8.0.1.1.0
python A1/mechanik/bauraum.py --modul ../t-display-s3-full.stp --step Bauraum.step
~~~

Die Option --write aktualisiert Bauraum.csv nach einer Änderung der Maße.
