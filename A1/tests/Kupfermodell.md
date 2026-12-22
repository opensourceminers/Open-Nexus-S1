# A1.1 · Spannungsabfall im Kupfer

Das Gleichstrommodell berechnet Verluste und Spannungsabfall im Platinenkupfer bei 35,18 A je Stufe. Der Strom stammt aus der [Messung am Referenzgerät](../../docs/Referenz.md), verteilt auf zwei gleiche Phasen.

| Strompfad | Strom | Verlust | Effektiver Widerstand | Spannungsabfall |
|---|---:|---:|---:|---:|
| SW1 · U101.8–12 nach L1.1 | 35,18 A | 0,750 W | 0,6060 mΩ | 21,32 mV |
| SW2 · U102.8–12 nach L2.1 | 35,18 A | 0,717 W | 0,5795 mΩ | 20,39 mV |
| CORE · L1.2 und L2.2 nach U21.31 | 70,36 A | 1,698 W | 0,3429 mΩ | 24,13 mV |
| GND · U21.32 zurück zu U101 und U102 | 70,36 A | 1,620 W | 0,3273 mΩ | 23,03 mV |

Für Hin- und Rückleiter hinter den Spulen ergeben sich zusammen etwa 47,2 mV. Die Fernmessung über R340/R341 greift deshalb direkt am ASIC ab. Im gesamten betrachteten Kupfer fallen rund 4,79 W an.

Die Bootstrap-Kondensatoren C310 und C320 liegen direkt am zugehörigen BOOT-Pin, die Schaltknoten bleiben kompakt auf der Vorderseite. Das folgt den [Layoutempfehlungen von TI](https://www.ti.com/lit/ds/symlink/tps546d24a.pdf#page=166).

## Rechenverfahren

[gleichstrom.py](gleichstrom.py) liest die gespeicherten Zonenfüllungen, Leiterbahnen, Pads und Vias aus dem [KiCad-Layout](../hardware/Open-Nexus-S1.kicad_pcb). Das Skript zerlegt jede leitende Fläche in ein quadratisches Gitter, verbindet die Nachbarzellen mit dem Flächenleitwert und verknüpft die Lagen über zylindrisch angenäherte Kupferhülsen. Ein dünn besetztes lineares Gleichungssystem liefert die Potentiale bei eingeprägten Strömen. Ein Rechteck mit bekanntem Widerstand prüft die Skalierung.

- Parameter bei 20 °C sind 17,2 nΩ·m für Kupfer, 35 µm je Lage, 309 µm Abstand der Lagenmitten und 20 µm Hülsenkupfer.
- Die einzelnen Pads einer Klemme sind ideal verbunden. SMD-Pads sind als Rechtecke angenähert. Die Massebohrungen der Leistungsregler sind einbezogen.
- U101 und U102 verwenden als Rückleiter die Pins 13 bis 20 und 41. Für CORE und GND gilt R_eff = P / I² und ΔU_eff = P / I mit dem Gesamtstrom.
- Rechenraster 40 und 20 µm für SW1/SW2 sowie 180 und 120 µm für CORE/GND. Das feinere Raster liefert die Tabelle. Die Abweichungen zwischen den Rasterstufen betragen in Tabellenreihenfolge 0,25 %, 0,61 %, 0,43 % und 0,37 %.
- Berechnet wird der Gleichstromanteil im Kupfer. Bauteile, Kontakte und Schaltverluste sind nicht enthalten.

## Wiederholen

Im Projektstamm in einer separaten Python-Umgebung ausführen. Für SW1 und SW2 genügt der erste Modellaufruf.

~~~sh
python -m pip install numpy scipy shapely pyamg
python A1/tests/gleichstrom.py SW1 SW2
python A1/tests/gleichstrom.py
~~~

Die [Ausgabe](Kupfer-A1.1.txt) enthält auch die Teilpotentiale.
