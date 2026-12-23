"""Reviewed display operands in the NPC and player conversation scripts."""
import hashlib
import re
import struct
from gpo import load, WORK

FILES={11903:'CSNNAQA.BIN',11904:'CSNPAQA.BIN'}
SLOTS={i:{} for i in (*FILES,11906)}
for stamp,record in load(WORK/'ui/cs-npc.json').items():
    member,j=map(int,stamp.split(':'))
    SLOTS[member][j]=record
START='11906:02e5de'
COUNT={i:sum(len(fields) for _,fields in group.values()) for i,group in SLOTS.items()}
assert COUNT=={11903:3,11904:270,11906:3}


def convert(member,j,source,start,targets,used):
    from cs_bytecode import parse
    from cs_lunch import value
    digest,indices=SLOTS[member][j]
    assert hashlib.sha256(source).hexdigest()==digest
    before=parse(source)
    result=before.copy()
    widths=load(WORK/'ui/widths.json')['24']
    for i in indices:
        op,arg,v,p=before[i]
        assert (op,arg)==(0x15a,0) and not v.isascii()
        k=f'{member}:{start+p:06x}'
        en=targets[k]
        assert re.fullmatch(r'[ -~]+',en) and not set('<>%|')&set(en),k
        assert en.count('\\')==en.count(r'\n')==v.count(br'\n'),k
        for line in en.split(r'\n'):
            assert len(line)<=46 and sum(widths[ord(c)-32] for c in line)<=544,k
        result[i]=(op,arg,en.encode('ascii'),p)
        used.add(k)
    # Test the actor and recipient separately. The same event takes either
    # an actor's name or a pronoun, according to which script initiated it.
    if j==124:
        i=77 if member==11904 else 143
        assert value(result,i-4)==b'set_txtchg'
        assert (value(result,i-2),value(result,i))==(
            (b'%071B',b'you') if member==11904 else (b'%071A',b'You'))
    for i,(op,arg,v,p) in enumerate(before):
        # Index references are unchanged, including menu label comparisons.
        if i not in indices:assert result[i]==before[i]
        if (v if op&0x8000 else i) not in indices:
            assert value(result,i)==value(before,i)
    return result


def rebuild(member,name,data,targets):
    from cs_bytecode import sections,encode,parse
    assert FILES[member]==name
    out=bytearray(data[:620])
    used=set()
    old=list(sections(member,data))
    for j,b,c in old:
        struct.pack_into('<I',out,4*j,len(out))
        if j in SLOTS[member]:
            out+=encode(convert(member,j,data[b:c],b,targets,used))
        else:out+=data[b:c]
    assert used==set(targets) and len(used)==COUNT[member]
    out=bytes(out)
    new=list(sections(member,out))
    assert len(old)==len(new)
    for (j,b,c),(k,u,v) in zip(old,new):
        assert j==k
        if j not in SLOTS[member]:
            assert data[b:c]==out[u:v]
            continue
        before=parse(data[b:c])
        after=parse(out[u:v])
        assert len(before)==len(after) and encode(after)==out[u:v]
        for (op,arg,z,p),row in zip(before,after):
            key=f'{member}:{b+p:06x}'
            expected=targets[key].encode('ascii') if key in targets else z
            assert row[:3]==(op,arg,expected)
    return out
