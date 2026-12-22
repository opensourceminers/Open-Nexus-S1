# Open Nexus S1 · Auslegungsgrundlagen

## Referenzgerät

Die Vergleichsmessungen stammen vom Nexus Miner S1-1 v1.1. Dessen Betrieb mit OSM-OS, ein BM1373 und der Anschluss des Lüfters an M2 bildeten die Grundlage für die Auswahl der Baugruppen. Die Leiterplatte misst 90 × 165 mm bei 1,6 mm Dicke. Die oberen Befestigungspunkte liegen 81 mm auseinander, die erste und zweite Reihe 50 mm.

Der aufgezeichnete Dauerlauf des Referenzgeräts ergab im letzten 20-Minuten-Fenster im Mittel 70,36 A und 85,74 W am Reglerausgang. Mit diesem Strom rechnet das [Kupfermodell](../A1/tests/Kupfermodell.md), verteilt auf zweimal 35,18 A.

Das Kürzel „Vorlage“ in Stückliste, Schaltplan und Pinmatrix steht für das Referenzgerät. Die übrigen Kürzel sind unter [Quellen](Quellen.md) erklärt.

## Leistungsstufen

U101 und U102 sind TPS546D24A und verwenden im Open Nexus S1 eine eigene zweiphasige Auslegung. Die Beschaltung und die Teiler sind in der [Systembeschreibung](../A1/README.md) dokumentiert.

## ASIC

Das Padfeld von U21 folgt der [Naja-Duo-Bibliothek](https://github.com/bitaxeorg/naja-duo/blob/103d35aba3c8b9944f78cf8c7154df54dc2ceaa9/bitaxe.pretty/BM1340.kicad_mod). Bei der [Gaia-Referenz](https://github.com/BitMaker-hub/NerdAxe/blob/3fe000c11dbfa1c48797d55d4b8cdd4344b1d06a/bitaxe.pretty/BM1373.kicad_mod) sitzt der Chip auf der Rückseite, das ist beim Vergleich zu beachten. A1.1 verwendet 30 seitliche und 63 innere Lötflächen auf der Vorderseite. Pin 14 liegt an V08, Pin 15 an V12, die Pins 16 und 17 sind abgeblockt. [Alle Kontakte](../A1/docs/Pinmatrix.csv) und [Quellen](Quellen.md).
