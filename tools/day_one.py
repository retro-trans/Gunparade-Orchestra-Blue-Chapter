"""June 1 pickup and payroll text. Address constants are for SCPS-15110."""
import struct
from vwf import BASE, call, jump
import hint_display as hint

CODE=0x3856c0
RANK=CODE+8

def install(elf):
    # Reuse the complete-key display dictionary before composing the sentence.
    # t9 modes 0/1 remain hint/notice, 2 is an item, 3 is a rank.
    def put(addr,old,new):
        assert elf[addr-BASE:addr-BASE+len(old)]==old,hex(addr)
        assert len(old)==len(new)
        elf[addr-BASE:addr-BASE+len(new)]=new
    def words(*w):return struct.pack('<%dI'%len(w),*w)
    put(BASE+0x6fe60,words(call(0x15c120)),words(call(CODE)))
    put(BASE+0x292df8,bytes.fromhex('82f08ca982c282af82bd814900000000'),b' found!'.ljust(16,b'\0'))
    # Successful hits enter word 11. Keep the stock substitution path.
    put(hint.CODE+120,words(jump(hint.FORMAT)),words(jump(CODE+44)))
    put(hint.CODE+148,words(0x1720fff8,0,jump(hint.SET),0),
        words(jump(CODE+38*4),0,0,0))
    w=[
        0x10000003,0x24190002,             # pickup
        0x00c02821,0x24190003,             # rank, a1 = a2
        0x90a20000,0x30420001,0x10400002,0x24a80001,0x8ca80008,
        jump(hint.CODE+40),0,
        0x24020001,0x17220003,0,jump(hint.FORMAT),0,
        0x24020003,0x17220003,0,jump(0x13b6c0),0, # English rank
        # Construct a temporary English item, join with suffix and destroy it.
        0x27bdffe0,0xafbf001c,0xafa40018,0xafa60014,
        call(0x13b6c0),0x03a02021,0x8fa40018,0x8fa60014,
        call(0x15c120),0x03a02821,0x03a02021,
        call(0x1080d0),0x2405ffff,0x8fbf001c,0x8fa20018,0x03e00008,0x27bd0020,
        # Miss. Fall back to the original value for unknown strings.
        0x17200003,0,jump(hint.SET),0,
        0x24020001,0x1322ffe2,0,
        0x24020002,0x17220003,0,jump(0x15c120),0,
        jump(0x108200),0,
    ]
    assert len(w)*4<=0x385790-CODE
    put(CODE,bytes(len(w)*4),words(*w))
    graphics(put)

def graphics(put):
    def words(*w):return struct.pack('<%dI'%len(w),*w)
    # Reports has two pages. Both shoulders toggle them. Use the existing
    # Switch sprite and move its right-hand copy clear of the R1 indicator.
    for off,old,new in [(0x1030d4,0x24080002,0x24080013),
                        (0x1030f8,0x24060203,0x240601e8),
                        (0x103104,0x00a0402d,0x24080013)]:
        put(BASE+off,words(old),words(new))
    # GS region clamp bounds are inclusive. Limit the 128x8 fade to its
    # last row instead of sampling the adjacent texture during filtering.
    site=BASE+0x94884
    target=0x388258
    put(site,words(0x30c303ff,0x308903ff),words(jump(target),0x308903ff))
    clip=words(0x38a30080,0x14600005,0x30c303ff,0x38630008,0x14600002,0x30c303ff,
               0x24030007,jump(site+8),0)
    put(target,bytes(len(clip)),clip)

def overlay(src):
    edits={}
    def word(p,old,new):
        assert struct.unpack_from('<I',src,p)[0]==old,hex(p)
        edits[p]=struct.pack('<I',new)
    word(0x4a064,call(0x4905f0),call(RANK))
    edits[0xcc2c8]=bytes(8)
    # Anchor the right surname at x=504 independent of Japanese byte length.
    word(0x9ace8,0x02a2a821,0x241501f8)
    # Point at stock copies of the four engine keys. Retain English labels.
    for n,(pc,key) in enumerate(zip((0x49d8c,0x49dec,0x49ed0,0x49f30),
                                   (0xcc248,0xcc258,0xcc288,0xcc290))):
        dst=(0xc8700,0xc7a48,0xc8708,0xc7a58)[n]
        assert src[key:src.index(0,key)+1]==src[dst:src.index(0,dst)+1]
        word(pc,0x24a50000|((0x46b280+key)&65535),0x24a50000|((0x46b280+dst)&65535))
    return edits
