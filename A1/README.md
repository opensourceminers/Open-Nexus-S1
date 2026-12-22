# Open Nexus S1 · Revision A1.1

Der [Schaltplan](docs/Schaltplan-A1.pdf) gliedert Open Nexus S1 in sechs Baugruppen. Der ESP32-S3 steuert den BM1373CC über UART, den W5500 über SPI und die Sensoren über I²C. Die Pinmatrix enthält die Zuordnung aller 564 logischen Anschlüsse.

**Revision A1.1** · GPIO21 steuert über R607 den Reglereingang VR_EN und die beiden Hilfsregler. Die [Firmware](firmware/README.md) verwendet die passende Startsequenz.

![Einbau und Bestückung](docs/Lageplan-A1.svg)

## Dateien

| Aufgabe | Unterlagen |
|---|---|
| KiCad öffnen | [KiCad 10 Projekt](hardware/Open-Nexus-S1.kicad_pro) · [Schaltplan](hardware/Open-Nexus-S1.kicad_sch) · [Layout](hardware/Open-Nexus-S1.kicad_pcb) · Symbol- und Footprintbibliothek liegen daneben |
| Schaltung lesen | [Schaltplan mit sieben Seiten](docs/Schaltplan-A1.pdf) · [564 logische Pins](docs/Pinmatrix.csv) · [Quellennachweise](../docs/Quellen.md) |
| Platzierung ansehen | [Interaktiver Bauteilplan](bom/Bauteilplan-A1.html) · [Lageplan](docs/Lageplan-A1.svg) · [STEP des Leiterplattenkörpers](mechanik/Open-Nexus-S1-A1.step) · [DXF-Kontur](mechanik/Kontur-A1.dxf) |
| Teile bestellen | [70 Teilegruppen](bom/Stueckliste-A1.csv) · [160 Einzelpositionen](bom/BOM.csv) · [Systemteile](bom/Systemteile.csv) · [KiCad-Koordinaten](bom/Positionen-KiCad.csv) |
| Einbau planen | [Bestückte Platine als vereinfachtes STEP-Modell](mechanik/Bauraum-A1.1.step) · [Abstände und Kontaktflächen](mechanik/README.md) |
| Platine fertigen | [Gerber, Bohrungen und Lagen](CAM/README.md) |
| Firmware bauen | [OSM-OS, Patch und Tests](firmware/README.md) · [Diagnoseprojekt](firmware/Diagnose/README.md) · [Build-Nachweis](firmware/Builds.csv) |
| Prüfungen wiederholen | [Prüfbericht](tests/Pruefbericht.md) · [Kupferverluste im Modell](tests/Kupfermodell.md) |

Das komplette Verzeichnis herunterladen und **A1/hardware/Open-Nexus-S1.kicad_pro** öffnen. Die HTML-Datei lokal im Browser öffnen, um einzelne Netze und Bauteile auf beiden Seiten hervorzuheben. Bei Ersatztypen müssen Gehäuse, Spannung, Toleranz, DC-Bias und ESR zur Stückliste passen.

## Elektrische Schnittstellen

**Eingang und Schutz.** J1 führt 12 V auf RAW12. F1 versorgt die beiden Leistungsstufen und die Lüfter über VIN12. F2 speist U5 über AUXIN unabhängig von F1. Bei entnommenem F1 führen die Steuerung und die Hilfsregler weiterhin Spannung. D1 sitzt am VIN12-Zweig. Der [Keystone 3568](https://www.keyelco.com/pdfs/M55-prod09.pdf#page=1) ist ein 20-A-Halter mit vier Bohrungen von 1,70 mm und einem Raster von 9,74 × 3,40 mm. Der MINI-Sicherungseinsatz darf 20 A nicht überschreiten.

**Steuerung.** Der [AP3211](https://www.diodes.com/datasheet/download/AP3211.pdf) erzeugt AUX5. R17 und R18 ergeben nominell 0,810 V × (1 + 84,5 / 16,2) = 5,035 V. Bei 12 V Eingang ergibt der unbelastete Teiler R601/R602 etwa 2,90 V am EN-Pin. U26 versorgt die Trägerlogik mit 3,3 V. J10.12 erhält die Modulversorgung über D3. Beide Modulanschlüsse für 3,3 V bleiben isoliert.

**Steckkarte.** Grundlage ist das [LILYGO T-Display-S3](https://github.com/Xinyuan-LilyGO/T-Display-S3/blob/39f2468b4c49f47cde5cfdf060696c8564103a01/schematic/T_Display_S3.pdf) ohne Touch. Blick von oben, LAN links, USB rechts. J10 entspricht P2 und J11 entspricht P1. Der jeweils linke Kontakt 1 am Träger trifft auf Modulpin 12. Raster 2,54 mm, Reihenabstand 22,86 mm. Die Zuordnung gilt ausschließlich für die genannte Modulvariante.

| Signal | Kontakte am Träger | GPIO am Modul |
|---|---|---|
| Reset ASIC und LAN-Interrupt | J10.2 und J10.3 | 1 und 2 |
| LAN CS, MOSI, SCK, MISO | J10.5 bis J10.8 | 10, 11, 12, 13 |
| I²C SCL und SDA | J11.3 und J11.4 | 43 und 44 |
| UART RX und TX aus Sicht des ESP | J11.5 und J11.6 | 18 und 17 |
| Freigabe der ASIC-Hilfsregler und über R607 der Kernregler | J11.7 | 21 |
| Optionales ARGB-Signal über U25 | J11.8 | 16 |

**Ethernet.** U2 ist ein [W5500](https://docs.wiznet.io/img/products/w5500/w5500_ds_v109e.pdf) mit 25-MHz-Quarz, RC-Reset und HanRun HR913550A. Pin 23 liegt an Masse, die reservierten Pins 38 bis 42 bleiben frei. Die [Quellen zu Ethernet und MagJack](../docs/Quellen.md) dokumentieren die Referenzschaltung.

**Kernspannung.** U101 und U102 arbeiten auf einen gemeinsamen CORE-Ausgang. Primärstufe U101 erhält MSEL1 über R344/R345 mit 4,64/3,16 kΩ und VSEL über R346/R347 mit 4,64/7,15 kΩ, jeweils zuerst der Widerstand nach Masse. U101.29 bleibt frei. Für U102 liegen MSEL2, MSEL1, VSEL, ADRSEL und die ungenutzten Busanschlüsse auf Masse. R343 bindet GOSNS an BP2. Grundlagen sind die [Auslegungsdaten](../docs/Referenz.md) und die [TI-Vorgaben für die Sekundärstufe](https://www.ti.com/lit/ds/symlink/tps546d24a.pdf#page=35). Der Abgriff für die Fernmessung liegt bei R340/R341 am ASIC.

**Start.** R605 zieht EN_LDO mit 47 kΩ und R606 zieht VR_EN mit 4,7 kΩ nach Masse. R607 verbindet beide Netze. So bleibt GPIO21 bei der Reglerkonfiguration niedrig. Erst nach den Startprüfungen hebt die Firmware den Pegel an. Damit schaltet sie die beiden Hilfsregler ein und gibt den EN-Eingang der Leistungsstufen frei. Der Einschaltbefehl über PMBus folgt später. [TI, Tabelle 7-20](https://www.ti.com/lit/ds/symlink/tps546d24a.pdf#page=50) beschreibt auch Modi, in denen der Regler den EN-Eingang ignoriert. GPIO21 ersetzt deshalb keinen Trennschalter. Vor Arbeiten an der Platine die 12-V-Versorgung und USB trennen.

**ASIC.** Die Bezeichnung V12 meint hier **1,2 V**. VIN12 meint 12 V. U19 speist V12 und U20 die 0,8-V-Schiene V08. U24 übersetzt die UART- und Reset-Pegel. U23 ist ein 1,2-V-Oszillator mit 25 MHz. An U21 liegen Pin 14 an V08 und Pin 15 an V12. Die Pins 16 und 17 sind lokal abgeblockt.

**Lüfter und Temperatur.** M2 liegt auf FAN2. M1 und M3 verwenden PWM1 gemeinsam, M3 hat keinen angeschlossenen Tacho. Der Lüfter für den ASIC-Kühler gehört an M2, weil die Firmware beim Start dessen Drehzahl prüft. R604 zieht CLK mit 22 kΩ hoch, siehe [Microchip EMC2302](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/EMC2301-2-3-5-Data-Sheet-DS20006532A.pdf#page=18). Beim [TMP1075N](https://www.ti.com/lit/ds/symlink/tmp1075.pdf) wählen die Adressanschlüsse 0x48 für U37 und 0x49 für U38. Die beiden Sensoren erfassen die lokale Platinentemperatur. J12 hat von links GND, Lücke, DIN, 5 V.

## Herkunft und Lizenz

Die Hardware steht unter [CERN-OHL-S-2.0](../LICENSE). Bei der Weitergabe die [Herkunft der Referenzdesigns](../docs/Quellen.md), diese Beschreibung und die Lizenzen erhalten. Aus Rev. 7 stammen die Grundgeometrien von LQFN40 und L_SLC. Der Durchmesser der durchkontaktierten LQFN40-Pads beträgt hier 0,60 mm. Das U21-Padfeld geht auf Naja Duo zurück. Vias, Flächen, Signalführung, Freihalteflächen, zusätzliche Bauteile und Schaltplan sind eigenständig ausgelegt. Die [OSM-OS-Ergänzung](firmware/GPL-3.0.txt) und [InteractiveHtmlBom](../LICENSES/InteractiveHtmlBom-MIT.txt) haben eigene Lizenzen.
