"""Native postwar outcomes, hospital record and save summaries in SCPS_151.10."""
import hashlib
import re
import struct
from gpo import MAIN, TR, WORK, original, readat, load

FILE = 'SCPS_151.10'
BASE = 0xfff00
SOURCE = 'f8237218f6c6db013a375ec72ac57fc0a6180c4ce6a1f777c63916caa1e81a25'
# Original source, ADDIU a1,a1 site and new string start, all file offsets.
# The long outcomes use space after five shorter translated card warnings.
DEST = {
    0x2a6d10:(0x14c070,0x2a6da0), 0x2a6d30:(0x14c0f8,0x2a6d60),
    0x2a6d60:(0x14c1c4,0x2a7988), 0x2a6da0:(0x14c23c,0x2a7a48),
    0x2a6dd0:(0x14c2bc,0x2a6dd0), 0x2a6e20:(0x14c344,0x2a7b10),
    0x2a6e60:(0x14c410,0x2a7de8), 0x2a6e90:(0x14c468,0x2a6e60),
    0x2a6eb0:(0x14c4c0,0x2a7e88), 0x2a6ed0:(0x14c518,0x2a6ed0),
    0x2a6f20:(0x14c570,0x2a6f20), 0x2a6f50:(0x14c5e8,0x2a6f50),
    0x2a6f70:(0x14c640,0x2a6d10), 0x2a6f80:(0x14c690,0x2a6f80),
}
DONORS = {0x2a7988:0x2a7900, 0x2a7a48:0x2a79c0, 0x2a7b10:0x2a7a80,
          0x2a7de8:0x2a7d80, 0x2a7e88:0x2a7e20}
KEYS = {f'ee:{p:06x}' for p in DEST}
FIRST = 'ee:2a6d10'


def read(path):
    with path.open('rb') as iso:
        return readat(iso, *MAIN[FILE])


def string(data, offset):
    return data[offset:data.index(0,offset)]


def instruction(p):
    # Each address pair already loads high half 0x3a.
    low = BASE + p - 0x3a0000
    assert -32768 <= low < 32768
    return struct.pack('<I',0x24a50000 | (low & 0xffff))


def place(source, before, changes):
    assert hashlib.sha256(source).hexdigest() == SOURCE
    widths = load(WORK/'ui/widths.json')['24']
    result = bytearray(before)
    assert len(set(q for site,q in DEST.values())) == len(DEST) == 14
    for p,(site,q) in DEST.items():
        key = f'ee:{p:06x}'
        assert source[site:site+4] == before[site:site+4] == instruction(p)
        assert struct.pack('<I',0x3c05003a) in source[site-20:site]
        donor = DONORS.get(q,q)
        assert q % 8 == 0 and (q in DEST or q in DONORS)
        end = (source.index(0,donor)+8)&~7
        assert not any(source[source.index(0,donor):end])
        if q in DONORS:
            original_label = changes[f'ee:{donor:06x}'].encode('ascii')
            assert before[donor:q] == (original_label+b'\0').ljust(q-donor,b'\0')
            assert not any(before[q:end])
        else:
            assert before[q:end] == source[q:end]
        raw = changes[key].encode('ascii')
        assert 0 < len(raw) < end-q and not re.search(rb'[\x00%<>|]',raw), key
        assert raw.count(b'\n') == string(source,p).count(b'\n')
        assert raw.endswith(b'\n') == string(source,p).endswith(b'\n')
        for line in raw.splitlines():
            width = sum(widths[c-32] for c in line)
            assert len(line) <= 46 and width <= 544, (key,width)
        result[q:end] = raw.ljust(end-q,b'\0')
        result[site:site+4] = instruction(q)
    return bytes(result)


def verify(source, data, changes):
    assert hashlib.sha256(source).hexdigest() == SOURCE and len(data) == len(source)
    for p,(site,q) in DEST.items():
        assert data[site:site+4] == instruction(q)
        assert string(data,q) == changes[f'ee:{p:06x}'].encode('ascii')
        assert data[site-20:site] == source[site-20:site]
    for p in DONORS.values():
        assert string(data,p) == changes[f'ee:{p:06x}'].encode('ascii')
    fixed = 0
    for k,en in changes.items():
        if not ('ee:2a7090'<=k<='ee:2a7120' or 'ee:2a87e0'<=k<='ee:2a89b0'):
            continue
        p = int(k[3:],16)
        assert string(data,p) == en.encode('ascii')
        assert re.findall(rb'%[-0-9]*[ds]|\n',string(data,p)) == re.findall(rb'%[-0-9]*[ds]|\n',string(source,p))
        fixed += 1
    assert fixed == 37, fixed
    for k,v in progress_fields().items():
        p = int(k[3:],16)
        if p not in DEST:
            assert string(data,p) == v.encode('932'), k
        assert changes[k] == v
    print('Verified 14 postwar outcomes, 5 card notices, 39 item and daily entries and',fixed,'record and save fields')


def progress_fields():
    path = TR/'native_progress.json'
    items = load(path if path.exists() else TR/'native_progress.en.json')
    assert len(items) == 90
    return items


def check_loaded(ram):
    fields = progress_fields()
    for key,text in fields.items():
        p = int(key[3:],16)
        if p in DEST:
            site,q = DEST[p]
            if ram[site+BASE:site+BASE+4] != instruction(q):
                raise ValueError(f'Stale postwar reference at {site:#x}')
            p = q
        if not ram.startswith(text.encode('932')+b'\0',BASE+p):
            raise ValueError('Stale field '+key)
    print('Matched',len(fields),'English fields in EE memory, including all 14 outcome references')


if __name__ == '__main__':
    import build
    if not __debug__:
        raise SystemExit('Assertions required')
    import argparse
    import zipfile
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state',type=Path,help='Check a cold-boot PCSX2 state as well')
    args = parser.parse_args()
    verify(read(original()),read(build.OUTPUT),build.translations())
    if args.state:
        with zipfile.ZipFile(args.state) as z:
            check_loaded(z.read('eeMemory.bin'))
