"""CS061 reactions, love triangle choices and participant checks."""
import hashlib
import re
from gpo import DATA, WORK, load, readat, unpack
from cs_lunch import value

SLOT=131
SHA='f2cef30abe3fd5e099fb975768ee471ff25d12e0799e828dc30a84c06023597c'
START='11906:0d5bec'
FIELDS=(215,322,324,326,328,497,505)
OPTIONS=('11789:003fb4','11789:003fc9','11789:003fda','11789:003fe9')


def convert(source,b,changes,used):
    from cs_bytecode import parse,encode
    assert hashlib.sha256(source).hexdigest()==SHA
    rows=parse(source)
    for i in FIELDS:
        op,n,v,p=rows[i]
        assert (op,n)==(0x15a,0) and not v.isascii()
        key=f'11906:{b+p:06x}'
        en=changes[key].encode('ascii')
        assert 0<len(en)<=19 and all(32<=c<=126 and c not in b'<>%\\' for c in en)
        rows[i]=(op,n,en,p)
        used.add(key)
    assert len(encode(rows))==len(source)
    return rows


def verify(old,new):
    assert len(old)==len(new)==1717
    def at(i):return value(new,i)
    for i,row in enumerate(old):
        if i not in FIELDS:assert row[:3]==new[i][:3]
    assert at(215)==at(320)==at(495)==b'Love Triangle'
    assert at(318)==at(493)==b'select2'
    assert at(450)==at(465)==b'sitto_a' and at(451)==at(466)==b'family_name'
    assert at(500)==b'select_name1' and at(503)==b'select_name2'
    for j,tag in enumerate(('369','382','383','384')):
        for k,who in enumerate((b'sitto_a',b'sitto_b',b'act')):
            i=78+24*j+8*k
            assert at(i)==('%'+tag+'BCA'[k]).encode() and at(i+4)==who
    assert at(825)==b'%382C' and at(828)==b'sitto_a'
    for i,tag in ((1133,b'003_004'),(1167,b'003_004'),(1277,b'003_006'),(1486,b'004_005')):
        assert at(i)==tag and at(i+3)==b'sitto_b'
    assert at(1714)==b'game_over'


def pages(rows,targets):
    import cs_chat
    import hint_display
    # The four response captions are alternatives in the source table.
    assert [r['id'] for r in rows[412:416]]==list(OPTIONS)
    cs_chat.check_pages(rows[:412]+rows[416:],targets)
    assert [targets[k] for k in OPTIONS[:3]]==[targets['11906:'+k] for k in ('0d5e96','0d5eb2','0d5eca')]
    for key,(old,new) in hint_display.TRIANGLE_SPEAKERS.items():
        text=hint_display.typeset(key,targets[key])
        assert text.count(new)==1 and old not in text


def labels(f,files):
    """Look up the complete key after the script inserts the first rival's surname."""
    import cs_bytecode as cb
    def data(i):
        x=files[i]
        return unpack(readat(f,DATA+x.offset,x.stored),x)
    script=data(11906)
    a,b=next((a,b) for j,a,b in cb.sections(11906,script) if j==SLOT)
    rows=cb.parse(script[a:b])
    def at(i):return value(rows,i).decode('932')
    cast=load(WORK/'glossary/characters.json')
    result={}
    index=0
    for member in range(11022,11025):
        source=data(member).decode('932')
        names=re.findall(r'\n\s*name\s+([^\r\n]+)',source)
        families=re.findall(r'\n\s*familyName\s+([^\r\n]+)',source)
        assert len(names)==len(families)
        for full,family in zip(names,families):
            person=cast[index]
            assert person['id']==index and person['jp'] in full
            name={21:'Atsushi',33:'Huang'}.get(index,person['en'].split()[-1])
            for pre,post,label in ((441,452,'I love '),(456,467,'Over ')):
                key=at(pre)+family+at(post)
                assert result.setdefault(key,label+name)==label+name
            index+=1
    assert index==len(cast)==69
    return result


def check(f,files,lookup):
    widths=load(WORK/'ui/widths.json')['24']
    table=labels(f,files)
    peak=0
    for jp,en in table.items():
        assert lookup[jp.encode('932')]==en.encode('ascii')
        px=sum(widths[ord(c)-32] for c in en)
        assert len(en)<=19 and px<=192,(en,px)
        peak=max(peak,px)
    print('Verified',len(table),'love triangle choices, widest',peak)
