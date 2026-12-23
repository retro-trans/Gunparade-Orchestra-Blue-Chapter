"""Replay the classroom result with the current disc's display labels."""
import argparse
import hashlib
import struct
import time
import zipfile
from debug import Pine, STATES, TICK
import build
import font_bank
from gpo import WORK, DATA, archive, readat, unpack, load

ANCHOR=STATES/'20261221_032528_235542_v0192_guide.p2s'
SHA='dea51914a92bf0779610cd9c062b601af5425eb4498b0d479ee3b9a53b502a47'

def preview(apply):
    if not __debug__:raise RuntimeError('Assertions required')
    with zipfile.ZipFile(ANCHOR) as state, build.OUTPUT.open('rb') as iso:
        b=bytearray(state.read('eeMemory.bin'))
        assert hashlib.sha256(b).hexdigest()==SHA
        assert b'You took Science' in b
        x=archive(iso)[font_bank.FONT]
        large=unpack(readat(iso,DATA+x.offset,x.stored),x)
        pos=font_bank.ADDRESS
        before=bytes(b[pos:pos+len(large)])
        assert before[:font_bank.OFFSET]==large[:font_bank.OFFSET]
        original=font_bank.read_labels(before)
        updated=font_bank.read_labels(large)
        assert original.items()<=updated.items()
        for term in ('体力','気力','発言力'):
            key=term.ljust(6,'　').encode('932')
            print(hex(font_bank.TABLE),key.hex(),original.get(key),'->',updated.get(key))
            assert updated[key]==load(WORK/'glossary/terms.json')['interface'][term].encode('ascii')
        b[pos:pos+len(large)]=large
        tag='v'+build.VERSION.replace('.','')+'_class_results'
        target=STATES/(tag+'_'+hashlib.sha256(b).hexdigest()[:12]+'.p2s')
        print('Disposable label check from 0.1.92. Do not continue or save.',target.name)
        if not apply:return
        client=Pine()
        if not target.exists():
            with zipfile.ZipFile(target,'x') as out:
                for name in state.namelist():
                    out.writestr(name,b if name=='eeMemory.bin' else state.read(name))
        else:
            with zipfile.ZipFile(target) as old:assert old.read('eeMemory.bin')==b
    client.restore(target.stem,True)
    for _ in range(100):
        time.sleep(.1)
        tick=struct.unpack('<I',client.read(TICK,4))[0]
        if 0<=(tick-struct.unpack_from('<I',b,TICK)[0])<120:break
    else:raise RuntimeError('Classroom anchor did not load')
    assert client.read(font_bank.TABLE,len(large)-font_bank.OFFSET)==large[font_bank.OFFSET:]
    client.press('circle')
    client.wait_tick(tick+350,60)
    client.capture(tag,False)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--apply',action='store_true')
    preview(cli.parse_args().apply)
