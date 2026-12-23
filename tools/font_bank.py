"""Repack the SCPS-15110 large font, retaining every bitmap and stock size."""
import hashlib
import struct
from gpo import SRC, unpack
from vwf import BASE, compact

FONT=10856
ADDRESS=0x7b2e00
OFFSET=0xa4ee0
SIZE=704924
TABLE=ADDRESS+OFFSET
SIGN=b'AoEN'
# C8 through CE are stock references in both fonts. Only unused tags
# become one-byte literals. Preserve the original decoder for C8..CE.
LUT=bytes.fromhex('00ffbb7744f7704000000000000000077f4f04b00bf40fbff0fb011003300220')
SHA='a60fa04f6cf54e9ad96739378eed10ea4d2451cffc978c13317e3285d706c845'
PACKED='2031d81f4f6a40d179ebe55350f69c18b00aaecb0a5a40602c8de2e85f15a086'

def decode(s,p,w,extended=True):
    out=bytearray(s[p:p+2])
    p+=2
    pitch=w//2
    target=pitch*w+4
    while len(out)<target:
        code=s[p];p+=1
        if code>=0xe0:
            n=min(code-0xdf,target-len(out))
            out+=s[p:p+n]
            p+=n
            continue
        if code<64:
            dist=1+(code>>3)
            n=(code&7)+2
            if n==9:n=s[p];p+=1
        elif code<192:
            dist=pitch*(code>>6)+8-((code>>2)&15)
            n=(code&3)+2
            if n==5:n=s[p];p+=1
        else:
            if not 200<=code<207:
                assert extended
                out.append(LUT[code&31])
                continue
            dist=1+(code&31)
            n=s[p+1];p+=2
        assert 1<=dist<=len(out),(p,dist)
        for _ in range(min(n,target-len(out))):out.append(out[-dist])
    assert len(out)==target
    return bytes(out)

def glyphs(s,extended=False):
    size,start,count,w,h=struct.unpack_from('<IIIHH',s,8)
    assert s[:8]==b'GPOFONT1' and size==len(s) and start==28+4*count
    assert w==h and w in (18,24)
    off=list(struct.unpack_from(f'<{count}I',s,28))+[len(s)-start]
    s+=bytes(16)
    return [decode(s,start+b,w,extended) for b in off[:-1]]

def compress_glyph(data,w):
    # Inverse of 0x1a58f0. The first two bytes are stored literally.
    # Other commands either copy up to 32 literal bytes or repeat a run
    # at a short distance, one row back or two rows back.
    pitch=w//2
    n=len(data)
    assert n==w*pitch+4
    cost=[0]*(n+1)
    step=[None]*n
    for i in range(n-1,1,-1):
        end=min(n,i+32)
        best=cost[i+1]+2
        take=1
        cmd=None
        for j in range(i+2,end+1):
            v=cost[j]+1+j-i
            if v<best:
                best=v
                take=j-i
        if data[i] in LUT and cost[i+1]+1<=best:
            cmd=bytes([192+LUT.index(data[i])])
            best=cost[i+1]+1
            take=1
        limit=min(n-i,255)
        if limit>=2:
            needle=data[i:i+2]
            scan=i+1
            upto=1
            while True:
                b=data.rfind(needle,max(0,i-w-8),scan)
                if b<0:break
                scan=b+1
                d=i-b
                length=2
                while length<limit and data[b+length]==data[i+length]:length+=1
                if d<=8:
                    tag=(d-1)<<3
                    short=8
                elif d<=pitch+8:
                    tag=64+((pitch+8-d)<<2)
                    short=4
                elif d<=w+8:
                    tag=128+((w+8-d)<<2)
                    short=4
                else:raise AssertionError(d)
                for k in range(upto+1,length+1):
                    v=cost[i+k]+1+(k>short)
                    if v<best:
                        best=v
                        take=k
                        cmd=bytes([tag+k-2]) if k<=short else bytes([tag+short-1,k])
                upto=max(length,upto)
                if upto==limit:break
        cost[i]=best
        step[i]=take,cmd
    i=2
    res=bytearray(data[:2])
    while i<n:
        k,cmd=step[i]
        if cmd is None:
            res.append(0xdf+k)
            res+=data[i:i+k]
        else:res+=cmd
        i+=k
    assert len(res)==cost[2]+2 and decode(res,0,w)==data
    return bytes(res)


def optimized(s,cache=False):
    assert hashlib.sha256(s).hexdigest()==SHA
    gs=glyphs(s)
    path=SRC/('font24-'+PACKED[:12]+'.bin')
    if path.exists():
        out=path.read_bytes()
    else:
        unique={}
        out=bytearray(s[:0x3f9c])
        for i,g in enumerate(gs):
            if g not in unique:
                unique[g]=len(out)-0x3f9c
                out+=compress_glyph(g,24)
            struct.pack_into('<I',out,28+4*i,unique[g])
        out=bytes(out)
    assert hashlib.sha256(out).hexdigest()==PACKED and len(out)<=OFFSET
    assert glyphs(out.ljust(SIZE,b'\0'),True)==gs
    if cache and not path.exists():path.write_bytes(out)
    return out.ljust(OFFSET,b'\0')

def pack(x,data):
    # Preserve all eleven archive spans. Block two now uses raw storage.
    # The last block absorbs eight more decoded bytes from its header.
    assert x.id==FONT and x.blocks==11 and x.length==len(data)==SIZE
    lz=compact(data[:65536])
    assert len(lz)+16<=59392
    out=(struct.pack('<iIII',-59392,65536,65536,len(lz))+lz).ljust(59392,b'\0')
    p=65536
    for span in [65536]*9+[51200]:
        chunk=data[p:p+span-8]
        out+=(struct.pack('<II',span,len(chunk))+chunk).ljust(span,b'\0')
        p+=len(chunk)
    assert p==SIZE and len(out)==x.stored and unpack(out,x)==data
    return out,x.blocks

def decoder(elf):
    p=0x1a59bc-BASE
    assert hashlib.sha256(elf[p:p+116]).hexdigest()=='2b847bdf932ff319410433215879f38df7b2187d565f8f5f142ad01034d3be2d'
    words=[
        0x25eeff38, # addiu t6,t7,-200 in dispatch delay slot
        0x2dce0007, # sltiu t6,t6,7
        0x15c00009, # bnez t6,1a59ec
        0x31ef001f, # andi t7,t7,31
        0x3c0e001a, # lui t6,1a
        0x01cf7021, # addu t6,t6,t7
        0x91cf5a10, # lbu t7,5a10(t6)
        0x00ad7021, # addu t6,a1,t5
        0xa1cf0000, # sb t7,0(t6)
        0x25ad0001, # addiu t5,t5,1
        0x10000082, # b 1a5bf0
        0x2442ffff, # addiu v0,v0,-1
        0x908c0001, # stock count in t4. Upper distance bits were masked off.
        0x01e07021, # move t6,t7
        0x1000001c, # b 1a5a68, original overlapping copy loop
        0x24840002, # addiu a0,a0,2
    ]
    struct.pack_into('<16I',elf,p,*words)
    elf[p+84:p+116]=LUT


def labels(pairs):
    # Group adjacent second bytes. The dispatch masks off the low bit.
    groups=[bytearray() for _ in range(128)]
    for jp,en in sorted(pairs.items()):
        k,v=jp.encode('932'),en.encode('932')
        assert 2<=len(k)<256 and 0<len(v)<256 and 0 not in k+v
        groups[k[1]>>1]+=bytes([len(k),len(v)])+k+v+b'\0'
    out=bytearray(SIGN+bytes(256))
    for i,g in enumerate(groups):
        struct.pack_into('<H',out,4+i*2,len(out))
        out+=g+b'\0'
    print('Font labels',len(pairs),'used',len(out)+4,'free',SIZE-OFFSET-4-len(out))
    assert len(out)<=SIZE-OFFSET-4
    return bytes(out).ljust(SIZE-OFFSET-4,b'\0')+SIGN

def read_labels(data):
    b=data[OFFSET:]
    assert len(data)==SIZE and b[:4]==b[-4:]==SIGN
    out={}
    p=260
    for i in range(128):
        assert struct.unpack_from('<H',b,4+i*2)[0]==p
        while b[p]:
            n,m=b[p:p+2]
            k=b[p+2:p+2+n]
            assert k[1]>>1==i and k not in out and b[p+2+n+m]==0
            out[k]=b[p+2+n:p+2+n+m]
            p+=n+m+3
        p+=1
    assert not any(b[p:-4])
    return out

def extend(elf,site,dispatch,miss):
    # Both UI and substitution loops use t0 for the source, t1 for the
    # table cursor and t2..t6 for scratch. Return to the original miss
    # when already in the second table or when the font is not resident.
    def branch(base,pc,dest):
        assert (dest-pc)%4==0 and -32768<=(dest-pc)//4-1<32768
        return base|(((dest-pc)//4-1)&65535)
    def redirect(i,op):
        return branch(op,dispatch+4*i,miss)
    magic=int.from_bytes(SIGN,'little')
    words=[
        0x00096402, # srl t4,t1,16
        0x398c0038, # xori t4,t4,38
        redirect(2,0x15800000), # bnez t4,miss
        0,
        redirect(4,0x11000000), # beqz t0,miss
        0x3c090000|(TABLE>>16),
        0x35290000|(TABLE&65535),
        0x8d2c0000, # lw t4,0(t1)
        0x3c0d0000|(magic>>16),
        0x35ad0000|(magic&65535),
        redirect(10,0x158d0000),
        0x8d2c0000|(SIZE-OFFSET-4),
        redirect(12,0x158d0000),
        0x910c0000, # lbu t4,0(t0)
        redirect(14,0x11800000),
        0,
        0x910c0001, # lbu t4,1(t0)
        0x318c00fe, # andi t4,t4,254
        0x012c6021, # addu t4,t1,t4
        0x958c0004, # lhu t4,4(t4)
        branch(0x10000000,dispatch+80,site-4),
        0x012c4821, # addu t1,t1,t4
    ]
    assert struct.unpack_from('<I',elf,site-BASE)[0]==branch(0x11400000,site,miss)
    assert not any(elf[dispatch-BASE:dispatch-BASE+4*len(words)])
    struct.pack_into('<I',elf,site-BASE,branch(0x11400000,site,dispatch))
    struct.pack_into('<22I',elf,dispatch-BASE,*words)

if __name__=='__main__':
    import argparse
    from gpo import original,archive,readat,DATA
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',action='store_true')
    args=parser.parse_args()
    with original().open('rb') as f:
        x=archive(f)[FONT]
        s=unpack(readat(f,DATA+x.offset,x.stored),x)
        b=optimized(s,args.cache)
        pack(x,b.ljust(SIZE,b'\0'))
        print('Decoded 4064 glyphs. Sample',b[0x3f9c:0x3fac].hex(),
              'reserved',SIZE-OFFSET,'cache',args.cache)
