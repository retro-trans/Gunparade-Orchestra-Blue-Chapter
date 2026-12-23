"""Redirect the first background command to the staff roll in a disposable PCSX2 state."""
import argparse
import hashlib
import re
import struct
import zipfile
import time
from build import OUTPUT, VERSION, TABLE, DATA, archive, readat, unpack, translations
from debug import Pine, STATES, TICK
import staffroll

def preview(stem,apply):
    if not __debug__:raise RuntimeError('Assertions required')
    ver='v'+VERSION.replace('.','')
    if not re.fullmatch(r'\d{8}_\d{6}_\d{6}_'+ver+'_dedication',stem):
        raise ValueError('Use a dedication capture from the matching build')
    with zipfile.ZipFile(STATES/(stem+'.p2s')) as state,OUTPUT.open('rb') as iso:
        ram=bytearray(state.read('eeMemory.bin'))
        tick,=struct.unpack_from('<I',ram,TICK)
        directory=readat(iso,TABLE,557872)
        assert ram[0x15ed600:0x15ed600+len(directory)]==directory,'Different archive'
        files=archive(iso)
        def member(i):
            x=files[i]
            return unpack(readat(iso,DATA+x.offset,x.stored),x)
        roll=member(staffroll.MEMBER)
        assert roll.startswith(b'\r\nOriginal Work\r\n') and roll.count(b'\r\n')==1003
        assert b'scroll\t\tstaffroll.txt' in member(13316)
        assert translations()[staffroll.HUANG].encode('ascii') in roll
        # SC5_1A has already queued its opening. The scene loader needs
        # an active protagonist. Never invoke it from a boot state.
        assert ram[0x175f80:0x175f84]==struct.pack('<I',0x2402000b)
        assert ram[0x176c04:0x176c08]==struct.pack('<I',0x24020011)
        assert ram.count(b'The walk to school always felt so empty.\n')==1
        old=b'moon/moon01'
        new=b'staffroll'
        candidates=[]
        for hit in re.finditer(struct.pack('<III',0x11,3,1),ram):
            p=hit.start()
            if not 0x1700000<p<0x1800000:continue
            if struct.unpack_from('<III',ram,p+52)!=(0x35,3,0):continue
            obj,=struct.unpack_from('<I',ram,p+12)
            if not 0x1600000<obj<0x1c00000 or obj%16:continue
            cap,n,ptr=struct.unpack_from('<III',ram,obj)
            if (cap,n)==(0x21,len(old)) and ram[ptr:ptr+n+1]==old+b'\0':
                candidates.append((p,obj,ptr))
        (p,obj,ptr),=candidates
        icap,count,ints=struct.unpack_from('<III',ram,p+28)
        assert icap>=1 and count==0 and 0x1600000<ints<0x1c00000
        # 175F80 builds demo_start with two strings and one boolean.
        # 176C04 builds set_bg with one string. Reuse existing capacity.
        struct.pack_into('<III',ram,p,0xb,3,2)
        struct.pack_into('<I',ram,obj+4,len(new))
        ram[ptr:ptr+len(old)+1]=new.ljust(len(old)+1,b'\0')
        ram[obj+12:obj+24]=bytes(12)
        struct.pack_into('<I',ram,p+32,1)
        struct.pack_into('<I',ram,ints,0)
        name=stem+'_staff_'+hashlib.sha256(ram).hexdigest()[:10]
        path=STATES/(name+'.p2s')
        print('Pad poll',tick,hex(p),old,'->',new,len(roll),'bytes',name)
        print('Temporary scene preview. Restore the clean title before playing.')
        if not apply:return
        client=Pine()
        if path.exists():
            with zipfile.ZipFile(path) as saved:assert saved.read('eeMemory.bin')==ram
        else:
            with zipfile.ZipFile(path,'x') as out:
                for entry in state.namelist():
                    out.writestr(entry,ram if entry=='eeMemory.bin' else state.read(entry))
    client.restore(name,True)
    for _ in range(150):
        time.sleep(.1)
        if client.read(ptr,len(new)+1)==new+b'\0':break
    else:raise TimeoutError('No matching state loaded')
    time.sleep(.7)
    client.press('circle')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stem')
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    preview(args.stem,args.apply)
