"""Compare EE font output against the original disc, including guard bytes."""
import struct
import argparse
import font_bank as bank
import build
from gpo import DATA, MAIN, original, archive, readat, unpack
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN
from unicorn.mips_const import (UC_MIPS_REG_A0 as A0, UC_MIPS_REG_A1 as A1,
                               UC_MIPS_REG_A2 as A2, UC_MIPS_REG_A3 as A3,
                               UC_MIPS_REG_V1 as V1, UC_MIPS_REG_RA as RA,
                               UC_MIPS_REG_PC as PC)

def run(elf,data,expect):
    u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
    u.mem_map(0x100000,0x300000)
    entry=0x1a58f0
    # The EE mult instruction writes its third register directly. Unicorn
    # supports standard MIPS32, so supply the product in v1 before each call.
    p=entry-bank.BASE
    code=bytearray(elf[p:p+0x310])
    assert code[4:8]==bytes.fromhex('1818c700'),code[4:8].hex()
    code[4:8]=bytes(4)
    # The stock compiler also uses daddu reg,reg,zero to copy small counters.
    for i in range(0,len(code),4):
        ins=struct.unpack_from('<I',code,i)[0]
        if ins in (0x682d,0x102d,0x180702d,0x300602d):
            struct.pack_into('<I',code,i,ins-12)
    u.mem_write(entry,bytes(code))
    w=struct.unpack_from('<H',data,20)[0]
    out=0x210040
    u.mem_write(0x280000,data)
    for i,g in enumerate(expect):
        pos=struct.unpack_from('<I',data,28+i*4)[0]
        u.mem_write(out-16,b'\x5a'*(len(g)+32))
        for reg,v in [(A0,0x283f9c+pos),(A1,out),(A2,w//2),(A3,w),(V1,w*w//2),(RA,0x110000)]:
            u.reg_write(reg,v)
        u.emu_start(entry,0x110000,count=20000)
        assert u.reg_read(PC)==0x110000
        got=bytes(u.mem_read(out-16,len(g)+32))
        assert got==b'\x5a'*16+g+b'\x5a'*16,(w,i,got.hex(),g.hex())
    print(w,len(expect),'glyphs match, including overscan and guards')

def font(f,i):
    x=archive(f)[i]
    return unpack(readat(f,DATA+x.offset,x.stored),x)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan',action='store_true')
    a=parser.parse_args()
    with original().open('rb') as f:
        stock=readat(f,*MAIN['SCPS_151.10'])
        fonts=[font(f,i) for i in (10855,10856)]
    if a.plan:
        elf=bytearray(stock)
        bank.decoder(elf)
        elf=bytes(elf)
        patched=[fonts[0],bank.optimized(fonts[1]).ljust(bank.SIZE,b'\0')]
    else:
        with build.OUTPUT.open('rb') as iso:
            elf=readat(iso,*MAIN['SCPS_151.10'])
            patched=[font(iso,i) for i in (10855,10856)]
    for before,after in zip(fonts,patched):
        refs=bank.glyphs(before)
        run(stock,before,refs)
        run(elf,after,refs)
