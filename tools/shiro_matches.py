"""Compare original assets with translated White Chapter 0.8.6 entries."""
from gpo import ROOT, WORK, TR, SRC, load, dump
from collections import defaultdict
from hashlib import sha256
import argparse

WHITE = ROOT.parent/'Gunparade Orchestra 1 Shiro no Sou'/'work'
OUTPUT = TR/'ui/story-cards.en.json'
INDEX = WORK/'ui/shiro-matches.json'

def compare():
    translated = load(WHITE/'ui/build-0.8.6.json')['files']
    captions = load(WHITE/'translation/en/graphics/story-cards.en.json')
    lookup = defaultdict(list)
    catalog = load(SRC/'catalog.json')
    for entry in catalog:
        lookup[entry['sha256']].append(entry['id'])
    sheets = {i for row in load(WORK/'ui/sprites.json').values() for i in row['ids']}
    report = dict(source='White Chapter 0.8.6',sprites={},stories={})
    text = {}
    for key,row in translated.items():
        name = row['file']
        if not name.endswith(('.TM2','.TUFF','.BUFF','.SUFF')):continue
        path = WHITE/'source/files'/f'{int(key):05}_{name}'
        digest = sha256(path.read_bytes()).hexdigest()
        hits = [i for i in lookup[digest] if catalog[i]['name'].endswith(name[-4:])]
        if name.endswith('.TM2'):
            report['sprites'][key] = dict(name=name,ao=hits)
            for i in hits:
                if i not in sheets and i not in (10851,10852):
                    print('Check untranslated sprite',key,name,i)
        elif key in captions:
            i, = hits
            assert catalog[i]['name']==name
            # Also compare the sequence file that refers to the caption cells.
            script = name.replace('.TUFF','.SUFF')
            original = WHITE/'source/files'/f'{int(key)-1:05}_{script}'
            assert catalog[i-1]['name']==script
            assert catalog[i-1]['sha256']==sha256(original.read_bytes()).hexdigest()
            group = captions[key]
            assert all(s.isascii() and s.strip() and '\r' not in s for s in group.values())
            text[str(i)] = group
            report['stories'][str(i)] = dict(white=int(key),file=name,original=digest,
                rendered=row['sha256'],count=len(group))
            print(key,'->',i,name,len(group),repr(next(iter(group.values()))[:60]))
        elif hits:
            print('Other exact image match',key,name,hits)
    assert len(text)==len(captions)==15 and sum(map(len,text.values()))==207
    print('White textures',len(report['sprites']),'with exact Ao match',
          sum(bool(r['ao']) for r in report['sprites'].values()))
    print('Story files',len(text),'captions',sum(map(len,text.values())))
    return report,text

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    report,text = compare()
    for path,obj in ((INDEX,report),(OUTPUT,text)):
        print(path)
        if args.write:
            if path.exists() and load(path)!=obj:raise FileExistsError(path)
            if not path.exists():dump(path,obj)
