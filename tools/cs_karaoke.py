"""CS137 genre choices and CS075's minimum-Friendship diagnostic."""
import hashlib
import cs_caller
from cs_lunch import value

START='11906:023798'
SLOTS=(11,59)
SHA='098bfcee81398882c0876762965e7154e68100323d6050e59ff586a62ab82018'
RUMOR_SHA='dee6f43d4121c9ca66d7a36c423fa376baa9b73a5164349db2f4abcf074ea233'
FIELDS=(74,151,153,161,171,181,191,364)
SHORT=FIELDS
COUNT=len(FIELDS)+1
BINDING=(6,8,7,b'%103A')
REFERENCES={}
# The inserted set_txtchg supplies the same four strings as these stock
# instructions. Reuse their bytes and point subsequent references directly
# at the first copy to keep the eighth compression block in place.
SHARE={24:12,25:13,26:14,353:7}


def convert(slot,source,b,changes,used):
    import cs_karaoke as spec
    from cs_bytecode import parse
    if slot==59:
        assert hashlib.sha256(source).hexdigest()==RUMOR_SHA
        rows=parse(source)
        op,n,v,p=rows[39]
        key=f'11906:{b+p:06x}'
        assert (op,n)==(0x15a,0) and changes[key]=='Min'
        rows[39]=(op,n,b'Min',p)
        used.add(key)
        return rows
    assert slot==11
    rows=cs_caller.convert(source,b,changes,used,spec)
    cs_caller.verify(parse(source),rows,spec)
    for j,(op,n,v,p) in enumerate(rows):
        if j<15:continue
        i=j-8
        if i==147:
            assert (op,n,v)==(0x815a,0,148)
            rows[j]=(0x15a,0,b'Karaoke',p)
        elif i in SHARE:
            assert rows[SHARE[i]][:3]==(op,n,v)
            rows[j]=(op|32768,n,SHARE[i],p)
        elif op&32768 and v-8 in SHARE:
            rows[j]=(op,n,SHARE[v-8],p)
    return rows


def verify(at,new):
    assert at(14)==b'001' and at(72)==b'print'
    assert at(138)==b'set_bg' and at(145)==b'time_list2'
    assert at(355)==b'%137A' and at(358)==at(363)==at(437)==b'song_name'
    assert at(384)==b'title' and at(387)==b'str'
    assert at(736)==b'%137B' and at(740)==b'pas'
    genres=[at(i) for i in (151,161,171,181,191)]
    assert genres==[b'Pop',b'Hip-Hop',b'Rock',b'Anime',b'Enka']
    assert genres==[at(i) for i in (232,260,288,316,344)]
    assert at(438)==genres[-1] and at(442)==b'003_002' and at(446)==b'003_005'
    assert at(364)==b' Duet'
    assert [int(at(i)) for i in (236,264,292,320,348)]==list(range(28,33))
    assert all(at(i)==at(153) for i in (163,173,183,193))


def check(slot,old,new):
    if slot==59:
        assert len(old)==len(new)==258
        for i,row in enumerate(old):
            if i!=39:assert row[:3]==new[i][:3]
        def at(i):return value(new,i)
        assert at(37)==b'print' and at(39)==b'Min' and at(46)==b'worst'
        assert at(48)==at(209) and at(211)==b'-20'
        assert [at(i) for i in (9,64,78,178,220,243)]==[
            b'%119B',b'%119A',b'%119C',b'%120A',b'%095A',b'%121A']
        return
    assert len(new)==858
    cs_caller.check_tree(new,7,6)
    def moved(i):return i+8 if i>=7 else i
    def at(i):return value(new,moved(i))
    verify(at,new)
    assert at(147)==b'Karaoke' and at(140)==value(old,140)
    for i,(op,n,v,_) in enumerate(old):
        op2,n2,v2,_=new[moved(i)]
        assert op&32767==op2&32767 and n2==n+(i==6)
        if op2&32768:assert not new[v2][0]&32768
        if i not in FIELDS and i!=147:
            assert at(i)==(at(v) if op&32768 else v)
