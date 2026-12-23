"""Daily Report date formatter. This is separate from the morning date card."""
import struct
from gpo import WORK,load

DAYS=tuple(range(0xd0648,0xd0680,8))
WEATHER=tuple(range(0xd0680,0xd06a0,8))
YEAR,SPACE,LEFT,RIGHT=range(0xd06a0,0xd06c0,8)
ALL=DAYS+WEATHER+(YEAR,SPACE,LEFT,RIGHT)
# The month and day counters reuse the Monday and Sunday strings on disc.
REDIRECT={0xbaed0:(DAYS[0],YEAR),0xbaf30:(DAYS[6],SPACE)}


def key(p):
    return 'free:%06x'%p


def literal(p):
    import daily_overlay
    addr=daily_overlay.BASE+p
    assert (addr+32768)>>16==0x54
    return struct.pack('<I',0x24a50000|(addr&65535))


def pack(src,targets):
    edits={}
    for p in ALL:
        s=targets[key(p)]
        assert 1<=len(s)<=7 and s.isascii() and s.isprintable()
        edits[p]=s.encode('ascii').ljust(8,b'\0')
    for pc,(old,new) in REDIRECT.items():
        assert src[pc:pc+4]==literal(old)
        edits[pc]=literal(new)
    return edits


def verify(src,data,targets):
    assert src[0xd0640:0xd0648]==b'date\0\0\0\0'
    for p,s in pack(src,targets).items():assert data[p:p+len(s)]==s
    def field(pc,p):
        assert data[pc:pc+4]==literal(p)
        return data[p:p+8].split(b'\0')[0].decode('ascii')
    week=[field(pc,p) for pc,p in zip([0xbad7c]+list(range(0xbada0,0xbadf1,16)),DAYS)]
    assert week==[targets[key(p)] for p in range(0xcc130,0xcc168,8)]
    year=field(0xbae70,YEAR)
    month=field(0xbaed0,YEAR)
    day=field(0xbaf30,SPACE)
    space=field(0xbaf80,SPACE)
    assert year==month=='-' and day==space==' '
    widths=load(WORK/'ui/widths.json')['18']
    tests=[]
    for j,p in enumerate(WEATHER):
        weather=field(0xbae00+16*j,p)
        a=field(0xbb010+0x84*j,LEFT)
        b=field(0xbb030+0x84*j,RIGHT)
        assert a+weather+b==targets[key([0xcc1c0,0xcc1d0,0xcc1e0,0xcc1e8][j])]
        for weekday in week:
            # Conservatively allow a full 18px cell per digit.
            suffix=year+month+day+weekday+space+a+weather+b
            width=8*18+sum(widths[ord(c)-32] for c in suffix)
            assert 8+len(suffix)<=38 and width<=19*18
            tests.append((width,weekday,weather))
    print('Verified Daily Report dates',len(tests),'combinations, widest',max(tests))
