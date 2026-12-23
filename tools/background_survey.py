"""Read-only GPO-BUFF background survey. Local sheets stay under work/source."""

import argparse
import struct
import numpy as np
from PIL import Image, ImageDraw
from gpo import SRC, DATA, archive, original, readat, unpack


def decode(b):
    assert b[:8] == b'GPO-BUFF'
    w,h,n=struct.unpack_from('<HHI',b,8)
    # MOON27A/H report 480 lines but only store seven rows of tiles.
    if (w,h,n)==(640,480,70):h=448
    assert w%64==h%64==0 and w*h==4096*n and len(b)==64+n*5120
    blocks=np.frombuffer(b,dtype=np.uint8,offset=64).reshape(n,5120)
    pixels=blocks[:,:4096]
    palette=blocks[:,4096:].reshape(n,256,4)
    idx=(pixels&231)|((pixels&8)<<1)|((pixels&16)>>1)
    rgb=palette[np.arange(n)[:,None],idx,:3]
    raster=rgb.reshape(h//64,w//64,64,64,3).transpose(0,2,1,3,4).reshape(h,w,3)
    return Image.fromarray(raster)


def survey(ids):
    with original().open('rb') as disc:
        rows=[]
        files=archive(disc)
        for i,x in enumerate(files):
            if ids and i not in ids:continue
            if not x.name.endswith('.BUFF'):continue
            b=unpack(readat(disc,DATA+x.offset,x.stored),x)
            if b.startswith(b'UFF File'):
                # Four cinematic UFF wrappers mirror the following GPO-BUFF.
                other=files[i+1]
                assert x.name==other.name and len(b)==363732
                dup=unpack(readat(disc,DATA+other.offset,other.stored),other)
                assert dup[:8]==b'GPO-BUFF' and len(dup)==358464
                for j in range(70):
                    first=2568+j*5160
                    tile=b[first:first+4096]+b[first+4100:first+5124]
                    assert tile==dup[64+j*5120:64+(j+1)*5120]
                print('Verified identical UFF tiles',i,i+1)
                if not ids:continue
                b=dup
            pic=decode(b)
            if ids:
                pic.save(SRC/('background-%d.png'%i))
                continue
            pic.thumbnail((180,120))
            rows.append((i,pic))
        for offset in range(0,len(rows),36):
            sheet=Image.new('RGB',(1080,810),'#262626')
            draw=ImageDraw.Draw(sheet)
            for j,(i,pic) in enumerate(rows[offset:offset+36]):
                x,y=j%6*180,j//6*135
                draw.text((x,y),str(i))
                sheet.paste(pic,(x,y+14))
            sheet.save(SRC/('background-sheet-%d.png'%offset))
        if rows:print(len(rows),'backgrounds')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ids',type=int,nargs='*')
    survey(p.parse_args().ids)

