"""Test tutorial and event backgrounds at the first set_bg call in a disposable state."""
import argparse
import hashlib
import re
import struct
import time
import zipfile
from build import OUTPUT, VERSION, TABLE, DATA, readat, archive, unpack
from debug import Pine, STATES
from gpo import load, WORK, TR
import hint_display

def first_page(member):
    index=load(WORK/'ui'/('combat-guide.json' if member<=300 else 'school-training.json'))
    guide,=[v for v in index['images'].values() if v['id']==member]
    lesson=guide['lessons'][0]
    en=load(TR/('cs154_combat.en.json' if member<=300 else 'cs_social_10.en.json'))
    ids=list(en)
    lines=[]
    for key in ids[ids.index(lesson['first']):ids.index(lesson['last'])+1]:
        line=hint_display.typeset(key,en[key])
        lines.append(line.strip('<>▽▼'))
        if '▽' in line:break
    assert lines and 1<=sum(1+line.count(r'\n') for line in lines)<=3
    assert all(not re.search(r'[<>%|]',line) for line in lines)
    print(lesson['first'],key,ascii(lines))
    return ('\n'.join(lines)+'▽\nEnd of preview.\n').encode('932')


SCENES={76:b'2c41a.buff',96:b'3c27a.buff',101:b'3c35a.buff',
        116:b'event3/c_c06',187:b'memory3/s_15b'}

BASE=0x15ed600
NAME=b'moon/moon01\0'

def preview(stem,member,apply):
    if not __debug__:raise RuntimeError('Assertions required')
    ver='v'+VERSION.replace('.','')
    assert re.fullmatch(r'[0-9]{8}_[0-9]{6}_[0-9]{6}_'+ver+'_dedication',stem)
    with zipfile.ZipFile(STATES/(stem+'.p2s')) as state,OUTPUT.open('rb') as iso:
        d=bytearray(state.read('eeMemory.bin'))
        # Guard the anchor against an early press during the dedication.
        if VERSION=='0.1.120':
            assert hashlib.sha256(d).hexdigest()=='fab724f8df9279c7e8fb02f4a7407a5ab9eec73c0599c31d47d21f668fc11d15'
        directory=readat(iso,TABLE,557872)
        assert d[BASE:BASE+len(directory)]==directory,'Directory mismatch'
        files=archive(iso)
        x=files[member]
        scene=member in SCENES
        old=files[198 if scene else 58]
        texture=unpack(readat(iso,DATA+x.offset,x.stored),x)
        if scene:
            assert old.name=='MOON01.BUFF' and x.name.endswith('.BUFF')
            assert old.length==x.length==358464 and old.blocks==x.blocks==6
            assert texture[:16]==struct.pack('<8sHHI',b'GPO-BUFF',640,448,70)
        else:
            assert old.name=='1C28A.TM2' and re.fullmatch(r'TU_(BATTLE|GAKUEN|KUNREN)_\d{3}\.TM2',x.name)
            assert old.length==x.length==308176 and old.blocks==x.blocks==5
            assert texture[:64]==unpack(readat(iso,DATA+old.offset,old.stored),old)[:64]
        matches=[m.start() for m in re.finditer(NAME,d)]
        # The heap can place the mutable copy before or after the parse tree.
        assert len(matches) in (2,3) and all(p%16==0 and 0x1600000<p<0x1c00000 for p in matches)
        tree,=[p for p in matches if struct.unpack_from('<I',d,p-16)[0]==p]
        assert 0x1b00000<tree<0x1c00000 and struct.unpack_from('<I',d,tree-4)[0]==0x11
        # A stale string may still occupy the next command slot. Follow
        # the first background argument in this dedication's command list.
        slots=[]
        for match in re.finditer(struct.pack('<III',0x11,3,1),d):
            slot=match.end()
            if not 0x1700000<slot<0x1800000:continue
            if struct.unpack_from('<III',d,slot+40)!=(0x35,3,0):continue
            obj=struct.unpack_from('<I',d,slot)[0]
            if 0x1600000<obj<0x1c00000 and struct.unpack_from('<I',d,obj+8)[0] in matches:
                slots.append(slot)
        slot,=slots
        assert struct.unpack_from('<III',d,slot-12)==(0x11,3,1)
        assert struct.unpack_from('<III',d,slot+40)==(0x35,3,0)
        obj=struct.unpack_from('<I',d,slot)[0]
        assert 0x1600000<obj<0x1c00000 and obj%16==0
        p=struct.unpack_from('<I',d,obj+8)[0]
        assert p in matches and p!=tree
        assert struct.unpack_from('<I',d,p-4)[0] in (0x20,0x21)
        # Pointer values also occur in the command list and stale heap data.
        # Only the string object has both the matching length and allocation.
        ref,=[m.start() for m in re.finditer(re.escape(struct.pack('<I',p)),d)
              if struct.unpack_from('<II',d,m.start()-8)==(0x21,len(NAME)-1)]
        assert ref==obj+8 and struct.unpack_from('<II',d,ref-8)==(0x21,len(NAME)-1)
        print('Background command',hex(slot),'descriptor',hex(obj),'path',hex(p))
        name=SCENES[member] if scene else b'tutorial/'+x.name.lower().encode()
        assert len(name)+1<=28
        struct.pack_into('<I',d,ref-4,len(name))
        d[p:p+len(name)+1]=name+b'\0'
        page='  ▽\nEnd of preview.\n'.encode('932') if scene else first_page(member)
        buf,=[m.start() for m in re.finditer(b'The walk to school always felt so empty.\\n',d)]
        length=d.index(0,buf)-buf
        assert length==733 and len(page)<length
        print('Narration',hex(buf),'bytes',length)
        # The command list may retain another copy of the pointer. Select
        # the sole string object with the observed allocation and byte count.
        pointer,=[m.start() for m in re.finditer(re.escape(struct.pack('<I',buf)),d)
                  if m.start()>=8 and struct.unpack_from('<II',d,m.start()-8)==(0x5c1,length)]
        assert struct.unpack_from('<I',d,pointer-4)[0]==length
        struct.pack_into('<I',d,pointer-4,len(page))
        d[buf:buf+length]=page.ljust(length,b'\0')
        label=ver+('_scene_' if scene else '_lesson_')+str(member)
        target=STATES/(label+'_'+hashlib.sha256(d).hexdigest()[:12]+'.p2s')
        print(NAME,'->',x.name,'in temporary RAM',list(map(hex,matches)),target.name)
        print('Do not continue gameplay or save to a memory card from this proof.')
        if not apply:return
        client=Pine()
        if not target.exists():
            with zipfile.ZipFile(target,'x') as out:
                for entry in state.namelist():
                    out.writestr(entry,d if entry=='eeMemory.bin' else state.read(entry))
        else:
            with zipfile.ZipFile(target) as z:assert z.read('eeMemory.bin')==d
    client.restore(target.stem,True)
    for _ in range(150):
        time.sleep(.1)
        if client.read(p,len(name))==name:break
    else:raise TimeoutError('State load timed out')
    time.sleep(.7)
    client.press('circle')
    for _ in range(130):
        time.sleep(.25)
        widget,caller=struct.unpack('<II',client.read(0x1a50f0,8))
        if caller!=0x23e748 or not 0x100000<=widget<0x1fffe00:continue
        offset=struct.unpack('<I',client.read(widget+0xb8,4))[0]
        if len(page)-16<=offset<=len(page)-14:break
    else:raise TimeoutError('Page did not finish')
    time.sleep(.7)
    if scene:
        assert client.read(0x8d9700,len(texture))==texture,'Background differs from ISO'
        print('All 70 background tiles and palettes matched the ISO')
        client.capture(label,False)
        return
    # Compare one row per TIM2 tile with the bytes read from the built ISO.
    offset=16
    for i in range(20):
        first=offset+struct.unpack_from('<H',texture,offset+12)[0]+128*32
        assert client.read(0x1572800+first,128)==texture[first:first+128],i
        offset+=struct.unpack_from('<I',texture,offset)[0]
    assert offset==len(texture)
    print('20 tile samples matched the ISO')
    client.capture(label,False)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stem')
    p.add_argument('member',type=int,choices=list(SCENES)+list(range(248,349)))
    p.add_argument('--apply',action='store_true')
    args=p.parse_args()
    preview(args.stem,args.member,args.apply)
