"""June school events and battle text for SCPS-15110."""
import struct
from vwf import BASE, call
from day_one import RANK, CODE

def aliases(labels,extra):
    for key,value in {
        '\u6c96\u7e04\uff33\u578b':'Okinawa S',
        '\uff19\uff17\u5f0f\u7a81\u6483\u9283':'Type 97 AR',
        '\u5e73\u5730':'Plain',
        'Unit \u6226\u95d8\u90e8\u968a':'Combat Unit',
        'Yase River\u3000\u5c71\u9053':'Yase River Trail',
        '\u5c71\u9053':'Trail',
    }.items():
        if key not in labels:extra.setdefault(key,value)

def install(elf):
    def patch(p,a,b):
        assert len(a)==len(b) and elf[p:p+len(a)]==a,hex(p)
        elf[p:p+len(a)]=b
    def word(p,a,b):
        patch(p,struct.pack('<I',a),struct.pack('<I',b))
    word(0x2642c8-BASE,call(0x108200),call(RANK+4))
    word(0x67b98,call(0x15c120),call(CODE))
    word(0x67cd4,call(0x15c120),call(CODE))
    # Name + " is now " followed by localized rank. The abbreviation includes its period.
    word(0x67cd8,0x24c62290,0x24c622df)
    for i,(a,b) in enumerate(zip(
        [0x27a500c0,call(0x13cf10),0x27a60160,0x3c060039,0x27a400a0,0x27a500b0,call(0x15c120),0x24c622e8],
        [0x3c060039,0x27a50160,call(CODE),0x24c622e8,0x27a400a0,0x27a500c0,call(0x13cf10),0x27a600b0])):
        word(0x67ce0+i*4,a,b)
    for p,n,out in [(0x2923d0,24,b' is promoted.\0\0 is now '),
                    (0x2923e8,24,b''),(0x299a70,40,b'I expect great things from you.'),
                    (0x299aa0,32,b'The officer left.'),(0x299ac0,24,b'The teacher arrived.')]:
        src=elf[p:p+n]
        assert src[0]>=128 and len(out)<n
        patch(p,src,out.ljust(n,b'\0'))

    results(elf)
    radio(elf)

def results(elf):
    # Message boxes assign a string then compute the reveal length. Translate
    # the copy before measuring it. War dispatches append the leader separately.
    for pc,func,addr in [(0x23f080,0x13b840,0x385550),
                         (BASE+0x1961a4,0x15c500,0x385650)]:
        assert struct.unpack_from('<I',elf,pc-BASE)[0]==call(func)
        code=[0x27bdffe0,0xafbf001c,0xafa40018,
              call(RANK+4),0x03a02021,
              0x8fa40018,call(func),0x03a02821,
              0x03a02021,call(0x1080d0),0x2405ffff,
              0x8fbf001c,0x8fa20018,0x03e00008,0x27bd0020]
        assert not any(elf[addr-BASE:addr-BASE+4*len(code)])
        struct.pack_into('<%dI'%len(code),elf,addr-BASE,*code)
        struct.pack_into('<I',elf,pc-BASE,call(addr))

def radio(elf):
    # The radio formatter retains a C pointer. Only return persistent strings
    # from the two resident dictionaries. The fallback is the caller's pointer.
    from vwf import jump
    import hint_display as hint
    def replace(pc,old,new):
        assert struct.unpack_from('<I',elf,pc-BASE)[0]==old
        struct.pack_into('<I',elf,pc-BASE,new)
    def emit(pc,code):
        for i,v in enumerate(code):replace(pc+4*i,0,v)
    replace(BASE+0x1c39b4,0x00101880,jump(0x385520))
    replace(BASE+0x1c39b8,0x00431021,0x02204021) # t0 = s1
    emit(0x385520,[0x02202821,jump(hint.CODE+40),0x2419ffff])
    for pos,original,pc in [(120,CODE+44,0x385620),(148,CODE+152,0x385630)]:
        replace(hint.CODE+pos,jump(original),jump(pc))
        emit(pc,[0x07200000|((0x385590-pc-4)//4&65535),0,jump(original),0])
    emit(0x385590,[0x8e4200f8,0x00101880,0x00431021,
                   jump(BASE+0x1c39c0),0xac450000])
