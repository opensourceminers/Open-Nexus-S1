"""A1, Python >= 3.10, KiCad 10. Run without editing the project."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse, csv, json, os, re, subprocess, xml.etree.ElementTree as ET
from collections import Counter

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--cli", default="kicad-cli", help="Path to kicad-cli")
cli = parser.parse_args().cli

def require(test, error):
    if not test:
        raise SystemExit("FEHLER: " + str(error))

def rows(filename, sep=";"):
    with Path(filename).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.reader(stream, delimiter=sep))[1:]

def run(*args):
    proc = subprocess.run([cli, *map(str, args)], capture_output=True)
    require(proc.returncode == 0, proc.stderr.decode(errors="replace") + proc.stdout.decode(errors="replace"))

def equal_map(expect, actual, label):
    diff = list(expect.items() ^ actual.items())
    require(not diff, (label, len(diff), diff[:8]))

with TemporaryDirectory() as d:
    tmp = Path(d)
    hw = root/"hardware"/"Open-Nexus-S1"
    sch, pcb = hw.with_suffix(".kicad_sch"), hw.with_suffix(".kicad_pcb")
    run("sch", "erc", "--format", "json", "-o", tmp/"erc.json", sch)
    run("pcb", "drc", "--refill-zones", "--schematic-parity", "--format", "json", "-o", tmp/"drc.json", pcb)
    erc, drc = [json.loads((tmp/f).read_text(encoding="utf-8")) for f in ("erc.json", "drc.json")]
    violations = [v for s in erc["sheets"] for v in s["violations"]]
    require(not violations, violations[:4])
    for key in ("violations", "unconnected_items", "schematic_parity"):
        require(not drc[key], (key, drc[key][:5]))
    print("KiCad", drc["kicad_version"], "ERC, DRC, offene Verbindungen, Schaltplanabgleich: 0 Befunde")
    for report in (erc, drc):
        print("Inaktiv:", ", ".join(item["key"] for item in report.get("ignored_checks", [])))
    run("sch", "export", "netlist", "--format", "kicadxml", "-o", tmp/"net.xml", sch)
    xml = ET.parse(tmp/"net.xml")
    nodes = {(x.attrib["ref"], x.attrib["pin"]): "-" if n.attrib["name"].startswith("unconnected-") else n.attrib["name"]
             for n in xml.findall(".//nets/net") for x in n.findall("node")}
    pins = rows(root/"docs/Pinmatrix.csv")
    require(len(pins) == len(nodes), "Pinzahl")
    equal_map({(ref, nr):net for ref,nr,_,net,*_ in pins}, nodes, "Pinmatrix")
    nets = Counter(n for n in nodes.values() if n != "-")
    require(min(nets.values()) >= 2, "Ein-Pin-Netz")
    for name, contacts in {
        "RAW12":"J1.1 F1.1 F2.1", "VIN12":"F1.2 M2.2 U101.21 U102.21", "AUXIN":"F2.2 U5.5",
        "PWM2":"U36.7 M2.4", "TACH2":"U36.8 M2.3", "PWM1":"M1.4 M3.4 U36.5",
        "GND":"J1.2 J10.11 J11.1 M2.1 U21.32 U37.4 U102.2",
        "CORE":"U21.31 R340.1", "VR_EN":"U101.27 U102.27 R606.1 R607.1",
        "MOD_5V":"J10.12 D3.1", "3V3":"U26.5 U38.4", "EN_LDO":"J11.7 U19.3 U20.3 R605.1 R607.2",
        "SCL":"J11.3 U37.1 U38.1 U101.3 U36.2", "SDA":"J11.4 U37.6 U38.6 U101.2 U36.1",
        "CLK25":"U23.3 U21.8", "V08":"U20.5 U21.14", "TX12":"U24.4 U21.6", "RX12":"U24.5 U21.7",
        "LAN_CS":"J10.5 U2.32", "LAN_IRQ":"J10.3 U2.36", "SPI_SCK":"J10.7 U2.33",
        "SPI_MISO":"J10.8 U2.34", "SPI_MOSI":"J10.6 U2.35", "ASIC_RST":"J10.2 U24.14",
        "UART_RX":"J11.5 U24.12", "UART_TX":"J11.6 U24.13", "V12":"U19.5 U21.15",
        "V12B":"U21.16", "V08B":"U21.17", "-":"J10.1 J11.12 M3.3"}.items():
        for contact in contacts.split():
            require(nodes.get(tuple(contact.split("."))) == name, f"{contact} -> {name}")
    print(len(nodes), "logische Pins,", len(nets), "benannte Netze,", len(nodes)-sum(nets.values()), "bewusste NC")
    parts = rows(root/"bom/BOM.csv")
    bom = {r[0]:r for r in parts}
    require(len(bom) == len(parts) and set(bom) == {x[0] for x in nodes}, "BOM vs Netzliste")
    groups = rows(root/"bom/Stueckliste-A1.csv")
    found = []
    for num,refs,_,_,mpn,fp,_ in groups:
        batch = refs.split(", ")
        require(int(num) == len(batch), "Menge " + refs)
        for ref in batch:
            require(bom[ref][3:5] == [mpn,fp], "MPN/Footprint " + ref)
        found.extend(batch)
    require(Counter(found) == Counter(bom.keys()), "Referenzen der Sammel-BOM")
    run("pcb","export","pos","--format","csv","--units","mm","--side","both","-o",tmp/"pos.csv",pcb)
    pos = rows(tmp/"pos.csv", ",")
    require(sorted(pos) == sorted(rows(root/"bom/Positionen-KiCad.csv", ",")), "PCB vs Positionsdatei")
    require(Counter(r[0] for r in pos) == Counter(bom.keys()), "Fehlende oder doppelte Positionen")
    for ref, value, fp, x, y, angle, side in pos:
        r = bom[ref]
        require(fp == r[4] and value == r[2] and side == {"F":"top","B":"bottom"}[r[6]], "Bauteil " + ref)
        require(abs(float(x)-100-float(r[7])) < .001 and abs(float(y)+20+float(r[8])) < .001, "Position " + ref)
        require((float(angle)-float(r[9]))%360 == 0, "Winkel " + ref)
        require((root/"hardware/OpenNexusS1.pretty"/(fp+".kicad_mod")).is_file(), "Bibliothek " + fp)
    print(len(parts),"Positionen,", len(groups),"Gruppen,",len(set(r[4] for r in parts)),"Gehäuse")
    cam = root/"CAM"
    job = json.loads((cam/"Open-Nexus-S1-job.gbrjob").read_text(encoding="utf-8"))
    require(job["GeneralSpecs"]["LayerNumber"] == 6 and job["GeneralSpecs"]["BoardThickness"] == 1.6,"Stack")
    files = {f.name for f in cam.glob("*.gbr")}
    require(files == {f["Path"] for f in job["FilesAttributes"]} and len(files)==13, "Gerberliste")
    # Compare against a fresh export. Ignore timestamp attributes only.
    testcam = tmp/"cam"
    testcam.mkdir()
    out = str(testcam) + os.sep
    layers = "F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts"
    run("pcb","export","gerbers","--no-protel-ext","--layers",layers,"-o",out,pcb)
    run("pcb","export","drill","--format","excellon","--excellon-units","mm","--excellon-separate-th","-o",out,pcb)
    def clean(filename):
        return [s for s in filename.read_text(encoding="utf-8").splitlines() if not
                ("CreationDate" in s or s.startswith(("; DRILL file", "G04 Created by")))]
    for name in sorted(files | {"Open-Nexus-S1-PTH.drl", "Open-Nexus-S1-NPTH.drl"}):
        data = clean(cam/name)
        require(data and data[-1] == ("M30" if name.endswith(".drl") else "M02*"), name)
        require(data == clean(testcam/name), "CAM unterscheidet sich, Exportversion 10.0.9 prüfen: " + name)
    print("13 Gerber und 2 Bohrdateien mit frischem Export verglichen")
    data = pcb.read_text(encoding="utf-8")
    print("Segmente / Vias", *(len(re.findall(r"^\s*\("+kind+r"\s", data, re.M)) for kind in ("segment","via")))
    print("Dateiprüfung bestanden.")
