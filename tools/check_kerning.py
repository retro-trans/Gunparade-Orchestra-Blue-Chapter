"""Verify White's sheets, pair spacing, and captured opening pages."""
import argparse
import struct
from gpo import MAIN, DATA, archive, readat, unpack, SRC
import build
import kerning as k
import vwf
from debug import ram
from shiro_font import pairs, HASHES, digest

def installed():
    with build.OUTPUT.open('rb') as iso:
        files = archive(iso)
        elf = readat(iso,*MAIN['SCPS_151.10'])
        for i,px in ((10851,18),(10852,24)):
            x = files[i]
            sheet = unpack(readat(iso,DATA+x.offset,x.stored),x)
            assert digest(sheet)==HASHES[px] and sheet==vwf.font(i)[0]
    expected = bytearray((SRC/'SCPS_151.10').read_bytes())
    k.install(expected)
    for addr,size in k.RANGES:
        p = addr-vwf.BASE
        assert elf[p:p+size] == expected[p:p+size]
    table = pairs()
    assert [k.shift(table,a,b) for a,b in zip(b'grandmother',b'randmother')]==[0,-1,0,-1,2,1,-1,0,-1,0]
    print('Both White 0.8.6 sheets and installed pair table match')
    return elf,table

def cpu_test(elf,table):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN
    from unicorn.mips_const import (UC_MIPS_REG_S0, UC_MIPS_REG_S1, UC_MIPS_REG_S4,
        UC_MIPS_REG_S5, UC_MIPS_REG_V1, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_PC)
    cpu = Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
    cpu.mem_map(0,0x500000)
    cpu.mem_write(vwf.BASE,elf)
    w,obj,q,heap = 0x410000,0x420000,0x430000,0x440000
    def put(p,v):
        cpu.mem_write(p,struct.pack('<I',v))
    def run(start,stop):
        cpu.emu_start(start,stop,count=100)
        assert cpu.reg_read(UC_MIPS_REG_PC)==stop
    put(w+0x60,obj)
    put(w+0xc0,3)
    put(obj+0x14,2)
    put(obj+0x18,q)
    put(q+8,12)
    def check(a,b,px,inline,column):
        delta = k.shift(table,a,b) if px==24 else 0
        put(obj+0x40,px)
        cpu.reg_write(UC_MIPS_REG_S5,obj)
        cpu.reg_write(UC_MIPS_REG_S1,a)
        cpu.reg_write(UC_MIPS_REG_S0,b)
        cpu.reg_write(UC_MIPS_REG_S4,100)
        cpu.reg_write(UC_MIPS_REG_V1,12)
        run(k.BOX,0x214018)
        assert cpu.reg_read(UC_MIPS_REG_S4)==112+delta,(a,b,px)
        cpu.reg_write(UC_MIPS_REG_S1,w)
        put(w+0x84,px)
        put(w+0xbc,column)
        if inline:
            cpu.mem_write(w+0x98,bytes([4,a,b,0]))
        else:
            put(w+0x98,33)
            put(w+0x9c,20)
            put(w+0xa0,heap)
            cpu.mem_write(heap+18,bytes([a,b]))
        put(q+20,112)
        run(k.REVEAL,k.REVEAL+8)
        expected = 112+(delta if column else 0)
        assert struct.unpack('<I',cpu.mem_read(q+20,4))[0]==expected,(a,b,inline)
        assert cpu.reg_read(UC_MIPS_REG_A1)==column and cpu.reg_read(UC_MIPS_REG_A2)==3
    for a in range(32,127):
        for b in range(32,127):
            check(a,b,24,(a+b)%2,1)
    for inline in (True,False):
        for a,b in [(109,109),(97,116)]:
            check(a,b,24,inline,0)
            check(a,b,18,inline,1)
    print('Both MIPS paths passed all 9025 printable pairs and first-column / 18px tests')

def capture(path,elf,table):
    d = ram(path)
    for addr,size in k.RANGES:
        assert d[addr:addr+size]==elf[addr-vwf.BASE:addr-vwf.BASE+size]
    def word(p):
        return struct.unpack_from('<I',d,p)[0]
    w = word(0x1a50f0)
    assert word(0x1a50f4)==k.REVEAL and word(w+0x84)==24
    obj = word(w+0x60)
    n,q = word(obj+0x14),word(obj+0x18)
    assert 1<=n<=256 and n==word(w+0x9c)
    t = word(w+0xa0)
    line = d[t:t+n]
    assert line.isascii() and all(32<=c<127 for c in line)
    widths = vwf.font(10852)[1]
    y = None
    changed = 0
    for j,c in enumerate(line):
        left,top,width = struct.unpack_from('<hhh',d,q+j*16+4)
        if top!=y:
            x,y=0,top
        else:
            delta=k.shift(table,line[j-1],c)
            x+=delta
            changed+=bool(delta)
        assert left==x and widths[c-32]==width,(j,chr(c),left,x,width)
        x+=width
    print(path,'verified',n,'glyphs,',changed,'pair corrections')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cpu',action='store_true',help='requires Unicorn')
    parser.add_argument('states',nargs='*')
    args=parser.parse_args()
    elf,table=installed()
    if args.cpu:cpu_test(elf,table)
    for path in args.states:capture(path,elf,table)
