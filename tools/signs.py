"""Compile and check SCPS-15110 background lettering at stock block boundaries."""
import struct
import subprocess
import vwf
from gpo import ROOT, WORK, TR, DATA, readat, unpack, load


def assemble(src,files):
    groups=load(WORK/'ui/signs.json')
    expected={i for g in groups.values() for i in g['ids']}
    results={}
    buf=subprocess.check_output(['node',str(ROOT/'tools/signs.cjs'),'--pack'])
    p=0
    while p<len(buf):
        i,n=struct.unpack_from('<II',buf,p)
        p+=8
        assert i in expected and i not in results and p+n<=len(buf)
        x=files[i]
        assert x.length==n and x.name.endswith('.BUFF')
        orig=unpack(readat(src,DATA+x.offset,x.stored),x)
        updated=buf[p:p+n]
        assert orig[:8]==b'GPO-BUFF' and orig[:64]==updated[:64]
        w,h,count=struct.unpack_from('<HHI',orig,8)
        assert w*h==count*4096 and n==64+count*5120
        boxes=[b['quad'] for g in groups.values() if i in g['ids'] for b in g['boxes']]
        hits=[0]*len(boxes)
        for j in range(count):
            q=64+5120*j
            assert orig[q+4096:q+5120]==updated[q+4096:q+5120]
            if orig[q:q+4096]==updated[q:q+4096]:continue
            for k in range(4096):
                if orig[q+k]==updated[q+k]:continue
                a=j%(w//64)*64+k%64
                b=j//(w//64)*64+k//64
                match,=[m for m,r in enumerate(boxes)
                        if min(r[::2])<=a<max(r[::2]) and min(r[1::2])<=b<max(r[1::2])]
                hits[match]+=1
        assert min(hits)>40,(i,hits)
        results[i]=updated
        p+=n
    assert results.keys()==expected and len(results)==17
    return results


def blocks(x,stock):
    p=q=0
    for _ in range(x.blocks):
        span,n=struct.unpack_from('<iI',stock,p)
        assert span and 0<n<=65536 and abs(span)%2048==0
        yield p,span,q,n
        q+=n
        p+=abs(span)
    assert p==x.stored and q==x.length


def pack(src,x,data):
    stock=readat(src,DATA+x.offset,x.stored)
    original=unpack(stock,x)
    packed=bytearray(stock)
    for p,span,q,n in blocks(x,stock):
        chunk=data[q:q+n]
        if original[q:q+n]==chunk:continue
        if span>0:
            assert n+8<=span
            packed[p+8:p+8+n]=chunk
        else:
            compressed=vwf.compress(chunk)
            if len(compressed)+16>-span:compressed=vwf.compact(chunk)
            assert len(compressed)+16<=-span,(x.id,p,len(compressed),span)
            struct.pack_into('<I',packed,p+12,len(compressed))
            packed[p+16:p-span]=compressed.ljust(-span-16,b'\0')
    assert len(packed)==x.stored
    return bytes(packed),x.blocks


def verify(src,out,old,new):
    entries=assemble(src,old)
    ui=TR/'ui/signs.json'
    if ui.exists():assert load(ui)==load(ui.with_suffix('.en.json'))
    total=0
    for i,target in entries.items():
        x=old[i]
        assert x==new[i]
        a=readat(src,DATA+x.offset,x.stored)
        b=readat(out,DATA+x.offset,x.stored)
        assert list(blocks(x,a))==list(blocks(x,b))
        assert unpack(b,x)==target
        before=unpack(a,x)
        for p,span,q,n in blocks(x,a):
            if before[q:q+n]==target[q:q+n]:
                assert a[p:p+abs(span)]==b[p:p+abs(span)]
            total+=1
    print('Verified',len(entries),'lettered backgrounds, palettes and',total,'block boundaries')

