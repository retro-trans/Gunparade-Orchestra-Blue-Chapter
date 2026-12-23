"""Re-scan the built ISO. Unparsed images and binary candidates are not translated by implication."""
from build import *
def remaining():
    """Report outstanding dialogue by member without exporting script text."""
    targets=translations()
    battle=collections.Counter()
    total=collections.Counter()
    pending=collections.Counter()
    names={}
    for r in load(SRC/'rows.json'):
        if r['kind']=='battle':
            battle['total']+=1
            if r['id'] in targets:battle['done']+=1
            else:battle[r['file']]+=1
        if r['kind']!='dialogue':continue
        member=r['id'].split(':',1)[0]
        names[member]=r['file']
        total[member]+=1
        if r['id'] not in targets:pending[member]+=1
    print('Member Script Remaining Total')
    for member,count in pending.most_common():
        print(member,names[member],count,total[member])
    n=sum(total.values())
    left=sum(pending.values())
    print(f'{n-left:,}/{n:,} dialogue rows translated ({(n-left)/n:.2%}). '
          f'{left:,} left in {len(pending)} scripts. Excludes DBX battles, UI and graphics.')
    if battle:
        n=battle.pop('total')
        done=battle.pop('done',0)
        print(f'{done:,}/{n:,} DBX battle messages translated. {n-done:,} left in {len(battle)} files.')
        for name,left in sorted(battle.items()):print(name,left)


def audit(write):
    ids=translations()
    originals=load(SRC/'rows.json')
    old=load(SRC/'inventory.json')
    result={}
    with OUTPUT.open('rb') as f:
        for k,n,d in corpus.inventory(f):
            before=old[k]['counts']
            after=collections.Counter(r['kind'] for r in corpus.scan(k,n,d))
            changed=hashlib.sha256(d).hexdigest()!=old[k]['sha256']
            # The dedicated DBX and staff parsers include English fields.
            # Keep original row counts separate from residual Japanese.
            if 'battle' in before or k=='13317':
                non_ascii=sum(any(ord(c)>127 and c!='▽' for c in r['jp']) for r in corpus.scan(k,n,d))
                if changed:assert non_ascii==0,(k,n,non_ascii)
            result[k]=dict(name=n,before=before,after=after,changed=changed)
            if changed:print(k,n,sum(before.values()),'->',sum(after.values()))
    assert set(old)==set(result)
    done=collections.Counter(r['kind'] for r in originals if r['id'] in ids)
    assert sum(done.values())==len(ids)
    print('Targets',len(ids),done)
    print('Dialogue remaining',sum(1 for r in originals if r['kind']=='dialogue' and r['id'] not in ids))
    if write:dump(SRC/'coverage.json',dict(version=VERSION,targets=done,files=result))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--write',action='store_true')
    mode.add_argument('--remaining',action='store_true',help='List outstanding dialogue counts without reading the built ISO')
    args=p.parse_args()
    if args.remaining:remaining()
    else:audit(args.write)
