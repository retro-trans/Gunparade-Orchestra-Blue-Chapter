"""Build and verify the campus map list in the daily overlay."""
import struct
from gpo import load, WORK
from daily_overlay import BASE

RECORDS=range(0xc6cf0,0xc6cf0+26*36,36)
START,END=0xcc7d8,0xcc9d8
TITLE='free:0cb2c8'
# Only use zero padding after the English terminator, aligned like the originals.
RESERVE=(0xcb7d0,0xcb850,0xcc300,0xcc4f0,0xce250,0xcf320,0xcf840)


def fields(data):
    for pos in RECORDS:
        tag,label=struct.unpack_from('<I28xI',data,pos)
        yield pos,tag-BASE,label-BASE


def string(data,p):
    return data[p:data.index(0,p)]


def align(end):
    return (end+7)&~7


def pack(src,targets):
    stock=list(fields(src))
    tags=[string(src,p) for _,p,_ in stock]
    assert len(set(tags))==26 and all(len(k)==5 for k in tags)
    assert stock[0][1]==START and align(src.index(0,stock[-1][2])+1)==END
    buffers={START:bytearray(END-START)}
    used={START:0}
    for p in RESERVE:
        text=targets[f'free:{p:06x}'].encode('ascii')
        end=align(src.index(0,p)+1)
        assert not any(src[src.index(0,p):end]) and len(text)<end-p
        buffers[p]=bytearray(text.ljust(end-p,b'\0'))
        used[p]=align(len(text)+1)
    def add(raw):
        for start,buf in buffers.items():
            q=used[start]
            if q+len(raw)<len(buf):
                buf[q:q+len(raw)]=raw
                used[start]=align(q+len(raw)+1)
                return struct.pack('<I',BASE+start+q)
        raise ValueError(('No room for map entry',raw))
    edits={pos:add(tag) for (pos,_,_),tag in zip(stock,tags)}
    for pos,_,label in stock:
        key=f'free:{label:06x}'
        edits[pos+32]=add(targets[key].encode('ascii'))
    edits.update({p:bytes(buf) for p,buf in buffers.items()})
    return edits


def verify(src,data,targets):
    widths=load(WORK/'ui/widths.json')['18']
    seen=set()
    widest=(0,'')
    for (a,p,q),(b,u,v) in zip(fields(src),fields(data)):
        assert a==b and src[a+4:a+32]==data[b+4:b+32]
        assert u%8==v%8==0 and string(src,p)==string(data,u)
        text=targets[f'free:{q:06x}']
        assert string(data,v)==text.encode('ascii')
        widest=max(widest,(sum(widths[ord(c)-32] for c in text),text))
        seen.add(text)
    assert len(seen)==26 and widest[0]<=190
    for p in RESERVE:
        assert string(data,p)==targets[f'free:{p:06x}'].encode('ascii')
    assert string(data,0xcb2c8)==targets[TITLE].encode('ascii')
    print('Verified campus map title, 26 destinations, tags and coordinates, widest',widest)
