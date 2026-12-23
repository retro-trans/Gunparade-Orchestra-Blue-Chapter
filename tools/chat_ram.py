"""Read-only check of the current debug build's topic tables in EE memory."""
import argparse
from pathlib import Path
import build
import cs_chat
import debug
import display
import font_bank
from gpo import MAIN,DATA,TABLE,archive,original,readat,unpack
from vwf import BASE


def verify(read):
    with build.OUTPUT.open('rb') as iso, original().open('rb') as source:
        files=archive(iso)
        for i in (font_bank.FONT,*map(int,cs_chat.MEMBERS),11760,11751,11860,11862,11863,11882,
                  11880,11881,11828,11808,11809,11810,11867,11868,11818,11792,11748,11789,11803,11864,11865,11866,11845,11773,11768,11858,11807,11812,11859,11841,11797,11819,11836,11837,11839,11906):
            p=files[i].toc
            assert read(0x15ed600+p,20)==readat(iso,TABLE+p,20),('Stale directory',i)
        elf=readat(iso,*MAIN['SCPS_151.10'])
        for addr in (0x1e6af0,0x213d4c,0x388200,0x388280):
            assert read(addr,8)==elf[addr-BASE:addr-BASE+8],hex(addr)
        table=read(display.TABLE,0x388200-display.TABLE)
        assert table==elf[display.TABLE-BASE:0x388200-BASE]
        x=files[font_bank.FONT]
        font=unpack(readat(iso,DATA+x.offset,x.stored),x)
        resident=read(font_bank.TABLE,font_bank.SIZE-font_bank.OFFSET)
        assert resident==font[font_bank.OFFSET:],'Large font bank differs'
        labels=font_bank.read_labels(font)
        p=0
        while table[p]:
            n,m=table[p:p+2]
            p+=2
            key=table[p:p+n]
            assert key not in labels and table[p+n+m]==0
            labels[key]=table[p+n:p+n+m]
            p+=n+m+1
        import cs_actions
        script=files[11906]
        cs_actions.check_sunday(unpack(readat(iso,DATA+script.offset,script.stored),script),labels)
        import cs_jealousy
        cs_jealousy.check(source,archive(source),labels)
        import cs_together
        cs_together.check(source,archive(source),labels)
        x=archive(source)[11906]
        cs_chat.check(unpack(readat(source,DATA+x.offset,x.stored),x),build.translations(),labels)
        print('Matched',len(labels),'labels and four hook sites to',build.OUTPUT.name)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions required')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state',type=Path,help='Read a local .p2s instead of live PINE')
    args=parser.parse_args()
    if args.state:
        ram=debug.ram(args.state)
        verify(lambda p,n:ram[p:p+n])
    else:
        verify(debug.Pine().read)
