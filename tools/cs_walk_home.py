"""CS131 conversation choices and invitation after the walk home."""
SLOT=15
SHA='9a2f53f4d6b84ffe9173eb3ba1533a4c73f8d8d91377259382bd6cd45353474a'
START='11906:02653e'
FIELDS=(77,79,83,89,95,905,910)
SHORT=(77,83,89,95,910)
BINDING=(6,3,7,b'%922A')
REFERENCES={}


def verify(at,new):
    assert [at(i) for i in (14,17,75,114,130,146,901,908,916)]==[
        b'001_001',b'001_002',b'select3',b'003_001',b'003_002',b'003_003',b'select2',b'str',b'select']
    assert [at(i) for i in (61,65,69,73,164,168,172,176)]==[
        b'%131A',b'act',b'%131B',b'pas',b'%131A',b'pas',b'%131B',b'act']
    assert at(873)==b'first_name' and at(899)==b'chara'
    assert at(940)==b'003_010' and at(944)==b'003_009'
    assert at(1028)==b'%007E' and at(1032)==b'pas'
