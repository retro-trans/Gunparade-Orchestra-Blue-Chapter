"""Patch the original embedded TIM2 files in five PS2 battle texture bundles."""
import struct
import subprocess
from gpo import ROOT, DATA, original, readat, archive, unpack

BUNDLES={1218:67,1223:25,1228:69,1232:7,1521:5}
CUSTOM={(1218,28),(1521,2)}
# These sheets and their original packed copies match White Chapter's
# briefing, clout, unit status, mission counters and breakdown textures.
SHARED={(1218,7):2186,(1218,8):2185,(1218,41):2417,(1218,43):2416,
        (1218,61):2425,(1228,33):2187}


def entries(data,count):
    assert struct.unpack_from('<II',data)==(80,count)
    end=8+8*count
    for j in range(count):
        quad,n=struct.unpack_from('<II',data,8+j*8)
        p=4*quad
        assert p==end and data[p:p+4]==b'TIM2' and p+n<=len(data)
        yield j,p,data[p:p+n]
        end=p+n
    assert end==len(data)


def variants():
    b=subprocess.check_output(['node',str(ROOT/'tools/packed_ui.cjs'),'--pack'])
    out={}
    p=0
    while p<len(b):
        i,j,n=struct.unpack_from('<III',b,p)
        p+=12
        assert (i,j) in CUSTOM and (i,j) not in out and p+n<=len(b)
        out[i,j]=b[p:p+n]
        p+=n
    assert set(out)==CUSTOM
    return out


def assemble(src,xs,compiled):
    # Only exact byte copies of a translated sheet qualify for automatic reuse.
    changes={}
    for i,image in compiled.items():
        raw=xs[i].path.read_bytes()
        # Some unrelated menus render different English from one source.
        changes.setdefault(raw,set()).add(image)
    special=variants()
    result={}
    copied=0
    for i,count in BUNDLES.items():
        x=xs[i]
        stock=unpack(readat(src,DATA+x.offset,x.stored),x)
        assert stock==x.path.read_bytes()
        out=bytearray(stock)
        for j,p,old in entries(stock,count):
            if (i,j) in special:
                assert old not in changes
                new=special[i,j]
            elif old in changes:
                assert len(changes[old])==1,(i,j)
                new,=changes[old]
                copied+=1
            else:continue
            assert len(new)==len(old) and struct.unpack_from('<H',old,6)==(1,)
            pic=128 if old[5] else 16
            first=pic+struct.unpack_from('<H',old,pic+12)[0]
            last=first+struct.unpack_from('<I',old,pic+8)[0]
            assert 0<first<last<=len(old) and old[:first]==new[:first]
            assert old[last:]==new[last:] and old!=new
            out[p:p+len(old)]=new
        assert out!=stock
        result[i]=bytes(out)
    assert copied==30
    print('Packed UI',copied,'identical sheets, 11 command buttons and 51 alternate HUD labels')
    return result


def verify(src,out,old,new,compiled):
    changes=assemble(src,old,compiled)
    updated=0
    for i,expected in changes.items():
        x=old[i]
        assert new[i]==x
        pos=DATA+x.offset
        a=readat(src,pos,x.stored)
        b=readat(out,pos,x.stored)
        q=0
        for _ in range(x.blocks):
            assert a[q:q+12]==b[q:q+12]
            q+=abs(struct.unpack_from('<i',a,q)[0])
        assert q==x.stored
        stock=unpack(a,x)
        actual=unpack(b,x)
        assert actual==expected
        count=BUNDLES[i]
        for (j,p,before),(k,r,after) in zip(entries(stock,count),entries(actual,count)):
            assert (j,p,len(before))==(k,r,len(after))
            if (i,j) in SHARED:
                member=SHARED[i,j]
                assert before==old[member].path.read_bytes() and after==compiled[member]
            if before!=after:updated+=1
    assert updated==32
    print('Verified 32 embedded English textures in 5 battle bundles, 141 others unchanged')


if __name__=='__main__':
    import build
    if not __debug__:raise SystemExit('Assertions required')
    with original().open('rb') as src,build.OUTPUT.open('rb') as out:
        old,new=archive(src),archive(out)
        verify(src,out,old,new,build.sprite_data(src,old))

