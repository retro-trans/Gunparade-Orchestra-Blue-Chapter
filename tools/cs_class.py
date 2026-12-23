"""Player timetable and attended-class menus, CSPCAQA slot 126."""
import hashlib

START='11906:0c5bb3'
SHA='f0f3503550c8deb5f017e964056000fdcea34d597b8a0852d2441d5b99a91e99'
SUBJECTS=(5,6,7,8,9,11,12,13,14,17,18,20,21,24,35,497)
FIELDS=SUBJECTS+(673,677,679,685,687,706,714,716,718,2012,2013,2015,2017,2025,2027,2504)
CAUSES=(1124,1133,1142)


def convert(source,rows,b,changes,used):
    assert hashlib.sha256(source).hexdigest()==SHA
    assert rows[2][2]==b'CS_028_001' and len(rows)==3571
    out=list(rows)
    for i in FIELDS:
        op,arg,v,p=rows[i]
        assert (op,arg)==(0x15a,0) and not v.isascii()
        key=f'11906:{b+p:06x}'
        text=changes[key].encode('ascii')
        assert text and all(32<=t<127 and t not in b'<>%' for t in text)
        assert text.count(b'\\')==text.count(br'\n')==int(i in (679,687))
        out[i]=(op,arg,text,p)
        used.add(key)
    # The lesson variables are local. Their comparisons in the two grading
    # switches follow the renamed table literals. The external PE event
    # must receive its original key and one of three original effort values.
    for i in CAUSES:
        assert rows[i][:3]==(0x815a,0,24)
        out[i]=rows[24]
    return out


def verify(old,new,widths):
    def value(i,r=new):
        op,_,v,_=r[i]
        return r[v][2] if op&32768 else v
    assert len(old)==len(new)
    for i,row in enumerate(new):
        if i in FIELDS:
            assert row[:2]==old[i][:2] and row[2].isascii()
        elif i in CAUSES:
            assert value(i-2)==b'set_cau'
            assert value(i)==value(i,old)==old[24][2]
            assert value(i+2)==value(i+2,old)
        else:
            assert row[:3]==old[i][:3],i
    assert value(697)==value(677) and value(709)==value(673)
    assert len(set(map(value,SUBJECTS)))==16
    for i in (486,1031,1248,1441,1991,2183,2276,2480,2530,2652,2721):
        assert value(i)==b'PE'
    for i in (1260,2002,2491,2663,2733):
        assert value(i)==b'Health'
    for i in (677,685,714,716,718,2025,2027):
        assert len(value(i))<=19
    def check(text):
        for line in text.split(br'\n'):
            assert len(line)<=46 and sum(widths[c-32] for c in line)<=544,line
    for i in FIELDS:
        check(value(i))
    for i in SUBJECTS:
        check(value(i)+value(706))
        check(value(2012)+value(2013)+value(i)+value(2015))
    for base in range(4,35,6):
        for odd in (False,True):
            names=[value(i) for i in range(base+1,base+5)]
            if odd:names=[value(497) if n==value(24) else n for n in names]
            check(b'You took '+value(2504).join(names))

