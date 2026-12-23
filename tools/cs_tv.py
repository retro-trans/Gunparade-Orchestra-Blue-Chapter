"""CS130 broadcast menus, the title concatenation and long-form pages."""
import hashlib
from cs_lunch import value
from gpo import load, WORK

SLOT=114
START='11906:0acf75'
FIELDS=(1625,1629,1631,1639,1649,1659,1669,1679,1955,2038,2040,2042)
PROGRAMS=range(1629,1680,10)
SHA='f51f7dee4fb441e16aee34ebfebd5a48a824cb4cbd05351d7fa5be6c08c5d278'


def fit(s,widths,short=False):
    assert s and s.isascii() and s.isprintable() and not set(s)&set('<>%\\'),s
    w=sum(widths[ord(c)-32] for c in s)
    assert len(s)<=(19 if short else 46) and w<=(192 if short else 544),(s,w)
    return w


def convert(source,b,changes,used):
    from cs_bytecode import parse
    assert hashlib.sha256(source).hexdigest()==SHA
    rows=parse(source)
    widths=load(WORK/'ui/widths.json')['24']
    for i in FIELDS:
        op,n,v,p=rows[i]
        assert (op,n)==(0x15a,0) and not v.isascii()
        key=f'11906:{b+p:06x}'
        s=changes[key]
        fit(s,widths,i in PROGRAMS or i in (1625,2040,2042))
        rows[i]=(op,n,s.encode('ascii'),p)
        used.add(key)
    # str = select_str + suffix. The two leaves have no other dependents.
    assert rows[1954][:3]==(0x8079,0,1948)
    assert not any(op&32768 and v in (1954,1955) for op,n,v,p in rows)
    rows[1954],rows[1955]=rows[1955],rows[1954]
    return rows


def verify(rows):
    widths=load(WORK/'ui/widths.json')['24']
    def at(i):return value(rows,i)
    assert [at(i) for i in (1943,1945,1948,1951,1954,1955,1962,1965)]==[
        b'set_txtchg',b'%130A',b'select_str',b'str',b'Watching ',b'select_str',b'title',b'str']
    for i in PROGRAMS:
        assert at(i+2)==at(1631)
        fit((at(1954)+at(i)).decode('ascii'),widths)
    for i in (2439,2560):
        assert [at(i+n) for n in (0,2,4)]==[at(2038),b'Yes',b'No']
    calls=[(int(at(i+2)),int(at(i+4))) for i in range(2730,3100) if at(i)==b'demo_cs']
    assert calls[:17]==[(p,e) for p,n in enumerate((4,2,9,2),2) for e in range(1,n+1)]


def pages(rows,targets):
    import hint_display
    widths=load(WORK/'ui/widths.json')['24']
    group=None
    count=lines=peak=longest=0
    assert len(rows)==4381
    for r in rows:
        k=r['id']
        event=(r['part'],r['event'])
        if group!=event:
            count+=1
            lines=0
            group=event
        # Source comments populate cue but don't cause page breaks in demo_cs.
        v=hint_display.typeset(k,targets[k])
        assert v.startswith('<') and v.endswith('>')
        lines+=1
        assert lines<=(11 if r['part'] else 3),(k,lines)
        if v.endswith('▽>'):lines=0
        s=v[1:-2] if v.endswith('▽>') else v[1:-1]
        choices=['']
        if k=='11858:0000af':
            assert s=='Watching %130A.'
            choices=[targets[key] for key in PROGRAM_KEYS]
        for choice in choices:
            sample=s.replace('%130A',choice)
            peak=max(peak,fit(sample,widths))
            longest=max(longest,len(sample))
    assert count==32
    print('Verified 17 TV episodes and 15 ordinary TV events, widest',peak,'longest',longest)


PROGRAM_KEYS=('11906:0acf95','11906:0acfe3','11906:0ad01f','11906:0ad05d','11906:0ad09b','11906:0ad0d7')
