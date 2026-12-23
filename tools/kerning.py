"""White Chapter's 24px optical spacing for Ao's text box and reveal paths."""
import struct
from shiro_font import pairs
from vwf import BASE, call, jump

BOX = 0x213f8c
REVEAL = 0x23e748
NAMES = 0x3ae3e0
TABLE = NAMES + 4*68 + 34
END = NAMES + 69*68
RANGES = ((BOX,8),(REVEAL,8),(NAMES,END-NAMES))

def entry(row):
    return NAMES + 68*row + (24 if row >= 62 else 16)

def shift(table, left, right):
    a,b = left-65,right-65
    if not (0<=a<58 and 0<=b<58):
        return 0
    return (table[29*a+b//2] >> (4*(b%2)) & 15)-4

def branch(site, target, opcode):
    offset = (target-site-4)//4
    assert -32768<=offset<32768 and target==site+4+4*offset
    return opcode | (offset & 65535)

def install(elf):
    # Each record has a 64-byte NUL-terminated texture name and two sizes.
    # Keep the string terminator, both sizes and the original record stride.
    def put(row, offset, data):
        p = NAMES-BASE + 68*row
        assert offset+len(data)<=64 and 0<=row<69
        assert not any(elf[p+offset-1:p+offset+len(data)])
        elf[p+offset:p+offset+len(data)] = data
    def code(row, *words):
        put(row,entry(row)-NAMES-68*row,struct.pack('<%dI'%len(words),*words))
    assert elf[NAMES-BASE:NAMES-BASE+10] == b'msgwintex\0'
    table = pairs()
    for i in range(58):
        put(i+4,34,table[i*29:i*29+29])

    # Leaf lookup. t0,t1 are unsigned bytes. Return zero for a nonletter
    # or the signed low/high nibble correction in v0. Never change UVs.
    ret = entry(2)+12
    code(0,
         0x2508ffbf, 0x2529ffbf,             # t0,t1 -= 'A'
         0x2d0a003a, 0x2d2b003a,             # range 0..57
         0x014b5024,                          # and t2,t2,t3
         branch(entry(0)+20,ret,0x11400000),  # beqz t2,ret
         0x00001021,                          # v0 = 0
         0x00085080, 0x00084180,              # t2 = row*4, t0 = row*64
         jump(entry(1)), 0x010a4021)
    code(1,
         0x00095042, 0x010a4021,              # t0 += column/2
         0x3c0a003b, 0x010a4021,
         0x91020000 | (TABLE & 65535),        # lbu v0,table(t0)
         0x31290001, 0x00094880,
         jump(entry(2)), 0)
    code(2,0x01221006,0x3042000f,0x2442fffc, # v0 = ((v0 >> t1)&15)-4
         0x03e00008,0)

    # Normal text boxes retain the width addition in the old delay slot.
    # s1 is the current byte, s0 the lookahead, s4 the destination pen.
    p = BOX-BASE
    assert elf[p:p+8] == bytes.fromhex('2200001021a08302')
    struct.pack_into('<I',elf,p,jump(entry(3)))
    code(3,
         0x8ea80040, 0x24090018,
         branch(entry(3)+8,entry(3)+32,0x15090000),
         0, 0x02204021, call(entry(0)), 0x02004821,
         0x0282a021, jump(0x214018), 0)

    # Animated ASCII already appended the current byte to widget+98.
    # Read its last pair from either inline or heap storage. Adjust only
    # the newly emitted quad, before the fade and dedication placement.
    p = REVEAL-BASE
    assert elf[p:p+8] == bytes.fromhex('bc00258ec000268e')
    struct.pack_into('<I',elf,p,jump(entry(62)))
    out = entry(67)
    code(62,
         0x8e2800bc,                          # byte column
         branch(entry(62)+4,out,0x11000000),  # first column
         0x8e280084, 0x24090018,
         branch(entry(62)+16,out,0x15090000), # 24px only
         0x922a0098, 0x31480001,
         jump(entry(63)),0x26290099)
    code(63,
         branch(entry(63),entry(63)+20,0x11000000),
         0x000a5042,                          # short length
         0x8e2900a0, 0x8e2a009c, 0,          # long pointer and length
         0x2d480002,
         branch(entry(63)+24,out,0x15000000),
         0x012a4821, jump(entry(64)),0)
    code(64,
         0x8e2c0060, 0x8d8d0014,             # layout and number of quads
         0x2dae0002,
         branch(entry(64)+12,out,0x15c00000),
         0x8d8c0018, 0x000d6900,
         0x018d6021,                          # t4 = end of quad array
         jump(entry(65)),0x958dffe8)          # previous sprite width
    code(65,
         0x2dad000d,
         branch(entry(65)+4,out,0x11a00000),  # skip full-width symbols
         0x9128fffe, call(entry(0)),0x9129ffff,
         0x858dfff4,                          # lh t5,last destination x
         0x01a26821,
         jump(out),0xa58dfff4)
    code(67,jump(REVEAL+8),0x8e2500bc)        # original lw a1,bc(s1)
