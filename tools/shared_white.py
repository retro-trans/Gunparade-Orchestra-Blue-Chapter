"""Validate the reviewed native fields shared with Shiro and Ao battle variants."""
from gpo import MAIN, TR, WORK, load, readat
from vwf import BASE
import struct
import re

def history_bounds(elf):
    addresses=[ptr-BASE for ptr in struct.unpack_from('<40I',elf,0x274690)]
    assert addresses[:4]==[0x291010,0x291018,0x291020,0x291028]
    assert [addresses[i:i+9].count(0x28faf8) for i in range(4,40,9)]==[5,4,0,3]
    assert elf[0x28faf8]==0
    slots=sorted(set(addresses)-{0x28faf8})
    assert len(slots)==24 and slots[-1]==0x291248
    return dict(zip(slots,slots[1:]+[0x291258]))

def verify(src,out,targets):
    import kerning
    t=load(TR/'shared_white.en.json')
    assert len(t)==66 and all(targets[key]==v for key,v in t.items())
    pairs=kerning.pairs()
    widths=load(WORK/'ui/widths.json')['24']
    for prefix,name,count in [('ee','SCPS_151.10',32),('btl','OVL_BTL.BIN',34)]:
        a,b=[readat(f,*MAIN[name]) for f in (src,out)]
        keys={int(k.split(':')[1],16):v for k,v in t.items() if k.startswith(prefix+':')}
        assert len(keys)==count
        bounds={}
        if prefix=='ee':
            bounds=history_bounds(a)
            assert bounds.keys()<=keys.keys() and history_bounds(b)==bounds
            assert a[0x274690:0x274730]==b[0x274690:0x274730]
            for site in (0x5569c,0x556bc,0x556d4,0x55718,0x55730,0x55748):
                assert a[site-4:site+4]==b[site-4:site+4]
                assert 0x390000+struct.unpack_from('<H',a,site)[0]-BASE in keys
        for p,en in keys.items():
            q=a.index(0,p)
            end=bounds.get(p,(q+8)&~7)
            assert q<end and not any(a[q:end])
            data=en.encode('932')
            assert len(data)<end-p and b[p:end]==data.ljust(end-p,b'\0')
            for row in re.split('[▽\n]',en):
                codes=row.encode('ascii')
                width=sum(widths[c-32] for c in codes)+sum(kerning.shift(pairs,c,d) for c,d in zip(codes,codes[1:]))
                assert len(row)<=46 and width<=544,(p,en,width)
    print('Verified 32 native fields, 40 history pointers and 34 battle labels')
