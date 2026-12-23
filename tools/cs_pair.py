"""Pair invitations, CS081 cafeteria selection and CS140's missing caller."""
import hashlib
from gpo import WORK,load
from cs_lunch import value

START='11906:01f641'
SHA={8:'a1ad25c05f360a6babbf5438f028d6214b4a885a8b5488dfe89dd63a20fa72a2',
     12:'be3d3537677724211e5120575054b00e646be8d5bfc3ab234f185bc4793daced'}
FIELDS=(981,1002,1015,1017,1019,1021,1054,1107,1109)


def caller(token=b'%103A'):
    return [(0x69,2,b'set_txtchg',0),(0x16,1,b'',0),(0x15a,0,token,0),
            (0x16,1,b'',0),(0x18,3,b'',0),(0x79,0,b'chr',0),
            (0x15c,0,b'act',0),(0x79,0,b'name',0)]


def convert(j,source,b,changes,used):
    from cs_bytecode import parse
    assert hashlib.sha256(source).hexdigest()==SHA[j]
    rows=parse(source)
    if j==12:
        # Like CS081 instructions 7–14, bind the caller before bup_on.
        # CS140 assigns %140B only after the game, never the invitation's %103A.
        assert rows[6][:2]==(8,8) and value(rows,7)==b'bup_on'
        call=caller()
        out=rows[:6]+[(8,9,b'',0)]+call
        for op,arg,v,p in rows[7:]:
            if op&32768 and v>=7:v+=len(call)
            out.append((op,arg,v,p))
        return out
    widths=load(WORK/'ui/widths.json')['24']
    for i in FIELDS:
        op,arg,v,p=rows[i]
        assert (op,arg)==(0x15a,0) and not v.isascii()
        key=f'11906:{b+p:06x}'
        en=changes[key].encode('ascii')
        assert en.count(b'\\')==en.count(br'\n')==v.count(br'\n')
        for line in en.split(br'\n'):
            assert line and all(32<=c<=126 and c not in b'<>%' for c in line)
            px=sum(widths[c-32] for c in line)
            short=i in (1015,1019,1021,1107)
            assert len(line)<=(19 if short else 46) and px<=(192 if short else 544)
        rows[i]=(op,arg,en,p)
        used.add(key)
    return rows


def verify(j,old,new):
    assert len(new)==len(old)+(8 if j==12 else 0)
    for i,(op,arg,v,_) in enumerate(old):
        dest=i+(8 if j==12 and i>=7 else 0)
        assert new[dest][:2]==(op,arg+(j==12 and i==6))
        if op&32768:
            assert new[dest][2]==v+(8 if j==12 and v>=7 else 0)
        elif j==12 or i not in FIELDS:
            assert new[dest][2]==v
    if j==8:
        assert value(new,1013)==b'select2' and value(new,1032)==b'pow_list'
        assert value(new,1107)==value(new,1187)==b'Never mind'
        assert value(new,1201)==b'del_item' and value(new,1204)==b'bentou_name'
        assert not {b'003_007',b'003_008'}&{value(new,i) for i in range(len(new))}
    else:
        assert value(new,20)==b'talk' and value(new,22)==b'001_001'
    pairs=[(value(new,i+2),value(new,i+6)) for i in range(len(new)) if value(new,i)==b'set_txtchg']
    assert pairs==([(b'%108A',b'act')] if j==8 else [(b'%103A',b'act'),(b'%140B',b'pas')])+[
        (b'%085A',b'act'),(b'%022A',b'act')]

