"""Check both text speeds in a disposable copy of the classroom inventory."""
import argparse
import hashlib
import struct
import time
import zipfile

import build
import option_layout
import postwar
from debug import Pine, STATES, TICK, ram

ANCHOR=STATES/'20261221_063851_099804_v01110_bag.p2s'
SHA='6dfa5f61bdd3680b6530897913c8d4e3e556f8210179979ee62515ad3983ded9'
START=0x296a20
END=0x296ad0
ADDR=postwar.BASE+START


def preview(apply):
    if not __debug__:raise RuntimeError('Assertions required')
    game=postwar.read(build.OUTPUT)
    targets=build.translations()
    option_layout.verify(game,targets)
    with zipfile.ZipFile(ANCHOR) as state:
        b=bytearray(state.read('eeMemory.bin'))
        assert hashlib.sha256(b).hexdigest()==SHA
        for key in option_layout.LABELS:
            pos=int(key[3:],16)
            assert postwar.string(b,pos+postwar.BASE)==targets[key].encode('ascii')
            print(key,targets[key],option_layout.advance(option_layout.padded(targets[key])))
        slots=game[START:END]
        b[ADDR:ADDR+len(slots)]=slots
        tag='v'+build.VERSION.replace('.','')+'_options_'
        target=STATES/(tag+hashlib.sha256(b).hexdigest()[:12]+'.p2s')
        print('Inventory to Options, then Text Speed to Instant. No audio changes.')
        print('Disposable 0.1.110 state. Do not continue or save.',target.name)
        if not apply:return
        client=Pine()
        if not target.exists():
            with zipfile.ZipFile(target,'x') as out:
                for name in state.namelist():
                    out.writestr(name,b if name=='eeMemory.bin' else state.read(name))
        else:assert ram(target)==b
    client.restore(target.stem,True)
    def tick():return struct.unpack('<I',client.read(TICK,4))[0]
    before=struct.unpack_from('<I',b,TICK)[0]
    for _ in range(100):
        time.sleep(.1)
        if 0<=tick()-before<120 and client.read(ADDR,len(slots))==slots:break
    else:raise RuntimeError('Options anchor did not load')
    def press(key,wait):
        client.press(key)
        client.wait_tick(tick()+wait,35)
    press('cross',38)
    press('start',64)
    client.capture(tag+'normal',False)
    press('up',14)
    press('right',40)
    client.capture(tag+'instant',False)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--apply',action='store_true')
    preview(cli.parse_args().apply)
