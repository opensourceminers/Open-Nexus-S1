"""Host test for the exact guard inserted by Open-Nexus-S1-A1.patch. No I/O to a board."""
import os, re, subprocess, sys, tempfile
from pathlib import Path
src=Path(__file__).with_name('Open-Nexus-S1-A1.patch').read_text(encoding="utf-8")
added="\n".join(s[1:] for s in src.splitlines() if s.startswith("+"))
guard=added[added.index("static bool a1ControlReady"):].split("#endif")[0]
value=re.search(r'#define TPS546_INIT_ON_OFF_CONFIG (0x[0-9A-F]+)',added)[1]
assert int(value,16)==31 and 'if (!a1AllowStart() || !a1LimitsOK()' in added and 'TMP1075_read_temperature(1)' in added
mock="""
typedef unsigned char uint8_t;
enum { PMBUS_OPERATION=1, PMBUS_ON_OFF_CONFIG=2, ESP_OK=0, OPERATION_OFF=0 };
static uint8_t regs[3];
static int calls, failAt, corruptAt;
static int smb_write_byte(int reg, uint8_t value) {
    if (++calls==failAt) return -1;
    regs[reg]=value;
    return ESP_OK;
}
static int smb_read_byte(int reg, uint8_t *value) {
    if (++calls==failAt) return -1;
    *value=regs[reg] ^ (calls==corruptAt);
    return ESP_OK;
}
"""
tests="""
int main() {
    if (a1AllowStart()) return 1;
    for(int i=1;i<=4;++i) {
        calls=0; failAt=i;
        if (a1PrepareControl() || a1AllowStart()) return 2;
    }
    failAt=0;
    for(int i=3;i<=4;++i) {
        calls=0; corruptAt=i;
        if (a1PrepareControl() || a1AllowStart()) return 3;
    }
    calls=0; corruptAt=0;
    if (!a1PrepareControl() || regs[1]!=0 || regs[2]!=31 || a1ControlReady) return 4;
    a1ControlReady=true;
    if (!a1AllowStart()) return 5;
    regs[1]=0x80; regs[2]=0x18;
    if (a1AllowStart() || a1ControlReady || regs[1]!=0) return 6;
    regs[2]=31;
    if (a1AllowStart()) return 7;
    a1ControlReady=true; failAt=calls+1;
    if (a1AllowStart() || a1ControlReady) return 8;
    return 0;
}
"""
with tempfile.TemporaryDirectory(dir=os.environ.get('A1_TEST_DIR')) as tmp:
    f=Path(tmp)/'control.cpp'
    target=Path(tmp)/('ctrl.exe' if os.name=='nt' else 'ctrl')
    f.write_text(mock+'\n#define TPS546_INIT_ON_OFF_CONFIG '+value+'\n'+guard+'\n'+tests,encoding='utf-8')
    subprocess.run([*(sys.argv[1:] or ['c++']),'-std=c++17',str(f),'-o',str(target)],check=True)
    subprocess.run([str(target.resolve())],check=True)
print('OK - A1 control guard, simulated PMBus, host only')
