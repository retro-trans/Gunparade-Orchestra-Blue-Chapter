"""Hangar panels, combat prompts and display-only identifiers in SCPS_151.10."""
import hashlib
import struct
from pathlib import Path

import font_bank
import postwar
from gpo import DATA, TR, WORK, archive, load, original, readat, unpack

FIRST = 'ee:2aa268'
# Some keys participate in stat, skill and actor lookups. Leave them intact,
# including the global constructors which copy the terrain names at startup.
INDIRECT = {f'ee:2{offset}' for offset in (
    'a3ea8 a3eb8 a3ec0 a3ec8 a3ed8 a3ee0 a3ee8 a3ef0 a3ef8 a3f00 a3f08 '
    'a3f10 a3f20 a3f38 a3f48 a3f58 c0a10 c0af0 c0b60 c0c40 c0cb0 c0e00 '
    'c0e70 c0ee0 c0f50 c10a0 c1110 c1180 c11f0 c1260 c12d0 c1340 c13b0 '
    'c1420 c1500 c1570 c15e0 c1650 aa840 aa848 ab758 ab770 ab780 ab850 '
    'ab860 ab870 b4d68 b4d78 b4d88'
).split()}
# Each of these pointers is shared by a data table of hangar UI labels.
TABLES = ((0x282480,4),(0x2824a8,3),(0x2824f0,3),(0x282500,2),
          (0x282510,5),(0x282528,3),(0x282570,2),(0x282580,2),
          (0x2825c0,2),(0x2825d0,2))


def fields():
    path = TR/'hangar.json'
    return load(path if path.exists() else TR/'hangar.en.json')


def aliases(source, targets):
    assert hashlib.sha256(source).hexdigest() == postwar.SOURCE
    pairs = {postwar.string(source,int(k[3:],16)).decode('932'):targets[k] for k in INDIRECT}
    assert len(pairs) == len(INDIRECT) == 49
    return pairs


def lookup(iso):
    with iso.open('rb') as f:
        x = archive(f)[font_bank.FONT]
        return font_bank.read_labels(unpack(readat(f,DATA+x.offset,x.stored),x))


def verify(source, patched, targets, bank):
    rows = fields()
    assert len(rows)==86 and rows.items() <= targets.items()
    assert INDIRECT < rows.keys()
    for jp,en in aliases(source,rows).items():
        assert bank[jp.encode('932')]==en.encode('ascii'),en
    widths = load(WORK/'ui/widths.json')['18']
    lengths = []
    for k,v in rows.items():
        p = int(k[3:],16)
        old = postwar.string(source,p)
        if k in INDIRECT:
            assert postwar.string(patched,p)==old,k
        else:
            assert postwar.string(patched,p)==v.encode('ascii'),k
            assert old.count(b'\n')==v.count('\n') and '%' not in v
            end = (p+len(old)+8)&~7
            assert p+len(v)<end and not any(patched[p+len(v):end]),k
        for line in v.splitlines():
            lengths.append((sum(widths[ord(c)-32] for c in line),k))
    assert max(lengths)[0] <= 320
    refs = 0
    for start,n in TABLES:
        assert source[start:start+n*4] == patched[start:start+n*4]
        for p in struct.unpack_from(f'<{n}I',patched,start):
            assert f'ee:{p-postwar.BASE:06x}' in rows
            refs += 1
    assert patched[0x2c09a0:0x2c16c0]==source[0x2c09a0:0x2c16c0]
    print('Verified 37 hangar and combat labels, 49 aliases,',refs,'table references, widest',max(lengths))


if __name__ == '__main__':
    import argparse
    import zipfile
    import build
    if not __debug__:
        raise SystemExit('Assertions required')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state',type=Path,help='Check an isolated title capture')
    args = parser.parse_args()
    src = postwar.read(original())
    bank = lookup(build.OUTPUT)
    verify(src,postwar.read(build.OUTPUT),build.translations(),bank)
    if args.state:
        with zipfile.ZipFile(args.state) as z:
            ram=z.read('eeMemory.bin')
        resident=font_bank.read_labels(ram[font_bank.ADDRESS:font_bank.ADDRESS+font_bank.SIZE])
        assert resident==bank
        verify(src,ram[postwar.BASE:postwar.BASE+len(src)],fields(),resident)
        print('Matched hangar labels, Genju keys and font lookup in EE memory')
