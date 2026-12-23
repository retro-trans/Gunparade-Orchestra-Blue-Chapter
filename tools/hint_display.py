"""SCPS-15110 quest messages and hint argument lookup. All addresses are EE VAs."""
import struct
from vwf import BASE, call, jump

# The two quest notices pass a C string. The text substitutions pass a
# const std::string&. Numeric substitutions continue down the original path.
NOTICE=(0x13e210,0x13e338)
HINT=(0x13e460,0x13f250,0x13f428,0x13f528,0x13f5f0,0x13f698,
      0x13f84c,0x13f998,0x13fa84,0x13faf4,0x13fc4c,0x13fd10,
      0x13fdd4,0x13fe98,0x13fee0,
      0x1e6af0) # string argument of set_txtchg, after cast resolution
FORMAT=0x1333d8
SET=0x1d51c0
CODE=0x388300
STRING=CODE+12
STATES=tuple(f'ee:{i:06x}' for i in range(0x2934d8,0x293500,8))

# A literal backslash and n are consumed by the typewriter at 0x23e660.
# Each entry remains one dialogue record, with its own brackets and cue.
BREAKS={
    '12572:00aed2':' gazing', '13185:0001be':' dislikes',
    '11168:000cf1':' %348B', '11168:000d42':' %348B',
    '11171:000cf1':' %348B', '11171:000d42':' %348B',
    '11193:000717':' %348B', '11193:000768':' %348B',
    '11168:001257':' close', '11171:001257':' close', '11193:000c7d':' close',
    '11803:0002aa':' about', '11803:000a11':" isn't", '11803:0012cf':' but',
    '11803:001724':' about',
    '11865:00057f':' to sing', '11865:0005d8':' to sing',
    '11859:00147d':' to walk', '11859:0014bf':' to walk',
    '11812:0004d8':' to work', '11812:000522':' to work',
    '11819:00150c':' %186A',
    '11819:00155b':' %186A',
    '11819:003285':' %186A',
    '11836:001579':' %205A',
    '11836:0015b8':' %205A',
    '11836:001e08':' %205A',
    '11836:002b50':' %205A',
    '11836:002fa5':' %055B',
    '11836:002fe8':' %055B',
    '11836:003d13':' %191C',
    '11837:0015ed':' for your',
    '11837:00163d':(' %206A',' for %206B'),
    '11837:001693':(' %206A',' for %206B'),
    '11837:0017c6':' for your',
    '11837:001917':' for your',
    '11837:00195d':' for your',
    '11837:0019e5':' for your',
    '11837:001a2d':' for your',
    '11837:001b38':' for your',
    '11837:001b80':' for your',
    '11837:001f34':' for %206B',
    '11837:0029b1':' for your',
    '11837:002bf8':' for %206B',
    '11839:001358':' %405A',
    '11839:001386':' %405A',
    '11839:0013cb':' %405A for me',
    '11839:00141f':' %405A',
    '11839:0014d6':' %405A',
    '11839:001510':' %405A',
    '11839:001557':' %405A',
    '11839:0015ae':' %405A',
    '11839:0041c5':' %406B',
    '11748:026536':' %152A', '11748:0269af':' %152A',
    '11748:026a68':' %152A', '11748:026ae1':' %152A',
    '11792:0010ec':' in %391B', '11792:002025':' as if', '11792:00206f':' as if',
    '11818:00134b':' for %185K', '11818:0015e0':' for %185K',
    '11818:001680':" let's fight", '11818:001cfd':' %185K',
    '11818:001fb6':' your %185K',
    '11818:0022f3':' %185K', '11818:0030e7':' and let',
    '11818:003f60':' %185L', '11818:00a6ed':' to the infirmary',
    '11818:00a7f4':' much less',
    **dict.fromkeys('11808:000558 11808:0005b3 11810:000560 11810:0005bb'.split(),' seems'),
    **dict.fromkeys('11751:0015f7 11751:001645 11863:001628 11863:00167a'.split(),' seems'),
    **dict.fromkeys('11860:009457 11862:00514b 11863:005f73'.split(),' is eating'),
    '11809:009451':' is eating',
    '11760:0014d5':' seems',
    '11760:001527':' seems',
    '11882:003599':' Aircraft',
    '11882:0037b6':' Aircraft',
    '11862:000735':' the two',
    **dict.fromkeys('11860:0004ba 11860:000509 11862:00051a 11862:000569'.split(),' complains'),
    '11760:009d97':' is eating',
    **dict.fromkeys('11761:001817 11770:001877'.split(), ' talked'),
    **dict.fromkeys('11761:0018e9 11762:002295 11762:00a7e3'.split(), ' glared'),
    **dict.fromkeys('11761:00325a 11761:003298 11762:003c01 11762:003c3f 11762:008d54 11762:008d92'.split(), ' seems'),
    **dict.fromkeys('11770:0040d0'.split(), ' broached'),
    **dict.fromkeys('11770:008270 11770:00af6e 11770:00cdc9 11828:005401 11828:008125 11828:009f7e'.split(), ' and'),
    **dict.fromkeys('11770:011599'.split(), ' against'),
    **dict.fromkeys((
        '11729:000530 11729:000575 11729:0005d6 11729:000f3e '
        '11729:00331b 11729:003360 11729:0033b5 11729:003cdb '
        '11763:00433e 11763:004385 11763:0043de 11763:004d16'
    ).split(), " talking about"),
    '11729:000842':" %008B",
    '11763:001639':" discussed",
    '11878:004edc':" As of today",
    **dict.fromkeys(('11811:0004f1','11811:00053b','11813:0004dd','11813:000527',
                     '11844:000511','11844:00055f')," seems"),
    '11811:0023fd':" %083A",
    '11813:0023a3':" %208B",
    '11844:0024eb':" %208B",
    '11844:0053a9':" %326B",
    '11869:00162e':" wants",
    '11869:00167e':" wants",
    '11869:00e760':" %005E",
    '11730:00042b':" in %005A",
    '11730:000474':" %005A",
    '11754:000279':" at %171B",
    '11754:0002be':" at %171B",
    '11800:000053':" %035B",
    '11800:0000b5':" %035B",
    **dict.fromkeys((
        '11800:001011 11800:00104f 11800:00108b 11800:0010cb 11800:001107 11800:001155 '
        '11800:00119f 11800:0011dd 11800:00121d 11800:00125c 11800:00129b 11800:0012e8 '
        '11800:001325 11800:001368 11800:0013a7 11800:0013eb 11800:00142f 11800:00146f '
        '11800:0014b1 11800:0014f7 11800:00153b 11800:00157d 11800:0015c1 11800:001609 '
        '11800:00164d 11800:001693 11800:0016d5 11800:00171b 11800:001763 11800:0017a5 '
        '11800:0017eb 11800:00182f 11800:00187d 11800:0018c3 11800:00190b 11800:00194d '
        '11800:00198f 11800:001a21 11800:001a68 11800:001ab1 11800:001afd 11800:001b42 '
        '11800:001b89 11800:001bd0 11800:001c15 11800:001c5c 11800:001ca5 11800:001cec '
        '11800:001d3d 11800:001d82 11800:001dc9 11800:001e10 11800:001e57 11800:001e98 '
        '11800:001edf 11800:001f26 11800:001f6b 11800:001fb2 11800:001ff7 11800:00208e '
        '11800:0020d5 11800:002134 11800:00217b 11800:0021c2 11800:002209 11800:002252 '
        '11800:00229b 11800:0022e4 11800:00232d 11800:002374 11800:0023b9 11800:002402 '
        '11800:002449 11800:002490 11800:0024d9 11800:002522 11800:002567 11800:0025a1 '
        '11800:0025e6 11800:00262d 11800:002674 11800:0026b9 11800:0026fe 11800:002743'
    ).split(), " from %037B"),
    '11735:001973':" about %044A",
    '11783:00251e':" at %055B",
    '11783:002561':" at %055B",
    '11737:000cd4':" %048B",
    '11752:00006c':" was",
    '11752:0000b7':" was",
    '11752:00010a':" was",
    '11752:000155':" was",
    '11752:00019a':" was",
    '11752:0001da':" is",
    '11752:00023e':" was",
    '11752:00026e':" was",
    '11752:0002c2':" is",
    '11752:00030c':" is",
    '11752:000356':" is",
    '11752:0004ad':" %160A",
    '11752:000bed':" is",
    '11752:000c76':" was",
    '11752:001c27':" was",
    '11752:002122':" slumped",
    '11753:00257e':" talked",
    '11731:000051':" you've",
    '11731:000157':" %014A",
    '11731:0006d8':" you",
    '11731:00092e':" I hear",
    '11731:00127b':" your",
    '11731:0019d0':" why",
    '11731:001a2c':" you",
    '11731:001bd9':" you're",
    '11731:001c80':" %014A",
    '11734:000055':' %030B',
    '11746:0001e3':' %131A',
    '11746:000347':' %132A',
    '11786:0000ba':' %371C',
    '11787:0000e9':' %372B',
    '11831:001f1d':' %093A',
    '11853:000080':' %125A',
    '11853:0000cc':' %125A',
    '11853:00015e':' and %125B',
    '11853:0001a2':' %125B',
    **dict.fromkeys(('11890:00044c','11890:0004c4','11890:00053c'),' %164A'),
    '11898:0000c9':' the %305C',
    '11899:0000c9':' the %306C',
    **dict.fromkeys(('11740:000413','12096:0003ff'),' and gazed'),
    **dict.fromkeys(('11740:000458','12096:000444'),' to %066B'),
    **dict.fromkeys(('11740:000ea4','12096:000e90'),' flattering %066B'),
    **dict.fromkeys(('11821:0003ec','11821:000444','12100:0003d8','12100:000430'),' %188B'),
    **dict.fromkeys(('11821:001c3f','12101:0000d9'),' %094A'),
    **dict.fromkeys(('11821:001c81','12101:00011b'),' %094B'),
    **dict.fromkeys(('11822:0005d7','11822:000633'),' %189B'),
    **dict.fromkeys(('11823:0004e5','11823:000543'),' %190B'),
    **dict.fromkeys(('11824:000517','11824:000576'),' what you think'),
    **dict.fromkeys(('11822:002a1c','11823:0027e2','11824:0029d7'),' %094B'),
    '11824:002995':' %094A',
    **dict.fromkeys(('11740:0053da','11740:005422','12099:0002fc','12099:000344'),' then turned'),
    **dict.fromkeys(('11196:000830','11199:0032a9','11202:003561','11254:00259f',
                     '11562:000823'),' and %001'),
    '13180:0000db':' for %QUES',
    '13180:000146':' to get closer',
    '13181:0000fb':' more than human',
    '13181:00017c':' to become',
    '13182:0000e9':' of the Gold',
    '13182:000166':' the Gold',
    '13183:000139':' of the Golden',
    '13183:0001b8':' expect the Golden',
}

AUTO_WRAP_MEMBERS={'11789','11803','11807','11859','11748','11744','11767','11791','11792','11801','11790','11802','11814','11815','11879','11750','11795','11816','11739','11830','11884','11755','11764','11834','11835','11782','11793','11820','11784','11817','11818','11741','11771','11798','11880'}
_TOKEN_RE=None
_WIDTHS_24=None

def _auto_wrap(value):
    global _TOKEN_RE, _WIDTHS_24
    import re
    from gpo import WORK, load
    if _TOKEN_RE is None:
        _TOKEN_RE=re.compile(r'%[0-9]{3}[A-Z]')
        _WIDTHS_24=load(WORK/'ui/widths.json')['24']
    if r'\n' in value or len(_TOKEN_RE.findall(value))<2:
        return value
    # Greedy word-wrap under stress-test name expansion (Scipio Numa Bufuricola = 22 bytes / 220 px)
    prefix='<' if value.startswith('<') else ''
    suffix='>' if value.endswith('>') else ''
    inner=value[len(prefix):len(value)-len(suffix) if suffix else len(value)]
    def fits(s):
        exp=_TOKEN_RE.sub('Scipio Numa Bufuricola',s.strip('<>▽▼'))
        b=len(exp.encode('932'))
        px=sum(_WIDTHS_24[ord(c)-32] if ' '<=c<='~' else 24 for c in exp)
        return b<=46 and px<=544
    if fits(inner):
        return value
    words=inner.split(' ')
    lines=[]
    cur=''
    for w in words:
        cand=(cur+' '+w).lstrip()
        if cur and not fits(cand):
            lines.append(cur)
            cur=w
        else:
            cur=cand
    if cur:
        lines.append(cur)
    return prefix+r'\n'.join(lines)+suffix

# Two source lines lost the leading % of the selected topic. Keep the
# exported translation aligned with source tokens and repair on insertion.
MISSING_TOPIC={'11762:0018a8':'905A','11770:000c45':'914A'}


# CS_032_001 binds act to %180A and each invited character to %020A.
# The generic animal lines reference stale codes from other interactions.
LUNCH_NAMES={
    '11862:00051a':('%132A','%133A'), '11862:000569':('%132A','%133A'),
    '11863:0002b6':('%A','%180A'), '11863:0002f7':('%A','%180A'),
    '11863:00631e':('%085A','%020A'), '11863:006368':('%085A','%020A'),
    '11863:007c4b':('%022A','%020A'), '11863:007c87':('%022A','%020A'),
    '11751:0002ae':('%A','%117A'), '11751:0002ef':('%A','%117A'),
    '11751:004454':('%085A','%020A'), '11751:00449e':('%085A','%020A'),
    '11751:005d89':('%022A','%020A'), '11751:005dc5':('%022A','%020A'),
    '11760:0002b8':('%A','%180A'), '11760:0002f9':('%A','%180A'),
    '11760:00a13b':('%085A','%020A'), '11760:00a185':('%085A','%020A'),
    '11760:00ba6e':('%022A','%020A'), '11760:00baaa':('%022A','%020A'),
}


# The three unbroken 4-5 line turns in CS154 need one more pause each.
COMBAT_PAUSES={'11882:00e91a','11882:00ee16','11882:010eca'}


# School and training lectures include unbroken turns up to seven lines.
# Place pauses at sentence or heading boundaries, inside any angle brackets.
GUIDE_PAUSES={
    *('11880:'+p for p in ('00086b 000df4 001032 0014d9 00170f 001e8b '
                           '0094e7 009a6e 00a0d9 00a7a7 00a7fc 00c9c4 00ca5d').split()),
    *('11881:'+p for p in ('003aa0 004bd2 004d25 004f0e 005076 0051c7 0053ef '
                           '005594 005722 00591d 009238 009919 00b86f').split()),
}
# Group long names in pairs beneath a heading, within the same speaker turn.
# The four variables keep their original order. The last two lists have
# only two source rows, so wrap the second into two physical lines.
GUIDE_ROSTERS={}
for _ids,_role,_letters in (
    ('0008bc 0008de 0008f8','Front-line soldiers','BCDE'),
    ('000917 000939 000953','Mechanics','FGHI'),
    ('0013d0 0013db 0013fa','Front-line soldiers','BCDE'),
    ('00140d 00142c','Mechanics','FGHI'),
    ('001b14 001b1f 001b3e','Front-line soldiers','BCDE'),
    ('001b4f 001b6e','Mechanics','FGHI'),
):
    _keys=['11880:'+p for p in _ids.split()]
    _names=['%018'+c for c in _letters]
    _pairs=[', '.join(_names[:2]),', '.join(_names[2:])]
    GUIDE_ROSTERS.update(zip(_keys,[_role,*(_pairs if len(_keys)==3 else [' '.join(_pairs)])]))


# The preferred person and item together need two lines, and an animal
# speaker sometimes adds a third name. Pause at a sentence or speech break.
GIFT_PAUSES={'11792:'+p for p in (
    '0000fd 000142 00027a 0002be 000355 0003b7 0004ad 0004f6 000619 000666 '
    '00079e 000976 0009d9 000a5a 000aa9 000b31 000d99 0010da 001264 0012c2 '
    '001335 001392 001443 001505 001567 001608 001669 00177b 00188f 0018fc '
    '0019a5 001a39 001ca7 001ce4').split()}


# CS020 game-over narration and interjections before two full names.
MEETING_PAUSES={'11748:'+p for p in (
    '0026ca 02eeab 02f0e9 02f565 02f5b5 02f64a 02f698 02f6ec 02f7be').split()}


REQUEST_PAUSES={'11837:'+p for p in '00162c 001682 0017e5 00190c 001b2f 001f1f'.split()}


# The second rival speaks after the first has left in slot 131.
TRIANGLE_SPEAKERS={
    **{'11789:'+p:('%383B','%383C') for p in ('00d9a2','00d9e4','00fa55','00faa2')},
    **{'11789:'+p:('%384B','%384C') for p in ('014eb3','014ef4')},
}


# Hold the speaker's last line before the two-name dare result.
PARTY_PAUSES={
    *('11864:'+p for p in '01930f 0194d3 01acf1 01ad50 01ae4a 01e5cf 0200ae 020418 020496 022cb8 023281 0233f7 02529f 0262a3 028a89 02a9a3 02ab6b 02b2c0 02cda0'.split()),
    *('11866:'+p for p in '01c8be 01ca82 01e2a0 01e2ff 01e3f9 021b7e 02365d 0239c7 023a45 026267 026830 0269a6 02884e 029852 02c038 02df52 02e11a 02e86f 03034f'.split()),
}


def restore_tokens(key,value):
    # These outing scenes bind the speaker at each greeting, the selected
    # venue at 001_005 and the player replying to the visitor at 002_004.
    if key in ('11845:0001b3','11773:0001d3'):
        return value.replace('%A','%316B')
    if key in ('11845:001cb2','11845:001d53'):
        return value.replace('%310A','%316A')
    if key in ('11773:023980','11773:0239bc'):
        return value.replace('%022A','%085A')
    if key.startswith('11866:'):
        # The caller and the current candidate are distinct people.
        for before,after in (('%A','%103A'),('%117A','%103A'),('%005E','%103A'),
                             ('%085A','%020A'),('%022A','%020A')):
            if before in value:return value.replace(before,after)
    if key in TRIANGLE_SPEAKERS:
        before,after=TRIANGLE_SPEAKERS[key]
        assert value.count(before)==1 and after not in value
        return value.replace(before,after)
    # CS108 is missing the A in slot 72's selected item reference.
    if key=='11836:0012ed':
        assert value.count('%205')==1 and '%205A' not in value
        return value.replace('%205','%205A')
    # Scipio pauses here in the date invitation. The outing lacks that pause.
    if key in ('11773:01f3e5','11858:00dc48','11768:03643c') or key in PARTY_PAUSES or key in REQUEST_PAUSES or key in GUIDE_PAUSES or key in GIFT_PAUSES or key in MEETING_PAUSES or key in ('11808:0011e3','11859:006cd3'):
        assert '▽' not in value
        return value[:-1]+'▽>' if value.endswith('>') else value+'▽'
    if key in GUIDE_ROSTERS:
        return ('<' if value.startswith('<') else '')+GUIDE_ROSTERS[key]+(
            '▽' if '▽' in value else '')+('>' if value.endswith('>') else '')
    if key in COMBAT_PAUSES:
        assert '▽' not in value
        return value+'▽'
    # CS090: original challenger uses the name registered at slot 51:7.
    # The counteroffer uses the second item. Event 002_002 is spoken by pas.
    if key in ('11818:001559','11818:0015a4'):
        assert value.count('%185A')==1
        return value.replace('%185A','%185B')
    if key in ('11818:003901','11818:0039a0'):
        assert value.count('%185K')==1
        return value.replace('%185K','%185L')
    if key in ('11818:005e3b','11818:005e78'):
        assert value.count('%090A')==value.count('%090B')==1
        return value.replace('%090A','%TEMP').replace('%090B','%090A').replace('%TEMP','%090B')
    if key in ('11807:0003ee','11807:00042f'):
        # Slot 46 sets the second name to %364B, not the printed %365B.
        assert value.count('%365B')==1
        return value.replace('%365B','%364B')
    if key in LUNCH_NAMES:
        before,after=LUNCH_NAMES[key]
        assert value.count(before)==1 and after not in value
        return value.replace(before,after)
    if key in MISSING_TOPIC:
        token=MISSING_TOPIC[key]
        assert value.count(token)==1 and '%'+token not in value
        return value.replace(token,'%'+token)
    return value


def typeset(key,value):
    value=restore_tokens(key,value)
    if key.startswith(('11770:','11807:')) and '%037A looked away from %037B.' in value:
        return value.replace(' from',r'\nfrom')
    if key in BREAKS:
        points=BREAKS[key]
        for point in ((points,) if isinstance(points,str) else points):
            assert value.count(point)==1,(key,point)
            value=value.replace(point,r'\n'+point[1:])
        return value
    if key.startswith(('11864:','11866:')) and '%138E' in value:
        return _auto_wrap(value)
    if key[:5] in AUTO_WRAP_MEMBERS:
        return _auto_wrap(value)
    return value

def sample(value):
    import re
    values={
        'QUES':'A Genju to Defeat','002A':'Masatoshi Fukazawa',
        '003A':'10','004A':'800','005A':'4','006A':'winning decisively',
        '007A':'Masatoshi Fukazawa','007B':'Yasumitsu Wakamiya',
        '008A':'Masatoshi Fukazawa','008B':'100','009A':'Leadership',
        '010A':'Max Stamina','013A':'Synchronization','014A':'Masatoshi Fukazawa',
        '015A':'300','021A':'Warrant Off.',
    }
    values.update({f'{n:03}A':'Inside the Hangar' for n in range(16,20)})
    return re.sub(r'%(\d{3}[A-Z]|QUES)',lambda m:values[m[1]],value)

def install(elf,table,end):
    # a0, a1 stay live until a complete key matches. Compare through
    # the final NUL. Advance by both byte counts and the terminator.
    words=[
        0x00a04021, # 0  t0 = a1 (notice)
        0x10000008, #    branch to init
        0x24190001, #    t9 = 1
        0x90a20000, # 3  string: lbu v0,0(a1)
        0x30590001, #    heap flag
        0x13200002, #    beqz t9,inline
        0x24a80001, #    t0 = a1 + 1
        0x8ca80008, #    t0 = *(a1 + 8)
        0x0000c821, # 8  inline: t9 = 0
        0,          #    nop
        0x3c090000 | (table>>16), # 10 init
        0x35290000 | (table&65535),
        0x912a0000, # 12 loop: t2 = key length
        0x11400017, #    beqz t2,miss (37)
        0x912b0001, #    t3 = value length
        0x00006021, #    t4 = index
        0x010c6821, # 16 compare
        0x012c7021,
        0x91ad0000,
        0x91ce0002,
        0x15ae000c, #    bne t5,t6,next (33)
        0x258c0001,
        0x158afff9, #    bne t4,t2,compare
        0,
        0x010c6821, # 24 require NUL in source
        0x91ad0000,
        0x15a00006, #    bnez t5,next
        0x012a7021, #    t6 = record + key length
        0x1320000c, #    beqz t9,hit (41)
        0x25c50002, #    a1 = English bytes
        jump(FORMAT),
        0,
        0,
        0x012a4821, # 33 next
        0x012b4821,
        0x1000ffe8, #    b loop
        0x25290003,
        0x1720fff8, # 37 miss: bnez t9,format (30)
        0,
        jump(SET),
        0,
        0x27bdffe0, # 41 hit: allocate 32 aligned bytes
        0xafbf001c, #    preserve 32-bit return PC
        0xafa40018, #    and substitution key pointer
        call(0x13b6c0), # construct the temporary from a1
        0x03a02021, #    a0 = sp
        0x8fa40018,
        call(SET),
        0x03a02821, #    a1 = sp
        0xafa20014,
        0x03a02021,
        call(0x1080d0), # destroy the temporary
        0x2405ffff,
        0x8fbf001c,
        0x8fa20014,
        0x03e00008,
        0x27bd0020,
    ]
    assert CODE+4*len(words)<=end and not any(elf[CODE-BASE:end-BASE])
    struct.pack_into('<%dI'%len(words),elf,CODE-BASE,*words)
    for addr in HINT+NOTICE:
        old,new=(SET,STRING) if addr in HINT else (FORMAT,CODE)
        assert struct.unpack_from('<I',elf,addr-BASE)[0]==call(old)
        struct.pack_into('<I',elf,addr-BASE,call(new))

