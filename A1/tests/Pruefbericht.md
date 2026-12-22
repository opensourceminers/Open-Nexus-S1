# A1.1 · Prüfbericht vom 22.12.2026

**Prüfumfang** · KiCad-Daten, Kupfermodell und beide Firmware-Builds. Die Ergebnisse stammen aus CAD-Prüfung, Berechnung und Softwaretests. Die [Messwerte des Referenzgeräts](../../docs/Referenz.md) liefern den Arbeitspunkt für die Rechnung.

| Prüfung | Ergebnis |
|---|---|
| ERC, alle sieben Seiten | 0 Fehler und 0 Warnungen |
| DRC nach Auffüllen der Kupferflächen | 0 Verstöße, alle Verbindungen geschlossen, 0 Abweichungen zwischen PCB und Schaltplan |
| Netzliste | 564 logische Pins, davon 43 bewusst unbeschaltet. 97 benannte Netze mit jeweils mindestens zwei Pins. Alle Pin-Netz-Paare stimmen mit der Pinmatrix überein |
| Baugruppenvergleich | 134 Positionen vorn und 26 hinten, 70 Sammelpositionen und 27 lokale Gehäuse. Referenzen, Seiten, Werte, Gehäuse, Koordinaten und Winkel stimmen mit der KiCad-Positionsdatei überein |
| Mechanik | [Einbau im CAD](../mechanik/README.md) mit 24 Achsen im LILYGO-Modell und 192 gültigen STEP-Volumenkörpern, keine Überschneidung |
| Fertigungsdaten | 13 Gerber und 2 Bohrdateien stimmen mit einem frischen Export aus KiCad 10.0.9 überein |
| Layout | 826 Leiterbahnsegmente und 374 eigenständige Vias, zusätzlich PTH-Pads in den Footprints. Freihalteflächen an allen 160 Positionen |
| ASIC | 93 Lötflächen, davon im Innenfeld 34 auf CORE und 29 auf GND. Die übrigen 30 liegen seitlich |
| Startlogik und PMBus | Freigabelogik, Treibercode mit simuliertem Bus und Startablauf mit 17 Fehlerfällen in drei C++17-Tests bestanden |
| Firmware | [OSM-OS für A1.1](../firmware/README.md) und [Diagnose](../firmware/Diagnose/README.md) für ESP32-S3 kompiliert. [Prüfsummen und Größen](../firmware/Builds.csv) |
| Strompfade | [Gleichstrommodell](Kupfermodell.md) mit zwei Gittergrößen je Netz. Verluste in den beiden SW-Strecken zusammen 1,47 W bei 35,18 A pro Phase |

ERC meldet single_global_label, four_way_junction, simulation_model_issue und footprint_filter als inaktiv. DRC meldet track_not_centered_on_via, tuning_profile_track_geometries, footprint_filters_mismatch und footprint_type_mismatch als inaktiv. Die Skripte geben die geladenen Einstellungen aus.

[pruefen.py](pruefen.py) vergleicht auch die Netzzuordnung einzelner kritischer Kontakte mit expliziten Erwartungen. [kupfer.py](kupfer.py) untersucht die gespeicherte KiCad-Geometrie. Der Padabstand bei C69/C70/C75/C76 sowie C79/C80/C81/C82 beträgt 0,29 mm. 184 Vias liegen in gleichnamigen SMD-Lötflächen, davon 68 an U21. Sie werden nach den [Fertigungsdaten](../CAM/README.md) gefüllt und gedeckelt.

Im Abschnitt Y = 65 bis 107 mm beträgt die kleinste Summe der Kupferbreiten über alle Lagen 210,97 mm für CORE und 158,23 mm für GND.

## Leistungsstufe

Der Rechenfall geht von 12 V Eingang, 1,225 V Sollwert, zwei gleichmäßig belasteten Phasen, 650 kHz pro Phase und L = 150 nH aus. Der Reglerstrom von 70,36 A ist am Referenzgerät gemessen. Das ideale Modell eines Abwärtswandlers ergibt pro Phase

- I_mittel = 70,36 / 2 = 35,18 A
- ΔI_spitze-spitze = 1,225 × (1 − 1,225 / 12) / (650000 × 150 × 10⁻⁹) = 11,28 A
- I_spitze = 35,18 + 11,28 / 2 = 40,82 A

Die Stufen [TPS546D24A](https://www.ti.com/lit/ds/symlink/tps546d24a.pdf) sind für 40 A ausgelegt, dazu kommt die Spule [Coilcraft SLC1175-151](https://www.coilcraft.com/en-us/products/power/shielded-inductors/high-current-flat-wire/slr-slc/slc1175/). Beide Regler brauchen Kühlung und Luftstrom.

## Inbetriebnahme

1. Lötstellen, Polarität und Pin 1 kontrollieren. Den ASIC-Kühler elektrisch isoliert montieren und C63 freihalten.
2. Den Lüfter an M2 anschließen und das Display mit USB nach rechts aufstecken.
3. Beim ersten Einschalten ein Netzteil mit Strombegrenzung verwenden. AUX5, 3V3 und MOD_5V kontrollieren.
4. OSM-OS mit dem Profil für A1.1 aufspielen. Die Firmware prüft Lüfter, Temperatursensoren und Regler, bevor sie die Kernspannung einschaltet.

## Wiederholung

Im Projektstamm mit KiCad 10.0.9 und Python ab 3.10 ausführen. Alternativ die ausführbare Datei mit dem Argument --cli angeben.

~~~sh
python A1/tests/pruefen.py
python A1/tests/kupfer.py
python A1/mechanik/bauraum.py
~~~
