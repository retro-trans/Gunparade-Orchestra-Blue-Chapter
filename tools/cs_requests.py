"""Local menu text in six social interactions. No changes to inventory keys."""
import hashlib
from gpo import WORK,load
from cs_lunch import value

MEMBERS={11841,11797,11819,11836,11837,11839}
CHOICES={11797:(255,267),11819:(358,367),11836:(311,316)}
CATEGORIES='0436af 0436bd 0436d5 0436ed 0436ff 043711 04371f 04372d 04373d 04374b 04375d 043775'.split()


def pages(member,rows,targets):
    import cs_chat
    a,b=CHOICES.get(member,(0,0))
    labels=[targets[row['id']] for row in rows[a:b]]
    widths=load(WORK/'ui/widths.json')['24']
    assert len(set(labels))==b-a
    for label in labels:
        assert len(label.encode('ascii'))<=19 and sum(widths[ord(c)-32] for c in label)<=192
    if member==11797:
        assert [s.lower() for s in labels]==[targets['11906:'+p] for p in CATEGORIES]
    cs_chat.check_pages(rows[:a]+rows[b:],targets)


START='11906:0261b7'
SHA={
    14:'319b7408c9c61d7700eb05fb80b3f00e38859eb3b71a54587878fca03c10c473',
    18:'3dbfb36b84111e07345969b705edd71e864b6ab5234a83ad8d76cf2b5c76a204',
    69:'e562d4792cd203184e9dca13bed49eeb71a4c8dcfce97862aaeacda8feba03f3',
    70:'680993307f6a64b22f0edbee2bad4c8b5cfdc25ef0b39c5033405a130c44de3a',
    71:'7c4dcdf277345f2d4ad18360824af3d174c99f8fe4c3ad9f764ccb9a816cd128',
    72:'a68021dbc61ae69833ef2a3cdb943cdcde147bb688a847b42aee724d76b2bb5c',
}
FIELDS={14:(66,),18:(26,),69:tuple(range(21,48,2)),70:(20,22),
        71:(28,30,59,95,116),72:(28,30)}
COUNT=sum(map(len,FIELDS.values()))


def convert(slot,source,b,changes,used):
    from cs_bytecode import parse
    assert hashlib.sha256(source).hexdigest()==SHA[slot]
    rows=parse(source)
    widths=load(WORK/'ui/widths.json')['24']
    for i in FIELDS[slot]:
        op,n,s,p=rows[i]
        key=f'11906:{b+p:06x}'
        assert (op,n)==(0x15a,0) and not s.isascii()
        en=changes[key].encode('ascii')
        option=slot==69 and i>=25
        assert all(32<=x<=126 and x not in b'<>%\\' for x in en)
        assert 0<len(en)<=(19 if option else 46)
        assert sum(widths[x-32] for x in en)<=(192 if option else 544)
        rows[i]=(op,n,en,p)
        used.add(key)
    return rows


def verify(slot,old,new):
    assert len(old)==len(new)
    for i,(op,n,v,_) in enumerate(old):
        assert new[i][:2]==(op,n)
        if i not in FIELDS[slot]:assert new[i][2]==v
    def at(*args):return [value(new,i) for i in args]
    if slot==14:
        assert at(64,67,69,71)==[b'print',b'npc_follow',b'pas',b'act']
    elif slot==18:
        assert at(24,45,48)==[b'act_select',b'%186A',b'select_str']
    elif slot==69:
        assert at(19,50,52,55,58,81)==[b'select2',b'index',b'select_str',b'%375A',b'index',b'select']
        assert len(set(at(*FIELDS[slot][2:])))==12
    elif slot==70:
        assert at(18,35,38,1972,1976,1980,1984,1995,1999,2004)==[
            b'pas',b'%405A',b'select_str',b'%406A',b'act',b'%406B',b'pas',b'%406C',b'act',b'pass_item']
    elif slot==71:
        assert value(new,28)==value(new,57)
        assert at(26,35,55,73,2092,2096,2103,2107,2112)==[
            b'act',b'%206A',b'pas',b'%206B',b'%200A',b'act',b'%200B',b'pas',b'exchg_item']
    elif slot==72:
        assert at(26,43,46,2723,2727,2731,2735,2746,2750,2755)==[
            b'act',b'%205A',b'select_str',b'%191B',b'act',b'%191C',b'pas',b'%191A',b'act',b'pass_item']
