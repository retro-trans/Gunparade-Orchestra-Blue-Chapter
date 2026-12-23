"""SCPS-15110 inventory display fields. Keep all other AQA bytes intact."""
import hashlib
import re
import struct
import unicodedata
from gpo import load,WORK
from vwf import compact

SHA='2b107df7fc60ceecdab95be56fb3a37ec734e909d288d58eaea2e319ddbcae7f'
ROW=rb'(?m)^\ti(\d{3})\s+(-?\d+),\s*(\d+),\s*".*?;[\r]*$'

def fields(data):
    result=[]
    records=list(re.finditer(ROW,data))
    assert len(records)==489
    for i,m in enumerate(records):
        assert int(m[1])==int(m[3])==i
        values=list(re.finditer(rb'"([^"]*)"',m[0]))
        assert len(values)==9
        for j in (1,2):
            r=values[j]
            if not r[1]:continue
            p=m.start()+r.start(1)
            result.append((p,p+len(r[1]),i,j,r[1]))
    assert len(result)==801 and sum(r[3]==1 for r in result)==489
    return result

def numbers(text):
    return re.findall(r'\d+',unicodedata.normalize('NFKC',text))

def compile_text(data,changes):
    assert hashlib.sha256(data).hexdigest()==SHA
    src=fields(data)
    out=bytearray(data)
    assert len(changes)==len(src)
    for p,q,i,j,old in reversed(src):
        key=f'11929:{p:06x}'
        en=changes[key]
        assert re.fullmatch(r'[ -~★]+',en) and not set('"%<>|')&set(en),key
        assert '\\' not in en.replace(r'\n','')
        jp=old.decode('932')
        assert [a.count('★') for a in jp.split(r'\n')]==[a.count('★') for a in en.split(r'\n')],key
        # Four wording differences. One piece, an hour, Type 0, one shot.
        if (i,j) not in {(23,1),(107,2),(450,1),(471,1)}:
            assert numbers(jp)==numbers(en),key
        v=en.encode('932')
        assert 0<len(v)<=78,key
        out[p:q]=v
    verify(data,bytes(out),changes)
    return bytes(out)

def verify(before,after,changes):
    # Reverse only the two display columns, then compare the entire member.
    src=fields(before)
    out=bytearray(after)
    widths=load(WORK/'ui/widths.json')
    maxima={18:0,24:0}
    for a,b in reversed(list(zip(src,fields(after)))):
        p,q,i,j,old=a
        x,y,n,t,v=b
        assert (i,j)==(n,t)
        value=changes[f'11929:{p:06x}']
        assert v==value.encode('932')
        for part in value.split(r'\n'):
            assert part.strip() and len(part.encode('932'))<=46
            for size in maxima:
                w=widths[str(size)]
                width=sum(size if c=='★' else w[ord(c)-32] for c in part)
                maxima[size]=max(maxima[size],width)
        out[x:y]=old
    assert out==before
    print('Verified 489 item descriptions, 312 results and original keys, widest',maxima)

def pack(x,data):
    assert x.id==11929 and x.blocks==2 and x.stored==26624
    chunks=[]
    for block,span in enumerate((18432,8192)):
        part=data[block*65536:(block+1)*65536]
        lz=compact(part)
        n=len(part)
        assert len(lz)+16<=span,(block,len(lz))
        hdr=struct.pack('<iIII',-span,n,n,len(lz))
        chunks.append((hdr+lz).ljust(span,b'\0'))
    assert n+65536==len(data)
    return b''.join(chunks),2
