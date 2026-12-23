"""Inspect the compiled CS archives and relocate reviewed display literals."""
import collections
import struct
import cs_npc
import cs_prompts
import cs_training
import cs_orders
import cs_class
import cs_briefing
import cs_chat
import cs_lunch
import cs_dining
import cs_combat
import cs_guides
import cs_pair
import cs_bowling
import cs_duel
import cs_gifts
import cs_meeting
import cs_requests
import cs_party
import cs_outings
import cs_tv
import cs_date
import cs_jealousy
import cs_karaoke
import cs_work
import cs_walk_home
import cs_caller
from gpo import WORK, load
from gpo import DATA, archive, original, readat, unpack

CALLER_SCRIPTS={m.SLOT:m for m in (cs_bowling,cs_duel,cs_work,cs_walk_home)}
SLOTS={11903:155,11904:155,11906:155,11909:6}
# Slot -> first function, zero-based instruction range, display argument.
ANSWERS={
    64:(b'CS_096_001',35,44,b'%094C'),
    66:(b'CS_094_001',85,86,b'%094A'),
    67:(b'CS_095_001',42,74,b'%094B'),
}
TOPICS=(*range(850,1067,12),1076)
TOPIC_START='11906:0bc6ec'


def sections(member,data):
    count=SLOTS[member]
    starts=[(j,v) for j,v in enumerate(struct.unpack_from(f'<{count}I',data)) if v]
    assert starts[0][1]==count*4
    for (j,b),(_,c) in zip(starts,starts[1:]+[(None,len(data))]):
        assert b<c<=len(data)
        yield j,b,c


def parse(s):
    """Resolve references to instruction indices so moved strings compare exactly."""
    n,=struct.unpack_from('<I',s)
    values={}
    rows=[]
    p=4
    for i in range(n):
        op,arg=struct.unpack_from('<HH',s,p)
        p+=4
        if op&0x8000:
            offset=struct.unpack_from('<H',s,p)[0]+((arg>>12)<<16)
            assert offset in values,(i,p,offset)
            rows.append((op,arg&4095,values[offset],p))
            p+=2
        else:
            end=s.index(0,p)
            values[p]=i
            rows.append((op,arg,s[p:end],p))
            p=end+1
    assert p==len(s)
    return rows


def encode(rows):
    result=bytearray(struct.pack('<I',len(rows)))
    offsets={}
    for i,(op,arg,v,_) in enumerate(rows):
        if op&0x8000:
            pos=offsets[v]
            assert pos<1<<20 and arg<4096
            result.extend(struct.pack('<HHH',op,arg|((pos>>16)<<12),pos&65535))
        else:
            result.extend(struct.pack('<HH',op,arg))
            offsets[i]=len(result)
            assert b'\0' not in v
            result.extend(v+b'\0')
    return bytes(result)


def slots(j,b,rows):
    if j in cs_briefing.FIELDS:
        yield from cs_briefing.slots(j,b,rows,encode(rows))
        return
    if j==121:
        assert rows[2][2]==b'CS_025_001' and rows[848][2]==b'%170A'
        refs={v for op,_,v,_ in rows if op&0x8000}
        for i in TOPICS:
            op,arg,v,p=rows[i]
            assert (op,arg)==(0x15a,0) and not v.isascii() and i not in refs
            assert rows[i-2][2]==(848 if i!=850 else b'%170A')
            call=rows[i-4]
            assert call[0]&0x7fff==0x69 and call[1]==2
            assert (rows[call[2]][2] if call[0]&0x8000 else call[2])==b'set_txtchg'
            yield i,f'11906:{b+p:06x}',v
        return
    name,start,stop,token=ANSWERS[j]
    assert rows[2][2]==name and any(v==token for _,_,v,_ in rows)
    if j!=66:
        assert rows[start-1][:3]==(0x64,stop-start,b'textHuman' if j==64 else b'answer_txt')
    else:
        assert rows[83][2]==token
    refs={v for op,_,v,_ in rows if op&0x8000}
    for i in range(start,stop):
        op,arg,v,p=rows[i]
        assert (op,arg)==(0x15a,0) and not v.isascii() and i not in refs
        yield i,f'11906:{b+p:06x}',v


def rebuild(data,changes):
    """Relocate reviewed functions only. Retain all other slots verbatim."""
    training='11906:06e3d3' in changes
    topics=TOPIC_START in changes
    orders=cs_orders.START in changes
    classes=cs_class.START in changes
    out=bytearray(data[:620])
    used=set()
    for j,b,c in sections(11906,data):
        struct.pack_into('<I',out,j*4,len(out))
        if j in cs_npc.SLOTS[11906] and cs_npc.START in changes:
            out.extend(encode(cs_npc.convert(11906,j,data[b:c],b,changes,used)))
            continue
        if j in cs_prompts.SLOTS and cs_prompts.START in changes:
            out.extend(encode(cs_prompts.convert(j,data[b:c],b,changes,used)))
            continue
        if j==cs_combat.SLOT and cs_combat.START in changes:
            out.extend(encode(cs_combat.convert(data[b:c],b,changes,used)))
            continue
        if j in cs_guides.FIELDS and cs_guides.START in changes:
            out.extend(encode(cs_guides.convert(j,data[b:c],b,changes,used)))
            continue
        if j in cs_pair.SHA and cs_pair.START in changes:
            out.extend(encode(cs_pair.convert(j,data[b:c],b,changes,used)))
            continue
        if j in CALLER_SCRIPTS and CALLER_SCRIPTS[j].START in changes:
            spec=CALLER_SCRIPTS[j]
            out.extend(encode(cs_caller.convert(data[b:c],b,changes,used,spec)))
            continue
        if j==cs_jealousy.SLOT and cs_jealousy.START in changes:
            out.extend(encode(cs_jealousy.convert(data[b:c],b,changes,used)))
            continue
        if j==cs_gifts.SLOT and cs_gifts.START in changes:
            out.extend(encode(cs_gifts.convert(data[b:c],b,changes,used)))
            continue
        if j in cs_party.SHA and cs_party.START in changes:
            out.extend(encode(cs_party.convert(j,data[b:c],b,changes,used)))
            continue
        if j==cs_tv.SLOT and cs_tv.START in changes:
            out.extend(encode(cs_tv.convert(data[b:c],b,changes,used)))
            continue
        if j==cs_date.SLOT and cs_date.START in changes:
            out.extend(encode(cs_date.convert(data[b:c],b,changes,used)))
            continue
        if j in cs_outings.SHA and cs_outings.START in changes:
            out.extend(encode(cs_outings.convert(j,data[b:c],b,changes,used)))
            continue
        if j in cs_karaoke.SLOTS and cs_karaoke.START in changes:
            out.extend(encode(cs_karaoke.convert(j,data[b:c],b,changes,used)))
            continue
        if j in cs_requests.FIELDS and cs_requests.START in changes:
            out.extend(encode(cs_requests.convert(j,data[b:c],b,changes,used)))
            continue
        if j==cs_meeting.SLOT and cs_meeting.START in changes:
            out.extend(encode(cs_meeting.convert(data[b:c],b,changes,used)))
            continue
        if j in cs_dining.FIELDS and cs_dining.START in changes:
            out.extend(encode(cs_dining.convert(j,data[b:c],b,changes,used)))
            continue
        if j==cs_lunch.SLOT and cs_lunch.START in changes:
            out.extend(encode(cs_lunch.convert(data[b:c],parse(data[b:c]),b,changes,used)))
            continue
        if cs_chat.enabled(j,changes):
            rows=parse(data[b:c])
            _,updates,keys=cs_chat.fields(j,data[b:c],rows,b,changes)
            used.update(keys)
            for i,r in updates.items():rows[i]=r
            out.extend(encode(rows))
            continue
        if classes and j==126:
            out.extend(encode(cs_class.convert(data[b:c],parse(data[b:c]),b,changes,used)))
            continue
        if orders and j==3:
            rows=parse(data[b:c])
            out.extend(encode(cs_orders.convert(data[b:c],rows,b,changes,used)))
            continue
        if training and j in cs_training.FIELDS:
            rows=parse(data[b:c])
            updates=cs_training.edits(j,b,data[b:c],rows,changes,used)
            for i,r in updates.items():
                rows[i]=r
            out.extend(encode(rows))
            continue
        if j not in ANSWERS and not (cs_briefing.START in changes and j in cs_briefing.FIELDS) and not (j==121 and topics):
            out.extend(data[b:c])
            continue
        rows=parse(data[b:c])
        for i,key,v in slots(j,b,rows):
            op,arg,_,p=rows[i]
            text=changes[key].encode('ascii')
            assert text and all(32<=r<=126 and r not in b'<>%\\' for r in text)
            rows[i]=(op,arg,text,p)
            used.add(key)
        out.extend(encode(rows))
    expected=42+training*cs_training.COUNT+topics*len(TOPICS)+orders*len(cs_orders.FIELDS)
    expected+=(cs_prompts.START in changes)*cs_prompts.COUNT
    expected+=(cs_npc.START in changes)*cs_npc.COUNT[11906]
    expected+=classes*len(cs_class.FIELDS)+(cs_briefing.START in changes)*cs_briefing.COUNT
    expected+=(cs_chat.START in changes)*cs_chat.COUNT
    expected+=sum(cs_chat.enabled(j,changes) for j in cs_chat.OTHER)
    expected+=(cs_pair.START in changes)*len(cs_pair.FIELDS)
    expected+=sum(len(m.FIELDS) for m in CALLER_SCRIPTS.values() if m.START in changes)
    expected+=(cs_jealousy.START in changes)*len(cs_jealousy.FIELDS)
    expected+=(cs_party.START in changes)*cs_party.COUNT
    expected+=(cs_outings.START in changes)*cs_outings.COUNT
    expected+=(cs_tv.START in changes)*len(cs_tv.FIELDS)
    expected+=(cs_date.START in changes)*len(cs_date.FIELDS)
    expected+=(cs_karaoke.START in changes)*cs_karaoke.COUNT
    expected+=(cs_requests.START in changes)*cs_requests.COUNT
    expected+=(cs_meeting.START in changes)*len(cs_meeting.FIELDS)
    expected+=(cs_gifts.START in changes)*len(cs_gifts.FIELDS)
    expected+=(cs_guides.START in changes)*cs_guides.COUNT
    expected+=(cs_combat.START in changes)*len(cs_combat.FIELDS)
    expected+=(cs_dining.START in changes)*cs_dining.COUNT
    expected+=(cs_lunch.START in changes)*len(cs_lunch.FIELDS)
    assert used==set(changes) and len(used)==expected
    verify(data,bytes(out),changes)
    return bytes(out)


def verify(a,z,changes):
    edits=0
    keys=set()
    before=list(sections(11906,a))
    after=list(sections(11906,z))
    assert len(before)==len(after)==155
    for (j,b,c),(jj,u,v) in zip(before,after):
        assert j==jj
        if j in cs_npc.SLOTS[11906] and cs_npc.START in changes:
            expected=cs_npc.convert(11906,j,a[b:c],b,changes,keys)
            assert encode(expected)==z[u:v] and encode(parse(z[u:v]))==z[u:v]
            continue
        if j in cs_prompts.SLOTS and cs_prompts.START in changes:
            expected=cs_prompts.convert(j,a[b:c],b,changes,keys)
            assert encode(expected)==z[u:v] and encode(parse(z[u:v]))==z[u:v]
            continue
        if j==cs_combat.SLOT and cs_combat.START in changes:
            expected=cs_combat.convert(a[b:c],b,changes,keys)
            assert encode(expected)==z[u:v]
            cs_combat.verify(parse(z[u:v]))
            continue
        if j in cs_guides.FIELDS and cs_guides.START in changes:
            expected=cs_guides.convert(j,a[b:c],b,changes,keys)
            assert encode(expected)==z[u:v]
            cs_guides.verify(j,parse(z[u:v]))
            continue
        if j in cs_pair.SHA and cs_pair.START in changes:
            expected=cs_pair.convert(j,a[b:c],b,changes,keys)
            assert encode(expected)==z[u:v]
            cs_pair.verify(j,parse(a[b:c]),parse(z[u:v]))
            continue
        if j in CALLER_SCRIPTS and CALLER_SCRIPTS[j].START in changes:
            spec=CALLER_SCRIPTS[j]
            expected=cs_caller.convert(a[b:c],b,changes,keys,spec)
            assert encode(expected)==z[u:v]
            cs_caller.verify(parse(a[b:c]),parse(z[u:v]),spec)
            continue
        if j==cs_jealousy.SLOT and cs_jealousy.START in changes:
            expected=cs_jealousy.convert(a[b:c],b,changes,keys)
            assert encode(expected)==z[u:v]
            cs_jealousy.verify(parse(a[b:c]),parse(z[u:v]))
            continue
        if j==cs_gifts.SLOT and cs_gifts.START in changes:
            expected=cs_gifts.convert(a[b:c],b,changes,keys)
            assert encode(expected)==z[u:v]
            cs_gifts.verify(parse(a[b:c]),parse(z[u:v]))
            continue
        if j in cs_party.SHA and cs_party.START in changes:
            expected=cs_party.convert(j,a[b:c],b,changes,keys)
            assert encode(expected)==z[u:v]
            continue
        if j==cs_tv.SLOT and cs_tv.START in changes:
            expected=cs_tv.convert(a[b:c],b,changes,keys)
            assert encode(expected)==z[u:v]
            cs_tv.verify(parse(z[u:v]))
            continue
        if j==cs_date.SLOT and cs_date.START in changes:
            expected=cs_date.convert(a[b:c],b,changes,keys)
            assert encode(expected)==z[u:v]
            assert encode(parse(z[u:v]))==z[u:v]
            continue
        if j in cs_outings.SHA and cs_outings.START in changes:
            expected=cs_outings.convert(j,a[b:c],b,changes,keys)
            assert encode(expected)==z[u:v]
            continue
        if j in cs_karaoke.SLOTS and cs_karaoke.START in changes:
            expected=cs_karaoke.convert(j,a[b:c],b,changes,keys)
            assert encode(expected)==z[u:v]
            cs_karaoke.check(j,parse(a[b:c]),parse(z[u:v]))
            continue
        if j in cs_requests.FIELDS and cs_requests.START in changes:
            expected=cs_requests.convert(j,a[b:c],b,changes,keys)
            assert encode(expected)==z[u:v]
            cs_requests.verify(j,parse(a[b:c]),parse(z[u:v]))
            continue
        if j==cs_meeting.SLOT and cs_meeting.START in changes:
            expected=cs_meeting.convert(a[b:c],b,changes,keys)
            assert encode(expected)==z[u:v]
            cs_meeting.verify(parse(a[b:c]),parse(z[u:v]))
            continue
        if j in cs_dining.FIELDS and cs_dining.START in changes:
            expected=cs_dining.convert(j,a[b:c],b,changes,keys)
            assert encode(expected)==z[u:v] and encode(parse(z[u:v]))==z[u:v]
            continue
        if j==cs_lunch.SLOT and cs_lunch.START in changes:
            original_rows=parse(a[b:c])
            assert encode(cs_lunch.convert(a[b:c],original_rows,b,changes,keys))==z[u:v]
            cs_lunch.verify(original_rows,parse(z[u:v]))
            continue
        if cs_chat.enabled(j,changes):
            original_rows=parse(a[b:c])
            new=parse(z[u:v])
            _,updates,ids=cs_chat.fields(j,a[b:c],original_rows,b,changes)
            assert len(new)==len(original_rows)
            for i,r in enumerate(new):
                assert r[:3]==updates.get(i,original_rows[i])[:3],(j,i)
            keys.update(ids)
            continue
        if j==126 and cs_class.START in changes:
            original_rows=parse(a[b:c])
            new=parse(z[u:v])
            expected=cs_class.convert(a[b:c],original_rows,b,changes,keys)
            assert encode(expected)==z[u:v]
            cs_class.verify(original_rows,new,load(WORK/'ui/widths.json')['24'])
            continue
        if j==3 and cs_orders.START in changes:
            original_rows=parse(a[b:c])
            new=parse(z[u:v])
            expected=cs_orders.convert(a[b:c],original_rows,b,changes,keys)
            assert encode(expected)==z[u:v]
            cs_orders.verify(original_rows,new)
            continue
        if '11906:06e3d3' in changes and j in cs_training.FIELDS:
            original_rows=parse(a[b:c])
            new=parse(z[u:v])
            assert len(original_rows)==len(new)
            changes_by_id=cs_training.edits(j,b,a[b:c],original_rows,changes,keys)
            for i,r in enumerate(new):
                assert r[:3]==changes_by_id.get(i,original_rows[i])[:3],(j,i)
            cs_training.verify(j,original_rows,new)
            continue
        if j not in ANSWERS and not (cs_briefing.START in changes and j in cs_briefing.FIELDS) and not (j==121 and TOPIC_START in changes):
            assert a[b:c]==z[u:v]
            continue
        original_rows=parse(a[b:c])
        new=parse(z[u:v])
        assert len(original_rows)==len(new)
        replacements={i:changes[k].encode('ascii') for i,k,_ in slots(j,b,original_rows)}
        for i,((op,arg,value,_),r) in enumerate(zip(original_rows,new)):
            assert r[:3]==(op,arg,replacements.get(i,value)),(j,i)
        if j in cs_briefing.FIELDS:cs_briefing.check_width(j,replacements)
        edits+=len(replacements)
    assert edits==42+(cs_briefing.START in changes)*cs_briefing.COUNT+(TOPIC_START in changes)*len(TOPICS) and edits+len(keys)==len(changes)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions required.')
    with original().open('rb') as f:
        files=archive(f)
        for member in SLOTS:
            x=files[member]
            data=unpack(readat(f,DATA+x.offset,x.stored),x)
            counts=collections.Counter()
            for j,b,c in sections(member,data):
                rows=parse(data[b:c])
                assert encode(rows)==data[b:c]
                counts.update(dict(sections=1,instructions=len(rows),
                                   references=sum(bool(r[0]&0x8000) for r in rows)))
                if member==11906 and (j in ANSWERS or j==121 or j in cs_briefing.FIELDS):
                    sample=list(slots(j,b,rows))
                    print(j,len(sample),sample[0][1],sample[-1][1])
            print(member,dict(counts))

