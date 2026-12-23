"""Verify the battle overlay's fixed text slots and assemble its 14 event pages."""
import argparse
import hashlib
import struct

from gpo import MAIN, WORK, original, readat, load

FILE = 'OVL_BTL.BIN'
TABLE = 0xcdcd0
PAGE_COUNT = 14
COLUMNS = 12
START, END = 0xd8590, 0xd8df0
SOURCE_SHA = '0e8ef1ed00b730e10dde5a3a0d9d12e0e6c81d2f8ae91189cdef0e31a5b00012'
MEMBER = 'Scipio Numa Bufuricola'
UNIT = 'Nue Mountain Cavalry'


def read(iso):
    with iso.open('rb') as f:
        return readat(f, *MAIN[FILE])


def pages(data, member=MEMBER, unit=UNIT):
    """Follow the string assembly cases at overlay offsets A02EC, A0430 and A0528."""
    base, = struct.unpack_from('<I', data, 8)
    assert base == 0x46b280
    for page in range(PAGE_COUNT):
        fields = struct.unpack_from('<12I', data, TABLE + 4*COLUMNS*page)
        parts = []
        for ptr in fields:
            p = ptr - base
            assert START <= p < END
            value = data[p:data.index(0, p, END)].decode('ascii')
            parts.append((f'btl:{p:06x}', value))
        i = 0
        lines = []
        while i < COLUMNS:
            key, word = parts[i]
            i += 1
            if word == 'END':
                assert not any(v for _, v in parts[i:])
                break
            if word in ('MNAMESTART', 'NAMEINSERT'):
                key, before = parts[i]
                last, after = parts[i+1]
                text = before + (member if word == 'MNAMESTART' else unit) + after
                ids = tuple(k for k, v in parts[i:i+2] if v)
                i += 2
            elif word == 'NAMESTART':
                key, after = parts[i]
                text = unit + after
                ids = (key,)
                i += 1
            else:
                text = word
                ids = (key,) if text else ()
            lines.append((ids, text))
        else:
            raise ValueError(f'No END in overlay page {page+1}')
        yield lines


def sample(data, key):
    """Use the first text fragment as the ID of a complete rendered line."""
    for lines in pages(data):
        for ids, text in lines:
            if ids and ids[0] == key:
                return text
    raise ValueError('Choose the first text fragment of the line: ' + key)


def verify(source, patched, changes, verbose=False):
    assert hashlib.sha256(source).hexdigest() == SOURCE_SHA
    assert len(source) == len(patched)
    pos = 0
    story = set()
    labels = {}
    for key, value in sorted(changes.items()):
        p = int(key.split(':')[1], 16)
        assert key.startswith('btl:') and p % 8 == 0 and pos <= p and p >= 0xcfbe8
        assert patched[pos:p] == source[pos:p], key
        q = source.index(0, p)
        end = (q+8) & ~7
        if any(source[q:end]):
            end = q+1
        assert not any(source[q:end])
        assert value and value.isascii() and '%' not in value
        raw = value.encode('ascii')
        assert len(raw) < end-p and patched[p:end] == raw.ljust(end-p, b'\0'), key
        assert source[p:q].count(b'\n') == raw.count(b'\n')
        jp = source[p:q]
        if START <= p < END:
            story.add(key)
        else:
            assert labels.setdefault(jp, value) == value, key
        pos = end
    assert patched[pos:] == source[pos:]
    widths = load(WORK/'ui/widths.json')['24']
    seen, sizes = set(), []
    for num, lines in enumerate(pages(patched), 1):
        if verbose:
            print('Page', num)
        for keys, line in lines:
            seen.update(keys)
            if verbose:
                print(' '.join(keys), line)
            px = sum(widths[ord(c)-32] for c in line)
            assert len(line) <= 46 and px <= 544, (num, line, px, len(line))
            sizes.append((px, len(line), num))
    assert seen == story and len(story) == 65, seen ^ story
    print('Verified battle overlay', len(changes), 'slots,', len(story), 'fragments,',
          PAGE_COUNT, 'pages, widest', max(sizes), 'longest', max(n for _, n, _ in sizes))


if __name__ == '__main__':
    import build
    if not __debug__:
        raise SystemExit('Assertions required')
    parser = argparse.ArgumentParser()
    parser.add_argument('--plan', action='store_true', help='Test targets before building')
    parser.add_argument('--pages', action='store_true', help='Print assembled English pages')
    args = parser.parse_args()
    before = read(original())
    edits = {k:v for k,v in build.translations().items() if k.startswith('btl:')}
    after = build.patch('btl', FILE, before, edits) if args.plan else read(build.OUTPUT)
    verify(before, after, edits, args.pages)
