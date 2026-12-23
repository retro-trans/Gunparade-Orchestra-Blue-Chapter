"""Reviewed CSPCAQA training, study and programming menus, by instruction."""
import hashlib
import re

HASH={
    90:'6e5c24cd961682643dbd3ee9718607f3e987d94ae4c29632966e3822e57f3af7',
    91:'50205568bf466aa256b42c8e7d165693aeea880788254607a252634d257145d0',
    93:'615ff09eb318426c4b457580eb9770dc3f7354ee2e3933806beb3d4553c5a636',
    94:'52dc301c4ae5e8fc0ab3a845d20df3771c5b6e4120546edea4e5518fcd8b1531',
}

# Instructions holding menu strings. Include repeated uses for comparison
# with select_str. Exclude locators, help flags, animations and item keys.
FIELDS={
    90:(
        603,607,609,616,618,625,627,634,636,643,645,652,654,
        661,663,670,672,679,681,688,690,697,699,706,708),
    91:(
        252,351,420,425,427,429,431,433,442,444,446,448,450,
        595,599,601,609,611,619,621,629,631,741,799,802,805,
        982,1051,1056,1058,1060,1062,1064,1073,1075,1077,1079,1081,1557,
        1626,1631,1633,1635,1637,1639,1648,1650,1652,1654,1656,2145,2214,
        2219,2221,2223,2225,2227,2236,2238,2240,2242,2244,2720,2789,2794,
        2796,2798,2800,2802,2811,2813,2815,2817,2819),
    93:(
        256,285,304,415,417,419,421,423,425,435,491,493,495,
        497,562,564,704,769,774,776,778,780,782,791,793,795,
        797,799,944,948,950,958,960,968,970,978,980,1090,1147,
        1150,1153,1280,1345,1350,1352,1354,1356,1358,1367,1369,1371,1373,
        1375,1856,1921,1926,1928,1930,1932,1934,1943,1945,1947,1949,1951,
        2428,2493,2498,2500,2502,2504,2506,2515,2517,2519,2521,2523,2995,
        3060,3065,3067,3069,3071,3073,3082,3084,3086,3088,3090,3602,3667,
        3672,3674,3676,3678,3680,3689,3691,3693,3695,3697,4184,4249,4254,
        4256,4258,4260,4262,4271,4273,4275,4277,4279,4756,4821,4826,4828,
        4830,4832,4834,4843,4845,4847,4849,4851,5328,5393,5398,5400,5402,
        5404,5406,5415,5417,5419,5421,5423,5901,5966,5971,5973,5975,5977,
        5979,5988,5990,5992,5994,5996,6474,6539,6544,6546,6548,6550,6552,
        6561,6563,6565,6567,6569,7047,7112,7117,7121,7123,7125,7134,7138,
        7140,7142,7636,7701,7710,7714,7723,7725,7729,7731,8212,8277,8282,
        8286,8288,8290,8303,8305,8307,8785,8850,8855,8859,8863,8872,8878,
        8880,9361,9426,9431,9433,9439,9450,9932,9997,10002,10004,10006,10008,
        10010,10019,10021,10023,10025,10027,10513,10578,10585,10600),
    94:(
        244,308,310,312,314,316,318,320,416,473,478,480,482,
        484,486,495,497,499,501,503,645,649,651,659,661,669,
        671,679,681,791,849,852,855,941,998,1003,1005,1009,1011,
        1020,1022,1024,1026,1028,1380,1466,1523,1528,1530,1532,1534,1536,
        1545,1547,1549,1551,1553,1905,1991,2048,2053,2055,2059,2061,2070,
        2072,2076,2078,2430),
}
# References to menu strings that must still resolve to the original bytes.
# The virtual pet is both a program name and an inventory key. Eleven skill
# names are used to read actor stats, award experience and move actors.
KEYS={
    90:{688:(885,)},
    93:{
        419:(639,658,11175),
        421:(1215,1234,11178),
        423:(7571,7590,11169),
        425:(8720,8739,11172),
        435:(3537,3556),
        491:(1791,1810,11682),
        493:(4119,4138,11685),
        495:(10448,10467,11688),
        497:(4691,4710,11691),
        562:(5836,5855),
        564:(6409,6428),
    },
}
COUNT=sum(map(len,FIELDS.values()))


def edits(j,b,source,rows,changes,used):
    assert hashlib.sha256(source).hexdigest()==HASH[j]
    result={}
    for i in FIELDS[j]:
        op,arg,v,p=rows[i]
        assert (op,arg)==(0x15a,0) and not v.isascii()
        k=f'11906:{b+p:06x}'
        value=changes[k]
        assert re.fullmatch(r'[ -~★]+',value) and not set('<>%|')&set(value),k
        assert value.count('★')==v.count('★'.encode('932')),k
        assert value.count(r'\n')==v.count(rb'\n') and '\\' not in value.replace(r'\n','')
        result[i]=(op,arg,value.encode('932'),p)
        used.add(k)
    for first,refs in KEYS.get(j,{}).items():
        for n,r in enumerate(refs):
            op,arg,ref,p=rows[r]
            assert (op,arg,ref)==(0x815a,0,first)
            # Keep the first game key inline, then share it locally.
            result[r]=(op,arg,refs[0],p) if n else (0x15a,arg,rows[first][2],p)
    return result


def verify(j,old,new):
    def resolved(rows,i):
        op,arg,v,_=rows[i]
        return (op&0x7fff,arg,rows[v][2] if op&0x8000 else v)
    preserve={k for refs in KEYS.get(j,{}).values() for k in refs}
    changed=set(FIELDS[j])
    for i,(op,arg,v,_) in enumerate(old):
        was=resolved(old,i)
        now=resolved(new,i)
        assert was[:2]==now[:2]
        if i in changed:continue
        if op&0x8000 and v in changed and i not in preserve:
            assert now[2]==new[v][2]
        else:
            assert was==now,(j,i)
    # Do not collapse distinct strings tested by menu branches.
    choices=[i for i in changed if any(t[2]==i for t in old)]
    for x in choices:
        for y in choices:
            if x!=y and new[x][2]==new[y][2]:
                assert old[x][2]==old[y][2],(j,x,y)

