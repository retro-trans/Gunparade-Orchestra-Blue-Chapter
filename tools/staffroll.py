"""Read the full staff scroll, including English and font-specific CP932 rows."""
import re
from gpo import WORK, load

MEMBER=13317
FILE='STAFFROLL.TXT'
HUANG='13317:001796'

def scan(data):
    for match in re.finditer(rb'[^\r\n]+',data):
        # FA42..FA45 are duplicate encodings. Re-encoding the Unicode string
        # loses the original font indices. Keep offsets from the byte stream.
        yield dict(id=f'{MEMBER}:{match.start():06x}',file=FILE,kind='cinematic',
                   part=0,jp=match[0].decode('932'))

def compile_text(data,changes):
    rows=list(scan(data))
    assert len(rows)==len(changes)==397
    assert [r['id'] for r in rows if r['jp'].encode('932')!=
            data[int(r['id'][6:],16):].split(b'\r\n',1)[0]]==[HUANG]
    assert data.count(b'\r\n')==1003
    def replace(match):
        value=changes[f'{MEMBER}:{match.start():06x}']
        assert re.fullmatch(r'[ -~]+',value) and value.strip() and '%' not in value
        return value.encode('ascii')
    return re.sub(rb'[^\r\n]+',replace,data)

def verify(original,patched,targets,commands):
    assert b'fontsize\tsmall' in commands and b'scroll\t\tstaffroll.txt' in commands
    widths=load(WORK/'ui/widths.json')['18']
    a,b=original.split(b'\r\n'),patched.split(b'\r\n')
    assert len(a)==len(b)==1004
    assert len(patched)<=len(original)
    pos=0
    stats=[]
    for source,line in zip(a,b):
        assert bool(source)==bool(line)
        if source:
            key=f'{MEMBER}:{pos:06x}'
            assert line.decode('ascii')==targets[key]
            px=sum(widths[c-32] for c in line)
            stats.append((px,len(line),key))
            assert px<=544 and len(line)<=62,(key,line,px)
        pos+=len(source)+2
    assert len(stats)==397
    print('Verified staff scroll',len(stats),'lines, widest',max(stats),
          'longest',max(n for _,n,_ in stats),'bytes')
