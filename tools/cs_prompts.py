"""Daily commands, errands, player choices and item prompts in CSPCAQA."""
import hashlib
import re
from gpo import WORK, load

START='11906:00ec87'
SLOTS={int(k):v for k,v in load(WORK/'ui/cs-prompts.json').items()}
COUNT=sum(len(v) for _,v in SLOTS.values())
assert COUNT==274 and len(SLOTS)==38

# The original literal is a game key. Give only these display arguments
# English copies, leaving all other references on the original string.
DISPLAY={
    87:{571:(639,),590:(646,),609:(653,877),628:(660,929)},
    130:{100:(191,289)},
}
# Here the original literal belongs to the menu. Preserve the native request
# argument separately. The select_str CASE must follow the translated entry.
NATIVE={89:{46:(607,),344:(372,)}}


def convert(j,source,b,changes,used):
    from cs_bytecode import parse
    from cs_lunch import value
    sha,indices=SLOTS[j]
    assert hashlib.sha256(source).hexdigest()==sha
    original=parse(source)
    rows=original.copy()
    widths=load(WORK/'ui/widths.json')['24']
    expected={}
    for i in indices:
        op,arg,v,p=original[i]
        assert (op,arg)==(0x15a,0) and not v.isascii()
        key=f'11906:{b+p:06x}'
        en=changes[key]
        assert en and re.fullmatch(r'[ -~]+',en) and not set('<>%|')&set(en),key
        assert en.count(r'\n')==v.count(br'\n')==en.count('\\'),key
        if j==104:assert en.count(':')==v.count(b':')
        for line in re.split(r'\\n|:',en):
            assert len(line)<=46 and sum(widths[ord(c)-32] for c in line)<=544,key
        text=en.encode('ascii')
        if i in DISPLAY.get(j,{}):
            for n in DISPLAY[j][i]:
                assert original[n][:3]==(0x815a,0,i)
                rows[n]=(op,arg,text,original[n][3])
                expected[n]=text
        else:
            rows[i]=(op,arg,text,p)
            expected[i]=text
            for n in NATIVE.get(j,{}).get(i,()):
                assert original[n][:3]==(0x815a,0,i)
                rows[n]=(op,arg,v,original[n][3])
        used.add(key)
    # Compare every resolved operand, including branch comparisons and all
    # uses of keys outside the reviewed calls. Keep instruction indices fixed.
    for n,(op,arg,v,p) in enumerate(original):
        assert (rows[n][0]&0x7fff,rows[n][1])==(op&0x7fff,arg)
        want=expected.get(n,value(original,n))
        if op&0x8000 and v in expected and n not in NATIVE.get(j,{}).get(v,()):
            want=expected[v]
        assert value(rows,n)==want,(j,n)
    if j==89:
        assert value(rows,607)==value(original,46) and value(rows,72)==value(rows,46)
        assert len({value(rows,i) for i in range(40,52,2)})==6
    if j in (88,119):
        assert value(rows,7)==b'yes_no'
        assert [value(rows,i) for i in (9,11,13,17)]==[b'End the day now?',b'Yes',b'No',b'End Day']
    return rows
