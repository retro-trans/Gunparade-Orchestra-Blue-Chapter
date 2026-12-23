"""Check EDITNAME source order, romanized forms and both loaded PS2 name arrays."""
import argparse
import re
from gpo import WORK, TR, DATA, archive, unpack, readat, load

MEMBER=11923
# SCPS-15110 creates 100 surname strings followed by 100 given names.
START,END=0x16d0000,0x16f0000
STRIDE=12
COUNT=100


def rows(data):
    assert re.search(rb'GpoEditChara\s+editname\s*\{\s*col\s+100,\s*4;',data)
    found=re.findall(rb'(?m)^\s*n(\d{3})\s+"([^"]+)","([^"]+)","([^"]+)","([^"]+)";',data)
    assert [int(r[0]) for r in found]==list(range(COUNT))
    return [r[1:] for r in found]


def compact(data):
    assert data.count(b'GpoEditChara')==1 and data.count(b'#')==3
    result=data[data.index(b'GpoEditChara'):].replace(b'\r\n',b'\n').replace(b'\n\t',b'\n')
    assert rows(data)==rows(result) and result.isascii()
    return result


def verify(get,targets):
    before,after=get(MEMBER)
    entries=load(WORK/'glossary/edit_names.json')
    english=load(TR/'edit_names.en.json')
    assert english=={k:s for k,s in targets.items() if k.startswith('11923:')}
    assert len(english)==400 and len(entries)==COUNT and after.isascii()
    assert len(after)<=len(before)+48
    expected=[]
    widths=load(WORK/'ui/widths.json')['24']
    for i,(a,b,v) in enumerate(zip(rows(before),rows(after),entries)):
        assert v['row']=='n%03d'%i and [s.decode('932') for s in a[2:]]==v['reading']
        assert tuple(s.decode('ascii') for s in b)==(v['surname'],v['given'])*2
        for name in b:
            assert re.fullmatch(rb'[A-Z][a-z]{1,9}',name) and len(name)+2<=STRIDE
            assert sum(widths[c-32] for c in name)<=120
            expected.append(name.decode('ascii'))
    assert [english[k] for k in sorted(english)]==expected
    print('Verified EDITNAME ordered 100 surname and given name pairs and 200 reading fields')


def check_loaded(read,iso,files):
    x=files[MEMBER]
    names=rows(unpack(readat(iso,DATA+x.offset,x.stored),x))
    heap=read(START,END-START)
    # Normal allocation changes move the arrays. Match two complete headers.
    a,b=names[0][0],names[1][0]
    tag=lambda s:bytes([len(s)*2])+s+b'\0'
    hits=[p for p in range(0,len(heap)-COUNT*2*STRIDE+1,16)
          if heap.startswith(tag(a),p) and heap.startswith(tag(b),p+STRIDE)]
    if len(hits)!=1:raise ValueError('Cannot identify EDITNAME arrays for this ISO')
    base,=hits
    data=heap[base:base+COUNT*2*STRIDE]
    for i,row in enumerate(names):
        for j,name in enumerate(row[:2]):
            p=(j*COUNT+i)*STRIDE
            expected=bytes([2*len(name)])+name+b'\0'
            if not data.startswith(expected,p):
                raise ValueError('EDITNAME mismatch at %d/%d. Boot the current ISO.'%(i,j))
    print('Matched all 200 EDITNAME strings in EE memory at',hex(START+base))


if __name__=='__main__':
    import build,debug
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('state',help='File stem under work/emulator/states')
    a=p.parse_args()
    if not re.fullmatch('[A-Za-z0-9_-]+',a.state):p.error('Invalid file stem')
    memory=debug.ram(debug.STATES/(a.state+'.p2s'))
    with build.OUTPUT.open('rb') as iso:
        check_loaded(lambda p,n:memory[p:p+n],iso,archive(iso))
