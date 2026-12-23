"""Position the four timed lines of SC5_1A demo 001 using the 24px atlas."""
import re
import struct
from vwf import BASE, jump

X = 0x386948
CODE = 0x3883e4
Y = 0x388480
SITE = 0x23ece8
# The formatter adds a break at column 46, in addition to explicit breaks.
ROWS = (1, 3, 6, 8)
TOP = (64, 100, 160, 196)
COLUMNS = 46

def layout(script, sheet):
    first = script[8:].split(b'002:', 1)[0]
    lines = re.findall(rb'<([^<>]*)>', first)
    assert len(lines) == 5 and lines.pop(2) == b''
    assert all(re.fullmatch(rb'[ -~]{46}', line) for line in lines)
    assert lines[0][27:35] == b' dedicat'
    # Use the visible edges, ignoring the faintest antialiasing pixels.
    def edges(c):
        n = c - 32
        start = 64 + (n//16)*24*96 + (n%16)*6
        ink = [x for x in range(12) if any(
            (sheet[start + y*96 + x//2] >> (4*(x%2))) & 15 >= 5 for y in range(24))]
        return min(ink), max(ink)
    for row, top, line in zip(ROWS, TOP, lines):
        text = line.lstrip()
        pad = len(line) - len(text)
        positions = []
        pen = 0
        for char in text:
            if char == 32:
                positions.append(pen)
                pen += 6
            else:
                left, right = edges(char)
                positions.append(pen - left)
                pen += right - left + 1 + 2
        width = pen - 2
        # The text widget starts at screen x=48. Keep the original blank
        # quads and their fade slots, but center only the visible text.
        start = (544 - width)//2
        assert start >= 8 and text[-1] != 32
        xs = [i*start//pad for i in range(pad)] + [start+x for x in positions]
        yield row, top, xs, width

def install(elf, script, sheet):
    offsets = bytearray()
    heights = bytearray(9)
    for row, top, xs, width in layout(script, sheet):
        # One byte per glyph relative to an 8px grid, including all spaces.
        offsets.extend(x - i*8 + 80 for i,x in enumerate(xs))
        heights[row] = top
        print('Dedication row',row,'visible width',width,'top',top)
    assert X + len(offsets) == 0x386a00
    # Non-centered timed path only. s3 = widget, s0 = latest quad,
    # s1 = formatted line, s2 = byte column, a0 = layout. The full
    # formatted string is available before the first glyph is displayed.
    words = []
    # Conditional branches cannot reach the caller. Target a local exit.
    exits = []
    def skip(op):
        exits.append(len(words))
        words.append(op)
    words += [0x926800a8, 0x31080001]   # long std::string
    skip(0x11000000)                    # beqz t0,exit
    words += [0x8e6900ac, 0x240800c2]   # length incl. line breaks
    skip(0x15090000)
    words += [0x8e6a00b0, 0x8d49001c, 0x3c086465, 0x35086420]  # " ded"
    skip(0x15090000)
    words += [0x8d490020, 0x3c087461, 0x35086369]  # "icat"
    skip(0x15090000)
    words += [0x2e0800b8]              # sltiu t0,s0,184
    skip(0x11000000)
    words += [0x2e280009]              # sltiu t0,s1,9
    skip(0x11000000)
    words += [
        0x3c080038,                    # lui t0,0x38
        0x3c090039, 0x01314821,        # t1 = 0x390000 + s1
        0x91290000 | (Y & 0xffff),     # lbu t1,Y(t1) (signed displacement)
    ]
    skip(0x11200000)
    words += [
        0x01104021,                    # addu t0,t0,s0
        0x91080000 | (X & 0xffff),     # lbu t0,X(t0)
        0x001250c0,                    # sll t2,s2,3
        0x010a4021, 0x2508ffb0,        # t0 += t2 - 80
        0x8c8a0018, 0x00105900,        # t2 = quads, t3 = index * 16
        0x014b5021,                    # addu t2,t2,t3
        0xa5480004, 0xa5490006,        # sh destination x,y
    ]
    for i in exits:
        words[i] |= len(words)-i-1
    words += [jump(SITE+8), 0]
    code = struct.pack('<%dI'%len(words), *words)
    assert CODE + len(code) <= Y
    for addr, data in ((X,offsets), (CODE,code), (Y,heights)):
        p = addr - BASE
        assert not any(elf[p:p+len(data)])
        elf[p:p+len(data)] = data
    assert elf[SITE-BASE:SITE-BASE+4] == bytes(4)
    struct.pack_into('<I',elf,SITE-BASE,jump(CODE))

def verify(path):
    """Compare every destination and glyph width in a finished debug capture."""
    from debug import ram
    from build import OUTPUT, DATA, readat, archive, unpack
    from vwf import font
    state = ram(path)
    def word(addr):
        return struct.unpack_from('<I',state,addr)[0]
    assert word(SITE) == jump(CODE)
    widget = word(0x1a50f0)
    assert word(0x1a50f4) == 0x23e748 and word(widget+0xac) == 194
    layout_ptr = word(widget+0x60)
    assert word(layout_ptr+0x14) == 184
    quads = word(layout_ptr+0x18)
    with OUTPUT.open('rb') as iso:
        entry = archive(iso)[11492]
        script = unpack(readat(iso,DATA+entry.offset,entry.stored),entry)
    sheet, widths = font(10852)
    text = word(widget+0xa0)
    assert state[text:text+184] == b''.join(re.findall(rb'<([^<>]*)>',script[8:].split(b'002:',1)[0]))
    for i, (row,top,xs,width) in enumerate(layout(script,sheet)):
        for j,x in enumerate(xs):
            index = i*COLUMNS+j
            observed = struct.unpack_from('<3h',state,quads+index*16+4)
            expected = (x,top,widths[state[text+index]-32])
            assert observed == expected,(row,j,observed,expected)
        print('Row',row,'top',top,'visible width',width)
    print('Verified all 184 character slots')

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('state',help='Completed dedication .p2s from the current debug image')
    verify(parser.parse_args().state)
