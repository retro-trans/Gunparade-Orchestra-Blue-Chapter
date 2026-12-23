"""Combat message records, including multipart taunts and quoted lines."""
import re

FIRST, LAST = 3184, 3257
HEADER = re.compile(rb'\{\s*msgno\s+(\d+)\s+state\s+(\d+)(.*?)\r\n\}',re.S)
ENTRY = re.compile(rb'\s+chara\s+(-?\d+)\s+voice\s+(-?\d+)\s+cntmax\s+(\d+)\s+text[ \t]+([^\r\n]+)')
TOKENS = re.compile(r'<[^<>\r\n]*>|\\n|▽')
EXTRAS = {839,840,863,864,1085,1481,1613}

AUX = {3182: ('BAMSGDB1.DBX', 21), 3183: ('BEMSGDB1.DBX', 12), 3258: ('SMSGDB1.DBX', 43)}
# Briefing entries include exchanges of up to nine successive parts.
BRIEFING_PARTS = {7:2, 11:2, 12:9, 13:5, 14:8, 15:4, 16:6, 17:4, 18:3, 19:3, 20:3,
                  21:4, 22:4, 23:4, 24:4, 25:2, 26:3, 27:3, 28:6, 29:2, 35:2}

def gap(i,data):
    for line in data.splitlines():
        assert not line.strip() or (i==3258 and line.startswith(b'#')), (i,line[:16])

def scan(i,name,data):
    if i in AUX:
        assert name==AUX[i][0]
    else:
        assert FIRST<=i<=LAST
        assert name==('BMSGDB1.DBX' if i==LAST else 'BMSGC%02d.DBX'%(i-FIRST))
    numbers=[]
    end=0
    for header in HEADER.finditer(data):
        gap(i,data[end:header.start()])
        end=header.end()
        number,state=map(int,header.groups()[:2])
        numbers.append(number)
        tail=header[3]
        pos=0
        parts=list(ENTRY.finditer(tail))
        count=BRIEFING_PARTS.get(number,1) if i==3258 else 1+int(number in EXTRAS)
        assert len(parts)==count,(i,number)
        for part,entry in enumerate(parts):
            assert entry.start()==pos
            pos=entry.end()
            offset=header.start(3)+entry.start(4)
            text=entry[4].decode('932')
            assert text.encode('932')==entry[4]
            chara,voice,frames=map(int,entry.groups()[:3])
            yield dict(id=f'{i:05}:{offset:06x}',file=name,kind='battle',part=part,jp=text,
                       msgno=number,state=state,chara=chara,voice=voice,frames=frames)
        assert not tail[pos:].strip()
    gap(i,data[end:])
    first=351+(i-FIRST)*132
    expected=list(range(351))+list(range(30000,30013)) if i==LAST else list(range(first,first+132))
    if i in AUX:expected=list(range(AUX[i][1]))
    assert numbers==expected,(i,numbers[:2],numbers[-2:])

def compile_text(i,name,data,changes):
    rows=list(scan(i,name,data))
    result=bytearray(data)
    assert changes.keys()=={r['id'] for r in rows}
    for row in reversed(rows):
        key=row['id']
        source=row['jp']
        en=changes[key]
        assert TOKENS.findall(source)==TOKENS.findall(en),key
        assert en and en.replace('▽','').isascii(),key
        assert not re.search(r'[{}\r\n\t%\\<>]',TOKENS.sub('',en)),key
        p=int(key[6:],16)
        result[p:p+len(source.encode('932'))]=en.encode('932')
    return bytes(result)

def verify(i,name,source,patched,targets):
    """Check text, metadata, command bytes and every multi-part boundary."""
    before=list(scan(i,name,source))
    after=list(scan(i,name,patched))
    assert len(before)==len(after)
    p=q=0
    for a,b in zip(before,after):
        key=a['id']
        u,v=int(key[6:],16),int(b['id'][6:],16)
        assert source[p:u]==patched[q:v],key
        assert targets[key]==b['jp'] and TOKENS.findall(a['jp'])==TOKENS.findall(b['jp']),key
        p=u+len(a['jp'].encode('932'))
        q=v+len(b['jp'].encode('932'))
    assert source[p:]==patched[q:]
    return len(before)
SAMPLES={
    'name':'Higashihara','name2':'Masatoshi Fukazawa','fullname':'Scipio Numa Bufuricola',
    'pcname':'Masatoshi Fukazawa','pfullname':'Scipio Numa Bufuricola',
    'animalname':'Queen of Hearts','tname':'Masatoshi Fukazawa','mytname':'Masatoshi Fukazawa',
    'pentaname':'Fifth-Generation Penta','uragen':'Fifth-Generation Penta',
    'uragiri':'Masatoshi Fukazawa','meiyo':'Masatoshi Fukazawa','unit':'Nue Mountain Cavalry',
    'enemy':'Fifth-Generation Penta','num':'999','year':'2000','month':'12',
    'ccname':'Nue Mountain Cavalry','ccpart':'Right Arm','pmtime0':'999','pmtime1':'999',
    'pmtime2':'999','pmareadata':'Uchinoura Space Center',
    'area':'Inside the Hangar','strategy':'Defensive Battle',
}

def sample(target):
    return re.sub(r'<(\w+)>',lambda m:SAMPLES[m[1]],target)

def measure(targets):
    from gpo import WORK,load
    widths=load(WORK/'ui/widths.json')['24']
    peak=(0,0,'')
    longest=0
    for k,en in targets.items():
        for line in re.split(r'\\n|▽',sample(en)):
            px=sum(widths[ord(c)-32] for c in line)
            n=len(line)
            peak=max(peak,(px,n,k))
            longest=max(n,longest)
            if n>46 or px>544:print('Battle fit',k,px,n,line)
    print('Battle samples',len(targets),'widest',peak,'longest',longest)
    return peak[0],longest

