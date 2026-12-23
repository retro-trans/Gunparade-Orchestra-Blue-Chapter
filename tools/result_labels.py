"""Display-only variants of the six-cell result rows in OVL_FREE."""
from gpo import WORK, load

def labels(plain):
    terms=load(WORK/'glossary/terms.json')['interface']
    keys=('体力 気力 発言力 所持金 累積功績点 最大体力 最大気力 士気 運動力 軍事知識 世界知識 '
          'ゴシップ知識 歴史知識 魅力 器用さ 白兵 狙撃 砲撃 医療 車両 航空 情報 整備 軍楽 統率 '
          '参謀 開発 家事 密会 話術 事務 同調 幻視 天才 強運 経験値 知識 功績点').split()
    extra={'強運':terms['強運'],'経験値':'Experience','知識':terms['知識'],'功績点':'Merit'}
    for key in keys:
        if key in extra:
            assert key not in plain
            en=extra[key]
        else:
            en=plain[key]
        if len(key)==6:continue
        padded=key.ljust(6,'　')
        assert len(padded.encode('932'))==12 and padded not in plain
        # Use the short glossary form in the 144-pixel results column.
        extra[padded]=terms[key] if key=='密会' else en
    return extra

def verify(lookup,widths):
    normal={k.decode('932'):v.decode('932') for k,v in lookup.items()
            if not k.endswith(b'\x81\x40') and k.decode('932') not in ('強運','経験値','知識','功績点')}
    pairs=labels(normal)
    for jp,en in pairs.items():
        assert lookup[jp.encode('932')]==en.encode('932'),jp
    padded={k:v for k,v in pairs.items() if k.endswith('　')}
    peak=max((sum(widths[ord(c)-32] for c in en),en)for en in padded.values())
    assert peak[0]<=144
    print('Verified',len(padded),'padded result labels, widest',peak)
