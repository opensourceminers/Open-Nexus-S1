"""A1.1 host tests. Compile the actual patched board startup against injected peripherals."""
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile

root=Path(sys.argv[1]).resolve()
rev="9fc3b262e0b23d5cedb5c9cecd1bb29c6681c6ef"
patch=Path(__file__).with_name("Open-Nexus-S1-A1.patch").resolve()
def git(*args):
    return sp.check_output(["git","-C",str(root),*args])
if git("rev-parse","HEAD").decode().strip()!=rev:
    raise SystemExit("OSM-OS revision mismatch")
def method(data,name):
    return re.search(r"^(?:bool|void|int|esp_err_t) "+re.escape(name)+r"\(.*?^\}",data,re.M|re.S)[0]

mock=r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <algorithm>
#define ESP_LOGE(...) ((void)0)
#define ESP_LOGW(...) ((void)0)
#define ESP_LOGI(...) ((void)0)
#define NEXUS_LDO_EN_PIN 21
#define NEXUS_ASIC_RST_PIN 1
#define NEXUS_PROBE_VOLTAGE 1.2f
#define SERIAL_set_baud(x) ((void)(x))
#define SERIAL_clear_buffer() ((void)0)
#define vTaskDelay(x) ((void)0)
#define CHECK(x) do { if(!(x)) {printf("FAIL %d, case %d: %s\n",__LINE__,fault,#x);exit(1);} } while(0)
typedef int esp_err_t;
enum {ESP_OK=0,ESP_FAIL=-1,EMC2302_ADDR=46,EMC2302_FAN2=64,EMC2302_FAN1=48,
      EMC2302_OFS_TACH_READING_MSB=14,EMC2302_OFS_TACH_READING_LSB=15};
static int fault=0, writes, reads, rising;
static bool en, resetHigh, programmed, output;
static int gpio_set_level(int pin,int value) {
    if(pin==1) {resetHigh=value;return ESP_OK;}
    CHECK(pin==21);
    if(value) {
        CHECK(programmed && !output && !resetHigh);
        if(fault==8) return ESP_FAIL;
        ++rising;
    }
    en=value;
    return ESP_OK;
}
static int EMC2302_set_fan_speed(int ch,float v){CHECK(ch==0 && v==1.f);return fault==1?ESP_FAIL:ESP_OK;}
static int i2c_master_register_read(int addr,int reg,uint8_t *dst,int n) {
    CHECK(addr==46 && (reg==78 || reg==79) && n==1);
    ++reads;
    if((reg==78 && fault==2)||(reg==79 && fault==3))return ESP_FAIL;
    *dst=fault==4?0:fault==5?255:reg==78?46:120;
    return ESP_OK;
}
static float TMP1075_read_temperature(int k){return fault==6+k?0.f:28.f;}
struct Driver {
    bool init(int,int,int){
        CHECK(!en && !resetHigh && reads==2);
        return programmed=fault!=9;
    }
    bool disable_vout(){output=false;return !(fault==10 && writes==1);}
    bool set_vout(float v) {
        CHECK(en && programmed && v>=.90f && v<=1.30f);
        ++writes;
        return output=(fault!=10+writes);
    }
};
struct Chips {
    int probeChipCount(int n){CHECK(n==1 && output && resetHigh);return fault==14?0:fault==15?2:1;}
    int init(int,int,int,int){CHECK(output && resetHigh);return fault==16?0:fault==17?2:1;}
    int setMaxBaud(){return 1000000;}
};
struct NexusS1 {
    bool m_wrongBoard=false,m_isInitialized=false,m_isBuckInitialized=false;
    int m_initVoltageMillis=1225,m_asicVoltageMillis=1225,m_chipsDetected=0,m_asicCount=1;
    int m_numPhases=2,m_imax=80,m_ifault=90,m_asicFrequency=875,m_asicMaxDifficulty=2048,m_vrFrequency=0;
    Driver driver; Driver *m_tps=&driver;
    Chips chips; Chips *m_asics=&chips;
    bool validateVoltage(float v){return !v || (v>=.9f && v<=1.3f);}
    bool initAsics(); int chipsAnsweringAtProbeVoltage();
    virtual bool checkBoardVariant()=0;
    bool setVoltage(float); void setAsicReset(bool); void LDO_disable();
};
struct NexusS1_1: NexusS1 { bool checkBoardVariant() override; };
"""
cases=r"""
int main() {
    for(fault=0;fault<=17;++fault) {
        en=resetHigh=programmed=output=false;
        writes=reads=rising=0;
        NexusS1_1 b;
        bool ok=b.initAsics();
        if(!fault) {
            CHECK(ok && b.m_isInitialized && en && output && resetHigh && writes==3 && rising==1);
        } else {
            CHECK(!ok && !en && !resetHigh && !b.m_isInitialized && b.m_wrongBoard);
            if(fault<=9)CHECK(!rising && !writes);
            int before=rising;
            CHECK(!b.setVoltage(1.225f) && !b.initAsics() && rising==before);
        }
    }
    puts("OK - A1.1 startup, nominal path and 17 injected faults");
}
"""
with tempfile.TemporaryDirectory(dir=os.environ.get("A1_TEST_DIR")) as folder:
    tmp=Path(folder).resolve()
    files=("main/boards/nexuss1.cpp","main/boards/nexuss1_1.cpp","main/boards/drivers/EMC2302.cpp")
    for f in files:
        (tmp/f).parent.mkdir(exist_ok=True,parents=True)
        (tmp/f).write_bytes(git("show",rev+":"+f))
    sp.run(["git","apply",*["--include="+f for f in files],str(patch)],cwd=tmp,check=True)
    b,s,e=[(tmp/f).read_text(encoding="utf-8") for f in files]
    functions=[method(e,"EMC2302_get_fan_speed"),method(s,"NexusS1_1::checkBoardVariant")]
    for name in ("initAsics","chipsAnsweringAtProbeVoltage","setVoltage","LDO_disable","setAsicReset"):
        functions.append(method(b,"NexusS1::"+name))
    target=tmp/("boot.exe" if os.name=="nt" else "boot")
    (tmp/"boot.cpp").write_text("\n".join([mock,*functions,cases]),encoding="utf-8")
    sp.run([*(sys.argv[2:] or ["c++"]),"-DOPEN_S1_A1=1","-std=c++17",str(tmp/"boot.cpp"),"-o",str(target)],check=True)
    sp.run([str(target)],check=True)
