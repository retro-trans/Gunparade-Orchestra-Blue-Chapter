"""Menu, visitor, ticket holder and meeting text in CS045 and CS117."""
import hashlib
import cs_party
from cs_pair import caller
from cs_lunch import value,roster
from cs_caller import check_tree
from gpo import load,WORK

SHA={129:'3d3d0611db73236c453a4a5499a12ac27011fa93cfebd603aa1f596ba10dce66',
     136:'d671b1b4856ca4348ff91f7d5c835b09aea8a96580b90003fca5264f55a0e4ec'}
START='11906:0cf972'
FIELDS={129:(106,108,110,112,114,356,524,670,801,*range(805,883,11),884),
        136:(62,385,397,997,1138,1256,*range(1260,1338,11),1339,1712)}
COUNT=sum(map(len,FIELDS.values()))
OPTIONS={129:(3168,3180),136:(3127,3139)}


def bind(token,variable):
    return [(0x69,2,b'set_txtchg',0),(0x16,1,b'',0),(0x15a,0,token,0),
            (0x16,1,b'',0),(0x14,1,b'',0),(0x77,0,variable,0)]


def lookup(name):
    return [(op,n,name if v==b'chara' else v,p) for op,n,v,p in roster(69)]


def additions(j):
    if j==136:
        return {853:(20,1,caller(b'%316B')),972:(889,1,bind(b'%316B',b'asobi_chara'))}
    # A visitor is cast2. The player, cast1, speaks both refusals.
    # Only the display copy of chara changes. The original is used for stats.
    copy=[(0x14,1,b'',0),(0x49b,2,b'',0),(0x77,0,b'missed',0),(0x77,0,b'chara',0)]
    return {10:(3,2,list(cs_party.cast_tables(False))),
            54:(41,1,bind(b'%085A',b'cast1')),
            351:(350,3,copy+lookup(b'missed')),
            456:(12,1,caller(b'%316B')),
            472:(12,1,[(op,n,b'pas' if v==b'act' else v,p) for op,n,v,p in caller(b'%316B')]),
            504:(12,2,lookup(b'pas_name'))}


def convert(j,source,b,changes,used):
    from cs_bytecode import parse
    assert hashlib.sha256(source).hexdigest()==SHA[j]
    rows=parse(source)
    add=additions(j)
    out=[]
    pos={}
    bg={i+2 for i in range(len(rows)) if value(rows,i)==b'set_bg'}
    assert len(bg)==8
    widths=load(WORK/'ui/widths.json')['24']
    first=805 if j==129 else 1260
    for i,(op,n,v,p) in enumerate(rows):
        if i in add:out.extend(add[i][2])
        pos[i]=len(out)
        n+=sum(inc for parent,inc,_ in add.values() if i==parent)
        if i in FIELDS[j]:
            assert (op,n)==(0x15a,0) and not v.isascii()
            k=f'11906:{b+p:06x}'
            v=changes[k].encode('ascii')
            short=i in range(first,first+78,11) or j==129 and i in (106,110,112,114)
            assert all(32<=x<=126 and x not in b'<>%\\' for x in v)
            assert 0<len(v)<=(19 if short else 46)
            assert sum(widths[x-32] for x in v)<=(192 if short else 544)
            used.add(k)
        elif i in bg:
            assert op==0x815a and v in FIELDS[j]
            op,v=0x15a,value(rows,i)
        elif j==129 and i==355:
            assert value(rows,i)==b'chara'
            op,v=0x77,b'missed'
        elif j==129 and i in range(671,798,21):
            assert v==524 and value(rows,i-1)==value(rows,670)
            op,v=0x15a,b' have the ticket.'
        elif op&32768:v=pos[v]
        out.append((op,n,v,p))
    def at(i):return value(out,pos[i])
    for i,(parent,_,z) in add.items():
        check_tree(out,pos[i]-len(z),pos[parent])
    for i,(op,n,v,_) in enumerate(rows):
        if i in FIELDS[j] or j==129 and (i==355 or i in range(671,798,21)):continue
        assert at(i)==(at(v) if op&32768 and i not in bg else value(rows,i)),i
    assert at(first-6)==b'select4'
    # The ticket check, destination jump and visible menu each have their own order.
    tickets,scene=(897,1091) if j==129 else (1352,1572)
    places=[at(first+i*11) for i in range(8)]
    assert places==[b'Aquarium',b'Cinema',b'Museum',b'Art Museum',b'Zoo',b'Botanical Garden',b'Amusement Park',b'Park']
    for i,z in enumerate((0,1,2,3,5,4,6,7)):
        assert at(tickets+20*i)==places[z]
    for i,z in enumerate((0,1,2,3,6,4,5,7) if j==129 else (0,1,2,3,6,4,5,8,7)):
        a=scene+20*i
        assert at(a+4)==b'%316A' and at(a)==at(a+6)==(places+[b'Pool'])[z]
    if j==129:
        assert at(50)==b'%045A' and at(53)==at(103)==b'cast2' and at(167)==at(227)==b'cast1'
        assert at(355)==b'missed' and at(323)==at(364)==b'chara'
        for i in range(7):
            assert at(523+21*i)==b'pas_name' and at(524+21*i)==b' has the ticket.'
            assert at(670+21*i)+at(671+21*i)==b'You have the ticket.'
    else:
        assert at(328)==b'%310C' and at(3464)==b'%316B' and at(3467)==b'chara'
    return out


def verify_names(data,slot=129):
    """Read the CS045 or CS040 tables and measure every ticket and no-show message."""
    import cs_bytecode as cb
    a,b=next((a,b) for j,a,b in cb.sections(11906,data) if j==slot)
    rows=cb.parse(data[a:b])
    def at(i):return value(rows,i)
    def table(key):
        i=next(i for i,(op,n,v,p) in enumerate(rows) if op==0x64 and v==key)
        assert rows[i][1]==69
        return [at(i+z) for z in range(1,70)]
    names=dict(zip(table(b'lunch_jp'),table(b'lunch_en')))
    assert len(names)==69
    messages=[at(i+1) for i in range(len(rows)-1)
              if at(i) in (b'missed',b'pas_name') and rows[i+1][0]&32767==0x15a]
    assert messages==[b' waited for you in vain!']+[b' has the ticket.']*7
    widths=load(WORK/'ui/widths.json')['24']
    for record in load(WORK/'glossary/characters.json'):
        name=names[record['game_name'].encode('932')]
        assert name.decode('ascii')==record['en'].split()[0]
        for suffix in messages:
            s=name+suffix
            assert len(s)<=46 and sum(widths[c-32] for c in s)<=544
    print('Verified 69 ticket holders and missed meetings in slot',slot)


def pages(i,rows,targets):
    import cs_chat
    a,b=OPTIONS[129 if i==11773 else 136]
    assert all(r['event']==rows[a]['event'] and r['cue']==rows[a]['cue'] for r in rows[a:b])
    cs_chat.check_pages(rows[:a]+rows[b:],targets)
    widths=load(WORK/'ui/widths.json')['24']
    for r in rows[a:b]:
        s=targets[r['id']]
        assert len(s)<=19 and sum(widths[ord(c)-32] for c in s)<=192,s
