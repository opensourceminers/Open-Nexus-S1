"""Build the patched Rev7 driver from a clean pinned checkout against an in-memory bus. No device I/O."""
import os, re, subprocess as sp, sys, tempfile
from pathlib import Path
src = Path(sys.argv[1]).resolve()
rev = "9fc3b262e0b23d5cedb5c9cecd1bb29c6681c6ef"
patch = Path(__file__).with_name("Open-Nexus-S1-A1.patch").resolve()
def git(*args):
    return sp.check_output(["git", "-C", str(src), *args])
if git("rev-parse","HEAD").decode().strip() != rev:
    raise SystemExit("OSM-OS revision mismatch")
path = "main/boards/drivers/"
fake = r"""
#pragma once
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define I2C_MASTER_READ 1
#define I2C_MASTER_WRITE 0
#define I2C_MASTER_NUM 0
#define pdMS_TO_TICKS(x) x
#define ESP_LOGE(...) ((void)0)
#define ESP_LOGW(...) ((void)0)
#define ESP_LOGI(...) ((void)0)
#define ESP_LOGD(...) ((void)0)
typedef int esp_err_t;
typedef int i2c_ack_type_t;
enum {ESP_OK=0,ESP_FAIL=-1};
struct Cmd { uint8_t bytes[64]; int count,reads; uint8_t *targets[4]; };
typedef Cmd* i2c_cmd_handle_t;
static Cmd cmd;
static int nackRead=-1, nackWrite=-1, wrongRead=-1, badLength=-1, starts=0;
static uint8_t reg[256][32];
static Cmd* i2c_cmd_link_create() { memset(&cmd,0,sizeof(cmd)); return &cmd; }
static void i2c_cmd_link_delete(Cmd*) {}
static void i2c_master_start(Cmd*) {}
static void i2c_master_stop(Cmd*) {}
static void i2c_master_write_byte(Cmd *c,uint8_t v,int){ c->bytes[c->count++]=v; }
static void i2c_master_read_byte(Cmd *c,uint8_t *v,int){ c->targets[c->reads++]=v; }
static void i2c_master_read(Cmd *c,uint8_t *v,int n,int f){ for(int i=0;i<n;++i)i2c_master_read_byte(c,v+i,f); }
static int i2c_master_cmd_begin(int,Cmd *c,int){
    if(c->count<2 || c->bytes[0]!=0x48) return ESP_FAIL;
    int a=c->bytes[1];
    if(c->reads) {
        if(a==nackRead || c->bytes[2]!=0x49) return ESP_FAIL;
        for(int i=0;i<c->reads;++i) *c->targets[i]=reg[a][i]^((a==wrongRead)&&(i==0));
    } else {
        if(a==nackWrite) return ESP_FAIL;
        if(a==1 && c->bytes[2]==128) ++starts;
        if(c->count>2)memcpy(reg[a],c->bytes+2,c->count-2);
    }
    return ESP_OK;
}
static int i2c_master_register_read(int addr,int a,uint8_t *dst,int n){
    if(a==nackRead || addr!=0x24)return ESP_FAIL;
    memcpy(dst,reg[a],n);
    if(a==badLength)dst[0]=0;
    if(a==wrongRead)dst[1]^=1;
    return ESP_OK;
}
"""
test = r"""
using namespace Rev7TPS546;
#define CHECK(x) do { if(!(x)){printf("FAIL line %d: %s\n",__LINE__,#x);return 1;} } while(0)
static void resetBus() {
    memset(reg,0,sizeof(reg));
    reg[PMBUS_IC_DEVICE_ID][0]=6;
    memcpy(&reg[PMBUS_IC_DEVICE_ID][1],DEVICE_ID2,6);
    reg[PMBUS_VOUT_MODE][0]=0x97;
    starts=0; nackRead=nackWrite=wrongRead=badLength=-1;
}
int main() {
    auto cfg=nexus1TpsConfig();
    resetBus();
    CHECK(TPS546_init(cfg)==0 && !starts);
    CHECK(TPS546_set_vout(1.225f) && starts==1);
    CHECK(reg[1][0]==128 && reg[2][0]==31);
    CHECK(TPS546_set_vout(0) && !reg[1][0]);
    CHECK(!TPS546_set_vout(1.6f) && starts==1);
    int critical[]={PMBUS_IC_DEVICE_ID,PMBUS_ON_OFF_CONFIG,PMBUS_OPERATION,PMBUS_VOUT_MODE,
        PMBUS_VOUT_MIN,PMBUS_VOUT_MAX,PMBUS_VOUT_SCALE_LOOP,PMBUS_COMPENSATION_CONFIG};
    for(int k:critical){
        resetBus(); wrongRead=k;
        CHECK(TPS546_init(cfg)!=0 && !TPS546_set_vout(1.225f) && !starts);
        resetBus(); nackRead=k;
        CHECK(TPS546_init(cfg)!=0 && !TPS546_set_vout(1.225f) && !starts);
    }
    resetBus();badLength=PMBUS_IC_DEVICE_ID;
    CHECK(TPS546_init(cfg)!=0 && !starts);
    int guard[]={PMBUS_VOUT_COMMAND,PMBUS_VOUT_MIN,PMBUS_VOUT_MAX,PMBUS_VOUT_MODE,
                 PMBUS_VOUT_SCALE_LOOP, PMBUS_ON_OFF_CONFIG};
    for(int k:guard){
        resetBus();CHECK(TPS546_init(cfg)==0);wrongRead=k;
        CHECK(!TPS546_set_vout(1.225f) && !starts);
        wrongRead=-1; CHECK(!TPS546_set_vout(1.225f) && !starts);
        resetBus();CHECK(TPS546_init(cfg)==0);nackRead=k;
        CHECK(!TPS546_set_vout(1.225f) && !starts);
    }
    int writes[]={PMBUS_VOUT_COMMAND,PMBUS_VOUT_OV_FAULT_LIMIT,PMBUS_VOUT_UV_FAULT_LIMIT,PMBUS_OPERATION};
    for(int k:writes){
        resetBus(); CHECK(TPS546_init(cfg)==0);nackWrite=k;
        CHECK(!TPS546_set_vout(1.225f) && !starts);
    }
    for (int missing=0; missing<2; ++missing) {
        resetBus();CHECK(TPS546_init(cfg)==0);
        if(missing)nackRead=PMBUS_OPERATION;else wrongRead=PMBUS_OPERATION;
        CHECK(!TPS546_set_vout(1.225f) && starts==1 && reg[1][0]==0);
        wrongRead=nackRead=-1;
        CHECK(!TPS546_set_vout(1.225f) && starts==1);
        resetBus();CHECK(TPS546_init(cfg)==0 && TPS546_set_vout(1.225f));
        if(missing)nackRead=PMBUS_OPERATION;else wrongRead=PMBUS_OPERATION;
        CHECK(!TPS546_set_vout(0.0f) && reg[1][0]==0);
        wrongRead=nackRead=-1;
        CHECK(!TPS546_set_vout(1.225f) && starts==1);
    }
    puts("OK - patched driver with fake I2C, positive path and injected faults");
}
"""
with tempfile.TemporaryDirectory(dir=os.environ.get('A1_TEST_DIR')) as tmp:
    t=Path(tmp).resolve()
    for f in ('CMakeLists.txt','tools/test_ca_bundle.py','main/boards/nexuss1.cpp',path+'EMC2302.cpp','main/boards/nexuss1_1.cpp',path+'BuckConverter.h',path+'nerdaxe/pmbus_commands.h',
              path+'rev7/TPS546.cpp',path+'rev7/TPS546.h'):
        (t/f).parent.mkdir(exist_ok=True,parents=True)
        (t/f).write_bytes(git("show",rev+":"+f))
    (t/"CMakeLists.txt").chmod(0o755)
    sp.run(["git","apply",str(patch)],cwd=t,check=True)
    (t/"esp_log.h").write_text(fake,encoding="utf-8")
    (t/"i2c_master.h").write_text('#include "esp_log.h"\n',encoding="utf-8")
    board=(t/"main/boards/nexuss1_1.cpp").read_text(encoding="utf-8")
    cfg=re.search(r'static Rev7TPS546::TPS546_CONFIG nexus1TpsConfig\(\).*?\n}',board,re.S)[0]
    (t/"test.cpp").write_text('#include "'+path+'rev7/TPS546.cpp"\n'+cfg+'\n'+test,encoding='utf-8')
    exe=t/("test.exe" if os.name=="nt" else "test")
    sp.run([*(sys.argv[2:] or ['c++']),'-std=c++17','-DNEXUSS1_1','-DOPEN_S1_A1=1','-I'+str(t),str(t/'test.cpp'),'-o',str(exe)],check=True)
    sp.run([str(exe)],check=True)
