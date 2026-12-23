"""Relocate display strings and add a caller binding to one script block."""
import hashlib
from gpo import WORK,load
from cs_lunch import value
from cs_pair import caller


def check_tree(rows,insert,parent):
    # Prefix instructions count children, including the inserted binding.
    stack=[]
    for i,(_,argc,_,_) in enumerate(rows):
        if i:
            assert stack
            if i==insert:assert stack[-1][0]==parent
            stack[-1][1]-=1
        stack.append([i,argc])
        while stack and not stack[-1][1]:stack.pop()
    assert not stack


def binding(rows,spec):
    call=caller(spec.BINDING[-1])
    for i,target in spec.REFERENCES.items():
        op,arg,v,p=call[i]
        assert target<spec.BINDING[2] and rows[target][2]==v
        call[i]=(op|0x8000,arg,target,p)
    return call


def convert(source,b,changes,used,spec):
    parent,arity,insert,_=spec.BINDING
    from cs_bytecode import parse
    assert hashlib.sha256(source).hexdigest()==spec.SHA
    rows=parse(source)
    check_tree(rows,insert,parent)
    assert rows[parent][:2]==(8,arity) and value(rows,insert)==b'bup_on'
    widths=load(WORK/'ui/widths.json')['24']
    result=[]
    call=binding(rows,spec)
    for i,(op,arg,v,p) in enumerate(rows):
        if i==parent:arg+=1
        if i==insert:result.extend(call)
        if op&32768 and v>=insert:v+=len(call)
        if i in spec.FIELDS:
            assert (op,arg)==(0x15a,0) and not v.isascii()
            key=f'11906:{b+p:06x}'
            en=changes[key].encode('ascii')
            assert en.count(b'\\')==en.count(br'\n')==v.count(br'\n')
            short=i in spec.SHORT
            for line in en.split(br'\n'):
                assert line and all(32<=c<=126 and c not in b'<>%' for c in line)
                assert len(line)<=(19 if short else 46)
                assert sum(widths[c-32] for c in line)<=(192 if short else 544)
            v=en
            used.add(key)
        result.append((op,arg,v,p))
    return result


def verify(old,new,spec):
    parent,_,insert,_=spec.BINDING
    check_tree(new,insert,parent)
    assert len(new)==len(old)+8
    assert [r[:3] for r in new[insert:insert+8]]==[r[:3] for r in binding(old,spec)]
    def moved(i):return i+8 if i>=insert else i
    for i,(op,arg,v,_) in enumerate(old):
        dest=moved(i)
        assert new[dest][:2]==(op,arg+(i==parent))
        if op&32768:assert new[dest][2]==moved(v)
        elif i not in spec.FIELDS:assert new[dest][2]==v
    spec.verify(lambda i:value(new,moved(i)),new)
