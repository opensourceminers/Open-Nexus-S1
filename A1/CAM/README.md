# Open Nexus S1 · CAM A1.1

Fertigungsdaten für alle 160 Positionen. Die [IPC-D-356-Netzliste](../docs/Open-Nexus-S1.ipc) ermöglicht den elektrischen Test und den Abgleich mit den Netzen aus Gerber und Bohrdaten.

## Daten und Ursprung

- 13 Gerber aus KiCad 10.0.9 für sechs Kupferlagen, zwei Lötstoppmasken, zwei Pastenlagen, zwei Bestückungsdrucke und Edge.Cuts. [Jobdatei](Open-Nexus-S1-job.gbrjob) und zwei metrische Excellon-Dateien für PTH und NPTH.
- Die Mittellinie von Edge.Cuts bestimmt die 90 × 165 mm große Kontur. Die in der Jobdatei gemeldeten 90,08 × 165,08 mm enthalten die Strichbreite. **Nicht skalieren.** Sechs runde Löcher und vier diagonale Langlöcher sind als Fräskonturen in Edge.Cuts enthalten. Die NPTH-Datei enthält die beiden Führungsbohrungen der LAN-Buchse.
- [Positionen-KiCad.csv](../bom/Positionen-KiCad.csv) verwendet mm und den absoluten KiCad-Nullpunkt. Gegenüber der [Einzelstückliste](../bom/BOM.csv) gilt X = 100 + x und Y = −20 − y. Ansicht von oben, THT-Teile sind enthalten.
- STEP zeigt den Leiterplattenkörper. Der Ursprung liegt links oben, X verläuft nach rechts und Y nach oben. Der DXF-Export enthält Edge.Cuts mit absolutem Ursprung wie die Positionsdatei.

## Lagenaufbau

| Lage | Aufgabe |
|---|---|
| F.Cu | Hauptbestückung, Schaltknoten, Eingang, Signale und Kernspannung |
| In1.Cu | Masse mit Aussparung am Netzwerkanschluss |
| In2.Cu | VIN12, 3V3, CORE und einzelne Verbindungen |
| In3.Cu | Hilfsversorgungen, CORE und einzelne Verbindungen |
| In4.Cu | Masse mit Aussparung am Netzwerkanschluss |
| B.Cu | Rückseitenbestückung, Eingang, CORE, Sensorik und Signalwege |

Sechs Kupferlagen à 35 µm, fünf FR4-Lagen à 0,274 mm und 2 × 0,01 mm Lötstopplack bei 1,6 mm Gesamtdicke. Ethernet-Paare mit 100 Ω differentiell. Für das Raster der ASIC-Pads eignet sich eine plane Oberfläche wie ENIG.

Die Projektregeln setzen 0,15 mm Kupferabstand, 0,20 mm Leiterbahnbreite, 0,30 mm zur Kante, 0,50 mm Via-Durchmesser, 0,25 mm Bohrung und 0,12 mm Restring als Minimum an.

**Via-in-Pad** betrifft U21, die Regler, Spulen und weitere Bauteile. Vias in Lötflächen plan füllen und mit Kupfer deckeln, zum Beispiel nach IPC-4761 Typ VII. Das gilt auch für die 0,30-mm-Bohrungen in den Regler-Footprints. Unter den Pastenöffnungen darf keine Hülse offen bleiben. Die verdeckten Lötstellen von U21, U101 und U102 per Röntgen kontrollieren.
