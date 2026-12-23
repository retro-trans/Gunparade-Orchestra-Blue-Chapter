"""Validate family names in the supplemental actor table without changing cast keys."""
import hashlib
from gpo import WORK, load, original
import postwar

SLOTS = (*range(0x28119c,0x281364,76),*range(0x281578,0x281908,76))
KEYS = tuple(f'ee:{p:06x}' for p in SLOTS)


def aliases(source, targets):
    assert hashlib.sha256(source).hexdigest() == postwar.SOURCE
    people = load(WORK/'glossary/support_cast.json')['people']
    assert tuple(r['id'] for r in people)==KEYS and len(KEYS)==18
    pairs = {}
    for p,r in zip(SLOTS,people):
        assert postwar.string(source,p)==r['jp'].encode('932')
        assert targets[r['id']]==r['en']
        pairs[r['jp']]=r['en']
    assert len(pairs)==18
    return pairs


def verify(data,bank,targets):
    src=postwar.read(original())
    for p in SLOTS:
        assert data[p:p+76]==src[p:p+76],hex(p)
    pairs=aliases(src,targets)
    widths=load(WORK/'ui/widths.json')
    for jp,en in pairs.items():
        assert bank[jp.encode('932')]==en.encode('ascii')
        for size in (18,24):
            assert sum(widths[str(size)][ord(c)-32] for c in en)<=8*size,en
    print('Verified 18 supplemental surnames, all actor records unchanged')


if __name__ == '__main__':
    import argparse
    import zipfile
    import font_bank
    import build
    import hangar
    if not __debug__: raise SystemExit('Assertions required')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state',help='Cold title capture')
    args=parser.parse_args()
    targets=build.translations()
    verify(postwar.read(build.OUTPUT),hangar.lookup(build.OUTPUT),targets)
    if args.state:
        with zipfile.ZipFile(args.state) as state:
            ram=state.read('eeMemory.bin')
        bank=font_bank.read_labels(ram[font_bank.ADDRESS:font_bank.ADDRESS+font_bank.SIZE])
        verify(ram[postwar.BASE:],bank,targets)
