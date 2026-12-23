"""Check native mission tables, result labels and hangar UI in SCPS_151.10."""
import hashlib
import re
import struct

import font_bank
import postwar
from gpo import WORK, TR, original, archive, unpack, DATA, readat, load

FIRST = 'ee:2b10f8'
# Inventory identifiers also used for lookups. Register their display translations only.
INDIRECT = {'ee:2bcb80','ee:2bcc00','ee:2bcc60'}
POOLS = [(0x2b10f8,0x2b1278),(0x2b1280,0x2b1298),(0x2b3538,0x2b35a8),(0x2b3e20,0x2b3f48)]
TABLES = [(0x283940,16),(0x283980,17),(0x283b60,5),(0x283b80,4),
          (0x283bc0,5),(0x283be0,9),(0x283c10,17)]
PERCENT = (0x2b3fd0,0x2b3ff0,0x2b4040,0x2b4090,0x2b40c0,0x2b40f0,0x2b4110)


def fields():
    path = TR/'native_combat.json'
    return load(path if path.exists() else TR/'native_combat.en.json')


def references(data):
    refs = {}
    for p,count in TABLES:
        for site in range(p,p+4*count,4):
            q = struct.unpack_from('<I',data,site)[0]-postwar.BASE
            assert q%8 == 0 and any(a<=q<b for a,b in POOLS), hex(q)
            refs[site] = q
    return refs


def key(p):
    return f'ee:{p:06x}'


def place(source, changes):
    """Pack identical mission and result labels once and adjust the data pointers."""
    assert hashlib.sha256(source).hexdigest() == postwar.SOURCE
    refs = references(source)
    positions = sorted(set(refs.values()))
    assert len(positions) == 69
    for start,end in POOLS:
        cursor = start
        for pos in positions:
            if start<=pos<end:
                assert cursor == pos
                stop = source.index(0,pos,end)
                cursor = (stop+8)&~7
                assert not any(source[stop:cursor])
        assert cursor == end
    packed = {a:bytearray(b-a) for a,b in POOLS}
    strings = {}
    addresses = {}
    used = 0
    for p in positions:
        raw = changes[key(p)].encode('ascii')
        assert raw and not re.search(rb'[\x00-\x1f%<>|]',raw)
        if raw not in strings:
            size = (len(raw)+8)&~7
            for a,b in POOLS:
                q = addresses.get(a,a)
                if q+size <= b:
                    packed[a][q-a:q-a+len(raw)] = raw
                    addresses[a] = q+size
                    strings[raw] = q
                    used += size
                    break
            else:
                raise ValueError('Mission label pools exhausted')
    for site,p in refs.items():
        q = strings[changes[key(p)].encode('ascii')]
        packed[site] = struct.pack('<I',postwar.BASE+q)
    print('Combat label pools',used,'of',sum(b-a for a,b in POOLS),'bytes')
    return packed


def direct(source, changes):
    special = {key(p) for p in references(source).values()} | INDIRECT
    return {k:v for k,v in changes.items() if k not in special}


def extra(source, changes):
    return {postwar.string(source,int(k[3:],16)).decode('932'):changes[k] for k in INDIRECT}


def verify(source, data, changes, labels=None):
    assert hashlib.sha256(source).hexdigest() == postwar.SOURCE
    assert len(data) == len(source)
    old,new = references(source),references(data)
    for site,p in old.items():
        assert postwar.string(data,new[site]) == changes[key(p)].encode('ascii')
    sizes = load(WORK/'ui/widths.json')
    items = fields()
    assert len(items) == 242 and items.items() <= changes.items()
    for k,v in items.items():
        p = int(k[3:],16)
        if k in INDIRECT:
            jp = postwar.string(source,p)
            assert postwar.string(data,p) == jp
            if labels is not None:
                assert labels[jp] == v.encode('ascii')
            continue
        if p in old.values():
            continue
        raw = postwar.string(data,p)
        assert raw == v.encode('932'), k
        assert re.findall(rb'%[ds]|\n',raw) == re.findall(rb'%[ds]|\n',postwar.string(source,p)), k
        if p in PERCENT or p in (0x2b4140,0x2b4170):
            # The digits are separate widgets. Keep their full-width space and unit.
            jp = postwar.string(source,p).decode('932')
            prefix,tail = v.split('\u3000',1)
            assert '\u3000'+tail == jp.split('\uff1a',1)[1], k
            for size in (18,24):
                pixels = sum(sizes[str(size)][ord(c)-32] for c in prefix)
                assert abs(pixels-5*size) <= (2 if size==18 else 8), (k,size,pixels)
    print('Verified combat UI',len(items),'fields and',len(new),'table references')


def check_iso(iso, changes):
    with iso.open('rb') as f:
        x = archive(f)[font_bank.FONT]
        labels = font_bank.read_labels(unpack(readat(f,DATA+x.offset,x.stored),x))
    verify(postwar.read(original()),postwar.read(iso),changes,labels)


def sample(data, k):
    p = int(k[3:],16)
    if k in INDIRECT:
        raise ValueError('Display-only label')
    if any(a<=p<b for a,b in POOLS):
        old = references(postwar.read(original()))
        site = next(s for s,q in old.items() if q==p)
        p = references(data)[site]
    return postwar.string(data,p).decode('932')


def check_loaded(ram):
    # The native tables use absolute EE addresses. Three item names use font labels.
    source = postwar.read(original())
    start = postwar.BASE
    data = ram[start:start+len(source)]
    verify(source,data,fields())
    print('Matched native combat UI in EE memory')


if __name__ == '__main__':
    import build
    if not __debug__:
        raise SystemExit('Assertions required')
    import argparse
    import zipfile
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state',type=Path,help='Verify the native tables in an emulator capture')
    args = parser.parse_args()
    check_iso(build.OUTPUT, build.translations())
    if args.state:
        with zipfile.ZipFile(args.state) as z:
            check_loaded(z.read('eeMemory.bin'))
