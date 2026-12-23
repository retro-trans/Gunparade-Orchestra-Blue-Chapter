"""Exercise the emitted R5900-compatible integer instructions in Unicorn.

Read-only. Stub only the four existing game routines beyond the lookup.
With --plan test a proposed image instead of the current ISO.
"""
import argparse
import struct
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import (UC_MIPS_REG_A0 as A0, UC_MIPS_REG_A1 as A1,
                               UC_MIPS_REG_SP as SP, UC_MIPS_REG_RA as RA,
                               UC_MIPS_REG_PC as PC)
import build, hint_display as h
from gpo import MAIN, readat, archive, unpack, DATA
import font_bank
from unicorn.mips_const import UC_MIPS_REG_S5 as S5, UC_MIPS_REG_S6 as S6
from vwf import BASE, call

def check(elf,font):
    u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
    u.mem_map(0x100000,0x300000)
    u.mem_map(0x700000,0x200000)
    u.mem_write(font_bank.ADDRESS,font)
    layout=build.display.CODE
    u.mem_write(layout,elf[layout-BASE:layout-BASE+256])
    u.mem_write(h.CODE,elf[h.CODE-BASE:h.CODE-BASE+256])
    tab=build.display.TABLE
    u.mem_write(tab,elf[tab-BASE:h.CODE-BASE])
    get,put=u.reg_read,u.reg_write
    raw=lambda p,n:bytes(u.mem_read(p,n))
    def cstr(p):return raw(p,256).split(b'\0')[0]
    stops=(h.SET,0x13b6c0,0x1080d0,h.FORMAT,0x13e468,0x213d90)
    def stop(uc,addr,size,user):
        uc.emu_stop()
    for pc in stops:u.hook_add(UC_HOOK_CODE,stop,begin=pc,end=pc)
    def run(addr):
        u.emu_start(addr,0,count=50000)
        return get(PC)
    for pc in h.HINT+h.NOTICE:
        assert struct.unpack_from('<I',elf,pc-BASE)[0]==call(h.STRING if pc in h.HINT else h.CODE)
    # Return stubs stop at the game's constructor, assignment, destructor or
    # formatter. Check the ABI before resuming each return path.
    for pc in (h.SET,0x13b6c0,0x1080d0,h.FORMAT):
        u.mem_write(pc,bytes.fromhex('00000000'))
    sp=0x3e0000
    ret=0x13e468
    src=0x3f0000
    def test(key,expected,fmt,heap):
        ptr=src+32
        u.mem_write(ptr,key+b'\0')
        if heap:u.mem_write(src,struct.pack('<III',257,len(key),ptr))
        else:u.mem_write(src,bytes([2*len(key)])+key+b'\0')
        arg=ptr if fmt else src
        put(A0,0x200000)
        put(A1,arg)
        put(SP,sp)
        put(RA,ret)
        stop=run(h.CODE if fmt else h.STRING)
        if fmt:
            assert stop==h.FORMAT and cstr(get(A1))==(expected or key)
            assert get(A0)==0x200000
        elif expected is None:
            assert stop==h.SET and get(A1)==src and get(A0)==0x200000
        else:
            assert stop==0x13b6c0 and cstr(get(A1))==expected
            assert get(A0)==sp-32
            assert run(get(RA))==h.SET and get(A0)==0x200000 and get(A1)==sp-32
            assert run(get(RA))==0x1080d0 and get(A0)==sp-32
            assert run(get(RA))==ret
        assert get(SP)==sp and get(RA)==ret and cstr(ptr)==key
        put(S5,src-0x58)
        assert run(layout)==0x213d90
        ptr_out=struct.unpack('<I',raw(sp+0x78,4))[0]
        assert get(S6)==len(expected or key) and cstr(ptr_out)==(expected or key)
    pairs={}
    while raw(tab,1)!=b'\0':
        n,m=raw(tab,2)
        pairs[raw(tab+2,n)]=raw(tab+2+n,m)
        tab+=n+m+3
    count=0
    more=font_bank.read_labels(font)
    assert not pairs.keys()&more.keys()
    pairs.update(more)
    for key in list(pairs)+[b'',b'unknown',b'100',next(iter(pairs))+b'!',b'abc'*25]:
        for fmt,heap in [(True,True),(False,True)]+([(False,False)] if len(key)<=10 else []):
            test(key,pairs.get(key),fmt,heap)
            count+=1
    for pos in (font_bank.TABLE,font_bank.ADDRESS+len(font)-4):
        u.mem_write(pos,bytes(4))
        for fmt in (True,False):test(next(iter(more)),None,fmt,True)
        u.mem_write(pos,font_bank.SIGN)
    print(count,'lookup tests plus UI,',len(pairs),'labels, sample',list(pairs.values())[:2])

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan',action='store_true')
    a=parser.parse_args()
    offset,size=MAIN['SCPS_151.10']
    if a.plan:
        import contextlib,io
        with contextlib.redirect_stdout(io.StringIO()):writes,data,_=build.plan(True)
        elf=dict(writes)[offset]
        font=data[font_bank.FONT]
    else:
        with build.OUTPUT.open('rb') as iso:
            elf=readat(iso,offset,size)
            x=archive(iso)[font_bank.FONT]
            font=unpack(readat(iso,DATA+x.offset,x.stored),x)
    check(elf,font)
