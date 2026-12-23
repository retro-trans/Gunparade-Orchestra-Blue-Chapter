"""Compile matched Shiro captions into Ao, retaining scene and archive boundaries."""
from gpo import ROOT, WORK, TR, DATA, load, unpack, readat
from hashlib import sha256
import vwf
import subprocess
import struct

INDEX = WORK/'ui/shiro-matches.json'
TEXT = TR/'ui/story-cards.en.json'
RANGES = [(2,8),(8,25),(5,27),(2,20),(2,26),(4,30),(4,12),(2,22),
          (2,9),(2,14),(2,15),(2,12),(0,1),(2,5),(0,5)]

def compile_cells(*args):
    # Shiro's card renderer uses the original punctuation before the
    # straight-quote patch for dialogue. The two discs share this artwork.
    sheet,widths=vwf.font(10852,straight_quotes=False)
    return subprocess.check_output(['node',str(ROOT/'tools/story_cards.cjs'),*args],
                                   input=bytes(widths)+sheet)

def cells(data,first,last):
    assert data[:8]==b'UFF File'
    table=struct.unpack_from('<I',data,48)[0]
    assert last<struct.unpack_from('<I',data,table)[0]
    for j in range(first,last+1):
        start,size=struct.unpack_from('<II',data,table+12+20*j)
        w,h,_,kind,n=struct.unpack_from('<5I',data,start+16)
        assert kind==13 and n==16 and size==48+w*h//2+4*n
        assert start+size<=len(data)
        yield j,start+44,w*h//2

def assemble(f,xs):
    index=load(INDEX)['stories']
    labels=load(TEXT)
    assert list(index)==list(labels) and len(index)==len(RANGES)
    buf=compile_cells()
    output={}
    offset=count=0
    for key,(first,last) in zip(index,RANGES):
        x=xs[int(key)]
        row=index[key]
        assert row['file']==x.name and row['count']==last-first+1
        assert list(map(int,labels[key]))==list(range(first,last+1))
        stock=unpack(readat(f,DATA+x.offset,x.stored),x)
        assert sha256(stock).hexdigest()==row['original']
        new=bytearray(stock)
        for j,p,n in cells(stock,first,last):
            val=buf[offset:offset+n]
            assert len(val)==n and val!=stock[p:p+n] and len(set(val))>3
            new[p:p+n]=val
            offset+=n
            count+=1
        assert sha256(new).hexdigest()==row['rendered'],x.name
        output[x.id]=bytes(new)
    assert offset==len(buf) and count==207
    print('Shiro story cards',count,'captions,',len(output),'matching files')
    return output

def pack(x,stock,data):
    # Raw runs can be 65528 bytes instead of the usual 65536. Walk the
    # actual block headers and leave every original boundary in place.
    old=unpack(stock,x)
    assert x.name.endswith('.TUFF') and len(old)==len(data)==x.length
    out=bytearray(stock)
    p=q=0
    for j in range(x.blocks):
        span,n=struct.unpack_from('<iI',stock,p)
        assert span and abs(span)%2048==0
        block=data[q:q+n]
        assert len(block)==n
        if block!=old[q:q+n]:
            if span>0:
                assert n+8<=span
                out[p+8:p+8+n]=block
            else:
                lz=vwf.compress(block)
                if len(lz)+16>-span:lz=vwf.compact(block)
                if len(lz)+16>-span:lz=vwf.compact(block,depth=2048)
                assert len(lz)+16<=-span,(x.name,j,len(lz)+16,-span)
                struct.pack_into('<I',out,p+12,len(lz))
                out[p+16:p-span]=lz.ljust(-span-16,b'\0')
        p+=abs(span)
        q+=n
    assert p==len(out)==x.stored and q==len(data)
    return bytes(out),x.blocks

def verify(src,out,old,new):
    compiled=assemble(src,old)
    for i,expected in compiled.items():
        x=old[i]
        assert x==new[i] and old[i-1]==new[i-1]
        scene=old[i-1]
        assert scene.name==x.name.replace('.TUFF','.SUFF')
        assert readat(src,DATA+scene.offset,scene.stored)==readat(out,DATA+scene.offset,scene.stored)
        a,b=[readat(f,DATA+x.offset,x.stored) for f in (src,out)]
        p=0
        for _ in range(x.blocks):
            assert a[p:p+8]==b[p:p+8]
            p+=abs(struct.unpack_from('<i',a,p)[0])
        assert p==x.stored and unpack(b,x)==expected
    print('Verified all story caption pixels, palettes, original timing files and block headers')
