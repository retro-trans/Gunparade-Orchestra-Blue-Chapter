"""Temporary PINE left stick for a running debug build. No disc edits."""
import argparse
import struct
from debug import Pine, BUTTONS, MASK, TICK, PAD

def walk(x,y,n,buttons,apply):
    assert 0<=x<=255 and 0<=y<=255 and 1<=n<=1800
    print('Left stick',x,y,n,buttons)
    if not apply:return
    p=Pine()
    assert p.read(PAD,4)==struct.pack('<I',0x3c08001a)
    # t0 still holds 0x1a0000 on return from the button hook.
    sites=[(0x2d8f6c,0x90a60006,0x91064fa2),(0x2d8f74,0x90a60007,0x91064fa3)]
    for addr,old,new in sites:
        assert p.read(addr,4)==struct.pack('<I',old)
    def write(a,v):
        p.command(struct.pack('<BII',6,a,v))
    assert p.read(MASK+2,2)==bytes(2)
    def stick(v):p.command(struct.pack('<BIH',5,MASK+2,v))
    tick=lambda:struct.unpack('<I',p.read(TICK,4))[0]
    try:
        stick(x+(y<<8))
        for addr,old,new in sites:write(addr,new)
        p.command(struct.pack('<BIH',5,MASK,sum(BUTTONS[k] for k in set(buttons))))

        start=tick()
        p.wait_tick(start+min(5,n),10)
        pad=struct.unpack('<I',p.read(MASK+8,4))[0]
        assert p.read(pad+4,2)==bytes((x,y)),p.read(pad,6)
        p.wait_tick(start+n,180)
    finally:
        stick(0x7f7f)
        p.command(struct.pack('<BIH',5,MASK,0))
        for addr,old,new in sites:write(addr,old)
        p.wait_tick(tick()+3,15)
        stick(0)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    for k in ('x','y','ticks'):a.add_argument(k,type=int)
    a.add_argument('buttons',nargs='*')
    a.add_argument('--apply',action='store_true')
    args=a.parse_args()
    if not __debug__:raise RuntimeError('Assertions required')
    walk(args.x,args.y,args.ticks,args.buttons,args.apply)
