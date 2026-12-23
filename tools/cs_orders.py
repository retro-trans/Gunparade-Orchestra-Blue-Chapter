"""CS105 training orders. Preserve the keys consumed by kunren and param."""
import hashlib

START='11906:00dd56'
SHA='f02b89a1c08441ad5923b4a6f79ad874f286356b7255bcbbee984ab1bf15f7f4'
SKILLS=tuple(range(53,88,2))
STATS=tuple(range(151,168,2))
RESULTS=(*range(189,330,20),342)
FIELDS=(30,32,34,36,*SKILLS,104,105,*STATS,*RESULTS)
# The skill order and both parameter lookups read select_str. It now
# contains a display label. Read the original key at the same index.
READS={118:4,126:4,356:23}


def convert(source,rows,b,changes,used):
    assert hashlib.sha256(source).hexdigest()==SHA
    assert rows[2][2]==b'CS_105_001' and rows[3][:3]==(3,0,b'')
    assert rows[40][:3]==(0x79,0,b'select') and rows[103][2]==b'select_str'
    # Declare two local arrays in the first function, before execute.
    # Same encoding as the string tables in CS_025_004.
    out=rows[:3]+[(3,2,b'',0)]
    keys={}
    for name,items in [(b'skill_id',SKILLS),(b'stat_id',STATS)]:
        out.append((0x64,len(items),name,0))
        for i in items:
            keys[i]=len(out)
            out.append(rows[i])
    assert len(out)==33
    index={i:i for i in range(4)}
    for i in range(4,len(rows)):
        op,arg,v,p=rows[i]
        index[i]=len(out)
        if i in FIELDS:
            assert (op,arg)==(0x15a,0) and not v.isascii()
            key=f'11906:{b+p:06x}'
            v=changes[key].encode('ascii')
            assert v.strip() and all(32<=t<=126 and t not in b'<>%\\' for t in v)
            used.add(key)
        elif i in READS:
            assert (op,arg,v)==(0x18,1,b'')
            out.extend([(0x8077,1,READS[i],0),(0x14,1,b'',0)])
        elif i-1 in READS:
            assert (op,arg,v)==(0x8079,0,103)
            v=index[40]
        elif op&0x8000:
            if v in keys:
                assert v in STATS and i in (*range(196,337,20),349)
                v=keys[v]
            else:
                v=index[v]
        out.append((op,arg,v,p))
    return out


def verify(old,new):
    # Decode the three reads independently and resolve all menu indices.
    def resolved(rows,i):
        op,arg,v,_=rows[i]
        return (op&32767,arg,rows[v][2] if op&32768 else v)
    assert len(new)==len(old)+35
    assert new[3][:3]==(3,2,b'')
    assert new[4][:3]==(0x64,18,b'skill_id')
    assert new[23][:3]==(0x64,9,b'stat_id')
    assert len({resolved(new,i+29)[2] for i in SKILLS})==18
    assert len({resolved(new,i+33)[2] for i in STATS})==9
    for n in range(18):
        assert resolved(new,5+n)==resolved(old,53+n*2)
    for n,ref in enumerate((*range(196,337,20),349)):
        assert resolved(new,24+n)==resolved(old,151+n*2)==resolved(new,ref+33)
    for pos,name in [(147,b'skill_id'),(157,b'skill_id'),(389,b'stat_id')]:
        assert [resolved(new,pos+k) for k in range(4)]==[
            (0x77,1,name),(0x14,1,b''),(0x18,1,b''),(0x79,0,b'select')]
    for i in range(len(old)):
        if i==3 or i in FIELDS or i in READS or i-1 in READS:continue
        j=i+29*(i>=4)+2*sum(i>x for x in READS)
        if i in (49,51,147,149):
            assert new[j][:3]==(0x815a,0,old[i][2]+29)
        else:
            assert resolved(old,i)==resolved(new,j),(i,j)
