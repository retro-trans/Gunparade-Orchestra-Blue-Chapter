"""Preview a hangar topic in a disposable small-font status help panel."""
import argparse
import hashlib
import re
import struct
import time
import zipfile
import build
from debug import Pine, STATES, TICK, ram
from gpo import DATA, archive, readat, unpack

ANCHOR=STATES/'20261221_063900_923328_v01110_traithelp.p2s'
SHA='ddf280ac4ed237546934ba3f83880062657a1052db0b142aeff4af3c081da832'
HEAD=0x1b7faa0
BODY=0x1b7fad0


def preview(topic,apply):
    if not __debug__:raise RuntimeError('Assertions required')
    with build.OUTPUT.open('rb') as f:
        x=archive(f)[10935]
        source=unpack(readat(f,DATA+x.offset,x.stored),x)
    matches=re.findall(rb'(?m)^\s*'+topic.encode('ascii')+rb'\s+"([^"]+)"\s*,\s*"([^"]+)";',source)
    (name,text),=matches
    assert 0<len(name)<=24 and 0<len(text)<=152
    print(topic,name,text,len(text))
    with zipfile.ZipFile(ANCHOR) as state:
        b=bytearray(state.read('eeMemory.bin'))
        assert hashlib.sha256(b).hexdigest()==SHA
        assert b[HEAD:HEAD+8]==b'\x0cMorale\0'
        assert struct.unpack_from('<III',b,HEAD+16)==(0x141,152,BODY)
        assert b[BODY:BODY+18]==b'Your will to fight'
        if len(name)<=10:
            b[HEAD:HEAD+16]=bytes([2*len(name)])+name.ljust(15,b'\0')
        else:
            # Long AQA strings require heap storage. Exchange the two existing
            # title objects in this copy so the buffer still has just one owner.
            other,buf=0x1b76ea0,0x1b76f20
            assert struct.unpack_from('<IIII',b,other)==(65,24,buf,0)
            assert b[buf:buf+25]==b'Leadership (Player Only)\0'
            b[other:other+16]=b[HEAD:HEAD+16]
            struct.pack_into('<IIII',b,HEAD,65,len(name),buf,0)
            b[buf:buf+25]=name.ljust(25,b'\0')
        struct.pack_into('<I',b,HEAD+20,len(text))
        b[BODY:BODY+153]=text.ljust(153,b'\0')
        tag='v'+build.VERSION.replace('.','')+'_help_'+topic
        target=STATES/(tag+'_'+hashlib.sha256(b).hexdigest()[:12]+'.p2s')
        print('Disposable status preview, not a hangar event. Do not continue or save.',target.name)
        if not apply:return
        if not target.exists():
            with zipfile.ZipFile(target,'x') as out:
                for name in state.namelist():
                    out.writestr(name,b if name=='eeMemory.bin' else state.read(name))
        else:assert ram(target)==b
    c=Pine()
    c.restore(target.stem,True)
    for _ in range(100):
        time.sleep(.1)
        if c.read(BODY,len(text))==text:break
    else:raise RuntimeError('Preview state did not load')
    for button,polls in [('down',10),('down',10),('circle',205)]:
        c.press(button)
        tick=struct.unpack('<I',c.read(TICK,4))[0]
        c.wait_tick(tick+polls,45)
    c.capture(tag,False)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('topic',choices=['m%02d'%i for i in range(5)]+['s%02d'%i for i in range(19)]+['a%02d'%i for i in range(9)])
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    preview(args.topic,args.apply)
