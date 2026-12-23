"""Display text in scripted scenes. The engine must receive the original keys."""
import re

MOVIES={13350:14,13361:12,13366:1,13372:1,13373:1,13377:9,13378:4,13379:7,
        13380:28,13382:26,13383:2,13384:33}
TERMINALS={13308:5,13310:3,13312:2}
KEYS={'{quest}':'{探し物,0}','{fallen}':'{戦死者,0}','{accused}':'{軍事裁判,0}',
      '[lead]':'[主人公]'}
DYNAMIC=re.compile(r'\{[^{}]*\}|\[[^\[\]]*\]')
PARTS=re.compile(r'\{[^{}]*\}|\[[^\[\]]*\]|[【】＜＞]')
SAMPLES={k:'Masatoshi Fukazawa' for k in KEYS}
SAMPLES['{quest}']='A Genju to Defeat'

def sample(s):
    return DYNAMIC.sub(lambda m:SAMPLES[m[0]],s)

def expand(s):
    return DYNAMIC.sub(lambda m:KEYS[m[0]],s)

def wrap(s):
    """Keep one physical row, including leading spaces and actor names."""
    left=s[:len(s)-len(s.lstrip(' '))]
    words=s.lstrip(' ').split(' ')
    best={0:(0,0,[])}
    for end in range(1,len(words)+1):
        options=[]
        for start in range(end):
            value=(left if start==0 else '')+' '.join(words[start:end])
            n=len(sample(value).encode('932'))
            if n>46:continue
            count,cost,prior=best[start]
            # Prefer fewer visual lines, then minimize raggedness.
            options.append((count+1,cost+(46-n)**2,prior+[value]))
        best[end]=min(options)
    lines=best[len(words)][2]
    assert len(lines)<=3,lines
    assert ' '.join(lines)==s
    assert all(len(sample(v).encode('932'))<=46 for v in lines)
    return r'\n'.join(lines)

def compile_line(jp,s):
    assert PARTS.findall(jp)==PARTS.findall(expand(s)),(jp,s)
    assert not re.search(r'[\x00-\x1f;\\]',s)
    assert jp.startswith('【')==s.startswith('【')
    assert jp.startswith('　')==s.startswith('  ')
    assert not re.search(r'[\[\]{}]',DYNAMIC.sub('',s))
    return expand(wrap(s))
