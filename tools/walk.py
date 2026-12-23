"""Play an explicit button sequence on the local debug build and capture a frame."""
import argparse
import re
import struct
import time
import debug
import build
import gpo


def parse(steps):
    if len(steps)>40:
        raise ValueError("Split long sequences at a visible checkpoint")
    for step in steps:
        if step in debug.BUTTONS:
            yield step
        elif re.fullmatch(r'[0-9]{1,3}',step) and 1<=int(step)<=600:
            yield int(step)
        else:
            raise ValueError(step)


def check_display_bank(read, iso, files):
    # Surname-only edits don't change the executable CRC or archive directory.
    import font_bank
    x=files[font_bank.FONT]
    font=gpo.unpack(gpo.readat(iso,gpo.DATA+x.offset,x.stored),x)
    if read(font_bank.TABLE,font_bank.SIZE-font_bank.OFFSET)!=font[font_bank.OFFSET:]:
        raise ValueError('Stale display labels. Boot the current image.')


def run(label,steps,save,apply):
    if not re.fullmatch('[a-zA-Z0-9_]+',label):
        raise ValueError(label)
    name='v'+build.VERSION.replace('.','')+'_'+label
    steps=list(parse(steps))
    print("Input and pad polls",steps,"then",("save" if save else "shot"),name)
    if not apply:return
    client=debug.Pine()
    if client.read(debug.PAD,4)!=struct.pack('<I',0x3c08001a):
        raise ValueError('Debug controller missing')
    # CRC can be the same across different script builds. Reject stale
    # directories, especially the old temporary narration proof state.
    with build.OUTPUT.open('rb') as f:
        files=gpo.archive(f)
        check_display_bank(client.read,f,files)
        import edit_names
        edit_names.check_loaded(client.read,f,files)
        import daily_overlay as daily
        daily.check_loaded(client.read,daily.read(build.OUTPUT),required=False)
        # Combat messages and the staff roll changed without an ELF CRC change.
        start=files[3182].toc
        size=files[3258].toc+20-start
        if client.read(0x15ed600+start,size)!=gpo.readat(f,gpo.TABLE+start,size):
            raise ValueError('Stale battle directory. Boot the current image.')
        for member in (13317,11729,11748,11789,11803,11864,11865,11866,11845,11773,11807,11812,11859,11841,11797,11819,11836,11837,11839,11751,11752,11760,11761,11762,11763,11770,11792,11808,11809,11810,11818,
                       11828,11833,11846,11860,11862,11863,11867,11868,11878,11880,11881,11882,11903,11904,11906):
            pos=files[member].toc
            if client.read(0x15ed600+pos,20)!=gpo.readat(f,gpo.TABLE+pos,20):
                raise ValueError('Boot the current image before walking')
    def wait(n):
        tick=struct.unpack('<I',client.read(debug.TICK,4))[0]
        client.wait_tick(tick+n,90)
    for step in steps:
        if isinstance(step,int):
            wait(step)
        else:
            client.press(step)
            wait(7)
    time.sleep(.1)
    client.capture(name,save)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('label')
    p.add_argument('steps',nargs='*',help='Button names or additional pad polls to wait')
    p.add_argument('--save',action='store_true',help='Keep a named state too')
    p.add_argument('--apply',action='store_true')
    args=p.parse_args()
    run(args.label,args.steps,args.save,args.apply)
