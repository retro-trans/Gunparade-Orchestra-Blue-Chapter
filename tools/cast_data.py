"""Cross-check the English cast against the three original CHR tables."""
import argparse
import re
from gpo import WORK, original, archive, load, dump

def main(write):
    path=WORK/'glossary/characters.json'
    roster=load(path)
    seen=set()
    with original().open('rb') as source:
        entries=archive(source)
    for idx in [11022,11023,11024]:
        x=entries[idx]
        script=x.path.read_bytes().decode('932')
        for m in re.finditer(r'\{([^{}]+)\}',script):
            v={k:t.strip() for k,t in re.findall(r'(?m)^[ \t]*([a-zA-Z]+)[ \t]+([^\r\n#]+)',m[1])}
            if 'gender' not in v:continue
            n=int(v['charaId'])
            record=roster[n]
            assert n not in seen and record['id']==n
            seen.add(n)
            if n not in (17,25):assert v['name']==record['jp'],n
            gender={'0':'male','1':'female'}[v['gender']]
            assert record['gender'] in (None,gender),n
            offset=len(script[:m.start()].encode('932'))
            origin=f'{x.name} {idx}:{offset:06x}'
            print(n,record['en'],gender,v['age'],origin)
            record['gender']=gender
            record['game_age']=int(v['age'])
            record['game_name']=v['name']
            record['code_name']=v['codeName']
            if origin not in record['source']:record['source'].append(origin)
    assert seen==set(range(len(roster)))
    if write:dump(path,roster)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    main(p.parse_args().write)
