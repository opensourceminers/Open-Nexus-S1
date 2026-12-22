# Open Nexus S1

![Open Nexus S1 · Hardware A1.1 von Open Source Miners](docs/Open-Nexus-S1.svg)

**Open Nexus S1** ist ein Bitcoin-Miner mit einem BM1373CC, Ethernet und einem abnehmbaren ESP32-S3-Display. Auf der 90 × 165 mm großen Platine sitzen zwei Leistungsstufen für den ASIC. Die Steuerung hat einen eigenen Versorgungszweig. Sensoren und Netzwerk laufen dadurch auch bei gesperrter Kernversorgung.

**[Schaltplan](A1/docs/Schaltplan-A1.pdf) · [Layout](A1/docs/Lageplan-A1.svg) · [KiCad](A1/hardware/Open-Nexus-S1.kicad_pro) · [Stückliste](A1/bom/Stueckliste-A1.csv) · [OSM-OS](A1/firmware/README.md)**

## Hardware A1.1

| Baugruppe | Ausführung |
|---|---|
| ASIC | 1 × BM1373CC, externer 25-MHz-Takt |
| Steuerung | LILYGO T-Display-S3 ohne Touch, USB rechts |
| Netzwerk | WIZnet W5500 mit RJ45 |
| Stromversorgung | 12 V DC über XT30, zwei TPS546D24A für die Kernspannung |
| Absicherung | Halter für eine MINI-Flachsicherung bis 20 A, eigene 2-A-Sicherung für die Steuerung |
| Lüfter | EMC2302, drei Anschlüsse auf zwei Kanälen. M2 liefert die Drehzahl für den Starttest |
| Temperatur | Zwei TMP1075N am ASIC und an den Leistungsstufen |
| Leiterplatte | 90 × 165 × 1,6 mm, sechs Kupferlagen |

## Projektdateien

| Bereich | Dateien |
|---|---|
| Elektronik | [Systembeschreibung](A1/README.md) · [Schaltplanquellen](A1/hardware/Open-Nexus-S1.kicad_sch) · [PCB](A1/hardware/Open-Nexus-S1.kicad_pcb) · [Pinmatrix](A1/docs/Pinmatrix.csv) |
| Mechanik | [3D-Modell mit Bauteilen](A1/mechanik/Bauraum-A1.1.step) · [DXF](A1/mechanik/Kontur-A1.dxf) · [Einbaumaße](A1/mechanik/README.md) |
| Bestückung | [Bauteilplan für den Browser](A1/bom/Bauteilplan-A1.html) · [160 Einzelpositionen](A1/bom/BOM.csv) · [Systemteile](A1/bom/Systemteile.csv) |
| Fertigungsdaten | [CAM und Lagenaufbau](A1/CAM/README.md) · [Positionsdaten](A1/bom/Positionen-KiCad.csv) · [IPC-D-356-Netzliste](A1/docs/Open-Nexus-S1.ipc) |
| Software | [OSM-OS und Build-Anleitung](A1/firmware/README.md) · [USB-Diagnose](A1/firmware/Diagnose/README.md) · [Build-Prüfsummen](A1/firmware/Builds.csv) |
| Qualität | [Prüfbericht](A1/tests/Pruefbericht.md) · [Kupfermodell](A1/tests/Kupfermodell.md) |

Für KiCad 10 das gesamte Verzeichnis herunterladen und **A1/hardware/Open-Nexus-S1.kicad_pro** öffnen. Der interaktive Bauteilplan lässt sich nach dem Entpacken lokal im Browser öffnen.

## Lizenz

Open Source Miners · [Hardware unter CERN-OHL-S-2.0](LICENSE) · [Firmware-Erweiterungen unter GPL-3.0](A1/firmware/GPL-3.0.txt) · [Quellen und Mitwirkende](docs/Quellen.md)
