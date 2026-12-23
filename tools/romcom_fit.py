"""Read-only checks on Romcom and War Record dialogue and objective headings."""
from collections import Counter
import re
import build
from gpo import DATA, WORK, archive, load, readat, unpack

TIME_LIMITS={'11104':120,'11114':180,'11116':120,'11118':120,
             '11181':180,'11183':240,'11185':360,'11187':240,'11189':240,'11193':240,
             '11196':360,'11199':360,'11202':360,'11205':180,'11207':180,'11213':360,
             '11236':30,'11225':360,'11231':360,'11234':360,
             '11244':120,'11284':360,'11286':360,'11288':360}
TIME_LIMITS.update(dict.fromkeys('11296 11302 11304 11314 11318 11328 11331 11334 11337 11340'.split(),360))
TIME_LIMITS.update(dict.fromkeys(('11360','11379'),60))
TIME_LIMITS.update({'11406':360,'11409':240,'11457':60})
TIME_LIMITS.update(dict.fromkeys('11415 11421 11429 11438 11440 11442 11444'.split(),120))
TIME_LIMITS.update(dict.fromkeys('11417 11419 11432 11434 11436'.split(),180))
TIME_LIMITS.update(dict.fromkeys('11447 11449 11451 11453'.split(),30))
TIME_LIMITS.update(dict.fromkeys('11526 11589 11599 11696'.split(),120))
TIME_LIMITS.update(dict.fromkeys(('11528 11530 11538 11542 11550 11570 11572 11581 11583 '
                                 '11585 11601 11610 11612 11616').split(),180))
TIME_LIMITS.update(dict.fromkeys('11562 11690 11692 11694'.split(),360))
TIME_LIMITS.update({'11614':480,'11618':480,'11700':240})

TOKEN = re.compile(r'%(?:001|348|090|050|085|023|042)[A-FIPT]')
QUESTS = {'11102': '%001A', '11106': '%001C', '11110': '%001A', '11120': '%001A'}


def samples(targets, files, widths):
    """Yield pixel and encoded-length bounds separately for each name source."""
    cast = load(WORK/'glossary/characters.json')
    labels = load(WORK/'glossary/visitors.json')
    names = [person['en'] for person in cast]
    sets = {
        'surname': [name.split()[-1] for name in names],
        'address': sorted(set(v for k,v in targets.items() if k.startswith('11916:'))),
        'full': names,
    }
    terms = [v for k,v in targets.items() if k.startswith('13200:')]
    assert len(terms) == 9
    def measure(value):
        return sum(widths[ord(c)-32] if ' '<=c<='~' else 24 for c in value)

    for group, words in sets.items():
        for key, line in targets.items():
            member = key.split(':')[0]
            if not ('11030'<=member<='11487' or '11525'<=member<='11728') or not TOKEN.search(line):
                continue
            line = build.hint_args.typeset(key,line.strip('<>▽▼'))
            choices = {}
            for token in TOKEN.findall(line):
                if token == '%001T':
                    options = [str(TIME_LIMITS[member])]
                elif int(member) in build.WAR_ITEMS and token=='%001A':
                    options=[targets[build.WAR_ITEMS[int(member)]]]
                elif member in ('11560','11562','11564','11566','11726') and token=='%001B':
                    options=[r['en'] for r in labels['people']]
                elif token == QUESTS.get(member):
                    options = terms
                elif int(member)-1 in build.HINT_SCENES and token=='%001C':
                    options=terms
                elif int(member) in build.SUPPLIES and token in ('%001D','%001I'):
                    options=[targets[build.SUPPLIES[int(member)]]]
                elif member in ('11462','11473','11476','11481') and token=='%001B':
                    options=sets['surname']
                elif member == '11114' and token == '%001B':
                    # No confirmed live substitution yet.
                    options = ['Hangar Entrance']
                elif member in ('11199','11202') and token=='%001D':
                    options = [r['en'] for r in labels['people']]
                elif member=='11213' and token=='%001I':
                    options = [r['en'] for r in labels['items']]
                elif member in ('11225','11228','11231','11234') and token=='%001I':
                    options = [r['en'] for r in labels['lost']]
                elif member=='11244' and token=='%001I':
                    options = [targets['11929:00a81c'],targets['11929:004c6d']]
                elif '11328'<=member<='11340' and token=='%001I':
                    scene=files[int(member)-2].name
                    options=[targets[build.ERRANDS[scene]]]
                elif member in ('11242','11244') and token=='%001P':
                    options = ['behind the school' if member=='11242' else 'at the school gate']
                elif key in ('11384:000599','11384:0005cb') and token=='%001B':
                    options=['Scipio','Penguin','Scipio the Cat','Pen-chan','Pentaro']
                elif token in ('%348A','%090A','%050A','%085A','%042A'):
                    # Only the cat and penguin have this row in 5CA, 5CB and 5DG.
                    options = ['Scipio','Penguin','Scipio the Cat','Pen-chan','Pentaro']
                else:
                    options = words
                choices[token] = options
            # Allow repeated widest values to provide an upper bound.
            def expand(metric):
                return TOKEN.sub(lambda m:max(choices[m[0]],key=metric),line)
            by_width = expand(measure)
            by_length = expand(lambda v:len(v.encode('932')))
            assert '%' not in by_width
            yield group,key,by_width,by_length


def bounds(targets):
    """Index independent upper bounds, without needing a built ISO."""
    from gpo import original
    with original().open('rb') as src:
        files=archive(src)
    widths=load(WORK/'ui/widths.json')['24']
    result={}
    for group,key,by_width,by_length in samples(targets,files,widths):
        result.setdefault(key,set()).update((by_width,by_length))
    return result


def check_fit():
    if not __debug__:
        raise RuntimeError('Assertions required')
    targets = build.translations()
    widths = load(WORK/'ui/widths.json')['24']
    with build.OUTPUT.open('rb') as iso:
        files = archive(iso)
        for member, minutes in TIME_LIMITS.items():
            # 3QK has two extra intervening archive entries.
            i = {'11114':11111,'11199':11197,'11202':11200,'11213':11211,
                 '11236':11222,'11225':11223,'11231':11229,'11234':11232}.get(member,int(member)-1)
            if '11328'<=member<='11340' or member=='11379':i=int(member)-2
            x = files[i]
            data = unpack(readat(iso,DATA+x.offset,x.stored),x)
            assert re.findall(rb'timeLimit\s+(\d+)',data) == [str(minutes).encode()], x.name
            headings = 2 if member=='11234' else 1
            assert len(re.findall(rb'talk_sc\(\s*"001",\s*"\d+",\s*"Objective"\s*\)',data)) == headings, x.name
            assert data.count(b'set_txtchg( "%001T", time )') >= headings, x.name
    print('Verified',len(TIME_LIMITS),'timers and',len(TIME_LIMITS)+1,'headings in the image')

    def measure(value):
        return sum(widths[ord(c)-32] if ' '<=c<='~' else 24 for c in value)

    counts={}
    widest={}
    for group,key,by_width,by_length in samples(targets,files,widths):
        totals=counts.setdefault(group,Counter())
        px = max(map(measure,by_width.split(r'\n')))
        n = max(len(s.encode('932')) for s in by_length.split(r'\n'))
        widest[group] = max(widest.get(group,(0,'','')),(px,key,by_width))
        totals['rows'] += 1
        if px > 544 or n > 46:
            totals['width' if px>544 else 'bytes_only'] += 1
            print(group,key,px,n,ascii(by_width))
    for group,totals in counts.items():
        print(group,dict(totals),'widest',ascii(widest[group]))
    assert len(counts)==3 and all(t['rows']==3521 and len(t)==1 for t in counts.values()),counts


if __name__ == '__main__':
    check_fit()
