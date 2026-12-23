"""Advance one archived test build without copying unchanged sectors."""
import argparse
import os
import re
import build
from history import digest
from gpo import SRC, WORK, original, readat, load, dump

def version(s):
    if not re.fullmatch(r'0\.\d+\.\d+',s):
        raise ValueError(s)
    return tuple(map(int,s.split('.')))

def compare(previous, writes, meta):
    size=meta['size']
    assert size==original().stat().st_size==previous.stat().st_size
    assert previous.stat().st_mtime_ns==meta['mtime'], 'Previous ISO changed'
    prior={w['start']:w for w in meta['writes']}
    planned=dict(writes)
    assert len(prior)==len(meta['writes']) and len(planned)==len(writes)
    changes=[]
    end=0
    with original().open('rb') as src, previous.open('rb') as old:
        for p in sorted(set(prior)|set(planned)):
            n=prior[p]['size'] if p in prior else len(planned[p])
            assert end<=p<p+n<=size
            end=p+n
            before=readat(old,p,n)
            if p in prior:
                assert digest(before)==prior[p]['sha256'],p
            else:
                assert before==readat(src,p,n),p
            after=planned[p] if p in planned else readat(src,p,n)
            assert len(after)==n
            if before!=after:
                changes.append((p,before,after))
                print('Offset',p,'length',n,digest(before)[:12],'->',digest(after)[:12])
    return changes

def update(path, changes, undo=False):
    with path.open('r+b') as f:
        for p,before,after in changes:
            f.seek(p)
            data=before if undo else after
            if f.write(data)!=len(data):raise IOError(p)
        f.flush()
        os.fsync(f.fileno())

def advance(start,debug,write,reuse=False):
    if not __debug__:raise RuntimeError('Assertions required')
    assert version(start)<version(build.VERSION)
    prior=WORK/'output'/('Ao-'+start+'.iso')
    delta=prior.with_suffix('.xdelta')
    partial=SRC/(build.VERSION+'.partial')
    assert not prior.is_symlink() and not prior.samefile(original())
    assert not partial.exists() and not build.OUTPUT.exists()
    manifest=load(SRC/('history-'+start+'.json'))
    assert manifest['version']==start and digest(delta.read_bytes())==manifest['delta']
    writes,check,metrics=build.plan(debug,(prior,manifest) if reuse else None)
    changes=compare(prior,writes,manifest)
    print('Advance',prior.name,'to',build.OUTPUT.name,len(changes),'changes',sum(len(c[2]) for c in changes),'bytes')
    if not write:return
    assert prior.stat().st_mtime_ns==manifest['mtime']
    stat=prior.stat()
    prior.rename(partial)
    try:
        update(partial,changes)
        build.verify(partial,writes,check)
        dump(WORK/'ui/widths.json',metrics)
        partial.rename(build.OUTPUT)
    except BaseException:
        if partial.exists():
            update(partial,changes,undo=True)
            os.utime(partial,ns=(stat.st_atime_ns,stat.st_mtime_ns))
            partial.rename(prior)
        raise

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--from-version',required=True)
    p.add_argument('--debug',action='store_true')
    p.add_argument('--write',action='store_true')
    p.add_argument('--reuse',action='store_true',help='Reuse matching archived blocks from the previous ISO')
    a=p.parse_args()
    advance(a.from_version,a.debug,a.write,a.reuse)

