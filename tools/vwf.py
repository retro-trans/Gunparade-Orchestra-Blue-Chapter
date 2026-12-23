"""SCPS-15110 even pixel advances for the two packed 4bpp ASCII sheets."""
from gpo import *
from collections import defaultdict
def slot(i):
    return next((SRC/'files').glob(f'{i:05}_*')).read_bytes()
def font(i,levels=16,*,straight_quotes=True):
    sheet=bytearray(slot(i))
    w,h=struct.unpack_from('<HH',sheet,36)
    cw,ch=w//16,h//6
    assert (cw,ch) in ((10,18),(12,24)) and len(sheet)==128+w*h//2
    widths=[]
    for n in range(96):
        start=(n//16*ch*w+n%16*cw)//2+64
        lines=[]
        for y in range(ch):
            p=start+y*w//2
            lines.append([(sheet[p+x//2]>>(4*(x%2)))&15 for x in range(cw)])
        ink=[x for line in lines for x,v in enumerate(line) if v]
        left=min(ink,default=0)
        advance=min(cw,((max(ink)-left+3)//2)*2) if ink else (6 if ch==24 else 4)
        widths.append(advance)
        for y,line in enumerate(lines):
            p=start+y*w//2
            line=[round(round(v*(levels-1)/15)*15/(levels-1)) for v in line[left:]+[0]*left]
            sheet[p:p+cw//2]=bytes(a+(b<<4) for a,b in zip(line[::2],line[1::2]))
    if straight_quotes:
        import shiro_font
        assert levels==16
        return shiro_font.apply(sheet,widths,ch)
    return bytes(sheet),widths
def compress(data):
    # LZSS window starts 259 bytes before wrap. Permit overlapping matches.
    assert 0<len(data)<=65536
    out=bytearray()
    chains=defaultdict(list)
    i=0
    while i<len(data):
        j=len(out)
        out.append(0)
        for bit in range(8):
            if i>=len(data):break
            best=0
            for a in reversed(chains[data[i:i+4]][-128:]):
                n=4
                while n<259 and i+n<len(data) and data[i+n]==data[a+n]:n+=1
                if n>best:best,start=n,a
                if n==259:break
            if best:
                out.extend(struct.pack('<HB',(start-259)&65535,best-4))
            else:
                out[j]|=1<<bit
                out.append(data[i])
                best=1
            for a in range(i,i+best):
                if a+4<=len(data):chains[data[a:a+4]].append(a)
            i+=best
    return bytes(out)


def compact(data,depth=128):
    """LZSS shortest path over a bounded set of backward matches."""
    assert 0<len(data)<=65536
    n=len(data)
    links=defaultdict(list)
    costs=[0]*(n+1)
    steps=[None]*n
    for i in range(n-3):
        links[data[i:i+4]].append(i)
    for i in range(n-1,-1,-1):
        longest=3
        chain=links[data[i:i+4]]
        if i+4<=n:assert chain.pop()==i
        limit=min(259,n-i)
        for src in reversed(chain[-depth:]):
            if data[src+longest]!=data[i+longest]:continue
            lo,hi=4,limit
            while lo<hi:
                mid=(lo+hi+1)//2
                if data[i:i+mid]==data[src:src+mid]:lo=mid
                else:hi=mid-1
            if lo>longest:
                longest,start=lo,src
                if longest==limit:break
        # Literals cost 8 data bits and references cost 24. Both need one
        # flag bit. Final rounding to whole bytes preserves the minimum.
        cost=9+costs[i+1]
        step=(1,0)
        if longest>=4:
            window=costs[i+4:i+longest+1]
            best=min(window)
            if best+25<cost:
                cost=best+25
                step=(4+window.index(best),start)
        costs[i]=cost
        steps[i]=step
    out=bytearray()
    i=0
    while i<n:
        j=len(out)
        out.append(0)
        for bit in range(8):
            if i>=n:break
            length,src=steps[i]
            if length==1:
                out[j]|=1<<bit
                out.append(data[i])
            else:
                out.extend(struct.pack('<HB',(src-259)&65535,length-4))
            i+=length
    assert len(out)==(costs[0]+7)//8
    return bytes(out)


ELF_SHA='f8237218f6c6db013a375ec72ac57fc0a6180c4ce6a1f777c63916caa1e81a25'
BASE=0xfff00
PAD=0x1a4f70
MASK=0x1a4fa0
TICK=MASK+4
METRICS=0x1a4fb0
LOOKUP=0x1a5090
TRACE=0x1a50bc
PAD_SITE=0x2d8f54

def jump(a):return 0x08000000 | (a>>2)
def call(a):return 0x0c000000 | (a>>2)
def apply(pristine,debug=False):
    assert hashlib.sha256(pristine).hexdigest()==ELF_SHA
    elf=bytearray(pristine)
    def put(va,*words):
        p=va-BASE
        end=p+4*len(words)
        assert elf[p:end]==pristine[p:end]
        struct.pack_into('<%dI'%len(words),elf,p,*words)
    # Both 4bpp glyphs have a positive even width. Replace unrolling with a
    # byte loop. t0/t1 are atlas and sheet, v1 is the sheet row pitch.
    put(0x1a4eec,0x8e0a0008,0x000a5043,0x00122843,
        0x00003021,0x01266021,0x918d0000,0x01066021,0x24c60001,
        0x00c5082a,0x1420fffa,0xa18d0000,0x24e70001,0x010a4021,
        0x00f1082a,0x1420fff4,0x01234821)
    # Glyph header width (s2), distinct from the bitmap row pitch.
    put(0x1a4f2c,0x8e020194,0x3c03001a,0x00621821,0x90624fb0,
        0x24030018,0x16230002,0,0x00021102,0x3052000f,jump(0x1a50f8),0)
    sheets={}
    widths={}
    for i,px in [(10851,18),(10852,24)]:
        sheets[i],widths[px]=font(i)
    pairs=bytes([0xc9]*32+[a|(b<<4) for a,b in zip(widths[18],widths[24])])
    put(METRICS,*struct.unpack('<32I',pairs))
    # Fold the fallback fill loop, preserving the illegal-glyph logging path.
    put(0x1a5068,0x26040056,0xa0930000,0x24a5ffff,0x14a0fffd,
        0x24840001,jump(0x1a50f8),0)
    # s1=ASCII, s5=layout. The wrap test needs v1, both advances need a1.
    put(LOOKUP,0x3c03001a,0x00711821,0x90634fb0,0x8ea20040,
        0x28420015,0x14400002,0,0x00031902,0x3063000f,0x03e00008,0x00602821)
    for site in (0x213e24,0x213ee8,0x213f60):
        put(site,call(LOOKUP),0,0,0,0)
    # Second blitter uses fixed source tiles. Retain its glyph width in t8.
    put(0x26467c,0x00e0c021,0x00072043,0,0)
    put(0x2643d4,0x03001821)
    put(0x2643f8,0x97a300c8)
    if debug:
        put(PAD_SITE,jump(PAD),0x00e63027)
        put(PAD,0x3c08001a,0x95094fa0,0x00c93025,0xad044fa8,0x8d094fa4,
            0x25290001,0xad094fa4,jump(PAD_SITE+8),0xa4860000)
        put(MASK,0,0,0,0)
        # Trace the last glyph dispatch at the common entry, before prologue.
        put(0x18f9f0,jump(TRACE),0x27bdfff0)
        put(TRACE,0x3c08001a,0xad1f4fac,0xad0550e8,0xad0650ec,
            0x14c00003,0xffbf0000,jump(0x18f9fc),0,jump(0x18fa0c),0)
    return elf,sheets,widths

