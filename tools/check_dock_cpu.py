"""Exercise the hangar's exact-key adapter in isolation, using the built ELF."""
import struct
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import (UC_MIPS_REG_A0 as A0, UC_MIPS_REG_A1 as A1,
                               UC_MIPS_REG_A2 as A2, UC_MIPS_REG_SP as SP,
                               UC_MIPS_REG_RA as RA, UC_MIPS_REG_PC as PC)
from gpo import original
from vwf import BASE,call
import build, postwar, equipment_catalog as e, dock_names as d


def check(elf):
    src=postwar.read(original())
    pairs=d.entries(src,e.references(src),e.fields())
    assert struct.unpack_from('<I',elf,d.SITE-BASE)[0]==call(d.CODE)
    u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
    u.mem_map(0xf0000,0x410000)
    u.mem_write(BASE,bytes(elf))
    get,put=u.reg_read,u.reg_write
    sp=0x4ff000
    obj=0x440000
    text=obj+0x100
    dest=0x480000
    ret=d.SITE+8
    def stop(u,p,n,data):u.emu_stop()
    for pc in [ret,d.SET,0x13b6c0,0x1080d0]:
        u.hook_add(UC_HOOK_CODE,stop,begin=pc,end=pc)
    def run(pc):
        u.emu_start(pc,0,count=50000)
        return get(PC)
    count=0
    for key in [*pairs,b'',b'Dock A',next(iter(pairs))+b'X',next(iter(pairs))[:-2]]:
        for heap in ([True,False] if len(key)<11 else [True]):
            u.mem_write(obj,struct.pack('<III',33,len(key),text) if heap else bytes([2*len(key)])+key+b'\0')
            u.mem_write(text,key+b'\0')
            put(A0,dest);put(A1,obj);put(A2,7);put(SP,sp);put(RA,ret)
            pc=run(d.CODE)
            if key in pairs:
                assert pc==0x13b6c0 and get(A0)==sp-32
                assert bytes(u.mem_read(get(A1),40)).split(b'\0')[0]==pairs[key][1].encode('ascii')
                put(A0,0);put(A1,0);put(A2,0)
                assert run(get(RA))==d.SET
                assert (get(A0),get(A1),get(A2))==(dest,sp-32,7)
                assert run(get(RA))==0x1080d0 and get(A0)==sp-32 and get(A1)==0xffffffff
                assert run(get(RA))==ret
            else:
                assert pc==d.SET and (get(A0),get(A1),get(A2))==(dest,obj,7)
            assert get(SP)==sp and get(RA)==ret and bytes(u.mem_read(text,len(key)+1))==key+b'\0'
            count+=1
    print('Verified hangar adapter',count,'paths for',len(pairs),'labels plus misses')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions required')
    check(postwar.read(build.OUTPUT))
