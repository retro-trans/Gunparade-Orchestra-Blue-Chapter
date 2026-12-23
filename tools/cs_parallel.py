"""Compare the two CS conversations also used by Chie's event."""
import collections
import re
import corpus
from gpo import original, archive, DATA, readat, unpack

# 1-based dialogue ordinals in each packed part. Inspect both files when
# these differ. The standalone copy of 093/001 has two extra lines.
PARALLEL = {11740:12096, 11821:12100}
MEMBERS = {str(i) for i in (*PARALLEL, *range(12096,12104),11822,11823,11824)}


def sample(key,text,answers=None):
    # The cat has the longest and widest full display name. Voice 14
    # is the penguin. The friendship question names two distinct actors.
    longest='Scipio Numa Bufuricola'
    penguin={'11740:000458','12096:000444','11740:0039f6','12098:0004b4',
             '11740:005422','12099:000344','11821:000444','12100:000430',
             '11822:000633','11823:000543','11824:000576'}
    if key in penguin:
        text=re.sub(r'%(?:066|068|069|188|189|190|192)A','Hardboiled Penguin',text)
    if key in ('11821:001cc1','12101:00015b','11822:002a5a','11823:002820','11824:002a17'):
        text=text.replace('%094E','Masatoshi Fukazawa')
    if answers and '11906:041dbf' in answers:
        text=text.replace('%094B',answers['11906:04215d']).replace('%094C',answers['11906:041466'])
    return re.sub(r'%(?:066[AB]|06[789]A|(?:188|189|190|192)[AB]|094[ABDE]|095A)',longest,text)


DIFFERENCES = {12096:{161,204,205,206},12097:{143,144},12098:{174,175},
               12099:{121,137,138},12100:{183,184,185},12101:set(),
               12102:{71,126,127,128},12103:{93,123,124}}


def members(f,files,packed):
    def read(i):
        x=files[i]
        data=unpack(readat(f,DATA+x.offset,x.stored),x)
        rows=[r for r in corpus.scan(str(i),x.name,data) if r['kind']=='dialogue']
        return data,rows
    data,rows=read(packed)
    sections=corpus.sections(data)
    assert len(sections)==4
    for part,(a,b) in enumerate(sections):
        i=PARALLEL[packed]+part
        assert files[i].name==f'{files[packed].name[:5]}_{part+1:03}.TXT'
        source,other=read(i)
        # Event and voice IDs must remain identical in both versions.
        labels=rb'(?m)^\d+[:,]'
        assert re.findall(labels,data[a:b])==re.findall(labels,source)
        segment=[r for r in rows if r['part']==part]
        extras=[]
        if i==12100:
            extras=other[182:184]
            other=other[:182]+other[184:]
            assert all(r['cue']==other[182]['cue'] for r in extras)
        assert len(segment)==len(other)
        assert all((x['event'],x['cue'])==(y['event'],y['cue']) for x,y in zip(segment,other))
        different={n for n,(x,y) in enumerate(zip(segment,other),1) if x['jp']!=y['jp']}
        assert different==DIFFERENCES[i],(i,different)
        yield i,segment,other,extras


def compare(f,files,targets=None):
    counts=collections.Counter()
    for packed in PARALLEL:
        for i,local,standalone,extras in members(f,files,packed):
            review=set()
            for n,(x,y) in enumerate(zip(local,standalone),1):
                if n in DIFFERENCES[i]:
                    counts['changed']+=1
                    review.add(y['id'])
                else:
                    counts['same']+=1
                if targets is None:
                    if n in DIFFERENCES[i]:
                        print(x['id'],y['id'],x['jp'],'->',y['jp'])
                    continue
                if x['id'] in targets or y['id'] in targets:
                    assert x['id'] in targets and y['id'] in targets
                    if n not in DIFFERENCES[i]:
                        assert targets[x['id']]==targets[y['id']],y['id']
            if targets is None:
                for row in extras:
                    print('Extra',row['id'],row['jp'])
            elif any(x['id'] in targets for x in local):
                assert all(k in targets for k in review)
                assert all(x['id'] in targets for x in extras)
            counts['extra']+=len(extras)
    print('Standalone CS counterparts',dict(counts))
    return counts


if __name__=='__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf8')
    with original().open('rb') as f:
        compare(f,archive(f))
