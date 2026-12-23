"""CS084 shared maintenance. Keep the selected work site and stat keys."""
SLOT=6
SHA='1fd1d4d4a575a9832cba8ef44cd174ece77011b600cccda686decc6afcaa02a4'
START='11906:013799'
FIELDS=(86,88,306,332,358,722,748,774)
SHORT=(86,)
BINDING=(6,2,7,b'%112A')
REFERENCES={}


def verify(at,new):
    assert at(14)==b'001' and at(84)==b'select2'
    assert [at(i) for i in (72,81,91,94,116,118,136,138)]==[
        b'pas',b'act',b'pas_work',b'act_work',b'get_locator_work',b'pas',b'get_locator_work',b'act']
    assert at(74)==at(83)
    assert at(170)==b'%458B' and at(174)==b'pas'
    for i,amount,mod in zip(FIELDS[2:],(4,3,2,4,3,2),(4,3,2,2,1,0)):
        assert at(i-2)==b'mess'
        assert at(i)==f'All dur. +{amount} pct or mods +{mod}'.encode()
    for i in (306,332,358):assert at(i)==at(i+223)
    assert at(207)==at(706) and at(385)==b'-15' and at(801)==b'-10'
