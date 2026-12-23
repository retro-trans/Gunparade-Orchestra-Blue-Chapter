"""Hangar-only name lookup. Resolve stock equipment keys at the text setter."""
import struct
from gpo import WORK, TR, load
from vwf import BASE, call, jump

SITE=0x36210c
SET=0x264850
CODE=0x388140
BANK=0x3c0000
END=0x2c55a0
COUNT=127
INDEX=END-4*COUNT


def entries(src,refs,targets):
    import equipment_catalog as e
    short=load(TR/'ui/dock.en.json')
    pairs={}
    widths=load(WORK/'ui/widths.json')['18']
    need=set()
    for stride,(p,n),(q,_) in zip((112,56),e.TABLES,e.STATS):
        for i in range(n):
            pos=q+i*stride
            key=src[pos:src.index(0,pos)]
            k=e.key(refs[p+28*i+4])
            if not key or k not in targets:continue
            value=targets[k]
            if len(value)>20:
                need.add(k)
                value=short[k]
            assert key[0]>=128 and 0<len(key)<stride
            assert 0<len(value)<=20 and value.isascii()
            assert sum(widths[ord(c)-32] for c in value)<=180,(k,value)
            assert pairs.setdefault(key,(pos,value))[1]==value
    assert len(pairs)==COUNT and set(short)==need
    return pairs


def install(elf):
    # At this one call a0 is the box, a1 a const string reference, a2 the
    # style. Keep the caller's source for its subsequent length calculation.
    # Both halves of an index pair are signed offsets from 0x3c0000.
    assert struct.unpack_from('<I',elf,SITE-BASE)[0]==call(SET)
    words=[
        0x90a80000, # 0 lbu t0,0(a1)
        0x31080001,
        0x11000002,
        0x24a80001, # source is inline
        0x8ca80008, # or on the heap
        0x91090000,
        0x2d290080, # skip empty and ASCII labels
        0x15200010, # 7 bnez t1,miss (24)
        0x3c09003c,
        0x252a0000|(INDEX+BASE-BANK), # t2 = first pair
        0x252f0000|(END+BASE-BANK),   # t7 = limit
        0x854b0000, # 11 lh t3,0(t2)
        0x01006021, # t4 = source
        0x012b5821, # t3 = original game key
        0x916d0000, # 14 compare
        0x918e0000,
        0x15ae0004, # bne t5,t6,next (21)
        0x256b0001,
        0x15a0fffb, # bnez t5,compare
        0x258c0001,
        0x10000005, # b hit (26)
        0x254a0004, # 21 next, also delay slot of hit
        0x154ffff4, # bne t2,t7,loop
        0,
        jump(SET),  # 24 miss
        0,
        0x8545fffe, # 26 lh a1,-2(t2)
        0x01252821,
        0x27bdffe0,
        0xafbf001c,
        0xafa40018,
        0xafa60014,
        call(0x13b6c0),
        0x03a02021, # temporary std::string on stack
        0x8fa40018,
        0x8fa60014,
        call(SET),
        0x03a02821,
        0xafa20010,
        0x03a02021,
        call(0x1080d0),
        0x2405ffff,
        0x8fbf001c,
        0x8fa20010,
        0x03e00008,
        0x27bd0020,
    ]
    assert CODE+4*len(words)<=0x388200 and not any(elf[CODE-BASE:0x388200-BASE])
    struct.pack_into('<I',elf,SITE-BASE,call(CODE))
    struct.pack_into(f'<{len(words)}I',elf,CODE-BASE,*words)


def verify(src,patched,refs,targets):
    for n,(key,(p,label)) in enumerate(entries(src,refs,targets).items()):
        q,v=struct.unpack_from('<hh',patched,INDEX+4*n)
        assert q+BANK-BASE==p and patched.startswith(key+b'\0',p)
        assert patched.startswith(label.encode('ascii')+b'\0',v+BANK-BASE)
    print('Verified',COUNT,'hangar display pairs against original equipment keys')
