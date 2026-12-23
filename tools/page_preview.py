"""Use the cached first narration window for a temporary typesetting proof."""
import argparse
import hashlib
import re
import struct
import time
import zipfile
import hint_display
import font_bank
import cinema
import school
import gt
import cs_parallel
import cs_actions
import cs_chat
from debug import Pine, STATES
from build import translations, VERSION, OUTPUT, display, vwf, ERRANDS, HINT_SCENES, SUPPLIES, WAR_ITEMS
from gpo import MAIN, DATA, readat, archive, unpack
from check import moon_variants, TIME_LIMITS

SOURCE = STATES/'20261215_211408_722139_v014_full_dedication.p2s'
EE_SHA = 'ea100a072220765ee3f72593cb42aebf39ae5506da87f21b58d561714835bc06'
BUFFER, SIZE, LENGTH = 0x1b6d390,733,0x1b55424

def content(ids, roster):
    targets=translations()
    lines=[]
    for key in ids:
        if key.startswith('ee:'):
            import postwar
            data=postwar.read(OUTPUT)
            pos=int(key[3:],16)
            import hangar
            import support_cast
            if key in hangar.INDIRECT or key in support_cast.KEYS:
                jp=postwar.string(data,pos)
                assert hangar.lookup(OUTPUT)[jp]==targets[key].encode('ascii')
            elif 'ee:2c1740'<=key<='ee:2c5598':
                import equipment_catalog as catalog
                assert catalog.sample(data,key)==targets[key]
            elif 'ee:2b10f8'<=key<='ee:2bd2d8':
                import combat_ui
                assert combat_ui.sample(data,key)==targets[key]
            else:
                if pos in postwar.DEST:
                    site,pos=postwar.DEST[pos]
                    assert data[site:site+4]==postwar.instruction(pos)
                import option_layout
                value=option_layout.padded(targets[key]) if key in option_layout.LABELS else targets[key]
                assert postwar.string(data,pos)==value.encode('932')
            line=targets[key].rstrip('\n')
            if key=='ee:2a8960':
                line=line%(25,4,123)
            if key=='ee:2a7090':
                line=line%('Masatoshi Fukazawa',12)
        elif key.startswith('free:'):
            import daily_overlay as daily
            data=daily.read(OUTPUT)
            pos=int(key[5:],16)
            if daily.START<=pos<daily.END:
                from gpo import original
                field=next(p for p,k in daily.references(daily.read(original())) if k==pos)
                pos=dict(daily.references(data))[field]
            elif 0xcc7e0<=pos<=0xcc9d0:
                import campus_map
                from gpo import original
                fields=campus_map.fields(daily.read(original()))
                field=next(p for p,_,q in fields if q==pos)
                pos=next(q for p,_,q in campus_map.fields(data) if p==field)
            assert data.startswith(targets[key].encode('ascii')+b'\0',pos)
            line=targets[key]
        elif key.startswith('btl:'):
            import battle_overlay
            data=battle_overlay.read(OUTPUT)
            pos=int(key[4:],16)
            assert data.startswith(targets[key].encode('ascii')+b'\0',pos)
            line=(battle_overlay.sample(data,key) if battle_overlay.START<=pos<battle_overlay.END else targets[key])
        elif '03182'<=key[:5]<='03258':
            import battle_text
            line=battle_text.sample(targets[key].split('▽',1)[0]).replace(r'\n','\n')
        elif key=='12572:006030':
            line=list(moon_variants(targets))[roster-1]
        else:
            line=targets[key].strip('<>▽▼')
            member=key.split(':')[0]
            if member in ('11906','11929'):
                line=line.replace(r'\n','\n')
            if key in ('11906:05a407','11906:05d05e'):
                import lunch_roster
                with OUTPUT.open('rb') as iso:
                    line=lunch_roster.outing_iso(iso,78 if key=='11906:05a407' else 79).replace(r'\n','\n')
            if key in ('11906:052ce7','11906:052dd7'):
                import lunch_roster
                with OUTPUT.open('rb') as iso:
                    guests=lunch_roster.verify(iso)
                line=guests.replace(r'\n','\n')+'\n'+line
            if key=='11858:0000af':
                import cs_tv
                line=line.replace('%130A',targets[cs_tv.PROGRAM_KEYS[roster-1]])
            if member in cs_chat.MEMBERS:
                line=cs_chat.sample(key,hint_display.typeset(key,line).replace('%037B','Masatoshi Fukazawa'))
            if member in cs_actions.MEMBERS:
                line=cs_actions.sample(key,hint_display.typeset(key,line))
            if member in cs_parallel.MEMBERS:
                line=hint_display.typeset(key,line)
                if key in ('11740:000413','12096:0003ff','11740:000ea4','12096:000e90'):
                    line=line.replace('%066B','Masatoshi Fukazawa')
                if key in ('11821:0003ec','12100:0003d8'):
                    line=line.replace('%188B','Masatoshi Fukazawa')
                if key in ('11821:001c3f','12101:0000d9'):
                    line=line.replace('%094D','Masatoshi Fukazawa')
                if key in ('11822:0005d7','11823:0004e5'):
                    line=line.replace('%189B','Masatoshi Fukazawa').replace('%190B','Masatoshi Fukazawa')
                if key=='11822:0029dd' and roster==1:
                    line=line.replace('%094A',targets['11906:041dbf'])
                if key=='11822:0029c5' and roster!=1:
                    line=line.replace('%094D','Masatoshi Fukazawa')
                line=cs_parallel.sample(key,line,targets)
            if member in gt.SAMPLES:
                line=gt.role_sample(line,member)
            if key in ('12137:0059bc','12137:0059f6','12137:005a32',
                       '12137:005a6c','12137:005aac','12137:005ad7'):
                line+=targets['12137:005aff']
            if key in ('12011:000239','12012:000233'):
                # Generic actor. Stress the same 20-character expansion used in check.py.
                line=line.replace('%A','W'*20)
            if member.isdigit() and int(member) in school.DIALOGUE:
                line=school.sample(key,line)
            if key=='13167:001df5':
                line=school.roster()
            if member.isdigit() and int(member) in cinema.MOVIES:
                line=cinema.sample(cinema.wrap(line)).replace(r'\n','\n')
                if member=='13380':
                    line=line.replace('A Genju to Defeat',targets['13200:000248'])
            if '13179'<=member<='13199':
                line=hint_display.sample(hint_display.typeset(key,line))
            elif key in hint_display.BREAKS and member not in cs_parallel.MEMBERS | cs_actions.MEMBERS and member not in cs_chat.MEMBERS:
                line=hint_display.typeset(key,line)
                for letter,name in zip('CDEF',('Nozomi Higashihara','Masatoshi Fukazawa',
                                               'Yasumitsu Wakamiya','Takayuki Setoguchi')):
                    line=line.replace('%001'+letter,name)
            if member.isdigit() and int(member) in WAR_ITEMS:
                line=line.replace('%001A',targets[WAR_ITEMS[int(member)]])
            if '11525'<=member<='11728':
                line=line.replace('%023A','Higashihara').replace('%023B','Shimashima')
                line=line.replace('%042A','Scipio' if key=='11538:000710' else 'Penguin')
                if member in ('11560','11562','11564','11566','11726'):
                    line=line.replace('%001B','Aburakawa')
            if member in ('11102','11110','11120'):
                line=line.replace('%001A',targets['13200:000408'])
            elif member=='11106':
                line=line.replace('%001C',targets['13200:000408'])
            elif member=='11114':
                line=line.replace('%001B','Hangar Entrance').replace('%001T','180')
            elif member=='11155' and key in ('11155:006105','11155:006822'):
                # The two widest distinct CALLNAME entries and surname samples.
                pair={1:('Higashihara','Shimashima'),
                      2:('younger Makihara','Higashihara-san'),
                      3:('Masatoshi Fukazawa','Yasumitsu Wakamiya'),
                      4:('Higashihara','Shimashima')}[roster]
                line=line.replace('%001D',pair[0]).replace('%001A',pair[1]).replace('%001C',pair[1])
            if key in ('11163:001846','11163:001a6e'):
                line=line.replace('%001B','Yasumitsu Wakamiya').replace('%001C','Masatoshi Fukazawa')
            if key=='12572:00aed2':
                line=line.replace('%001B',targets['ee:296500'])
            if member in ('11168','11171','11193') and key in hint_display.BREAKS:
                line=line.replace('%348A','Penguin' if key.endswith(('0d42','0768')) else 'Scipio the Cat')
                line=line.replace('%348B','Masatoshi Fukazawa').replace('%348C','Nozomi Higashihara')
            if member in TIME_LIMITS:
                line=line.replace('%001T',str(TIME_LIMITS[member]))
            if member.isdigit() and int(member)-1 in HINT_SCENES:
                line=line.replace('%001C',targets['13200:000408'])
            if member.isdigit() and int(member) in SUPPLIES:
                line=line.replace('%001I' if member=='11406' else '%001D',targets[SUPPLIES[int(member)]])
            if member in ('11199','11202'):
                line=line.replace('%001D','Minegishi')
            if '11225'<=member<='11236':
                line=line.replace('%001I','Cheap Ring').replace('%050A','Scipio').replace('%085A','Penguin')
            if member in ('11242','11244'):
                line=line.replace('%001I','Four-Leaf Clover').replace('%001P','behind the school' if member=='11242' else 'at the school gate')
            if member=='11254':
                line=line.replace('%001E','Shibamura')
            if '11328'<=member<='11340':
                idx=(int(member)-11328)//3
                line=line.replace('%001I',targets[ERRANDS['SC3_5Q'+'ABCDE'[idx]+'.BIN']])
            if member=='11316':
                line=line.replace('%090A','Scipio').replace('%090B','Higashihara')
            if key in ('11384:000599','11384:0005cb'):
                line=line.replace('%001B','Scipio' if key.endswith('599') else 'Penguin')
            if '11196'<=member<='11216':
                line=line.replace('%001E','Higashihara').replace('%001F','Shibamura')
                line=line.replace('%001I','Spiked Bracelet').replace('%090A','Scipio').replace('%090B','Higashihara')
            line=line.replace('%348A','Scipio').replace('%348B','Higashihara').replace('%348C','Higashihara')
            line=line.replace('%001A','Yokoyama').replace('%001B','Higashihara').replace('%001C','Shinoyama').replace('%001D','Hikomuro')
            if key.startswith('12259:'):
                line=line.replace('%001E','Higashihara')
        for part in line.split('\n'):
            check=part.replace(r'\n','') if key in hint_display.BREAKS or key[:5] in cs_chat.MEMBERS or key[:5] in hint_display.AUTO_WRAP_MEMBERS | {'11864','11866'} else part
            if re.search(r'[\x00-\x1f%<>|\\]',check):raise ValueError(key)
            lines.append(part)
    return lines

def render(ids, roster, apply, wait):
    lines=content(ids,roster)
    if not 1<=sum(1+s.count(r'\n') for s in lines)<=3:raise ValueError('One to three lines per window')
    print('Narration proof',ascii(lines))
    page=('\n'.join(lines)+'▽\nEnd of preview.\n').encode('932')
    if len(page)>SIZE:raise ValueError('Page too big')
    with zipfile.ZipFile(SOURCE) as z:
        b=bytearray(z.read('eeMemory.bin'))
        if hashlib.sha256(b).hexdigest()!=EE_SHA:raise ValueError('Unexpected anchor')
        assert struct.unpack_from('<II',b,LENGTH)==(SIZE,BUFFER)
        assert b[BUFFER:BUFFER+SIZE].startswith(b'The walk to school') and b[BUFFER+SIZE]==0
        # Carry matched sheets, decoder and both label tables into the proof.
        with OUTPUT.open('rb') as iso:
            elf=readat(iso,*MAIN['SCPS_151.10'])
            files=archive(iso)
            for i in (10851,10852):
                old,_=vwf.font(i,straight_quotes=False)
                pos=b.index(old)
                assert b.count(old)==1
                x=files[i]
                sheet=unpack(readat(iso,DATA+x.offset,x.stored),x)
                assert sheet==vwf.font(i)[0] and len(sheet)==len(old)
                b[pos:pos+len(sheet)]=sheet
            x=files[font_bank.FONT]
            pos=font_bank.ADDRESS
            stock=bytes(b[pos:pos+font_bank.SIZE])
            large=unpack(readat(iso,DATA+x.offset,x.stored),x)
            assert large[:font_bank.OFFSET]==font_bank.optimized(stock)
            assert font_bank.read_labels(large)
            b[pos:pos+len(large)]=large
            font_bank.decoder(memoryview(b)[vwf.BASE:])
            p=0x1a58f0
            assert b[p:p+0x310]==elf[p-vwf.BASE:p-vwf.BASE+0x310]
        code,start,end=display.CODE,display.TABLE,display.END
        # Only the table miss branch changed in the original UI loop.
        assert struct.unpack_from('<I',b,code+48)[0]==0x11400013
        b[code+48:code+52]=elf[code+48-vwf.BASE:code+52-vwf.BASE]
        assert b[code:start]==elf[code-vwf.BASE:start-vwf.BASE]
        b[start:end]=elf[start-vwf.BASE:end-vwf.BASE]
        import kerning, dedication
        for p,n in [(vwf.METRICS,128),(dedication.SITE,4),
                    (dedication.X,184),(dedication.CODE,dedication.Y+9-dedication.CODE),
                    *kerning.RANGES]:
            b[p:p+n]=elf[p-vwf.BASE:p-vwf.BASE+n]
        b[BUFFER:BUFFER+SIZE]=page.ljust(SIZE,b'\0')
        struct.pack_into('<I',b,LENGTH,len(page))
        label='v'+VERSION.replace('.','')+'_kurano_proof_'+ids[0].replace(':','_')+'_'+EE_SHA[:8]+'_'+hashlib.sha256(page).hexdigest()[:10]
        target=STATES/(label+'.p2s')
        print('Temporary page',len(page),'bytes',target.name)
        if not apply:return
        client=Pine()
        if not target.exists():
            with zipfile.ZipFile(target,'x') as out:
                for name in z.namelist():
                    out.writestr(name,b if name=='eeMemory.bin' else z.read(name))
        else:
            with zipfile.ZipFile(target) as old:assert old.read('eeMemory.bin')==b
    client.restore(target.stem,True)
    for _ in range(100):
        time.sleep(.1)
        if client.read(BUFFER,len(page))==page:break
    else:raise RuntimeError('State load timed out')
    time.sleep(.5)
    client.press('circle')
    stop=time.monotonic()+wait
    while time.monotonic()<stop:
        time.sleep(.3)
        widget,caller=struct.unpack('<II',client.read(0x1a50f0,8))
        # Original symbols and dialogue ellipses use the fullwidth call.
        valid_caller=caller==0x23e748 or (lines[-1].endswith(('♪','★','…')) and caller==0x23e910)
        if not valid_caller or not 0x100000<=widget<0x1fffe00:continue
        offset=struct.unpack('<I',client.read(widget+0xb8,4))[0]
        if len(page)-16<=offset<=len(page)-14:
            time.sleep(.7)
            break
    else:raise TimeoutError('Page did not finish. Check the anchor and typewriter trace.')
    client.capture(label,False)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ids',nargs='+')
    p.add_argument('--roster',type=int,choices=range(1,5),default=4)
    p.add_argument('--wait',type=float,default=25)
    p.add_argument('--apply',action='store_true')
    a=p.parse_args()
    render(a.ids,a.roster,a.apply,a.wait)
