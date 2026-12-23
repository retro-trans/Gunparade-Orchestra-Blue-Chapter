"""Measure rendered PLACE glyphs in local PCSX2 states, including older builds."""
import argparse
from pathlib import Path
import re
import struct
import zipfile


def measure(memory):
    def word(p):
        return struct.unpack_from('<I',memory,p)[0]
    def pointer(p):
        value=word(p)
        return value if 0x1000000<=value<len(memory)-256 and not value%4 else 0
    for match in re.finditer(re.escape(struct.pack('<I',0x373cc0)),memory):
        widget=match.start()
        if widget%16 or not 0x1000000<=widget<len(memory)-256:continue
        if (word(widget+0x60),word(widget+0x64))!=(276,32):continue
        link=pointer(widget+0x94)
        child=pointer(link+8) if link else 0
        if not child or memory[child+0x5c:child+0x63]!=b'\x0aPLACE\0':continue
        layout=pointer(child+0x78)
        if not layout or word(layout)!=0x373d48:continue
        quads=pointer(layout+0x18)
        count=word(layout+0x14)
        if not quads or not 0<count<=word(layout+0x10)<=256:continue
        if quads+16*count>len(memory):continue
        x=word(widget+0x54)+word(child+4)
        glyphs=[struct.unpack_from('<hhH',memory,quads+16*i+4) for i in range(count)]
        right=max(left+w for left,_,w in glyphs)
        yield dict(widget=hex(widget),x=x,glyphs=count,width=right,
                   right=x+right,margin=640-x-right,lines=len({v[1] for v in glyphs}))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('states',nargs='+',type=Path)
    parser.add_argument('--check',action='store_true',help='Require one line and 20px right margin')
    args=parser.parse_args()
    failed=False
    for path in args.states:
        with zipfile.ZipFile(path) as z:
            found=list(measure(z.read('eeMemory.bin')))
        print(path.name,found)
        if len(found)!=1 or found[0]['margin']<20 or found[0]['lines']!=1:failed=True
    if args.check and failed:raise SystemExit(1)
