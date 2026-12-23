"""Look up complete display strings without modifying the engine's identifiers."""
import struct
from vwf import jump,BASE
import hint_display
import font_bank
CODE=0x386a00
TABLE=0x386b00
END=0x388400
def install(elf,strings,debug=False):
    # PLACE stores a display length at +0x3c. Both the origin (1fbc8c)
    # and FRAME width (1ff90c) use 24px cells. Eight fit inside the
    # existing ten-cell label, including the widest walking location.
    assert elf[0x1ff8a8-BASE:0x1ff8b8-BASE]==bytes.fromhex('421002003a00053c5000a4273c0022ae')
    struct.pack_into('<I',elf,0x1ff8a8-BASE,0x24020008)
    # A layout object's std::string lives at +0x58. Use the unused high half of
    # the saved RA slot for a local read pointer. Leave the object itself alone.
    lookup=[
        0x92a30058, # lbu v1,58(s5)
        0x30620001, # andi v0,v1,1
        0x14400004, # bnez v0,heap
        0x0003b042, # srl s6,v1,1
        0x26a80059, # addiu t0,s5,59
        0x10000003, # b init
        0,
        0x8eb6005c, # heap: lw s6,5c(s5)
        0x8ea80060, # lw t0,60(s5)
        0x3c090038, # init: lui t1,38
        0x35296b00, # ori t1,t1,6b00
        0x912a0000, # loop: lbu t2,0(t1)  11
        0x11400013, # beqz t2,done (32)
        0x912b0001, # lbu t3,1(t1)
        0x1556000d, # bne t2,s6,next (28)
        0x00006021, # move t4,zero
        0x010c6821, # compare: addu t5,t0,t4  16
        0x012c7021, # addu t6,t1,t4
        0x91ad0000, # lbu t5,0(t5)
        0x91ce0002, # lbu t6,2(t6)
        0x15ae0007, # bne t5,t6,next (28)
        0x258c0001, # addiu t4,t4,1
        0x158afff9, # bne t4,t2,compare
        0,
        0x012a4021, # addu t0,t1,t2
        0x25080002, # skip both length bytes
        0x10000005, # b done
        0x0160b021, # move s6,t3
        0x012a4821, # next: addu t1,t1,t2  28
        0x012b4821, # addu t1,t1,t3
        0x1000ffec, # b loop
        0x25290003, # addiu t1,t1,3
        jump(0x213d90), # done: 32
        0xafa80078, # sw t0,78(sp)
    ]
    payload=bytearray()
    for jp,en in sorted(strings.items()):
        k=jp.encode('932')
        v=en.encode('932')
        assert 0<len(k)<256 and 0<len(v)<256
        payload+=bytes([len(k),len(v)])+k+v+b'\0'
    payload.append(0)
    assert TABLE+len(payload)<=0x388200 and not any(elf[CODE-BASE:END-BASE])
    hint_display.install(elf,TABLE,END)
    struct.pack_into('<%dI'%len(lookup),elf,CODE-BASE,*lookup)
    elf[TABLE-BASE:TABLE-BASE+len(payload)]=payload
    font_bank.decoder(elf)
    font_bank.extend(elf,CODE+12*4,0x388200,CODE+32*4)
    font_bank.extend(elf,hint_display.CODE+13*4,0x388280,hint_display.CODE+37*4)
    struct.pack_into('<II',elf,0x213d4c-BASE,jump(CODE),0)
    struct.pack_into('<7I',elf,0x213d98-BASE,0x8fa30078,0x00721821,
                     0x90660000,0x26450001,0x00c08821,jump(0x213ddc),0x24640001)
    # Loop back-edge lands at +4. Its delay slot must reload the same pointer.
    struct.pack_into('<I',elf,0x214024-BASE,0x8fa30078)
    print('Display-only',len(strings),'keys',len(payload),'bytes')


    # Typewriter path. Fetch the previous quad's destination and real width.
    # The byte index, timing, page marker logic and source atlas stay untouched.
    typewriter=[
        0x8c820060, # lw v0,60(a0)
        0x8c430014, # lw v1,14(v0)
        0x1060000b, # beqz v1,out
        0x8c490018, # lw t1,18(v0)
        0x00031900, # sll v1,v1,4
        0x01234821, # addu t1,t1,v1
        0x852afff6, # lh t2,-10(t1)
        0x15460006, # bne t2,a2,out
        0x852bfff4, # lh t3,-12(t1)
        0x0165602a, # slt t4,t3,a1
        0x11800003, # beqz t4,out
        0x852dfff8, # lh t5,-8(t1)
        0x016d2821, # addu a1,t3,t5
        0,
        jump(0x1a64d8),
        0xffbf0000,
    ]
    struct.pack_into('<16I',elf,0x386a90-BASE,*typewriter)
    struct.pack_into('<II',elf,0x1a64d0-BASE,jump(0x386a90),0x27bdfff0)

    if debug:
        # Record the text widget and its caller in the compacted fill routine.
        struct.pack_into('<I',elf,0x386ac8-BASE,jump(0x386ad0))
        struct.pack_into('<5I',elf,0x386ad0-BASE,0x3c09001a,0xad2450f0,
                         0xad3f50f4,jump(0x1a64d8),0)
    # The timed text effect otherwise overwrites our variable X with column*12.
    # Preserve its separate centered path and its fade queue.
    assert elf[0x23ece8-BASE:0x23ecec-BASE]==bytes.fromhex('c456080c')
    struct.pack_into('<I',elf,0x23ece8-BASE,0)
