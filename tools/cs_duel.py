"""CS090 challenge, counteroffer and wager results in CSPCAQA slot 51."""
from cs_lunch import value

SLOT=51
START='11906:03724f'
SHA='de96a28abefc392260b5e7c730a24304944c1f683959a64e77f1e693609ad373'
FIELDS=(29,31,33,35,67,106)
SHORT=(29,33,35)
# Parent, stock arity, insertion index and name before the item counteroffer.
BINDING=(477,4,498,b'%185A')
# Stock references keep the next slot and the tightly packed eighth block fixed.
REFERENCES={0:7,5:12,6:13,7:14}


def verify(at,new):
    assert len(new)==1813
    assert [at(i) for i in (27,61,63,104)]==[b'select2',b'item_select',b'pas',b'act_select']
    assert (at(9),at(13),at(14))==(b'%185B',b'act',b'name')
    assert at(89)==at(144)==b'%185K' and at(92)==at(147)==b'select_str'
    assert at(156)==b'001_005' and at(505)==b'001_007'
    assert (at(489),at(493),at(494))==(b'%185L',b'pas',b'item')
    assert at(585)==b'002_001' and at(587)==b'act'
    assert at(597)==b'002_002' and at(599)==b'pas'
    assert (at(550),at(558))==(b'act',b'pas')
    assert (at(1078),at(1086))==(b'act',b'pas')
    assert (at(1559),at(1567))==(b'pas',b'act')
    assert (at(1158),at(1641))==(b'pas',b'act') and at(1165)==at(1648)==b'chara'
    assert at(1207)==at(1697)==b'pass_item'
    assert at(1217)==at(1709)==b'act' and at(1219)==at(1707)==b'pas'
    assert sum(value(new,i)==b'%185A' for i in range(len(new)))==1


def pages(rows,targets):
    import cs_chat,hint_display
    # The stock list templates are menu entries, not a 22-line speech.
    assert len(rows)==1248 and rows[471]['id'].startswith('11818:')
    assert [targets[r['id']] for r in rows[474:493]]==(
        ['Person '+c for c in 'ABCDEFGHI']+['Item '+c for c in 'ABCDE']*2)
    assert all(len(targets[r['id']].encode('ascii'))<=19 for r in rows[471:493])
    cs_chat.check_pages(rows[:471]+rows[493:],targets)
    def shown(i):
        key=rows[i]['id']
        return hint_display.typeset(key,targets[key])
    assert all('%185B' in shown(i) and '%185K' in shown(i) for i in (112,114))
    assert all('%185A' in shown(i) and '%185L' in shown(i) for i in (287,289))
    assert all('%185L' in shown(i) for i in (382,387))
    assert all(shown(i).startswith('<%090B') for i in (646,648))
    assert shown(1074).startswith('<%090E') and '%090D' in shown(1074)
    print('Verified 1248 CS090 rows, two wager directions and 22 menu entries')
