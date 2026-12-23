"""Translate equipment display tables without changing the game's lookup records."""
import hashlib
import re
import struct
import postwar
from gpo import original, TR, WORK, load

FIRST = 'ee:2c1740'
# One fallback record follows each array. Validate that too.
TABLES = [(0x289250,129),(0x28a070,173)]
STATS = [(0x2bdec0,129*112),(0x2c2410,173*56)]
POOLS = [(0x2c1740,0x2c2368),(0x2c2370,0x2c23a8),
         (0x2c49e8,0x2c4a48),(0x2c4a50,0x2c4eb8),
         (0x2c4ec0,0x2c5018),(0x2c5020,0x2c55a0)]
MARKERS = {0x2c1730,0x2c2368,0x2c4a48,0x2c4eb8,0x2c5018}


def key(p):
    return f'ee:{p:06x}'


def fields():
    path = TR/'equipment_catalog.json'
    return load(path if path.exists() else TR/'equipment_catalog.en.json')


def references(data):
    result = {}
    for base,count in TABLES:
        for row in range(base,base+count*28,28):
            for delta in (4,16,20):
                site = row+delta
                p = struct.unpack_from('<I',data,site)[0]-postwar.BASE
                assert p%8 == 0 and (p in MARKERS or any(a<=p<b for a,b in POOLS)),hex(p)
                result[site] = p
    return result


def place(source,changes):
    assert hashlib.sha256(source).hexdigest() == postwar.SOURCE
    refs = references(source)
    points = set(refs.values()) - MARKERS
    assert len(points) == 231
    edits = {a:bytearray(b-a) for a,b in POOLS}
    addresses = {a:a for a,b in POOLS}
    widths = load(WORK/'ui/widths.json')['18']
    names = {v['jp']:v['en'] for v in load(WORK/'glossary/items.json')}
    lengths = []
    by_text = {}
    for p in sorted(points):
        s = changes[key(p)]
        jp = postwar.string(source,p).decode('932')
        assert re.fullmatch(r'[ -~★]+',s) and not set(s)&set('%<>|')
        assert s.count('★') == jp.count('★') and ('Dev' in s) == ('要開発' in jp or '開発技能' in jp), key(p)
        if jp in names:
            assert names[jp] == s, key(p)
        width = sum(18 if c=='★' else widths[ord(c)-32] for c in s)
        lengths.append((width,len(s),key(p)))
        assert width<=360 and len(s)<=46, lengths[-1]
        if s in by_text:
            continue
        raw = s.encode('932')
        size = (len(raw)+8)&~7
        for a,b in POOLS:
            q = addresses[a]
            if q+size <= b:
                edits[a][q-a:q-a+len(raw)] = raw
                by_text[s] = q
                addresses[a] = q+size
                break
        else:
            raise ValueError('Equipment text exceeds display pools')
    for site,p in refs.items():
        if p in points:
            edits[site] = struct.pack('<I',postwar.BASE+by_text[changes[key(p)]])
    print('Equipment catalog',len(points),'fields, widest',max(lengths),'spare bytes',
          sum(b-addresses[a] for a,b in POOLS))
    return edits


def verify(source,data,changes):
    assert len(data) == len(source)
    before,after = references(source),references(data)
    assert len(before) == len(after) == 906
    rows = fields()
    assert set(rows) == {key(p) for p in set(before.values())-MARKERS}
    assert rows.items() <= changes.items()
    for site,p in before.items():
        if p in MARKERS:
            assert after[site] == p
            assert postwar.string(source,p) == postwar.string(data,p)
        else:
            assert postwar.string(data,after[site]) == rows[key(p)].encode('932')
    for start,count in TABLES:
        for pos in range(start,start+count*28,28):
            for a,b in ((0,4),(8,16),(24,28)):
                assert source[pos+a:pos+b] == data[pos+a:pos+b],hex(pos)
    for p,n in STATS:
        assert source[p:p+n] == data[p:p+n],hex(p)
    print('Verified all equipment descriptions, 906 references and 302 unchanged lookup records')


def sample(data,k):
    p = int(k[3:],16)
    field = next(s for s,q in references(postwar.read(original())).items() if q==p)
    return postwar.string(data,references(data)[field]).decode('932')


if __name__ == '__main__':
    import argparse
    import zipfile
    from pathlib import Path
    import build
    if not __debug__:
        raise SystemExit('Assertions required')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state',type=Path,help='Cold-boot title capture')
    args = parser.parse_args()
    source = postwar.read(original())
    current = postwar.read(build.OUTPUT)
    targets = build.translations()
    verify(source,current,targets)
    if args.state:
        with zipfile.ZipFile(args.state) as z:
            ram = z.read('eeMemory.bin')
        verify(source,ram[postwar.BASE:postwar.BASE+len(source)],targets)
