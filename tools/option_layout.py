"""Place Options values between the arrows without expanding the ELF slots."""
from gpo import WORK, load
from postwar import read, string

LABELS=('ee:296a20','ee:296a40','ee:296a60','ee:296a80')
VALUES=('ee:296aa0','ee:296aa8','ee:296ab0','ee:296ab8','ee:296ac0','ee:296ac8')


def advance(label):
    widths=load(WORK/'ui/widths.json')['24']
    return sum(24 if c=='\u3000' else widths[ord(c)-32] for c in label)


def padded(label):
    # The game appends the current value directly to the label. Start
    # the value near x=392, 324 pixels to the right of the label origin.
    assert label.isascii() and label==label.strip()
    gap=324-advance(label)
    full,rest=divmod(gap,24)
    assert full>=0 and advance(' ')==6
    result=label+'\u3000'*full+' '*round(rest/6)
    assert len(result.encode('932'))<32 and abs(advance(result)-324)<=3
    return result


def verify(data,targets):
    samples=[]
    for i,key in enumerate(LABELS):
        text=padded(targets[key])
        p=int(key[3:],16)
        assert data[p:p+32]==text.encode('932').ljust(32,b'\0')
        for k in (VALUES[:4] if i<3 else VALUES[4:]):
            value=targets[k]
            assert string(data,int(k[3:],16))==value.encode('ascii')
            left=68+advance(text)
            right=left+advance(value)
            assert 382<=left<right<=486
            samples.append((right,key,value))
    print('Verified Options layout',len(samples),'combinations, right edge',max(samples))


if __name__=='__main__':
    import build
    if not __debug__:raise SystemExit('Assertions required')
    verify(read(build.OUTPUT),build.translations())
