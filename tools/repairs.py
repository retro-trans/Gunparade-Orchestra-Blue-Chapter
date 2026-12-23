"""Replace lettered TIM2 regions in HANGER.BIN and keep its portraits intact."""
import struct
import subprocess
from gpo import ROOT, WORK, TR, load, unpack, readat, DATA

MEMBER=13220
SHEETS={1,5,7,11,12,14}


def assemble(f,xs):
    x=xs[MEMBER]
    assert x.name=='HANGER.BIN' and x.blocks==13
    a=unpack(readat(f,DATA+x.offset,x.stored),x)
    assert a==x.path.read_bytes()
    b=subprocess.check_output(['node',str(ROOT/'tools/repairs.cjs'),'--pack'])
    check(a,b)
    return b


def check(a,b):
    assert len(a)==len(b)==849364
    layout=load(WORK/'ui/repairs.json')
    assert set(map(int,layout))==SHEETS
    n,end=struct.unpack_from('<II',a)
    assert n==5 and struct.unpack_from('<I',a,20)==(15,)
    offsets=[80]+[20+4*k for k in struct.unpack_from('<14I',a,24)]+[end*4]
    assert struct.unpack_from('<I',a,end*4)==(79,)
    last=0
    for i,(start,stop) in enumerate(zip(offsets,offsets[1:])):
        assert a[start:start+4]==b'TIM2'
        if i not in SHEETS:continue
        p=start+(128 if a[start+5] else 16)
        assert p+struct.unpack_from('<I',a,p)[0]==stop
        first=p+struct.unpack_from('<H',a,p+12)[0]
        palette=first+struct.unpack_from('<I',a,p+8)[0]
        assert start<first<palette<stop
        assert a[last:first]==b[last:first] and a[first:palette]!=b[first:palette]
        last=palette
    assert a[last:]==b[last:]


def verify(f,old,get):
    a,b=get(MEMBER)
    assert b==assemble(f,old)
    en=load(TR/'ui/repairs.en.json')
    if (TR/'ui/repairs.json').exists():assert en==load(TR/'ui/repairs.json')
    assert en['1']==en['5'] and len(en['1'])==7
    print('Verified Repairs',sum(map(len,en.values())),'labels, 6 textures, 79 unchanged portraits')
