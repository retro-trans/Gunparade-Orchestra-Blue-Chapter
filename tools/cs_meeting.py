"""CS020. Translate meeting displays without renaming actors or event keys."""
import hashlib

import cs_chat
import cs_lunch
from cs_caller import check_tree
from cs_lunch import value
from gpo import WORK,load

SLOT=125
SHA='e6c6b69450cc1d39e11efd1624782c0dfb1c69f450e4f744d151f17a666016e8'
START='11906:0c05ea'
FIELDS=(281,308,310,312,314,443,447,453,459,465,471,478,484,492,677,1168,1176,
        1178,2341,2411,2659,2661,2663,2665,2711,2808,2810,2934,3377,3381,
        3389,3397,3403,3411,3605)
HEADINGS=(306,441,1171,2657,3375)
OPTIONS=(310,312,314,447,453,459,465,471,478,484,492,1176,1178,2661,2663,2665,
         3381,3389,3397,3403,3411)


def names():
    pairs=dict(cs_lunch.names())
    for r in load(WORK/'glossary/characters.json'):
        jp=r['jp'].encode('932')
        pairs.setdefault(jp,r['en'].encode('ascii'))
    return list(pairs.items())


def insertions():
    pairs=names()
    tables=[]
    for col,key in enumerate((b'mtg_jp',b'mtg_en')):
        tables.append((0x64,len(pairs),key,0))
        tables.extend((0x15a,0,p[col],0) for p in pairs)
    def lookup(var):
        return [(op,n,var if s==b'chara' else s.replace(b'lunch_',b'mtg_'),p)
                for op,n,s,p in cs_lunch.roster(len(pairs))]
    # Only the second reassignment prompt concatenates a full name.
    # Never overwrite haichi_A, which is still needed to transfer the actor.
    copy=[(0x14,1,b'',0),(0x49b,2,b'',0),(0x77,0,b'mtg_name',0),(0x77,0,b'haichi_A',0)]
    return {4:(3,2,tables),276:(45,2,lookup(b'title_str')),
            2405:(2390,4,lookup(b'man1')+lookup(b'man2')),
            2803:(45,3,copy+lookup(b'mtg_name'))}


def convert(source,b,changes,used):
    from cs_bytecode import parse
    assert hashlib.sha256(source).hexdigest()==SHA
    rows=parse(source)
    add=insertions()
    out=[]
    pos={}
    for i,(op,arg,v,p) in enumerate(rows):
        if i in add:out.extend(add[i][2])
        pos[i]=len(out)
        arg+=sum(n for parent,n,_ in add.values() if i==parent)
        if i in FIELDS:
            key=f'11906:{b+p:06x}'
            assert (op,arg)==(0x15a,0) and not v.isascii()
            en=changes[key].encode('ascii')
            assert en and all(32<=x<=126 and x not in b'<>%' for x in en)
            assert en.count(b'\\')==en.count(br'\n')==v.count(br'\n')
            v=en
            used.add(key)
        elif i in HEADINGS:
            # The original references the event condition at 170.
            assert (op,arg,v)==(0x815a,0,170)
            op,v=0x15a,b'Strategy Meeting'
        elif i==2809:
            assert value(rows,i)==b'haichi_A'
            op,v=0x77,b'mtg_name'
        elif op&32768:
            v=pos[v]
        out.append((op,arg,v,p))
    return out


def verify(old,new):
    add=insertions()
    def pos(i):return i+sum(len(z) for j,(_,_,z) in add.items() if i>=j)
    def at(i):return value(new,pos(i))
    assert len(old)==3962 and len(new)==pos(len(old))
    for i,(parent,n,z) in add.items():
        check_tree(old,i,parent)
        check_tree(new,pos(i)-len(z),pos(parent))
        assert [r[:3] for r in new[pos(i)-len(z):pos(i)]]==[r[:3] for r in z]
    for i,(op,arg,v,_) in enumerate(old):
        if i in HEADINGS or i==2809:continue
        arg+=sum(n for parent,n,_ in add.values() if i==parent)
        assert new[pos(i)][:2]==(op,arg)
        if i not in FIELDS:assert new[pos(i)][2]==(pos(v) if op&32768 else v)
    assert all(at(i)==b'Strategy Meeting' for i in HEADINGS)
    assert at(170)==at(1851)==value(old,170)
    assert at(2809)==b'mtg_name' and at(2909)==at(3247)==b'haichi_A'
    assert at(2411)==b' & ' and at(3769)==at(3784)==b'costume_name'
    widths=load(WORK/'ui/widths.json')['24']
    def fit(s,option=False):
        assert 0<len(s)<=(19 if option else 46),s
        assert sum(widths[x-32] for x in s)<=(192 if option else 544),s
    for i in FIELDS:
        for line in at(i).split(br'\n'):
            if line:fit(line,i in OPTIONS)
    for i in (447,453,459,465,677,484,2661,2663):fit(at(i)+at(1168))
    table=dict(names())
    for jp,en in cs_lunch.names():
        assert table[jp]==en
        fit(en+at(281))
    for _,en in names():fit(at(2808)+en)


def pages(rows,targets):
    assert len(rows)==5120
    menu=set(range(832,839))|set(range(3834,3840))
    widths=load(WORK/'ui/widths.json')['24']
    for j in menu:
        s=targets[rows[j]['id']].encode('ascii')
        assert len(s)<=19 and sum(widths[x-32] for x in s)<=192
    cs_chat.check_pages([r for j,r in enumerate(rows) if j not in menu],targets)

