# Open Nexus S1 · Herkunft und Lizenzen

Open Source Miners · Hardware A1.1 · [CERN-OHL-S-2.0](../LICENSE)

Open Nexus S1 ist eine eigenständige Trägerplatine nach dem Vorbild des Nexus Miner S1-1 v1.1. Gerätefotos, Abmessungen und OSM-OS-Protokolle dienten als Referenz. Die Innenlagen, die Leiterbahnführung und die Schaltpläne wurden für diese Hardware ausgearbeitet. Der Durchmesser der durchkontaktierten LQFN40-Pads beträgt 0,60 mm.

- **Q7** · [NerdQAxe++ Rev. 7, benjamin-wilson/qaxe](https://github.com/benjamin-wilson/qaxe/tree/ec925d5f1e137ed8518ab215bc977450eb104147/nerdqaxe%2B%2B/nerdqaxe%2B%2B), auf Basis von [shufps/qaxe](https://github.com/shufps/qaxe) und den Beiträgen der jeweiligen Autoren. [Lizenz](https://github.com/benjamin-wilson/qaxe/blob/ec925d5f1e137ed8518ab215bc977450eb104147/LICENSE) CERN-OHL-S-2.0. Aus der KiCad-Datei ergeben sich 89 × 165 mm und runde Löcher bei X = 4 und 85 mm sowie Y = 4, 54 und 161 mm. Die Differenzen erklären die beiden Abstände 81 und 50 mm. Die Steckleisten, die Layerliste, das zweiphasige Reglerkonzept und die Hilfsversorgung dienen als Referenz. Paddefinitionen aus bitaxe.pretty/LQFN40-CLIP und SLC1175-271MEC_COC in OpenNexusS1.pretty/LQFN40 und L_SLC übernommen, IDs entfernt, Beschriftungen und Umrisse neu gezeichnet. Bestückt ist SLC1175-151 mit 150 nH.

- **ND** · [Bitaxe Naja Duo, bitaxeorg und Mitwirkende](https://github.com/bitaxeorg/naja-duo/tree/103d35aba3c8b9944f78cf8c7154df54dc2ceaa9), [Lizenz](https://github.com/bitaxeorg/naja-duo/blob/103d35aba3c8b9944f78cf8c7154df54dc2ceaa9/LICENSE) CERN-OHL-S-2.0. Das Projekt nennt BM1373. Die Bibliotheksdatei heißt [BM1340.kicad_mod](https://github.com/bitaxeorg/naja-duo/blob/103d35aba3c8b9944f78cf8c7154df54dc2ceaa9/bitaxe.pretty/BM1340.kicad_mod). Aus dieser Vorlage stammen die seitlichen Pads und das SMD-Feld von BM1373_A0. Umriss und Beschriftung wurden neu gezeichnet. Open Nexus S1 verwendet einen einzelnen ASIC. Die Doppelchip-Schaltung dient zum Vergleich von Pegelanpassung und LDOs.

- **Weitere Vergleiche** · [BitMaker-hub/NerdQaxe](https://github.com/BitMaker-hub/NerdQaxe) war der Ausgangshinweis. Für die Maße wurde die konkret verlinkte Rev. 7 verwendet. [NerdAxe Gaia](https://github.com/BitMaker-hub/NerdAxe/tree/3fe000c11dbfa1c48797d55d4b8cdd4344b1d06a) diente als funktionaler Vergleich für einen einzelnen ASIC und die Abblockung an dessen Pins 16 und 17. Daraus wurden keine CAD-Dateien übernommen.

## Software

Für die Firmware-Erweiterungen und die Diagnose gilt die [GPL-3.0](../A1/firmware/GPL-3.0.txt). Der [interaktive Bestückungsplan](../A1/bom/Bauteilplan-A1.html) verwendet InteractiveHtmlBom unter der [MIT-Lizenz](../LICENSES/InteractiveHtmlBom-MIT.txt).

## Technische Quellen

- [BM1373-Zeichnungen von Bitfortun BS-1](https://github.com/liaojinguu/bitfortun-BS-1/tree/d98f1c2bc836b0d5e0146e6e842bc1b5660ecae7/BM1373%20Specifications)
- [NerdQAxe++ Rev. 7, benjamin-wilson/qaxe](https://github.com/benjamin-wilson/qaxe/tree/ec925d5f1e137ed8518ab215bc977450eb104147/nerdqaxe%2B%2B/nerdqaxe%2B%2B)
- [shufps/qaxe](https://github.com/shufps/qaxe)
- [Bitaxe Naja Duo, bitaxeorg und Mitwirkende](https://github.com/bitaxeorg/naja-duo/tree/103d35aba3c8b9944f78cf8c7154df54dc2ceaa9)
- [BM1340.kicad_mod](https://github.com/bitaxeorg/naja-duo/blob/103d35aba3c8b9944f78cf8c7154df54dc2ceaa9/bitaxe.pretty/BM1340.kicad_mod)
- [BitMaker-hub/NerdQaxe](https://github.com/BitMaker-hub/NerdQaxe)
- [NerdAxe Gaia](https://github.com/BitMaker-hub/NerdAxe/tree/3fe000c11dbfa1c48797d55d4b8cdd4344b1d06a)
- [OSM-OS für S1-1](https://github.com/opensourceminers/OSM-OS-Nerdaxe/blob/9fc3b262e0b23d5cedb5c9cecd1bb29c6681c6ef/main/boards/nexuss1_1.cpp)
- [gemeinsame GPIO-Definitionen](https://github.com/opensourceminers/OSM-OS-Nerdaxe/blob/9fc3b262e0b23d5cedb5c9cecd1bb29c6681c6ef/main/boards/nexuss1.cpp)
- [LILYGO T-Display-S3, Abschnitt GPIO pin header](https://github.com/Xinyuan-LilyGO/T-Display-S3/blob/39f2468b4c49f47cde5cfdf060696c8564103a01/schematic/T_Display_S3.pdf)
- [W5500 Datenblatt](https://docs.wiznet.io/img/products/w5500/w5500_ds_v109e.pdf)
- [Referenzschaltung](https://docs.wiznet.io/img/products/w5500/w5500_sch_v110_use_mag_.pdf)
- [HanRun HR913550A, Blatt 1 und 3](https://datasheet.lcsc.com/datasheet/pdf/63ae3a7254e1457b9040e00d3e298a74.pdf?productCode=C163507)
- [Espressif ESP32-S3-WROOM-1, Abb. 3-1](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)
- [Diodes AP3211, Datenblatt bei Mouser](https://www.mouser.com/datasheet/2/115/AP3211-271560.pdf)
- [SN74AVC4T774](https://www.ti.com/lit/ds/symlink/sn74avc4t774.pdf)
- [SN74AXC4T774](https://www.ti.com/lit/ds/symlink/sn74axc4t774.pdf)
- [Littelfuse SMBJ-Serie](https://www.littelfuse.com/assetdocs/tvs-diodes-smbj-series-datasheet?assetguid=ba555e99-a12d-4f72-a0b6-86b06c67171e)
- [Rectron 2N7002](https://www.rectron.com/public/product_datasheets/2n7002.pdf)
- [Microchip EMC2302, Tabelle 3-1 und Abschnitt 7.2](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/EMC2301-2-3-5-Data-Sheet-DS20006532A.pdf)
- [DigLucky, Ersatzmodule](https://diglucky.com/parts-accessories/)
- [TPS546D24A](https://www.ti.com/lit/ds/symlink/tps546d24a.pdf)
- [TPS546D24S](https://www.ti.com/lit/ds/symlink/tps546d24s.pdf)
- [TLV773](https://www.ti.com/lit/ds/symlink/tlv773.pdf)
- [TMP1075N, Tabelle 5-1](https://www.ti.com/lit/ds/symlink/tmp1075.pdf)
- [EMC2302, Tabelle 1.1](https://www.mouser.com/datasheet/2/268/2302-468136.pdf)
- [Fluke, Hinweise zur Widerstandsmessung](https://media.fluke.com/a2b5d6f0-7ff2-4ff3-bed9-b10800c0e897_original%20file.pdf)
- [GPL-3.0-Lizenz](https://github.com/opensourceminers/OSM-OS-Nerdaxe/blob/9fc3b262e0b23d5cedb5c9cecd1bb29c6681c6ef/LICENSE)
- [InteractiveHtmlBom](https://github.com/openscopeproject/InteractiveHtmlBom)
