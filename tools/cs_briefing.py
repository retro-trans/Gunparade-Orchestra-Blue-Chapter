"""Reviewed display operands for object inspection and homeroom choices."""
import hashlib
from gpo import WORK,load

START='11906:0b1168'
FIELDS={
    115:(595,606,617,628,639,650,655,1130,1146,1156,1326,1356,2434,2450,
         2460,2556,2590,2606,2616,2743),
    135:(150,2131,2133,2135,2260,2262,3553,3555,3557,8177,8179),
}
COUNT=sum(map(len,FIELDS.values()))
DIGEST={
    115:'f69dc75bc52f60b66ce7da73a4457fc2a82675bb0008e93cdf7ea738de9ff767',
    135:'91b6d1062b880147309a55aec65a79454f50209527143ccabf7ccb1fac180336',
}


def slots(j,b,rows,original):
    assert hashlib.sha256(original).hexdigest()==DIGEST[j]
    assert rows[2][2]==(b'CS_118_001' if j==115 else b'CS_150_001')
    def literal(i):
        op,_,v,_=rows[i]
        return rows[v][2] if op&32768 else v
    if j==115:
        # day_chk is read only by caption. The month strings feed %118A.
        assert [n for n in range(len(rows)) if literal(n)==b'day_chk']==[
            594,605,616,627,638,649,654,659]
        assert literal(656)==b'caption'
        for i in FIELDS[j][7:]:
            if i in (1326,1356,2556):
                assert literal(i-2)==(b'mess' if i==1356 else b'yes_no')
            elif i==2743:
                assert literal(i-4)==b'param_win_chr2'
            else:
                assert literal(i-4)==b'set_txtchg' and literal(i-2)==b'%118A'
    else:
        for call,n in ((2127,4),(2254,4),(3547,5),(8171,4)):
            assert literal(call)==b'select2' and rows[call][1]==n
            assert literal(call+4)==literal(2131)
    links={1326:[1959,2784],1356:[1989,2814],2131:[2258,3551,8175]}
    for i in FIELDS[j]:
        op,arg,v,p=rows[i]
        assert (op,arg)==(0x15a,0) and not v.isascii()
        assert [n for n,r in enumerate(rows) if r[2]==i]==links.get(i,[])
        yield i,f'11906:{b+p:06x}',v


def check_width(j,values):
    widths=load(WORK/'ui/widths.json')['24']
    for i,text in values.items():
        pixels=sum(widths[c-32] for c in text)
        assert pixels<=(220 if j==135 else 420) and len(text)<=46,(j,i,text,pixels)

