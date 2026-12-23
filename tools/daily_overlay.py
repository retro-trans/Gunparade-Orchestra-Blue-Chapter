"""Pack the relationship text tables and check daily notices in OVL_FREE.BIN."""
import hashlib
import re
import struct
from gpo import MAIN, original, readat, load, WORK

FILE = 'OVL_FREE.BIN'
SOURCE = '4799075a254a9e5c3d5d231b6e6bdbe263c019ad6d59c3f21e07604b79b106d9'
BASE = 0x46b280
START, END = 0xce348, 0xce760
OPINIONS = tuple(range(0xc70f4, 0xc71c8, 8))
PAIRS = tuple(range(0xc71d0, 0xc7314, 4))
FIRST = 'free:0ce348'


def read(path):
    with path.open('rb') as f:
        return readat(f, *MAIN[FILE])


def references(data):
    for field in OPINIONS + PAIRS:
        p = struct.unpack_from('<I', data, field)[0] - BASE
        assert START <= p < END and p % 8 == 0
        yield field, p


def pack(source, changes):
    """Return English text and pointer edits without changing any score thresholds."""
    assert hashlib.sha256(source).hexdigest() == SOURCE
    ref = dict(references(source))
    pool = bytearray(END-START)
    addresses = {}
    cursor = START
    assert len(set(ref.values())) == 72
    for p in sorted(set(ref.values())):
        key = f'free:{p:06x}'
        raw = changes[key].encode('ascii')
        # Centering subtracts byte length from 18 and 16 respectively
        # before a logical right shift at 0x9ADA0 and 0x9AE40.
        assert 0 < len(raw) <= (18 if p < 0xce4c8 else 16), key
        assert not re.search(rb'[%\x00-\x1f<>]', raw)
        addresses[p] = cursor
        assert cursor + len(raw) < END, key
        pool[cursor-START:cursor-START+len(raw)] = raw
        cursor = (cursor+len(raw)+8) & ~7
    edits = {START: bytes(pool)}
    for field, original_pos in ref.items():
        edits[field] = struct.pack('<I', BASE+addresses[original_pos])
    if 'free:0cb2c8' in changes:
        import campus_map
        edits.update(campus_map.pack(source,changes))
    if 'free:0d0648' in changes:
        import report_date
        edits.update(report_date.pack(source,changes))
    import day_one
    edits.update(day_one.overlay(source))
    return edits


def verify(source, data, changes):
    assert len(data) == len(source)
    expected = pack(source, changes)
    labels = dict(references(data))
    old = dict(references(source))
    assert len(labels) == 108
    widths = load(WORK/'ui/widths.json')['18']
    sizes = []
    for field, p in labels.items():
        key = f'free:{old[field]:06x}'
        raw = data[p:data.index(0, p, END)]
        assert raw == changes[key].encode('ascii')
        width = sum(widths[c-32] for c in raw)
        assert width <= (162 if field in OPINIONS else 144), (key,width)
        sizes.append((width,key))
    for i, field in enumerate(PAIRS):
        assert labels[field] == labels[PAIRS[i%9*9+i//9]]
    ordinary = 0
    for key, text in changes.items():
        p = int(key[5:], 16)
        if START <= p < END:
            assert p in old.values(), key
            continue
        if p >= 0xd0000 or 0xcc7e0 <= p <= 0xcc9d0 or p in (0xc8a40, 0xcbb10, 0xcbb30, 0xcba38):
            continue  # Status, area and civilian labels pass through display lookup.
        end = source.index(0, p)
        stop = (end+8) & ~7
        if any(source[end:stop]):
            stop = end+1
        raw = text.encode('932')
        assert len(raw) < stop-p and p % 8 == 0
        if p in expected:
            assert expected[p].startswith(raw+b'\0') and len(expected[p])==stop-p
        else:
            expected[p] = raw.ljust(stop-p,b'\0')
        if p == 0xcf210:
            assert re.findall(rb'%[-0-9]*[ds]',raw) == [b'%2d', b'%-12s', b'%3s']
            assert raw.endswith(b'\n\n')
        ordinary += 1
    if 'free:0cb2c8' in changes:
        import campus_map
        campus_map.verify(source,data,changes)
    if 'free:0d0648' in changes:
        import report_date
        report_date.verify(source,data,changes)
    expected[0x49470] = bytes.fromhex('2874a524')
    cursor = 0
    for p, raw in sorted(expected.items()):
        assert cursor <= p and data[cursor:p] == source[cursor:p], hex(p)
        assert data[p:p+len(raw)] == raw, hex(p)
        cursor = p+len(raw)
    assert data[cursor:] == source[cursor:]
    print('Verified daily overlay',ordinary,'fixed fields, 27 opinions, 81 pairs, widest',max(sizes))


def check_loaded(reader, data, required=True):
    """Compare immutable tables in a live or captured EE memory image."""
    if reader(BASE,64) != data[:64]:
        if required:
            raise ValueError('Daily overlay is not loaded')
        return
    for a,b in [(OPINIONS[0]-4, PAIRS[-1]+4), (START,END),
                (0xbaed0,0xbaf34), (0xd0640,0xd06c0),
                (0xc6cf0,0xc7098), (0xc7e20,0xc7e40), (0xc83d8,0xc8420),
                (0xc8760,0xc89c8), (0xc8b60,0xc8bc8), (0xc8e60,0xc8ec0), (0xcb2c8,0xcb2d0), (0xcc330,0xcc340),
                (0xcc7d8,0xcc9d8), (0xccca0,0xcccb8),
                (0xcb760,0xcb8c0), (0xcc3e0,0xcc718),
                (0xce190,0xce2a0), (0xcf320,0xcf460), (0xcf798,0xcf868)]:
        if reader(BASE+a,b-a) != data[a:b]:
            raise ValueError(f'Stale daily overlay at {a:#x}. Boot the current image.')
    print('Matched daily overlay in EE memory including all 108 relationship references')


if __name__ == '__main__':
    import build
    import argparse
    from pathlib import Path
    import zipfile
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state', type=Path, help='Check an additional cold-boot PCSX2 capture')
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit('Assertions required')
    targets = {k:v for k,v in build.translations().items() if k.startswith('free:')}
    data = read(build.OUTPUT)
    verify(read(original()), data, targets)
    if args.state:
        with zipfile.ZipFile(args.state) as z:
            ram = z.read('eeMemory.bin')
        check_loaded(lambda p,n:ram[p:p+n], data)
