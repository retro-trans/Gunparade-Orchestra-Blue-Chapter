"""CS064 random gift suggestions, including the generic socks fallback."""
import hashlib
from cs_lunch import value
from cs_caller import check_tree

SLOT=36
SHA='904d30b1715dea505c4051f831ffb874c9bdf09e7387ecf6a1a31d67643b873d'
START='11906:02e9b4'
# Only 364 feeds the gift message. The 32 answer_txt strings go to print.
FIELDS=(*range(5,37),364)
# Bind each response in its own function, regardless of the preceding branch.
BEFORE={415:((b'%393A',44),),452:((b'%055A',44),(b'%055B',49))}


def moved(i):
    return i+(8 if i>=415 else 0)+(16 if i>=452 else 0)


def convert(source,b,changes,used):
    from cs_bytecode import parse,encode
    assert hashlib.sha256(source).hexdigest()==SHA
    rows=parse(source)
    assert rows[414][:2]==(8,3) and rows[451][:2]==(8,2)
    assert [value(rows,i) for i in (43,44,49,383)]==[b'chr',b'act',b'pas',b'name']
    out=[]
    for i,(op,arg,v,p) in enumerate(rows):
        if i+1 in BEFORE:arg+=len(BEFORE[i+1])
        for token,who in BEFORE.get(i,()):
            # Copy the engine's existing chr.act.name assignment.
            binding=rows[393:401]
            binding[2]=(0x15a,0,token,0)
            binding[6]=(0x815c,0,who,0)
            out.extend(binding)
        if op&32768:v=moved(v)
        if i in FIELDS:
            assert (op,arg)==(0x15a,0) and not v.isascii()
            key=f'11906:{b+p:06x}'
            v=changes[key].encode('ascii')
            assert 0<len(v)<=30 and all(32<=c<=126 and c not in b'<>%\\' for c in v)
            used.add(key)
        out.append((op,arg,v,p))
    # Do not move later scripts across the full eighth LZSS block.
    assert len(encode(out))==len(source)
    return out


def verify(old,new):
    assert len(old)==460 and len(new)==484
    for i in BEFORE:
        check_tree(old,i,i-1)
        check_tree(new,moved(i-1)+1,moved(i-1))
    for i,(op,arg,v,_) in enumerate(old):
        row=new[moved(i)]
        assert row[:2]==(op,arg+len(BEFORE.get(i+1,())))
        if i not in FIELDS:assert row[2]==(moved(v) if op&32768 else v)
    def at(i):return value(new,moved(i))
    assert at(91)==b'print' and at(94)==b'answer_txt' and at(101)==b'random_item'
    assert at(364)==b'Socks' and at(367)==b'%391B' and at(370)==b'str'
    assert at(76)==b'%391A' and at(79)==b'chara_name'
    assert [at(i) for i in (386,408,423,445,459)]==[b'001',b'002',b'003',b'004',b'005']
    names=[(value(new,i+2),value(new,i+6)) for i in range(len(new))
           if value(new,i)==b'set_txtchg' and value(new,i+2) not in (b'%391A',b'%391B')]
    assert names==[(b'%391C',b'act'),(b'%392A',b'act'),(b'%393A',b'act'),
                   (b'%024A',b'act'),(b'%055A',b'act'),(b'%055B',b'pas')]


def check_gifts(rows,targets):
    """Verify name and item limits independently, using the actual labels."""
    import re
    from collections import Counter
    import hint_display
    from gpo import WORK,load

    widths=load(WORK/'ui/widths.json')['24']
    def pixels(s):return sum(widths[ord(c)-32] if ' '<=c<='~' else 24 for c in s)
    def size(s):return len(s.encode('932'))
    items=[r['en'] for r in load(WORK/'glossary/items.json')]+['Socks']
    names=[r['en'] for r in load(WORK/'glossary/characters.json')]+['Scipio Numa Bufuricola']
    assert len(rows)==600 and len(items)==490 and len(names)==70
    token=re.compile(r'%[0-9]{3}[A-Z]')
    lines=[]
    for r in rows:
        key=r['id']
        text=hint_display.typeset(key,targets[key]).strip('<>▽')
        lines.extend((key,line) for line in text.split(r'\n'))
    assert Counter(t for _,line in lines for t in token.findall(line))=={
        '%391A':84,'%391B':84,'%391C':2,'%392A':2,'%393A':2,'%024A':1,'%055A':2,'%055B':2}
    for measure,limit in ((pixels,544),(size,46)):
        person=max(names,key=measure)
        item=max(items,key=measure)
        def replace(match):return item if match[0]=='%391B' else person
        peak=max((measure(token.sub(replace,line)),key) for key,line in lines)
        assert peak[0]<=limit,peak
        print('Verified CS064 gifts',measure.__name__,peak)
