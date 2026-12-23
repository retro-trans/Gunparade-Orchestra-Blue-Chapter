"""Compile visible DBX text fields and weapon and carrier help, SCPS-15110."""
import re
from gpo import load, WORK
import corpus

HELP=10935
PANELS={4:1,11:5,16:12,10936:8,13539:1,13540:1,13542:1,13547:2}
# Each tuple is the original coordinate, adjusted coordinate, original cell
# capacity and new cell capacity. Cell counts are in full-width characters.
ALIGN={
    '00011:005d40':(407,403,2,3),
    '00011:005da3':(487,484,1,2),
    '00011:005e08':(583,581,2,3),
    '10936:0040eb':(289,284,1,2),
    '10936:00445e':(332,332,2,3)
}
ROOM={'00011:005d40':44,'00011:005da3':26,'00011:005e08':46,
      '10936:0040eb':31,'10936:00445e':54,'10936:0044b1':54,
      '10936:004504':54,'10936:004557':54,'00004:0041c7':36,
      '00016:00373c':72,'00016:0037ed':72,'00016:003847':180,
      '00016:0038b1':252,'00016:003925':144}


def compile_fields(i,name,src,targets):
    from build import TOKEN,help_wrap
    rows=list(corpus.scan(f'{i:05}',name,src))
    keys={r['id'] for r in rows}
    assert targets.keys()<=keys and len(targets)==(66 if i==HELP else PANELS[i])
    widths=load(WORK/'ui/widths.json')['18']
    out=bytearray(src)
    for r in reversed(rows):
        k=r['id']
        if k not in targets:continue
        p=int(k[6:],16)
        text=targets[k]
        jp=r['jp'].encode('932')
        assert src[p:p+len(jp)]==jp and text.isascii()
        assert TOKEN.findall(r['jp'])==TOKEN.findall(text)
        assert not re.search(r'["%\r\n\t{}]',text)
        if i==HELP:
            assert src[p-1]==src[p+len(jp)]==34
            text=help_wrap(text)
        else:
            prefix=src[src.rfind(b'\n',0,p)+1:p]
            assert prefix.strip()==b'text' and src[p+len(jp)] in (10,13)
            if k in ALIGN:
                x,u,m,n=ALIGN[k]
                start=src.rfind(b'\n\tstrspr',0,p)
                assert start>0
                head=bytes(out[start:p])
                pos=b'\n\tpos\t'+str(x).encode()+b','
                size=b'\n\ttextsize\t'+str(m).encode()+b','
                assert head.count(pos)==head.count(size)==1
                repl=head.replace(pos,b'\n\tpos\t'+str(u).encode()+b',')
                repl=repl.replace(size,b'\n\ttextsize\t'+str(n).encode()+b',')
                assert len(repl)==len(head)
                out[start:p]=repl
            if k in ROOM:
                for line in text.split(r'\n'):
                    assert sum(widths[ord(c)-32] for c in line)<=ROOM[k],k
        out[p:p+len(jp)]=text.encode('ascii')
    if i==HELP:
        # Retain active keys and IDs. Drop only whole developer comment lines.
        out=re.sub(rb'(?m)^#.*\n',b'',out)
    assert len(out)<=len(src)
    return bytes(out)


def verify(get,targets):
    from build import help_wrap
    for i in [HELP,*PANELS]:
        before,after=get(i)
        group={k:s for k,s in targets.items() if k.startswith(f'{i:05}:')}
        if i==HELP:
            def parts(data):
                return re.findall(rb'(?m)^\s*([msa]\d\d)\s+"([^"]+)"\s*,\s*"([^"]+)";',data)
            a,b=parts(before),parts(after)
            assert len(a)==len(b)==33
            assert [r[0] for r in a]==[r[0] for r in b]
            en=[s.decode('ascii') for r in b for s in r[1:]]
            assert en==[help_wrap(group[k]) for k in sorted(group)]
            peak=max(len(s.split(r'\n')) for s in en)
        else:
            def fields(data):
                return re.findall(rb'(?m)^[ \t]*text[ \t]+([^\r\n]+)',data)
            a,b=fields(before),fields(after)
            assert len(a)==len(b)
            assert [v.decode('ascii') for u,v in zip(a,b) if u!=v]==[group[k] for k in sorted(group)]
            assert not any(re.search('[ぁ-んァ-ヶ一-龠]',s.decode('932')) for s in b)
    print('Verified 33 hangar help topics, maximum',peak,'lines and',sum(PANELS.values()),'static panel labels')
