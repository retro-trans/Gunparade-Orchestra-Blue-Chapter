"""Read-only CS conversation concordance. Parallel voices are alternatives."""
import argparse
import collections
import re
import sys

import corpus
from gpo import SRC, DATA, archive, original, load, readat, unpack
from build import translations


def turns():
    rows = [r for r in load(SRC/'rows.json') if r['kind']=='dialogue'
            and re.fullmatch(r'CS[0-9]+TXT\.BIN',r['file'])]
    by_id = {r['id']:r for r in rows}
    groups = []
    with original().open('rb') as f:
        for entry in archive(f):
            if not re.fullmatch(r'CS[0-9]+TXT\.BIN',entry.name):
                continue
            buf = unpack(readat(f,DATA+entry.offset,entry.stored),entry)
            for part,(a,b) in enumerate(corpus.sections(buf)):
                event = role = None
                turn = []
                for m in re.finditer(rb'[^\0\r\n]+',buf[a:b]):
                    line = m[0].strip(b' \t')
                    if re.fullmatch(rb'\d+:',line):
                        event,role,turn = line.decode(),None,[]
                    elif re.match(rb'\d+,',line):
                        role,turn = line.split(b',')[0].decode(),[]
                    else:
                        offset = a+m.start()+len(m[0])-len(m[0].lstrip(b' \t'))
                        row = by_id.get(f'{entry.id:05}:{offset:06x}')
                        if not row:
                            continue
                        assert row['part']==part and row['event']==(event or '')
                        assert row['jp'].encode('932')==line
                        if not turn:
                            groups.append((role,turn))
                        turn.append(row)
    assert [r for _,turn in groups for r in turn]==rows
    return groups


def signature(role,turn):
    # Keep literal tokens and row boundaries. Missing voices never share a key.
    first = turn[0]
    key = (first['file'],first['part'],first['event'],role,
           tuple((r['cue'],r['jp']) for r in turn))
    if role is None or not first['event']:
        key += (first['id'],)
    return key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('member',nargs='?',type=int,help='archive number, e.g. 11729')
    parser.add_argument('--slice',type=int,default=1,help='1-based group of 80 rows')
    parser.add_argument('--find',help='show exact whole-turn matches for this row ID')
    args = parser.parse_args()
    if args.slice<1 or (args.member and args.find):
        parser.error('use positive slices and one search mode')
    groups = turns()
    english = translations()
    texts = collections.Counter()
    clusters = collections.defaultdict(list)
    strict = collections.Counter()
    for role,turn in groups:
        texts.update(r['jp'] for r in turn)
        clusters[tuple(r['jp'] for r in turn)].append(turn[0]['id'])
        strict[signature(role,turn)] += 1
    print(sum(texts.values()),'rows,',len(texts),'distinct strings,',len(groups),'turns,',
          len(clusters),'distinct wordings,',len(strict),'with event and speaker')
    print(sum(len(turn) for role,turn in groups if role is None),'rows without a role')
    if args.find:
        key, = [tuple(r['jp'] for r in turn) for _,turn in groups
                if any(r['id']==args.find for r in turn)]
        wanted = set(clusters[key])
        indexes = [i for i,(_,turn) in enumerate(groups) if turn[0]['id'] in wanted]
    elif args.member is not None:
        indexes = [i for i,(_,turn) in enumerate(groups)
                   if turn[0]['id'].startswith(str(args.member)+':')]
    else:
        return
    seen = 0
    start = (args.slice-1)*80
    for i in indexes:
        role,turn = groups[i]
        first = turn[0]
        if seen < start+80 and seen+len(turn)>start:
            print(first['file'],first['part'],first['event'],role,first['cue'],
                  'whole matches',len(clusters[tuple(r['jp'] for r in turn)]))
            for j,r in enumerate(turn,seen):
                mark = '*' if start<=j<start+80 else '-'
                print(mark,j+1,r['id'],r['jp'],english.get(r['id'],''))
        seen += len(turn)
    if seen<=start:
        parser.error('no rows in slice')
    print('Selected',start+1,'to',min(seen,start+80),'of',seen,'rows. - marks context only.')


if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    main()
