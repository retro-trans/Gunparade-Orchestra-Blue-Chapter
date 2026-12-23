"""Exact display keys constructed at run time for CS084 and CS131."""
import re
from gpo import DATA, WORK, load, readat, unpack
from cs_lunch import value


def labels(f,files):
    import cs_bytecode as cb
    def data(i):
        x=files[i]
        return unpack(readat(f,DATA+x.offset,x.stored),x)
    script=data(11906)
    def slot(j):
        a,b=next((a,b) for i,a,b in cb.sections(11906,script) if i==j)
        return cb.parse(script[a:b])
    work,walk=slot(6),slot(15)
    assert value(work,74)==value(work,83)
    site=value(work,74).decode('932')
    invite=value(walk,900).decode('932')
    aliases={value(walk,i).decode('932'):value(walk,i+5).decode('932') for i in (878,889)}
    cast=load(WORK/'glossary/characters.json')
    result={}
    def add(jp,en):
        assert result.setdefault(jp,en)==en
    fields=[]
    for i in range(11022,11025):
        source=data(i).decode('932')
        names=re.findall(r'\n\s*name\s+([^\r\n]+)',source)
        given=re.findall(r'\n\s*firstName\s+([^\r\n]+)',source)
        assert len(names)==len(given)
        fields.extend(zip(names,given))
    assert len(fields)==len(cast)==69
    for i,((full,first),actor) in enumerate(zip(fields,cast)):
        assert actor['id']==i and actor['jp'] in full
        short=actor['en'].split()[0]
        # These two first names are reassigned before select2, never in the DBX.
        if i in (33,38):assert first in aliases
        if i==38:short='Toko (Count)'
        add(aliases.get(first,first)+invite,'Invite '+short)
        for name in {full,actor['jp']}:
            add(name+site,actor['en'].split()[0]+"'s site")
    return result


def check(f,files,lookup):
    widths=load(WORK/'ui/widths.json')['24']
    table=labels(f,files)
    peak=0
    for jp,en in table.items():
        assert lookup[jp.encode('932')]==en.encode('ascii')
        px=sum(widths[ord(c)-32] for c in en)
        assert len(en)<=19 and px<=192,(en,px)
        peak=max(peak,px)
    print('Verified',len(table),'work sites and home invitations, widest',peak)
