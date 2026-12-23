"""Import the two English ASCII sheets and optical pairs from White 0.8.6."""
from gpo import ROOT, WORK, dump, index, load, readat, unpack
import hashlib
import struct

FILE = WORK/'ui/shiro-font.json'
SOURCE = ROOT.parent/'Gunparade Orchestra 1 Shiro no Sou/work/output/GPO-White-v0.8.6.iso'
HASHES = {
    18:'3575fe7ba01f3cdbdc3884d2584bd06c862a3c61385bf3e65d36ea5f43125fc3',
    24:'024b33df04ae1b5ca6666a90c54af54dd7d9cd10237da003de30db2d466e2357',
}
PAIR_HASH = '5ac54dbbfb432fd60999152f180ca419124b1ed19796460aff7478ad051c136c'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def rows(px, code):
    pitch = 80 if px == 18 else 96
    n = code - 32
    start = 64 + n//16*px*pitch + n%16*(pitch//16)
    for y in range(px):
        p = start + y*pitch
        yield slice(p,p+pitch//16)

def apply(sheet, widths, px, data=None):
    # All other pixels, header and palette are shared. Check the complete
    # reconstructed sheet against the White build, including those bytes.
    if data is None:
        data = load(FILE)
    out = bytearray(sheet)
    widths = widths.copy()
    for key, (advance, bits) in data['cells'][str(px)].items():
        code = int(key)
        widths[code-32] = advance
        block = bytes.fromhex(bits)
        for y, region in enumerate(rows(px,code)):
            n = region.stop-region.start
            out[region] = block[y*n:(y+1)*n]
    assert digest(out) == HASHES[px]
    return bytes(out), widths

def pairs(data=None):
    if data is None:
        data = load(FILE)
    table = bytes.fromhex(''.join(data['pairs']))
    assert len(table)==58*29 and digest(table)==PAIR_HASH
    return table

def extract(path):
    import vwf
    result = dict(source=path.name, cells={})
    with path.open('rb') as iso:
        start = 32581*2048
        size = struct.unpack('<I',readat(iso,start+8,4))[0]
        assert 0 < size < 1024*1024
        files = list(index(readat(iso,start,size)))
        base = 297*2048-0xfff00
        metrics = readat(iso,base+0x1a1e70,96)
        for i,j,px,shift in [(9128,10851,18,0),(9129,10852,24,4)]:
            x = files[i]
            assert x.name == f'ASCII_{px}.TM2'
            source = unpack(readat(iso,1028632*2048+x.offset,x.stored),x)
            assert digest(source) == HASHES[px]
            widths = [(b >> shift)&15 for b in metrics]
            old, advances = vwf.font(j,straight_quotes=False)
            cells = result['cells'][str(px)] = {}
            for c in range(32,128):
                pieces = list(rows(px,c))
                if advances[c-32]!=widths[c-32] or any(source[r]!=old[r] for r in pieces):
                    cells[str(c)] = [widths[c-32],b''.join(source[r] for r in pieces).hex()]
            assert apply(old,advances,px,result) == (source,widths)
            print(x.name,'changed codes',list(cells),'apostrophe',cells['39'][1][:24],digest(source))
        start = base + 0x39d8b8 - 50*68 + 34
        result['pairs'] = [readat(iso,start+68*i,29).hex() for i in range(58)]
        print('Optical pairs A..z, signed adjustments biased by 4, first row',result['pairs'][0])
        pairs(result)
    return result

if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    data = extract(SOURCE)
    print('Destination',FILE)
    if args.write:
        dump(FILE,data)
