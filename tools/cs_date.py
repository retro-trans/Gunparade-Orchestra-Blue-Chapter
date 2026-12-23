"""CS040 date tickets, destination choices and the two missed-date outcomes."""
import hashlib
import cs_party
from cs_caller import check_tree
from cs_lunch import value
from cs_outings import lookup
from gpo import load,WORK

SLOT=127
SHA='0ccf28ff8ca1c9336f56024467169050bb93cf96ca2798a2ec807c7cb3c3b510'
START='11906:0cb0cf'
PLACES=tuple(range(947,1025,11))
FIELDS=(77,658,804,935,939,941,*PLACES,1201,1395)


def convert(source,b,changes,used):
    from cs_bytecode import parse
    assert hashlib.sha256(source).hexdigest()==SHA
    rows=parse(source)
    assert rows[2][2]==b'CS_040_001'
    # Look up display names only. The original chara is still needed for
    # relationship changes. pas_name is reloaded at 2713 for date counters.
    copy=[(0x14,1,b'',0),(0x49b,2,b'',0),(0x77,0,b'missed',0),(0x77,0,b'chara',0)]
    additions={4:(3,2,list(cs_party.cast_tables(False))),
               72:(71,3,copy+lookup(b'missed')),
               638:(6,2,lookup(b'pas_name'))}
    # These instructions share display strings with the English menu.
    # Preserve eight background lookups and the movement argument at Ogiura.
    keep={i+2 for i in range(len(rows)) if value(rows,i)==b'set_bg' and i!=1885}
    assert len(keep)==8 and value(rows,1868)==b'move' and rows[1870][2]==1395
    keep.add(1870)
    player=range(805,932,21)
    widths=load(WORK/'ui/widths.json')['24']
    out=[]
    pos={}
    for i,(op,n,v,p) in enumerate(rows):
        if i in additions:out.extend(additions[i][2])
        pos[i]=len(out)
        n+=sum(inc for parent,inc,_ in additions.values() if i==parent)
        if i in FIELDS:
            assert (op,n)==(0x15a,0) and not v.isascii()
            key=f'11906:{b+p:06x}'
            v=changes[key].encode('ascii')
            short=i in PLACES or i in (939,1201)
            assert all(32<=c<=126 and c not in b'<>%\\' for c in v)
            assert 0<len(v)<=(19 if short else 46)
            assert sum(widths[c-32] for c in v)<=(192 if short else 544)
            used.add(key)
        elif i in keep:
            assert op==0x815a and v in FIELDS
            op,v=0x15a,value(rows,i)
        elif i==76:
            assert value(rows,i)==b'chara'
            op,v=0x77,b'missed'
        elif i in player:
            assert op==0x815a and v==658
            op,v=0x15a,b' have the ticket.'
        elif op&32768:v=pos[v]
        out.append((op,n,v,p))
    def at(i):return value(out,pos[i])
    for i,(parent,_,body) in additions.items():
        check_tree(out,pos[i]-len(body),pos[parent])
    for i,(op,n,v,_) in enumerate(rows):
        if i in FIELDS or i==76 or i in player:continue
        assert at(i)==(at(v) if op&32768 and i not in keep else value(rows,i)),i
    assert at(29)==b'%310B' and at(32)==at(85)==b'chara' and at(76)==b'missed'
    assert at(194)==b'%310C' and at(198)==b'pas' and at(1573)==at(1634)==b'act'
    assert at(211)==at(220)==b'%310D' and (at(215),at(224))==(b'pas',b'act')
    assert at(2713)==b'pas_name' and (at(2715),at(2716),at(2717))==(b'chr',b'pas',b'name')
    assert at(933)==b'select4' and at(941)==at(1026)==b'No ticket required.'
    places=[at(i) for i in PLACES]+[at(939)]
    assert places==[b'Aquarium',b'Cinema',b'Museum',b'Art Museum',b'Zoo',b'Botanical Garden',
                    b'Amusement Park',b'Park',b'Ogiura Beach']
    for i in range(7):
        assert at(657+21*i)==b'pas_name' and at(658+21*i)==b' has the ticket.'
        assert at(804+21*i)+at(805+21*i)==b'You have the ticket.'
        assert at(419+29*i)==at(646+21*i)==at(793+21*i)
    for i,z in enumerate((0,1,2,3,5,4,6,8)):
        assert at(1039+20*i)==places[z]
        if z!=8:assert at(1044+20*i)==at(419+29*z)
    assert at(1195)==places[7] and at(1201)==b'Fine Dining'
    for i,z in enumerate((0,1,2,3,6,4,5,8,7)):
        start=1249+20*i
        assert at(start)==places[z] and at(start+4)==b'%310A'
        assert at(start+6)==(b'beach at Ogiura' if z==8 else places[z])
        assert at(start+14)==b'001_005'
    return out
