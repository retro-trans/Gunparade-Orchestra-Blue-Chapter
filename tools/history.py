"""Produce an original-relative VCDIFF for a verified local build. No ISO rewrite."""
from pathlib import Path
from contextlib import redirect_stdout
import argparse
import hashlib
import io
import re
import subprocess
import struct
import build
from gpo import SRC, WORK, original, readat, dump, load

WINDOW=1024*1024
def vint(n):
    assert n>=0
    b=[n&127]
    while n>=128:
        n>>=7
        b.append(128|(n&127))
    return bytes(reversed(b))

def delta_windows(writes,size):
    """Default VCDIFF code table, variable-length ADD and COPY (SELF mode)."""
    yield b'\xd6\xc3\xc4\0\0'
    by_window={}
    for pos,block in writes:
        while block:
            base=pos//WINDOW*WINDOW
            n=min(len(block),WINDOW-(pos-base))
            by_window.setdefault(base,[]).append((pos-base,block[:n]))
            pos+=n
            block=block[n:]
    for base in range(0,size,WINDOW):
        n=min(WINDOW,size-base)
        data=bytearray()
        inst=bytearray()
        addr=bytearray()
        pos=0
        for start,values in by_window.get(base,[])+[(n,b'')]:
            assert pos<=start<=n
            if start>pos:
                inst+=b'\x13'+vint(start-pos)
                addr+=vint(pos)
            if values:
                inst+=b'\x01'+vint(len(values))
                data+=values
            pos=start+len(values)
        body=vint(n)+b'\0'+vint(len(data))+vint(len(inst))+vint(len(addr))+data+inst+addr
        yield b'\1'+vint(n)+vint(base)+vint(len(body))+body

def changes(writes):
    # Keep short unchanged gaps inside ADD records. Skip the large unaltered
    # sections of native binaries and unchanged sectors.
    with original().open('rb') as src:
        last=0
        for start,target in writes:
            assert last<=start
            last=start+len(target)
            before=readat(src,start,len(target))
            a=b=None
            for j,(old,new) in enumerate(zip(before,target)):
                if old==new:continue
                if a is None:a=j
                elif j-b>16:
                    yield start+a,target[a:b+1]
                    a=j
                b=j
            if a is not None:yield start+a,target[a:b+1]

def digest(data):
    return hashlib.sha256(data).hexdigest()

def fingerprint(writes):
    return [{'start':p,'size':len(b),'sha256':digest(b)} for p,b in writes]

def _read_vint(buf, pos):
    v = 0
    while True:
        b = buf[pos]
        pos += 1
        v = (v << 7) | (b & 127)
        if not (b & 128):
            return v, pos

def decode_hash_builtin(path, size):
    """Pure-Python RFC 3284 VCDIFF verifier for SELF-mode ADD/COPY windows."""
    delta = path.read_bytes()
    assert delta[:5] == b'\xd6\xc3\xc4\0\0', 'Unsupported VCDIFF header'
    pos = 5
    h = hashlib.sha256()
    total = 0
    with original().open('rb') as src:
        while pos < len(delta):
            win_ind = delta[pos]
            pos += 1
            assert win_ind == 1, f'Unsupported window indicator {win_ind}'
            src_len, pos = _read_vint(delta, pos)
            src_pos, pos = _read_vint(delta, pos)
            body_len, pos = _read_vint(delta, pos)
            body_end = pos + body_len
            tgt_len, pos = _read_vint(delta, pos)
            delta_ind = delta[pos]
            pos += 1
            assert delta_ind == 0, f'Unsupported delta indicator {delta_ind}'
            data_len, pos = _read_vint(delta, pos)
            inst_len, pos = _read_vint(delta, pos)
            addr_len, pos = _read_vint(delta, pos)
            data_pos = pos
            inst_pos = data_pos + data_len
            addr_pos = inst_pos + inst_len
            assert addr_pos + addr_len == body_end
            src.seek(src_pos)
            src_buf = src.read(src_len)
            assert len(src_buf) == src_len
            out = bytearray()
            ip = inst_pos
            dp = data_pos
            ap = addr_pos
            while ip < addr_pos:
                op = delta[ip]
                ip += 1
                if op == 0x01:
                    n, ip = _read_vint(delta, ip)
                    out.extend(delta[dp:dp+n])
                    dp += n
                elif op == 0x13:
                    n, ip = _read_vint(delta, ip)
                    addr, ap = _read_vint(delta, ap)
                    out.extend(src_buf[addr:addr+n])
                else:
                    raise ValueError(f'Unsupported VCDIFF opcode {op:#x}')
            assert len(out) == tgt_len and dp == inst_pos and ap == body_end
            h.update(out)
            total += tgt_len
            pos = body_end
    if total != size:
        raise ValueError(f'Decoded size {total} != {size}')
    return h.hexdigest()

def decode_hash(program,path,size):
    if program == 'builtin':
        return decode_hash_builtin(path, size)
    h=hashlib.sha256()
    total=0
    with subprocess.Popen([program,'-d','-c','-s',str(original()),str(path)],stdout=subprocess.PIPE) as proc:
        while True:
            block=proc.stdout.read(WINDOW)
            if not block:break
            total+=len(block)
            h.update(block)
        if proc.wait()!=0 or total!=size:raise ValueError('xdelta3 verification failed')
    return h.hexdigest()

def expire(destination):
    """Preview only versioned local deltas that would fall out of history."""
    folder=WORK/'output'
    assert folder.resolve()==folder and destination.parent==folder
    def version(path):
        m=re.fullmatch(r'Ao-(0\.\d+\.\d+)\.xdelta',path.name)
        if m:return tuple(map(int,m[1].split('.')))
    current=version(destination)
    assert current
    earlier=[p for p in folder.glob('Ao-*.xdelta') if version(p) and version(p)<current]
    expired=sorted(earlier,key=version,reverse=True)[9:]
    for path in expired:
        assert path.is_file() and not path.is_symlink() and path.resolve()==path
        data=path.read_bytes()
        assert data.startswith(b'\xd6\xc3\xc4\0')
        meta=SRC/('history-'+path.stem[3:]+'.json')
        if meta.exists():assert digest(data)==load(meta)['delta']
        else:
            # The first build predates the local history manifests.
            assert path.name=='Ao-0.1.0.xdelta'
            assert digest(data)=='6ce459b307523dd2f187f18640fb8d2cf243ae6b77b2fac8dc5e0edf5aad7de6'
        print('Retire after verified reconstruction',path.name,len(data),digest(data))
        yield path,digest(data)

def prepare(program,expected,write,reuse_from=None,debug=False):
    if not __debug__:raise RuntimeError('Assertions required')
    path=build.OUTPUT
    reuse=None
    if reuse_from:
        if not re.fullmatch(r'0\.\d+\.\d+',reuse_from):raise ValueError(reuse_from)
        previous=load(SRC/('history-'+reuse_from+'.json'))
        assert previous['version']==reuse_from
        reuse=(path,previous)
    with redirect_stdout(io.StringIO()):writes,check,_=build.plan(debug,reuse)
    build.verify(path,writes,check)
    size=path.stat().st_size
    assert size==original().stat().st_size
    diff=list(changes(writes))
    binary=b''.join(delta_windows(diff,size))
    dest=path.with_suffix('.xdelta')
    meta=SRC/('history-'+build.VERSION+'.json')
    print('Archive',path.name,'->',dest.name,'bytes',len(binary),'runs',len(diff))
    print('First edit',diff[0][0],diff[0][1][:16].hex(),'last',diff[-1][0])
    print('Expected reconstructed SHA-256',expected)
    expired=list(expire(dest))
    if not write:return
    if dest.exists() and dest.read_bytes()!=binary:raise FileExistsError(dest)
    if not dest.exists():
        with dest.open('xb') as out:out.write(binary)
    observed=decode_hash(program,dest,size)
    if observed!=expected.lower():raise ValueError((observed,expected))
    print('xdelta3 reconstruction verified',observed)
    info=dict(version=build.VERSION,iso=observed,delta=digest(binary),writes=fingerprint(writes),
              size=size,mtime=path.stat().st_mtime_ns)
    dump(meta,info)
    for path,sha in expired:
        assert path.resolve()==path and not path.is_symlink() and digest(path.read_bytes())==sha
        path.unlink()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--decoder',default='xdelta3')
    p.add_argument('--sha256',required=True)
    p.add_argument('--write',action='store_true')
    p.add_argument('--reuse-from',help='Verify unchanged ranges using this earlier history manifest')
    p.add_argument('--debug',action='store_true',help='Verify a local debug build')
    a=p.parse_args()
    prepare(a.decoder,a.sha256,a.write,a.reuse_from,a.debug)

