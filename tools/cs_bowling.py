"""CS139 alley menus and the acting animal's name in event 002_001."""
from cs_lunch import value

SLOT=106
START='11906:096007'
SHA='501d62ef8a23531033ed13947b166ee1179e5daa7e401172e462ebcf42a0f8ab'
FIELDS=(55,59,61,67,69,95,235,237,243,251,289,302,304,306,348,350)
SHORT=(55,59,67,237,243,251,304,306,348)
BINDING=(28,133,512,b'%103A')
REFERENCES={}


def verify(at,new):
    assert at(235)==at(310) and at(63)==b'60' and at(65)==b'1000'
    assert at(106)==at(148) and at(346)==b'select3' and at(355)==b'chara_table'
    assert at(517)==b'talk' and at(519)==b'002_001'
    assert (at(523),at(525),at(526))==(b'issho_chara',b'select_str',b'bup_chr')
    bindings=[value(new,i+2) for i in range(len(new)) if value(new,i)==b'set_txtchg']
    assert bindings==[b'%103A',b'%140B',b'%141B']
    assert at(1151)==b'issho_chara' and at(2051)==b'chara'
    assert not {b'001_007',b'001_008'}&{at(i) for i in range(2299)}
