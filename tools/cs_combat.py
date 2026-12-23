"""CS154 combat lesson labels, selection branches and paginated control diagrams."""
import hashlib
import re
from gpo import WORK, load
from cs_lunch import value

SLOT=111
START='11906:0a4524'
SHA='163051f1e1fbf294331af4fb804ba8e27d70b3c59bb54858e180437297786955'
TEXT_SHA='ecf00727502e5c906ea673eafac848290b9212ba6de21ec34b986bbbb5c2ef48'
FIELDS=(16,18,20,24,*range(141,162,2),*range(221,294,9),644,646,648,667,
        *range(854,863,2),*range(984,1001,2),*range(1465,1480,2),
        2203,2207,2209,2211,2267,2753,2755,2757,2759,3096,3098)
# select call, first CASE literal, stride, number of choices excluding Back/Exit.
# Both equipment menu variants use the same switch. The controls switch has
# an extra Sync Attack case that the original menu doesn't offer.
MENUS=((137,217,9,9),(638,693,6,2),(657,693,6,3),(848,888,16,5),
       (978,1026,6,9),(1459,1505,6,8),(2197,2237,6,5),(2747,2785,6,4),(3090,3124,6,2))
SYMBOLS=re.compile('[◆●▲■⊂⊃①②∈∋⊆⊇％▽]')


def convert(source,b,changes,used):
    from cs_bytecode import parse
    assert hashlib.sha256(source).hexdigest()==SHA and len(FIELDS)==61
    rows=parse(source)
    assert value(rows,2)==b'CS_154_001' and value(rows,14)==b'yes_no'
    widths=load(WORK/'ui/widths.json')['24']
    for i in FIELDS:
        op,arg,v,p=rows[i]
        assert (op,arg)==(0x15a,0) and not v.isascii()
        key=f'11906:{b+p:06x}'
        en=changes[key].encode('ascii')
        assert en and all(32<=c<=126 and c not in b'<>%\\' for c in en)
        assert len(en)<=(46 if i==16 else 19),key
        assert sum(widths[c-32] for c in en)<=(544 if i==16 else 192),key
        rows[i]=(op,arg,en,p)
        used.add(key)
    return rows


def verify(rows):
    for call,first,stride,count in MENUS:
        assert value(rows,call)==b'select' and rows[call][1]==count+3
        assert value(rows,call+4)==value(rows,141)
        choices=[value(rows,call+6+i*2) for i in range(count+1)]
        assert len(set(choices))==count+1
        back={137:172,638:680,657:680,848:875,978:1013,1459:1492,
              2197:2224,2747:2772,3090:3111}[call]
        assert choices[-1]==value(rows,back)
        cases=[]
        for i in range(first,first+stride*count,stride):
            assert rows[i-1][0]==0x422f and rows[i][0]==0x815a
            cases.append(value(rows,i))
        assert sorted(choices[:-1])==sorted(cases)
        if call==137:
            for n in range(9):
                assert choices[n]==f'{n+1}. '.encode()+value(rows,221+n*9)
        if call==2197:
            assert value(rows,2267) not in choices and value(rows,2270)==b'BATTLE_HELP006_10'


def pages(source,rows,targets):
    import hint_display
    assert hashlib.sha256(source).hexdigest()==TEXT_SHA and len(rows)==1637
    last=lines=pages=icons=0
    for r in rows:
        key=r['id']
        offset=int(key.split(':')[1],16)
        # 0, 218, and 321, can change the speaker without a new event.
        if re.search(rb'(?m)^\d+[:,]',source[last:offset]):lines=0
        text=targets[key]
        assert SYMBOLS.findall(text)==SYMBOLS.findall(r['jp']),key
        icons+=len(SYMBOLS.findall(text.replace('▽','').replace('％','')))
        shown=hint_display.typeset(key,text)
        if lines==0:pages+=1
        lines+=1+shown.count(r'\n')
        assert lines<=3,(key,lines)
        if '▽' in shown:lines=0
        last=offset+len(r['jp'].encode('932'))
    assert icons==135
    print('Verified CS154',len(rows),'rows,',pages,'pages and',icons,'button glyphs')

