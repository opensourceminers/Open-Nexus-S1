"""Verify local ESP-IDF artifacts for Open Nexus S1 A1.1. No serial or network I/O."""
import argparse, csv, hashlib, json, struct
from pathlib import Path

def need(ok,msg):
    if not ok:
        raise SystemExit(msg)
def get(p):
    return json.loads(p.read_bytes())
def sha(b):
    return hashlib.sha256(b).hexdigest()
def image(b):
    need(b[0]==0xe9 and int.from_bytes(b[12:14],"little")==9,"Not ESP32-S3")
    need(b[23]==1 and hashlib.sha256(b[:-32]).digest()==b[-32:],"Image digest")
    cursor=24
    check=0xef
    for _ in range(b[1]):
        length=int.from_bytes(b[cursor+4:cursor+8],"little")
        cursor+=8
        for v in b[cursor:cursor+length]:
            check^=v
        cursor+=length
    need((cursor//16+1)*16==len(b)-32 and check==b[-33],"Segment checksum")

def verify(root,diag):
    meta=get(root/"project_description.json")
    s=get(root/"config/sdkconfig.json")
    args=get(root/"flasher_args.json")
    need(meta["target"]=="esp32s3" and s["ESPTOOLPY_FLASHSIZE_16MB"] and
         s["ESP_CONSOLE_USB_SERIAL_JTAG"] and not s.get("ESP_CONSOLE_UART_DEFAULT"),"Config")
    app="open_nexus_s1_diag.bin" if diag else "esp-miner.bin"
    expected={0:"bootloader/bootloader.bin",0x8000:"partition_table/partition-table.bin",0x10000:app}
    if not diag:
        expected.update({0x410000:"www.bin",0xf10000:"ota_data_initial.bin"})
    need({int(k,16):v for k,v in args["flash_files"].items()}==expected,"Flash layout")
    parts=(root/expected[0x8000]).read_bytes()
    bounds={}
    last=0x9000
    for i in range(0,len(parts),32):
        magic,typ,sub,addr,size,label,flags=struct.unpack_from("<HBBII16sI",parts,i)
        if magic!=0x50aa:
            break
        need(addr>=last and addr+size<=16777216 and size>0,"Overlapping partitions")
        last=addr+size
        bounds[addr]=(size,label.rstrip(b"\0").decode())
    need(bounds[0x10000][1]=="factory","Factory slot")
    if not diag:
        need(bounds[0x410000]==(3145728,"www") and bounds[0xf10000]==(8192,"otadata"),"Data slots")
        need(all(bounds[x][0]==4194304 for x in (0x10000,0x710000,0xb10000)),"App slots")
    img=(root/app).read_bytes()
    if diag:
        need(b"A1_DIAG" in img and b"OPERATION_ON" not in img,"Diagnostic image")
    else:
        need(s["SPIRAM_MODE_OCT"] and b"Open Nexus S1 A1.1" in img and b"A1: expected one" in img,"Profile")
        cmds=get(root/"compile_commands.json")
        for file in ("boards/nexuss1_1.cpp","boards/nexuss1.cpp","drivers/rev7/TPS546.cpp","drivers/EMC2302.cpp"):
            lines=[a["command"] for a in cmds if a["file"].replace("\\","/").endswith(file)]
            need(len(lines)==1 and "-DNEXUSS1_1 " in lines[0] and "-DOPEN_S1_A1=1" in lines[0],file)
        store=(root/"esp-idf/mbedtls/x509_crt_bundle").read_bytes()
        need(len(store)>0 and store in img,"Missing trust store")
        web=(root/"www.bin").read_bytes()
        need(b"index.html" in web and len(set(web))>128,"Missing web image")
    records=[]
    profile="Diagnose" if diag else "OSM-A1.1"
    for off,name in sorted(expected.items()):
        blob=(root/name).read_bytes()
        limit={0:32768,0x8000:4096}.get(off) or bounds[off][0]
        need(0<len(blob)<=limit,name+" size")
        if off in (0,0x10000):
            image(blob)
        records.append([profile,name,hex(off),len(blob),limit,sha(blob)])
    print(profile,len(records),"files OK,",len(img),"app bytes,",bounds[0x10000][0]-len(img),"free")
    return records

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("osm",type=Path)
    cli.add_argument("diagnose",type=Path)
    cli.add_argument("--csv",type=Path)
    args=cli.parse_args()
    rows=verify(args.osm,False)+verify(args.diagnose,True)
    if args.csv:
        with args.csv.open("w",encoding="utf-8-sig",newline="") as out:
            w=csv.writer(out,delimiter=";",lineterminator="\n")
            w.writerow(["Profil","Datei","Offset","Bytes","Platz in Bytes","SHA256"])
            w.writerows(rows)
