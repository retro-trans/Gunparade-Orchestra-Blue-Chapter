"""Update archive lengths in a copy of a known pre-scene state, then restore via PINE."""
import zipfile
from debug import Pine,STATES
from build import *
# These anchors predate the first load of the three allowlisted scripts.
ANCHORS={'20261215_211108_283120_v014_story','20261215_211235_544493_v014_opening'}
ALLOWED={11492,12572,13205}
def update(stem,write):
    if stem not in ANCHORS:raise ValueError("Use a documented pre-load anchor")
    client=Pine()
    with OUTPUT.open('rb') as f:
        tab=readat(f,TABLE,557872)
        files=archive(f)
    with zipfile.ZipFile(STATES/(stem+'.p2s')) as z:
        ram=bytearray(z.read('eeMemory.bin'))
        pos=ram.find(tab[:64])
        assert pos>=0 and ram.count(tab[:64])==1
        current=bytearray(ram[pos:pos+len(tab)])
        for i in ALLOWED:
            p=files[i].toc+12
            if current[p:p+4]==tab[p:p+4]:continue
            print(files[i].name,hex(pos+p),struct.unpack_from('<I',current,p)[0],'->',files[i].length)
            current[p:p+4]=tab[p:p+4]
        if current!=tab:raise RuntimeError('Unsupported archive changes')
        if not write:return
        ram[pos:pos+len(tab)]=tab
        dst=STATES/(stem+'_reload_'+hashlib.sha256(tab).hexdigest()[:12]+'.p2s')
        if not dst.exists():
            with zipfile.ZipFile(dst,'x') as out:
                for name in z.namelist():out.writestr(name,ram if name=='eeMemory.bin' else z.read(name))
        else:
            with zipfile.ZipFile(dst) as out:assert out.read('eeMemory.bin')==ram
    client.restore(dst.stem,True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('stem',choices=sorted(ANCHORS))
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    update(args.stem,args.apply)

