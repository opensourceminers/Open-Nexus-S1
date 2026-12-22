# OSM-OS für A1.1

Der [OSM-OS-Patch](Open-Nexus-S1-A1.patch) ergänzt das Geräteprofil **Open Nexus S1 A1.1**. Die Build-Option OPEN_S1_A1 und die Boardauswahl NEXUSS1_1 bleiben für die Kompatibilität zum Upstream erhalten. Die Anzeige verwendet den Namen **Open Nexus S1**.

Zur Fehlersuche gibt es zusätzlich die [USB-Diagnose](Diagnose/README.md). Die Betriebsfirmware schaltet die Kernversorgung ein. Kühler und Lüfter müssen deshalb vor dem ersten Start montiert sein. Die [Inbetriebnahme](../tests/Pruefbericht.md#inbetriebnahme) ist im Prüfbericht beschrieben.

[Dateien, Partitionsgrenzen und SHA-256](Builds.csv)

## Umfang des Patches

- Die CMake-Option OPEN_S1_A1 ist standardmäßig aus. Eingeschaltet setzt sie BOARD=NEXUSS1_1 voraus. Der Patch ergänzt die Initialisierung im gemeinsamen Rev7-Treiber nur unter dieser Option.
- Im A1.1-Modus ist der Gerätename Open Nexus S1 A1.1. GPIO21 liegt über R607 am Reglereingang und zugleich an U19/U20. Vor dem Anheben des Pegels prüft die Software den Lüfter M2 nach einer Anlaufzeit von zwei Sekunden, beide lokalen Temperaturwerte auf positive Rückmeldung und den Regler. Der Lüftertreiber fängt einen Tacho-Rohwert von null vor der Division ab. Diese Prüfung läuft einmal beim Start.
- Beim Probelauf und der Initialisierung muss genau ein ASIC antworten. Eine fehlende oder mehrfache Antwort verwirft den Start. Das Programm fordert Reset an, setzt GPIO21 niedrig und versucht den Regler abzuschalten. Der Treiber vergleicht nach Befehlen zum Ein- und Ausschalten auch das Register OPERATION. Vor erfolgreicher Reglerinitialisierung kann die Abschaltfunktion ohne Buskommando zurückkehren.
- U37 am ASIC bleibt auf 0x48. Für die Reglertemperatur liest A1 U38 auf 0x49. M2 entspricht FAN2 und damit Kanal 0 in der [EMC2302-Ansteuerung](https://github.com/opensourceminers/OSM-OS-Nerdaxe/blob/9fc3b262e0b23d5cedb5c9cecd1bb29c6681c6ef/main/boards/drivers/EMC2302.cpp). M3 hat keinen eigenen Messwert. GPIO16 führt das optionale ARGB-Signal.
- Der Startcode prüft Blocklänge und TPS546D24A-Kennung 54 49 54 6D 24 41, fordert OPERATION OFF an, setzt ON_OFF_CONFIG auf 0x1F und liest den Zustand zurück. Die Freigabe erfordert einen aktiven EN-Eingang und das Buskommando. Siehe [TI, Tabelle 7-20](https://www.ti.com/lit/ds/symlink/tps546d24a.pdf#page=50).
- Der Treiber erwartet VOUT_MODE 0x97, Skalierung 0,25 und die Grenzen 0,90 und 1,30 V im Format des Treibers. Er vergleicht die fünf Kompensationsbytes und vor dem Einschaltbefehl den Sollwert. Bei einer Abweichung bleibt der Start gesperrt. [TI zu VOUT_MODE und VOUT_COMMAND](https://www.ti.com/lit/ds/symlink/tps546d24a.pdf#page=65) und [VOUT_MIN](https://www.ti.com/lit/ds/symlink/tps546d24a.pdf#page=75).
- Ein negativer Exponent für SLINEAR11 wird vor dem Linksschieben als vorzeichenloses Fünfbitfeld kodiert. A1 initialisiert außerdem den Wortlesepuffer und prüft die Speicherzuweisung beim Blocklesen. Der Test mit aktivierten Laufzeitprüfungen lief nach der Korrektur durch.

Die Stromschwellen 80 und 90 A sowie Takt und Spannung stammen aus dem [OSM-Profil](https://github.com/opensourceminers/OSM-OS-Nerdaxe/blob/9fc3b262e0b23d5cedb5c9cecd1bb29c6681c6ef/main/boards/nexuss1_1.cpp). Das Abschalten im Fehlerfall läuft über PMBus und GPIO21. Es ersetzt keine Sicherung und keinen Trennschalter.

## Reproduzierbare Tests

Die Befehle beginnen im Stamm des ausgepackten Projekts. Sie benötigen Python ab 3.10, Git und einen C++17-Compiler. Das erste Skript lädt den [festen Quellstand](https://github.com/opensourceminers/OSM-OS-Nerdaxe/tree/9fc3b262e0b23d5cedb5c9cecd1bb29c6681c6ef) einschließlich Untermodulen. Der Treibertest patcht sieben Dateien in einem temporären Verzeichnis und verwendet einen simulierten I²C-Bus im Arbeitsspeicher. Er öffnet keine Geräteschnittstelle.

~~~sh
python firmware/quelle.py --dest build/osm-a1
python A1/firmware/test_control.py c++
python A1/firmware/test_driver.py build/osm-a1 c++
python A1/firmware/test_start.py build/osm-a1 c++
~~~

Für einen eigenen Build in einer vorbereiteten ESP-IDF-5.3.6-Umgebung gelten zusätzlich die [Upstream-Voraussetzungen](https://github.com/opensourceminers/OSM-OS-Nerdaxe/blob/9fc3b262e0b23d5cedb5c9cecd1bb29c6681c6ef/.github/workflows/build.yml). Beispiel für eine POSIX-Shell nach den Tests.

~~~sh
cd build/osm-a1
git apply --check ../../A1/firmware/Open-Nexus-S1-A1.patch
git apply ../../A1/firmware/Open-Nexus-S1-A1.patch
cp ../../A1/firmware/dependencies.lock .
export BOARD=NEXUSS1_1
(cd main/http_server/axe-os && npm ci --no-fund --no-audit && npm run build)
cp sdkconfig.defaults sdkconfig.a11
printf '\nCONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y\nCONFIG_ESP_CONSOLE_SECONDARY_NONE=y\n' >> sdkconfig.a11
idf.py -B rev11 "-DSDKCONFIG=$PWD/sdkconfig.a11" -DOPEN_S1_A1=ON -DBUILD_WEB=OFF -DIDF_TARGET=esp32s3 build
python tools/test_ca_bundle.py --build-dir rev11
cd ../..
(cd A1/firmware/Diagnose && idf.py -B build -DIDF_TARGET=esp32s3 build)
python A1/firmware/check_build.py build/osm-a1/rev11 A1/firmware/Diagnose/build
~~~

## Build und Testumfang

- Gebaut mit ESP-IDF 5.3.6, Xtensa GCC 13.2.0 (esp-13.2.0_20250707), Python 3.11.15, CMake 3.30.2, Ninja 1.12.1, Node 24.16.0 und npm 11.13.0. Der Web-Build erfolgt vor ESP-IDF. BUILD_WEB=OFF übernimmt anschließend die erstellte Weboberfläche in www.bin. Der [Komponentenstand](dependencies.lock) enthält mDNS 1.16.1 und LVGL 8.3.11. Die USB-Konsole hält GPIO43/44 für I²C frei.
- Der lokale Versionsstring lautet v1.1.3.8-osm-dirty durch den angewendeten Patch. Das entpackte IDF-Release meldet v5.3.6-dirty. Die Bytefolge eines erneuten Builds kann beispielsweise durch Zeitstempel abweichen.
- Der mitgelieferte Upstream-Test akzeptierte die Positivkontrolle, fand 118 vertrauenswürdige Wurzeln, verwarf alle zwölf Negativfälle und bestätigte die Einbettung des 54.752 Byte großen Zertifikatsspeichers. Für Windows vergleicht der Patch den relativen Dateinamen mit POSIX-Trennzeichen. Der Test benötigt OpenSSL 3.
- [check_build.py](check_build.py) prüft Zielchip, USB-Konsole, A1-Kompilieroptionen, Profilkennungen, Partitionsgrenzen, Image-Prüfsummen und die eingebetteten Daten. Es liest zwei ESP-IDF-Ausgabeverzeichnisse. Die [Ergebnisse](Builds.csv) dokumentieren die hier gebauten Dateien. OSM-OS benötigt 3.452.096 Byte im 4-MiB-Slot. Die separate Diagnose benötigt 216.368 Byte im 1-MiB-Slot.
- [test_control.py](test_control.py) prüft die Freigabelogik. [test_driver.py](test_driver.py) führt den gepatchten Reglercode mit einem simulierten Bus aus. [test_start.py](test_start.py) übersetzt die Startmethoden und den Tacho-Lesecode mit simulierten Peripheriegeräten. Der Normalfall und 17 Fehlerfälle wurden geprüft. Die Tests laufen am PC gegen simulierte Peripherie.

Der Firmware-Patch, die Firmwaretests und das Diagnoseprojekt stehen unter [GPL-3.0](GPL-3.0.txt). Der ursprüngliche Quellcode und seine Autoren sind im verlinkten OSM-OS-Projekt dokumentiert. Änderungen für Open Nexus S1 vom 21. und 22.12.2026.
