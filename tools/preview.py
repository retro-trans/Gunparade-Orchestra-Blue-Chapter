"""Preview one English line on the cast selection screen using a temporary display entry."""
from debug import Pine, MASK, PAD, struct, time, argparse
from display import CODE,TABLE,END
from build import translations,WORK,load,VERSION
import font_bank
from vwf import jump
TRACE_DATA=0x1a50e8

def trace(client):
    mask,tick,pad,ra=struct.unpack('<4I',client.read(MASK,16))
    glyph,font,widget,caller=struct.unpack('<4I',client.read(TRACE_DATA,16))
    print('tick',tick,'mask',hex(mask),'pad',hex(pad),'glyph',hex(glyph),'font',font,'return',hex(ra))
    if 0x100000<=widget<0x1fffe00 and caller in (0x1b5820,0x1b5890,0x1b5b04,0x1b5c68,0x23e42c,0x23e478,0x23e748,0x23e910):
        data=client.read(widget,0xd0)
        print('widget',hex(widget),'return',hex(caller),'text offset, column, line, page line',struct.unpack_from('<4I',data,0xb8))

def preview(client,line,apply):
    width=load(WORK/'ui/widths.json')['24']
    if not line.isascii() or not line.isprintable() or '%' in line or '\\' in line:raise ValueError('Use plain ASCII')
    pixels=sum(width[ord(c)-32] for c in line)
    if not (0<pixels<=520):raise ValueError(f'{pixels}px exceeds the 520px cast preview area')
    if client.read(0x213d4c,4)!=struct.pack('<I',jump(CODE)):raise RuntimeError('Wrong build')
    data=client.read(TABLE,END-TABLE)
    i=0
    while data[i]:i+=3+data[i]+data[i+1]
    payload=bytes([15,len(line)])+b'Choose the Cast'+line.encode('ascii')+b'\0\0'
    addr=TABLE+i
    assert addr+len(payload)<=0x388200 and not any(data[i:i+len(payload)])
    print('Preview',line,pixels,'px at',hex(addr))
    if not apply:return
    def write(offset,buf):
        assert offset>=0 and offset+len(buf)<=len(payload)
        client.command(b''.join(struct.pack('<BIB',4,addr+offset+j,b) for j,b in enumerate(buf)))
    # Publish one length byte last. Never overwrite running code or active text.
    write(1,payload[1:])
    try:
        write(0,payload[:1])
        client.press('circle')
        time.sleep(1.2)
        client.capture('cast_preview',False)
        client.press('cross')
    finally:
        write(0,b'\0')
        time.sleep(.4)
        write(1,bytes(len(payload)-1))

def item(client,number,apply):
    # At story selection only. Feed an actual Shift-JIS inventory key to
    # the title layout, without inserting its English equivalent anywhere.
    p=0x3966a0
    original=b'Choose the Cast\0'
    assert 0<=number<489 and client.read(p,16)==original
    row=load(WORK/'glossary/items.json')[number]
    key=row['jp'].encode('932')
    if len(key)>=16:raise ValueError('Choose a shorter key for this 16-byte test slot')
    table=client.read(font_bank.TABLE,font_bank.SIZE-font_bank.OFFSET)
    assert font_bank.read_labels(bytes(font_bank.OFFSET)+table)[key]==row['en'].encode('ascii')
    print('Temporary cast heading',hex(p),key.hex(),'expect',row['en'])
    if not apply:return
    def write(data):
        client.command(b''.join(struct.pack('<BIB',4,p+j,v) for j,v in enumerate(data)))
        assert client.read(p,16)==data
    try:
        write(key.ljust(16,b'\0'))
        client.press('circle')
        time.sleep(2)
        client.capture('v'+VERSION.replace('.','')+'_cast_item_'+str(number),False)
        client.press('cross')
        time.sleep(1)
    finally:
        write(original)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['trace','cast','item'])
    p.add_argument('text',nargs='?')
    p.add_argument('--apply',action='store_true')
    a=p.parse_args()
    client=Pine()
    if a.action=='trace':trace(client)
    elif a.action=='item':item(client,int(a.text),a.apply)
    else:preview(client,translations().get(a.text,a.text),a.apply)

