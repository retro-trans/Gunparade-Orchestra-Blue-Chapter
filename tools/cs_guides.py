"""School and training guides. Retain every script reference and branch."""
import hashlib
import re
from cs_lunch import value
from gpo import load, WORK

START='11906:09d114'
SHA={
    109:'3cc1159794b6359d835f636510c51cbfbbf5e40671dda194fa677e53a6206b2a',
    110:'ba7b1f43bb426d4fb143e69c6fcb2ec6e897fa2b5698873e8e90a7c7299e585f',
}
# Exclude the speaker, room key, full-width space and three eva selectors.
FIELDS={
    109:(124,126,*range(130,221,6),228,236,244,*range(290,417,9),421,425,434,443,452,
         *range(665,680,2),1185,1189,1191,1193,1847,1881,1915,1963,*range(1967,1976,2),
         *range(2277,2296,2),*range(2409,2420,2),*range(2513,2524,2)),
    110:(*range(94,105,2),155,164,404,*range(408,421,2),742,*range(746,753,2),
         978,*range(982,1021,2)),
}
COUNT=sum(map(len,FIELDS.values()))
# select instruction, Back or Exit comparison, CASE instructions in menu order
MENUS={
    109:((122,259,(*range(286,413,9),430,439,448)),
         (663,690,range(709,734,6)),(1183,1206,(1225,1235,1241)),
         (1961,1988,range(2007,2072,16)),(2275,2308,range(2321,2392,10)),
         (2403,2432,range(2445,2496,10)),(2507,2536,range(2549,2600,10))),
    110:((92,115,(142,151,160)),(402,431,range(450,481,6)),
         (740,765,range(778,797,6)),(976,1033,(*range(1052,1161,6),1178))),
}
ICONS=re.compile('[●▲■⊃①②]')


def convert(j,source,b,changes,used):
    from cs_bytecode import parse
    assert hashlib.sha256(source).hexdigest()==SHA[j] and COUNT==126
    rows=parse(source)
    widths=load(WORK/'ui/widths.json')['24']
    for i in FIELDS[j]:
        op,arg,v,p=rows[i]
        assert (op,arg)==(0x15a,0) and not v.isascii()
        key=f'11906:{b+p:06x}'
        en=changes[key]
        assert ICONS.findall(v.decode('932'))==ICONS.findall(en),key
        assert en and all(32<=ord(c)<=126 and c not in '<>%\\' for c in ICONS.sub('',en)),key
        px=sum(widths[ord(c)-32] if c.isascii() else 24 for c in en)
        text=en.encode('932')
        prompt=(j==109 and i in (126,667,2279)) or (j==110 and i==96)
        assert len(text)<=(46 if prompt else 19) and px<=(544 if prompt else 192),key
        rows[i]=(op,arg,text,p)
        used.add(key)
    return rows


def verify(j,rows):
    for call,back,cases in MENUS[j]:
        if call==122:
            assert value(rows,call)==b'select3' and rows[call][1]==60
            choices=[*range(130,221,6),228,236,244]
            # Unlisted Animal Care is an original, separate CASE with no option.
            assert rows[420][0]==0x422f and value(rows,421)==b'16. '+value(rows,425)
            assert value(rows,421) not in [value(rows,i) for i in choices]
        else:
            assert value(rows,call)==b'select' and rows[call][1]==len(cases)+3
            choices=range(call+6,call+8+2*len(cases),2)
        assert len(set(value(rows,i) for i in choices))==len(cases)+1
        assert value(rows,choices[-1])==value(rows,back)
        for n,i in enumerate(cases):
            assert rows[i-1][0]==0x422f and rows[i][0]==0x815a
            assert value(rows,choices[n])==value(rows,i),(call,i)
            if call in (122,92):
                assert value(rows,i)==f'{n+1}. '.encode()+value(rows,i+4)


def pages(member,source,rows,targets):
    import cs_actions
    import hint_display
    from cs_combat import SYMBOLS
    meta={
        11880:('ac3c12704ecc55bafc20152aca3e7be7b83d488168778fcd9b6c3800a2d573dd',1321,46),
        11881:('fa969689fbb4b056bf761cea4233f338f9a8ced1bd1ecab88a156a6f21b8f5c7',1144,3),
    }
    digest,count,expected=meta[member]
    assert hashlib.sha256(source).hexdigest()==digest and len(rows)==count
    widths=load(WORK/'ui/widths.json')['24']
    last=lines=pages=icons=pauses=widest=longest=0
    names=re.compile(r'%\d{3}[A-Za-z]')
    before,after=[],[]
    for r in rows:
        key=r['id']
        offset=int(key.split(':')[1],16)
        if re.search(rb'(?m)^\d+[:,]',source[last:offset]):
            assert before==after,key
            before,after=[],[]
            lines=0
        text=targets[key]
        assert SYMBOLS.findall(text)==SYMBOLS.findall(r['jp']),key
        icons+=len(SYMBOLS.findall(text.replace('▽','').replace('％','')))
        shown=hint_display.typeset(key,text)
        before.extend(names.findall(text))
        after.extend(names.findall(shown))
        pauses+=shown.count('▽')-text.count('▽')
        if lines==0:pages+=1
        for line in cs_actions.sample(key,shown.strip('<>▽'),True).split(r'\n'):
            px=sum(widths[ord(c)-32] if ' '<=c<='~' else 24 for c in line)
            n=len(line.encode('932'))
            assert px<=544 and n<=46,(key,px,n)
            widest=max(widest,px)
            longest=max(longest,n)
            lines+=1
        assert lines<=3,(key,lines)
        if '▽' in shown:lines=0
        last=offset+len(r['jp'].encode('932'))
    assert before==after and icons==expected and pauses==13
    print('Verified',member,count,'rows,',pages,'pages,',icons,'button glyphs,',widest,'px,',longest,'bytes')


def verify_index(data,files,source):
    """Cross-check the preview index against the rebuilt menu scripts and disc."""
    from cs_bytecode import parse, sections
    index=load(WORK/'ui/school-training.json')
    images={'tutorial/'+x.name.lower():dict(id=x.id,lessons=[]) for x in files[301:349]}
    absent={}
    events={}
    for r in source:
        if r['id'][:5] in ('11880','11881'):
            events.setdefault((r['id'][:5],r['event']),[]).append(r['id'])
    for j,b,c in sections(11906,data):
        if j not in FIELDS:continue
        rows=parse(data[b:c])
        key=None
        for i in range(len(rows)):
            if value(rows,i)==b'set_bg':
                name=value(rows,i+2)
                key=name.decode('ascii') if name.startswith(b'tutorial/') else None
            if key and value(rows,i)==b'talk':
                event=value(rows,i+2).decode('ascii').split('_')[1]
                ids=events[('11880' if j==109 else '11881',event+':')]
                lesson=dict(call=i,event=event,first=ids[0],last=ids[-1])
                if key in images:images[key]['lessons'].append(lesson)
                else:absent[key]=lesson
    assert index==dict(images=images,absent=absent)
    assert len(images)==48 and all(r['lessons'] for r in images.values())
    assert len(absent)==5 and not {x.name.lower() for x in files}&{k.split('/')[1] for k in absent}
    print('Verified 11 guide menus,',sum(len(v['lessons']) for v in images.values()),'illustrated calls and 5 unlisted Animal Care references')


