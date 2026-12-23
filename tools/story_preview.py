"""Expose all three story choices in a copy of a local title state for UI tests."""
import argparse
import hashlib
import re
import struct
import zipfile
from build import OUTPUT, VERSION, TABLE, readat
from debug import Pine, STATES

def title_object(data):
    # The story builder reads menu+124 to choose the count. Check its exact
    # instruction sequence and the story order before using the title layout.
    assert data[0x1aece0:0x1aecf0].hex()=='2401628e010010240100505403001024'
    assert struct.unpack_from('<III',data,0x3960a8)==(4,3,2)
    candidates=[]
    for match in re.finditer(re.escape(struct.pack('<I',0x373cc0)),data):
        p=match.start()
        if p%16 or p<0x1600000 or p+0x160>len(data):continue
        if struct.unpack_from('<I',data,p-4)[0]!=0x1b1:continue
        if struct.unpack_from('<8I',data,p+0x124)!=(1,0,0,1,5,0,0,0xffffffff):continue
        children=struct.unpack_from('<16I',data,p+0xe4)
        if not all(0x1600000<=x<0x2000000 and not x%16 for x in children):continue
        candidates.append(p)
    if len(candidates)!=1:raise RuntimeError('Expected one title menu, found '+str(len(candidates)))
    return candidates[0]

def preview(stem,apply):
    if not __debug__:raise RuntimeError('Assertions required')
    version='v'+VERSION.replace('.','')
    if not re.fullmatch(r'[0-9]{8}_[0-9]{6}_[0-9]{6}_'+version+'_title',stem):
        raise ValueError('Use a matching cold-boot title capture')
    with zipfile.ZipFile(STATES/(stem+'.p2s')) as state,OUTPUT.open('rb') as iso:
        data=bytearray(state.read('eeMemory.bin'))
        directory=readat(iso,TABLE,557872)
        assert data[0x15ed600:0x15ed600+len(directory)]==directory,'Stale archive table'
        p=title_object(data)+0x124
        dest=STATES/(stem+'_stories_'+hashlib.sha256(data).hexdigest()[:10]+'.p2s')
        print('Title menu',hex(p-0x124),'field',hex(p),'1 -> 2 in',dest.name)
        print('Disposable emulator test only. Do not save to a memory card.')
        if not apply:return
        client=Pine()
        struct.pack_into('<I',data,p,2)
        if not dest.exists():
            with zipfile.ZipFile(dest,'x') as out:
                for name in state.namelist():
                    out.writestr(name,data if name=='eeMemory.bin' else state.read(name))
        else:
            with zipfile.ZipFile(dest) as z:assert z.read('eeMemory.bin')==data
    client.restore(dest.stem,True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stem')
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    preview(args.stem,args.apply)

