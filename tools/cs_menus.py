"""Fixed CS command labels. Each label precedes its script ID."""
import re
import struct
import corpus
from gpo import load, WORK

FILES={11905:('CSPC.BIN',155,483),11908:('CSSC.BIN',6,6)}


def labels(member,data):
    _,total,count=FILES[member]
    parts=corpus.sections(data)
    assert len(parts)==total
    result={}
    for a,b in parts:
        n=struct.unpack_from('<H',data,a+48)[0]
        assert n and b-a==50+92*n
        for j in range(n):
            p=a+52+92*j
            code=data[p+32:p+48].split(b'\0')[0]
            assert re.fullmatch(rb'CS_\d{3}_\d{3}',code),code
            original=data[p:p+32].split(b'\0')[0]
            assert 0<len(original)<32 and original.ljust(32,b'\0')==data[p:p+32]
            result[f'{member}:{p:06x}']=(p,code)
    assert len(result)==count
    return result


def compile_labels(member,name,data,changes):
    assert name==FILES[member][0]
    fields=labels(member,data)
    assert fields.keys()==changes.keys()
    out=bytearray(data)
    for key,(p,code) in fields.items():
        text=changes[key].encode('ascii')
        assert 0<len(text)<=20 and all(32<=b<=126 for b in text)
        out[p:p+32]=text.ljust(32,b'\0')
    return bytes(out)


def verify(member,original,compiled,targets):
    fields=labels(member,original)
    assert fields==labels(member,compiled)
    widths=load(WORK/'ui/widths.json')
    cursor=0
    peak={}
    for key,(p,code) in fields.items():
        assert original[cursor:p]==compiled[cursor:p]
        value=targets[key].encode('ascii')
        assert value.ljust(32,b'\0')==compiled[p:p+32]
        for size,w in widths.items():
            px=sum(w[c-32] for c in value)
            assert len(value)<=20 and px<=240,key
            peak[size]=max(peak.get(size,(0,'')),(px,key))
        cursor=p+32
    assert original[cursor:]==compiled[cursor:]
    print('Verified CS menu',member,len(fields),'labels, widest',peak)

