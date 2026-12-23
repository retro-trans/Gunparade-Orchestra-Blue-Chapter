"""Replay locally archived June checkpoints with the 0.1.122 disc via PINE."""
import argparse
import zipfile
from build import OUTPUT, VERSION
from debug import Pine, STATES
from gpo import SRC, MAIN, TABLE, DATA, archive, readat, unpack
import daily_overlay
import vwf
import font_bank

def restore(tag,apply=False):
    assert VERSION=='0.1.122' and tag.isalnum()
    src,=STATES.glob('*_june_'+tag+'.p2s')
    dest=STATES/('qa122_'+tag+'.p2s')
    with zipfile.ZipFile(src) as z, OUTPUT.open('rb') as iso:
        m=bytearray(z.read('eeMemory.bin'))
        def update(addr,name,data):
            old=(SRC/('qa121-'+name)).read_bytes()
            assert len(data)==len(old)
            for i,(a,b) in enumerate(zip(old,data)):
                if a!=b:
                    assert m[addr+i]==a,(name,hex(addr+i))
                    m[addr+i]=b
        update(vwf.BASE,'SCPS_151.10',readat(iso,*MAIN['SCPS_151.10']))
        base=daily_overlay.BASE
        for name in ('OVL_FREE.BIN','OVL_BTL.BIN'):
            data=readat(iso,*MAIN[name])
            if data[:32]==m[base:base+32]:
                update(base,name,data)
                break
        else:raise ValueError('Unknown overlay')
        update(0x15ed600,'directory',readat(iso,TABLE,557872))
        x=archive(iso)[font_bank.FONT]
        update(font_bank.TABLE,'font',unpack(readat(iso,DATA+x.offset,x.stored),x)[font_bank.OFFSET:])
        print(src.stem,name)
        if not apply:return
        with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as out:
            for item in z.namelist():
                out.writestr(item,m if item=='eeMemory.bin' else z.read(item))
    Pine().restore(dest.stem,True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    restore(args.tag,args.apply)
