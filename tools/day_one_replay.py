"""Rebase a local June 1 checkpoint onto the installed native code for PINE."""
import argparse
import hashlib
import zipfile
from gpo import MAIN, SRC, WORK, load, readat
from debug import STATES, Pine, ram
from build import OUTPUT, VERSION
from daily_overlay import BASE
from vwf import BASE as EE

TAGS=('p07','u09','o07','zb09','ze05')

def changes():
    assert VERSION=='0.1.121'
    prior={x['start']:x['sha256'] for x in load(SRC/'history-0.1.120.json')['writes']}
    with OUTPUT.open('rb') as iso:
        for name,base,count in [('SCPS_151.10',EE,200),('OVL_FREE.BIN',BASE,31)]:
            p,n=MAIN[name]
            old=(SRC/('qa120-'+name)).read_bytes()
            assert hashlib.sha256(old).hexdigest()==prior[p]
            new=readat(iso,p,n)
            changed=[(base+i,a,b) for i,(a,b) in enumerate(zip(old,new)) if a!=b]
            assert len(changed)==count
            yield from changed

def verify():
    from PIL import Image
    patch=list(changes())
    captures=0
    for row in load(WORK/'ui/screens-0.1.121.json')['screens']:
        image=WORK/'ui'/row['file']
        with Image.open(image) as im:
            assert im.size==(640,480)
            if row['id'].startswith('items'):
                assert all(abs(im.getpixel((x,421))[0]-im.getpixel((x,416))[0])<=2
                           for x in range(67)),image
        state=STATES/(image.stem+'.p2s')
        if state.exists():
            m=ram(state)
            assert all(m[p]==new for p,old,new in patch),state
            captures+=1
    assert captures==5
    print('Matched',len(patch),'changed bytes in',captures,'captures and checked both panel edges')

def replay(tag,apply):
    assert tag in TAGS
    src,=STATES.glob('*_qa120_'+tag+'.p2s')
    dest=STATES/('v01121_checkpoint_'+tag+'.p2s')
    with zipfile.ZipFile(src) as z:
        mem=bytearray(z.read('eeMemory.bin'))
        patch=list(changes())
        for p,old,new in patch:
            assert mem[p]==old,hex(p)
            mem[p]=new
        print(len(patch),'changed bytes',src.stem)
        if not apply:return
        with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as out:
            for name in z.namelist():
                out.writestr(name,mem if name=='eeMemory.bin' else z.read(name))
    client=Pine()
    client.restore(dest.stem,True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('tag',choices=TAGS+('verify',))
    p.add_argument('--apply',action='store_true')
    args=p.parse_args()
    if not __debug__:raise RuntimeError('Assertions required')
    if args.tag=='verify':verify()
    else:replay(args.tag,args.apply)
