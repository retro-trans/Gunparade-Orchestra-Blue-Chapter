"""Chat topics. Preserve shared identifiers used by select_str and cs.*.wadai."""
import hashlib
import re
from gpo import load,WORK

START='11906:0002a3'
SHA=(
    '13d3e50406af9c41043397cd08c307d7c67933a1d3d71d89adb85b5a042e1388',
    '9f1d46c50f3c79e6a8357ff3c29b32f79626698d53f6f66baf43022f025535eb',
)
TOPICS=(27,5,16,17,39,50,28,51,52,53,54,55,6,56,29,67,68,69,57,58)
COUNT=103
MEMBERS=('11729','11763','11761','11762','11770')
# These three functions choose a local topic. Their fifteenth option
# is a euphemism, not the shared menu key. Never remap it globally.
OTHER={
    58:('11906:03e782',b'%903A','97462ad8329355971a8885c25f4b64099a72dfcd7efe0141b2f8f9290d060ae8'),
    56:('11906:03ca15',b'%905A','b62eaa07b58c72f13a590a938edb958f880e34e09c1ac7b32d5ebdd5a4c401c8'),
    37:('11906:02f743',b'%914A','626739b92e64817ad2f20a94d4db08e43a477b7e65f542d33616853832beff37'),
}


def enabled(j,changes):
    if j in OTHER:return OTHER[j][0] in changes
    return j in (0,1) and START in changes


def fields(j,source,rows,b,changes):

    def ref(n):
        op,_,v,_=rows[n]
        return v if op&32768 else n
    def literal(n):return rows[ref(n)][2]
    def key(n):return f'11906:{b+rows[ref(n)][3]:06x}'
    if j in OTHER:
        name,topic,sha=OTHER[j]
        assert hashlib.sha256(source).hexdigest()==sha
        assert key(29)==name and literal(29)==bytes.fromhex('82a082ea')
        assert [i for i,r in enumerate(rows) if r[0]&32768 and r[2]==29]==[66,151,158]
        n=302 if j==56 else 299
        assert (literal(n-2),literal(n),literal(n+3))==(b'set_txtchg',topic,b'wadai')
        op,arg,_,p=rows[29]
        text=changes[name].encode('ascii')
        assert (op,arg)==(0x15a,0) and re.fullmatch(rb'[a-zA-Z -]{1,19}',text)
        return {},{29:(op,arg,text,p)},{name}
    assert hashlib.sha256(source).hexdigest()==SHA[j]
    assert literal(2)==(b'CS_001_001' if j==0 else b'CS_035_001')
    # Both menus feed select_str. The second disables the previous topic.
    for call,stride in ((1409-227*j,8),(3738-226*j,12)):
        assert literal(call)==b'select3' and rows[call][1]==63
        assert tuple(ref(call+8+n*stride) for n in range(20))==TOPICS
    assert literal(1122-227*j)==b'select4'
    display={literal(i).decode('932'):changes[key(i)] for i in TOPICS}
    assert len(display)==len(set(display.values()))==20
    assert all(re.fullmatch(r'[a-zA-Z -]{1,19}',v) for v in display.values())
    menu=[i-227*j for i in (1128,1130,1138,1140,1411,1413)]
    edits=set(menu)
    # Nine of the second switch's strings alias earlier display literals.
    groups=[(b'%009A',(*range(2872-j*227,3090-j*227,12),3094-j*227))]
    if j==0:groups.append((b'%008B',(*range(378,595,12),604)))
    for token,values in groups:
        assert len(values)==20
        for i,topic in zip(values,TOPICS):
            assert literal(i-4)==b'set_txtchg' and literal(i-2)==token
            label=changes[key(topic)]
            assert changes[key(i)]==('training' if label=='Training' else label)
            edits.add(ref(i))
    assert len(edits)==(37 if j==0 else 26)
    assert not edits.intersection(TOPICS)
    widths=load(WORK/'ui/widths.json')['24']
    replacements={}
    for i in sorted(edits):
        op,arg,v,p=rows[i]
        assert (op,arg)==(0x15a,0) and not v.isascii()
        text=changes[key(i)].encode('ascii')
        assert text and all(32<=c<=126 and c not in b'<>%' for c in text)
        assert text.count(b'\\')==text.count(br'\n')==v.count(br'\n')
        for line in text.split(br'\n'):
            assert 0<len(line)<=46 and sum(widths[c-32] for c in line)<=544
        if i in menu[::2]:assert len(text)<=19
        replacements[i]=(op,arg,text,p)
    return display,replacements,{key(i) for i in (*TOPICS,*edits)}


def labels(data,changes):
    from cs_bytecode import sections,parse
    tables=[]
    for j,b,c in sections(11906,data):
        if j>1:break
        table,_,_=fields(j,data[b:c],parse(data[b:c]),b,changes)
        tables.append(table)
    assert len(tables)==2 and tables[0]==tables[1]
    return tables[0]


def sample(key,text,topic='the opposite sex'):
    # Cat roles can bind the longest name. Other roles use the maximum
    # human or penguin name. Unqualified result messages allow either.
    long_name='Scipio Numa Bufuricola'
    if key[:5] in MEMBERS[2:]:
        text=re.sub(r'%(?:903|905|914)A',topic,text)
        return re.sub(r'%[0-9]{3}[AB]',long_name,text)
    human='Masatoshi Fukazawa'
    animal=key in ('11729:000530','11729:000f3e','11729:00331b','11729:003cdb',
                   '11763:00433e','11763:004d16','11763:001639')
    text=re.sub(r'%(?:001[AB]|004A|007A|010A|011A|908C)',long_name,text)
    text=re.sub(r'%(?:008C|009B|908B)',long_name if animal else human,text)
    return re.sub(r'%(?:008[AB]|009[AC]|908A)',topic,text)


def check_pages(rows,targets):
    """Check each alternative independently, counting typesetter breaks."""
    import hint_display
    previous=None
    lines=0
    for row in rows:
        k=row['id']
        group=(row['part'],row['event'],row['cue'])
        if group!=previous:lines=0
        text=hint_display.typeset(k,targets[k])
        lines+=1+text.count(r'\n')
        assert lines<=3,(k,lines)
        if '▽' in text:lines=0
        previous=group


def check(data,targets,lookup):
    import hint_display
    table=labels(data,targets)
    for jp,en in table.items():
        assert lookup[jp.encode('932')]==en.encode('ascii')
    widths=load(WORK/'ui/widths.json')['24']
    peak=(0,0,'')
    from cs_bytecode import sections,parse
    choices=[list(table.values())]*2
    parts={j:(b,c) for j,b,c in sections(11906,data)}
    for j in OTHER:
        b,c=parts[j]
        rows=parse(data[b:c])
        _,updates,_=fields(j,data[b:c],rows,b,targets)
        names=[updates[29][2].decode('ascii') if i==29 else table[rows[i][2].decode('932')]
               for i in TOPICS]
        assert len(set(names))==20 and len(set(names)&set(table.values()))==19
        choices.append(names)
    counts=[0]*len(MEMBERS)
    for k,v in targets.items():
        if k[:5] not in MEMBERS:continue
        counts[MEMBERS.index(k[:5])]+=1
        text=hint_display.typeset(k,v.strip('<>▽'))
        for name in choices[MEMBERS.index(k[:5])]:
            for line in sample(k,text,name).split(r'\n'):
                assert '%' not in line
                n=len(line.encode('932'))
                px=sum(widths[ord(c)-32] if c.isascii() else 24 for c in line)
                assert n<=46 and px<=544,(k,line,n,px)
                peak=max(peak,(px,n,k))
    assert counts==[600,767,529,1140,1921]
    print('Verified 20 chat topics,',sum(counts),'rows, widest',peak)

