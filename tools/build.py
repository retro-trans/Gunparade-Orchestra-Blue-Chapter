"""Build a local SCPS-15110 image from an original and vetted row IDs."""
from gpo import *
import display,corpus,vwf,shutil,re,collections,subprocess
from dataclasses import replace
import hint_display as hint_args
import cinema
import school
import homeroom
import gt
import cs_bytecode
import cs_menus
import font_bank
import item_text
VERSION='0.8.0'
OUTPUT=WORK/'output'/('Ao-'+VERSION+'.iso')
QUEST_SCENES={11101:'SC3_3QA.BIN',11105:'SC3_3QC.BIN',11109:'SC3_3QJ.BIN',11119:'SC3_3QN.BIN'}
SCENE_SCRIPTS={'SC3_1B.BIN','SC2_1AA.BIN','SC2_1F.BIN','SC2_1O.BIN','SC3_3QG.BIN',*QUEST_SCENES.values()}
SCENE_SCRIPTS.update('SC3_5A'+suffix+'.BIN' for suffix in 'ABCD')
for group, letters in [('3Q','BKLM'),('5C','ABDE'),('5D','ABCDEFG'),('5E','ABC'),('5F','ABCDE')]:
    SCENE_SCRIPTS.update('SC3_'+group+suffix+'.BIN' for suffix in letters)
TOKEN=re.compile(r'\\n|\n|%QUES|%[0-9]{3}[A-Za-z]|%[0-7]|%[AMs]|[<>▽▼|【】]')
SCENE_SCRIPTS.update(('SC3_3R.BIN','SC3_6D.BIN'))
SCENE_SCRIPTS.update('SC2_4'+suffix+'.BIN' for suffix in (
    'AA AB AC AD AF BA BD BE CB CC CD EA EB ED FA FB FC FE FF GC GD GE '
    'HA HB HC HD HE HF LD QA QB QC QD RA RC').split())
WAR_ITEMS={11690:'11929:000c7f',11692:'11929:00c333',11694:'11929:00c051',11696:'11929:001a41'}
SCENE_SCRIPTS.update('SC3_5'+suffix+'.BIN' for suffix in ('GA','GB','H','HA','HB','HC','HD'))
SCENE_SCRIPTS.update('SC3_5'+suffix+'.BIN' for suffix in 'IBA IBB IC IDA JA JB JC JD JE JF KA KB MA MB MC'.split())
SCENE_SCRIPTS.update('SC3_5'+suffix+'.BIN' for suffix in 'NA NB NC ND NE NF NG NH OA OB OC OD OE PA PB QA QB QC QD QE RA RB'.split())
SCENE_SCRIPTS.update('SC3_5U'+suffix+'.BIN' for suffix in 'B C D E G GA'.split())
HINT_SCENES={i:'SC3_5Y'+s+'.BIN' for i,s in zip(
    [11414,11416,11418,11420,11428,11431,11433,11435,11437,11439,11441,11443,11454,11456],
    'A B C D RA RBA RBB RBC RC RD RE RF X Y'.split())}
assert len(HINT_SCENES)==14
SCENE_SCRIPTS.update(HINT_SCENES.values())
SCENE_SCRIPTS.update('SC3_'+s+'.BIN' for s in '5WC 5XA 5XC 5YF 5YUA 5YUB 5YUC 5YUD 6E 6FA 6HA'.split())
SUPPLIES={11406:'11929:004e11',11417:'11929:007b7a',11419:'11929:000601',
          11432:'11929:007b7a',11434:'11929:000601',11436:'11929:00a165',11457:'11929:000354'}
def translations():
    merged={}
    paths={p.name.replace('.en.json','.json') for p in TR.glob('*.json')}
    for name in sorted(paths):
        p=TR/name
        if not p.exists():p=p.with_suffix('.en.json')
        changes=load(p)
        if changes.keys() & merged.keys():raise ValueError(p)
        merged.update(changes)
    return merged
def help_wrap(en,width=248):
    # STATUS.DBX uses the small font. Raw runs ignore the right panel edge.
    widths=load(WORK/'ui/widths.json')['18']
    def measure(s):return sum(widths[ord(c)-32] for c in s)
    lines=[]
    for paragraph in en.split('\\n'):
        line=''
        for word in paragraph.split(' '):
            candidate=(line+' '+word).lstrip()
            if measure(candidate)>width:
                assert line and measure(word)<=width
                lines.append(line)
                line=word
            else:line=candidate
        lines.append(line)
    result='\\n'.join(lines)
    assert result.replace('\\n',' ')==en.replace('\\n',' ') and len(lines)<=9
    return result

def quest_terms(data,changes):
    # The first field is also a dynamic goto label. Never modify QUEST.AQA.
    result={}
    for m in re.finditer(rb'(?m)^[ \t]*qu[0-9]+[ \t]+"([^"]+)"',data):
        k=f'13200:{m.start(1):06x}'
        label=changes[k]
        assert re.fullmatch(r'[A-Za-z ]{1,20}',label)
        result[m[1]]=label.encode('ascii')
    assert len(result)==len(changes)==9
    return result

def quest_display(name,segment,terms):
    # objct is local and has no consumer other than set_txtchg.
    qc=name=='SC3_3QC.BIN'
    segment=re.sub(rb'(?m)^[ \t]*#[^\r\n\0]*\r?\n',b'',segment)
    if b'objct' not in segment:return segment
    marker=b'\t\tset_txtchg( "%001'+(b'C' if qc else b'A')+b'", objct );'
    assert segment.count(marker)==1 and segment.count(b'objct')==2
    assert segment.index(b'objct = $cau[')<segment.index(marker)
    # Only the victory conversation in QC displays the objective.
    if qc and b'talk_sc( "001","011", cast2 );' not in segment:return segment
    code=b''.join(b'if( objct == "'+source+b'" ) {\r\n\tobjct = "'+target+b'";\r\n}\r\n'
                  for source,target in terms.items())
    return segment.replace(marker,code+marker)

SUBSTITUTIONS={
    'SC3_5EB.BIN':('people',(1,2),b'%001D',b'cast4'),
    'SC3_5EC.BIN':('people',(1,2),b'%001D',b'cast4'),
    'SC3_5FD.BIN':('items',(1,3,4),b'%001I',b'item'),
    'SC3_5HA.BIN':('lost',(2,),b'%001I',b'item'),
    'SC3_5HB.BIN':('lost',(1,3,4,5),b'%001I',b'item'),
    'SC3_5HC.BIN':('lost',(1,2),b'%001I',b'item'),
    'SC3_5HD.BIN':('lost',(1,2),b'%001I',b'item'),
    'SC3_5IBB.BIN':('search',(3,4,5),b'%001I',b'item'),
}
SCHOOL={'SC3_5IBA.BIN':b'behind the school','SC3_5IBB.BIN':b'at the school gate'}
ERRANDS=dict(zip(('SC3_5Q'+c+'.BIN' for c in 'ABCDE'),
                 ['11929:0056da','11929:004c6d','11929:00d1a6','11929:005151','11929:00cc8c']))

def inventory_names(edits,labels,items):
    # Validate the signed category too. A negative category is still a row.
    pattern=rb'\bi(\d+)\s+(-?\d+),\s*(\d+),\s*"([^"]*)"'
    records=list(re.finditer(pattern,items))
    names=load(WORK/'glossary/items.json')
    assert len(records)==len(names)==489
    assert len({r['en'] for r in names})==len({r['jp'] for r in names})==489
    for i,(m,row) in enumerate(zip(records,names)):
        k,jp,en=row['id'],row['jp'],row['en']
        assert i==int(m[1])==int(m[3])==row['number']
        assert k==f'11929:{m.start(4):06x}' and jp.encode('932')==m[4]
        assert re.fullmatch(r'[ -~]{1,25}',en) and not set('<>%|\\\"')&set(en)
        if jp in labels:
            assert labels[jp]==en and k not in edits
        else:
            assert edits.pop(k)==en
            labels[jp]=en
    assert len(edits)==801
    return names

def display_names(edits,labels,ee,items):
    glossary=load(WORK/'glossary/visitors.json')
    for group,count in [('people',6),('roles',1),('items',5),('lost',3),('clover',1),('faction',6),('school',2),('errands',4),('supplies',5),('cookies',2),('crafts',27)]:
        assert len(glossary[group])==count
        for row in glossary[group]:
            k,jp,en=row['id'],row['jp'],row['en']
            member,pos=k.split(':')
            data={'ee':ee,'11929':items}[member]
            raw=jp.encode('932')
            assert data.startswith(raw,int(pos,16))
            assert jp not in labels and edits[member].pop(k)==en
            assert re.fullmatch('[A-Za-z -]{1,20}',en)
            labels[jp]=en
    glossary['inventory']=inventory_names(edits['11929'],labels,items)
    glossary['search']=glossary['clover']+[r for r in glossary['lost'] if r['id']=='11929:004c6d']
    assert len(glossary['search'])==2
    glossary['errand_labels']={row['id']:row for row in glossary['errands']+glossary['lost']}
    return glossary

def scene_display(name,part,segment,glossary):
    group,parts,token,variable=SUBSTITUTIONS[name]
    if group in ('items','lost'):
        segment=re.sub(rb'(?m)^[ \t]*#[^\r\n\0]*\r?\n',b'',segment)
    if part not in parts:return segment
    marker=b'set_txtchg( "'+token+b'", '+variable+b' );'
    assert segment.count(marker)==1 and b'shown' not in segment
    # Keep the live inventory key and the actor passed to talk_sc intact.
    code=b'shown = '+variable+b';\r\n'
    for row in glossary[group]:
        code+=b'if( shown == "'+row['jp'].encode('932')+b'" ) {\r\n\tshown = "'+row['en'].encode('ascii')+b'";\r\n}\r\n'
    return segment.replace(marker,code+marker.replace(variable,b'shown'))

def hint_display(key,part,segment,terms,glossary):
    # Only the first section shows the requested item. del_item keeps obj1.
    if key in HINT_SCENES:
        segment=re.sub(rb'(?m)^[ \t]*#[^\r\n\0]*\r?\n',b'',segment)
    if part==1 and key+1 in SUPPLIES:
        row,=[r for r in glossary['supplies'] if r['id']==SUPPLIES[key+1]]
        token,var=(b'I',b'obj1') if key==11405 else (b'D',b'obj2')
        marker=b'set_txtchg( "%001'+token+b'", '+var+b' );'
        assert segment.count(var+b' = "'+row['jp'].encode('932')+b'";')==1
        assert segment.count(marker)==1 and b'shown' not in segment
        code=b'shown = "'+row['en'].encode('ascii')+b'";\r\n\t\t'
        segment=segment.replace(marker,code+marker.replace(var,b'shown'))
    if part==2 and key in HINT_SCENES:
        # The local copy has exactly two uses, both for display. The quest
        # itself and the state read by talk_hint must keep the original keys.
        var=b'objct' if key in (11414,11420,11454) else b'obj1'
        marker=b'set_txtchg( "%001C", '+var+b' );'
        assert len(terms)==9 and segment.count(var)==3 and segment.count(marker)==2
        assert segment.index(var+b' = $cau[')<segment.index(marker)<segment.index(b'talk_hint(')
        code=b''.join(b'if( '+var+b' == "'+jp+b'" ) {\r\n\t'+var+b' = "'+en+b'";\r\n}\r\n'
                      for jp,en in terms.items())
        segment=segment.replace(marker,code+marker,1)
    return segment

def patch(key,name,data,changes,terms=None,glossary=None):
    import panel_text
    if key.isdigit() and (int(key)==panel_text.HELP or int(key) in panel_text.PANELS):
        return panel_text.compile_fields(int(key),name,data,changes)
    if key.isdigit() and 3182<=int(key)<=3258:
        import battle_text
        return battle_text.compile_text(int(key),name,data,changes)
    if key=='13317':
        import staffroll
        assert name==staffroll.FILE
        return staffroll.compile_text(data,changes)
    if key=='11929':
        assert name=='ITEMDATA.AQA'
        return item_text.compile_text(data,changes)
    if key.isdigit() and int(key) in cs_menus.FILES:
        return cs_menus.compile_labels(int(key),name,data,changes)
    if key.isdigit() and int(key) in cs_bytecode.cs_npc.FILES:
        return cs_bytecode.cs_npc.rebuild(int(key),name,data,changes)
    if key=='11906':
        assert name=='CSPCAQA.BIN'
        return cs_bytecode.rebuild(data,changes)
    source={r['id']:r for r in corpus.scan(key,name,data)}
    result=bytearray(data)
    scene=name in SCENE_SCRIPTS
    sections=corpus.sections(data) if scene or name.endswith('TXT.BIN') else []
    deltas=[0]*len(sections)
    for id,en in sorted(changes.items(),reverse=True):
        r=source[id]
        jp=r['jp']
        # A stray ASCII percent consumes subsequent characters in the text renderer.
        if r['kind']=='dialogue' and '%' in TOKEN.sub('',en):
            raise ValueError((id,'unrecognized percent control'))
        if TOKEN.findall(jp)!=TOKEN.findall(en) or not en or '\0' in en:
            raise ValueError((id,'tokens',ascii(jp),ascii(en)))
        p=int(id.split(':')[1],16)
        a=jp.encode('932')
        if key=='10972':
            assert name=='HELP.AQA'
            en=help_wrap(en)
        en=hint_args.typeset(id,en)
        if key.isdigit() and int(key) in cinema.MOVIES:
            assert r['kind']=='cinematic' and (data[p-1]==9 or jp.startswith('【'))
            en=cinema.compile_line(jp,en)
        v=en.encode('932')
        q=p+len(a)
        assert data[p:q]==a
        if key in corpus.BASE:
            # Only explicitly reviewed string slots. Allow NUL alignment padding.
            assert p%8==0 and data[q]==0
            end=((q+8)//8)*8
            if key=='ee' and 0x291010<=p<=0x291248:
                # Age and education strings have dedicated zero-filled
                # slots. Bound each by the next distinct history pointer.
                import shared_white
                end=shared_white.history_bounds(data)[p]
                assert q<end and not any(data[q:end])
            if any(data[q:end]):end=q+1
            if p+len(v)>=end:raise ValueError((id,en,end-p-1))
            result[p:end]=v.ljust(end-p,b'\0')
        elif key=='11916':
            assert p%20==0 and len(v)<20
            result[p:p+20]=v.ljust(20,b'\0')
        elif scene or name.endswith(('.TXT','.AQA','TXT.BIN')):
            if (scene or name.endswith('.AQA')) and '"' in en: raise ValueError(id)
            if scene:
                assert r['kind']=='quoted' and data[p-1]==data[q]==34
            # Event 901 builds a roster in AQA before expanding %001E. Break
            # after the second surname for the three- and four-person variants.
            if id in ('12120:009a13','12120:009a78'):
                assert name=='GTA_MOON01.AQA' and jp=='、' and en.endswith(' ')
                v=v[:-1]+b'\\n'
            if sections:
                part=r['part']
                start,stop=sections[part]
                assert start<=p<q<stop and data[stop-1]==0
                deltas[part]+=len(v)-len(a)
            result[p:q]=v
        else:raise ValueError('Unsupported format '+name)
    if key=='11923':
        import edit_names
        assert name=='EDITNAME.AQA' and len(changes)==400
        return bytes(edit_names.compact(result))
    if key.isdigit() and int(key) in homeroom.MENUS and changes:
        assert name == homeroom.MENUS[int(key)]
        result = bytearray(homeroom.compile_choices(int(key),data,changes,result))
    if name.endswith('.AQA') and (name.startswith('GT_') or name in (
            'GTA_ERISU.AQA','GTA_CHIE.AQA','GTA_RISU.AQA','GTA_HIRO.AQA',
            'GTA_KOZE.AQA','GTA_EVENT.AQA','GTA_EVENT2.AQA','GTA_MATUO.AQA','GTA_MOB.AQA',
            'GTA_NAGA.AQA','GTA_ONO.AQA','GTA_TOSHI.AQA','GTA_SERIE.AQA','GTA_WAKA.AQA')):
        result = gt.compile_menu(name,data,result)
    if name in ('GY004.AQA','GY008.AQA','GY013.AQA'):
        result=school.presentation(name,result)
    if name=='D-40A.TXT':
        # Uncompressed member. Shorten only the decoration on comment lines.
        result=re.sub(rb'(?m)^;={40,}(?=\r?$)',b';===',result)
    if (name.startswith('GT_') and name.endswith('.TXT')) or re.fullmatch(r'(?:(?:HINT|GH_)\d{3}|CS(?:012|093)_00[1-4])\.TXT',name):
        result=re.sub(rb'(?m)^/[*][^\r\n]*\r?\n',b'',result)
    if scene or name.endswith('TXT.BIN'):
        if not sections:raise ValueError('Missing section table in '+name)
        # Offsets are byte aligned. Rebuild after both replacements and comment removal.
        pos=sections[0][0]
        rebuilt=result[:pos]
        for i,(start,stop) in enumerate(sections):
            end=pos+stop-start+deltas[i]
            segment=result[pos:end]
            assert segment.endswith(b'\0')
            struct.pack_into('<I',rebuilt,4+4*i,len(rebuilt))
            if name in QUEST_SCENES.values():
                assert terms
                segment=quest_display(name,segment,terms)
            if name in HINT_SCENES.values() or name=='SC3_5WC.BIN':
                segment=hint_display(int(key),i,segment,terms,glossary)
            if name in SUBSTITUTIONS:
                segment=scene_display(name,i,segment,glossary)
            if name in ERRANDS and i:
                # The item is fixed in each event. The inventory uses item again.
                row=glossary['errand_labels'][ERRANDS[name]]
                assert segment.count(b'item = "'+row['jp'].encode('932')+b'";')==1
                marker=b'set_txtchg( "%001I", item );'
                assert segment.count(marker)==1 and b'shown' not in segment
                code=b'shown = "'+row['en'].encode('ascii')+b'";\r\n\t\t'
                segment=segment.replace(marker,code+marker.replace(b'item',b'shown'))
            if name in SCHOOL and i==3:
                # Both locations are fixed by the scene, independent of cast.
                marker=b'set_txtchg( "%001P", place );'
                assert segment.count(marker)==1
                assert b'place' not in segment.split(marker)[1]
                segment=segment.replace(marker,b'place = "'+SCHOOL[name]+b'";\r\n\t\t'+marker)
            rebuilt+=segment if scene else re.sub(rb'(?m)^/[*][^\r\n]*\r?\n',b'',segment)
            pos=end
        assert pos==len(result) and len(corpus.sections(rebuilt))==len(sections)
        result=rebuilt
    return bytes(result)
PRESERVE_SPANS={104,110,1218,1223,1228,1232,1518,1521,2253,11011,13220,13509,13513,13556,13557}

def pack_texture(f,x,data):
    """Keep every original block boundary, reusing untouched blocks verbatim."""
    stock=readat(f,DATA+x.offset,x.stored)
    decoded=unpack(stock,x)
    assert len(decoded)==len(data) and x.blocks==(len(data)+65535)//65536
    if x.id not in PRESERVE_SPANS:assert len(data)==308176 and x.blocks==5
    packed=bytearray(stock)
    p=0
    for q in range(0,len(data),65536):
        span,n,m=struct.unpack_from('<iII',stock,p)
        part=data[q:q+65536]
        if span>0:
            # PARTS2 has a raw tail containing texture padding and the CLUT.
            assert x.id==1518 and n==len(part) and n+8<=span
            assert part==decoded[q:q+n]
            p+=span
            continue
        assert span<0 and n==m==len(part)
        if part!=decoded[q:q+n]:
            lz=vwf.compress(part)
            if len(lz)+16>-span:lz=vwf.compact(part)
            assert len(lz)+16<=-span,(x.id,q,span,len(lz))
            struct.pack_into('<I',packed,p+12,len(lz))
            packed[p+16:p-span]=lz.ljust(-span-16,b'\0')
        p-=span
    assert p==len(packed)==len(stock)
    return bytes(packed),x.blocks

def pack(x,data):
    if x.id==11929:return item_text.pack(x,data)
    if x.id==font_bank.FONT:return font_bank.pack(x,data)
    if not x.blocks:
        assert len(data)<=x.stored,(x.name,len(data),x.stored)
        return data.ljust(x.stored,b'\0'),0
    chunks=[]
    for p in range(0,len(data),65536):
        chunk=data[p:p+65536]
        # The first block includes the relocated bytecode directory.
        # Keep 16 windows and the stock archive allocation. CS136/138
        # borrow one sector each from the preceding block at 7 and 15.
        lz=vwf.compact(chunk) if x.id in (11905,11906) and p==0 else vwf.compress(chunk)
        n=len(chunk)
        span=(len(lz)+16+2047)//2048*2048
        if x.id==11906:
            sectors=(6,6,8,6,7,7,8,6,7,8,6,8,8,7,4,6)
            assert x.name=='CSPCAQA.BIN' and len(data)<=16*65536 and x.blocks==len(sectors)
            expected=sectors[p//65536]*2048
            if span>expected:
                lz=vwf.compact(chunk)
            if len(lz)+16>expected:
                lz=vwf.compact(chunk,depth=2048)
            assert len(lz)+16<=expected,(x.name,p//65536,len(lz)+16,expected)
            span=expected
        chunks.append((struct.pack('<iIII',-span,n,n,len(lz))+lz).ljust(span,b'\0'))
    if sum(map(len,chunks))>x.stored:
        chunks=[]
        for p in range(0,len(data),65536):
            chunk=data[p:p+65536]
            lz=vwf.compact(chunk)
            n=len(chunk)
            span=(len(lz)+16+2047)//2048*2048
            chunks.append((struct.pack('<iIII',-span,n,n,len(lz))+lz).ljust(span,b'\0'))
    if sum(map(len,chunks))>x.stored:raise ValueError((x.name,sum(map(len,chunks)),x.stored))
    last=bytearray(chunks[-1].ljust(x.stored-sum(map(len,chunks[:-1])),b'\0'))
    struct.pack_into('<i',last,0,-len(last))
    chunks[-1]=last
    return b''.join(chunks),len(chunks)

def sprite_data(f,xs,lesson=False):
    layouts=load(WORK/('ui/lesson.json' if lesson else 'ui/sprites.json'))
    expected={i for layout in layouts.values() for i in layout['ids']}
    if lesson:
        assert expected=={x.id for x in xs if re.fullmatch(r'TU_(BATTLE|GAKUEN|KUNREN)_\d{3}\.TM2',x.name)}==set(range(248,349))
    script='tools/lesson_text.cjs' if lesson else 'tools/sprites.cjs'
    data=subprocess.check_output(['node',str(ROOT/script),'--pack'])
    p=0
    sheets={}
    while p<len(data):
        i,n=struct.unpack_from('<II',data,p)
        p+=8
        assert i in expected and i not in sheets
        x=xs[i]
        value=data[p:p+n]
        assert len(value)==n==x.length and x.name.endswith('.TM2')
        before=unpack(readat(f,DATA+x.offset,x.stored),x)
        assert before==x.path.read_bytes()
        pic=128 if before[5]==1 else 16
        count=struct.unpack_from('<H',before,6)[0]
        assert count==(20 if lesson else 4 if i==13513 else 1)
        end=0
        for j in range(count):
            first=pic+struct.unpack_from('<H',before,pic+12)[0]
            assert before[end:first]==value[end:first],(i,j)
            end=first+struct.unpack_from('<I',before,pic+8)[0]
            pic+=struct.unpack_from('<I',before,pic)[0]
            assert first<end<=pic<=n
        assert before[end:]==value[end:] and before!=value,i
        sheets[i]=value
        p+=n
    assert sheets.keys()==expected
    return sheets

def area_labels(edits,labels,f,xs):
    # BG and SIGN entries can be used as lookup keys. Translate only
    # exact screen strings, including duplicate names in the map list.
    if '00033' not in edits:return
    counts=collections.Counter()
    for key in list(edits):
        if key=='ee':
            ids={'ee:28fae8','ee:28faf0'}
        elif key=='free':
            ids={k for k in edits[key] if 'free:0cc7e0'<=k<='free:0cc9d0'}
            ids.add('free:0c8a40')
        elif key.isdigit() and (key=='00033' or xs[int(key)].name.endswith('_SIGN.DBX')):
            ids=set(edits[key])
        else:continue
        if key in corpus.EXE:
            name=corpus.EXE[key]
            data=readat(f,*MAIN[name])
        else:
            x=xs[int(key)]
            name=x.name
            data=unpack(readat(f,DATA+x.offset,x.stored),x)
        for row in corpus.scan(key,name,data):
            if row['id'] not in ids:continue
            target=edits[key].pop(row['id'])
            assert re.fullmatch(r"[A-Za-z '()]{1,24}",target)
            assert labels.setdefault(row['jp'],target)==target
            counts[row['jp']]+=1
        if key.isdigit():assert not edits.pop(key)
    assert sum(counts.values())==164 and len(counts)==59

def reusable_blocks(iso,manifest,files,expected):
    """Reuse only archived byte ranges whose full decoded data still matches."""
    hashes={w['start']:(w['size'],w['sha256']) for w in manifest['writes']}
    result={}
    with iso.open('rb') as cached:
        for i,data in expected.items():
            x=files[i]
            pos=DATA+x.offset
            if pos not in hashes:continue
            info=hashes.get(TABLE+x.toc+6)
            if not info or info[0]!=10:continue
            header=readat(cached,TABLE+x.toc+6,10)
            if hashlib.sha256(header).hexdigest()!=info[1]:continue
            n,offset,length=struct.unpack('<HII',header)
            if offset!=x.offset or length!=len(data) or hashes[pos][0]!=x.stored:continue
            packed=readat(cached,pos,x.stored)
            if hashlib.sha256(packed).hexdigest()!=hashes[pos][1]:continue
            if unpack(packed,replace(x,blocks=n,length=length))==data:
                result[i]=(packed,n)
    print('Reused verified archive members',len(result))
    return result


def plan(debug,reuse=None):
    edits=collections.defaultdict(dict)
    for id,v in translations().items():edits[id.split(':')[0]][id]=v
    labels={}
    with original().open('rb') as f:
        xs=archive(f)
        exe='SCPS_151.10'
        b=readat(f,*MAIN[exe])
        elf,sheets,metrics=vwf.apply(b,debug)
        localized=sprite_data(f,xs)
        import packed_ui
        localized.update(packed_ui.assemble(f,xs,localized))
        lessons=sprite_data(f,xs,lesson=True)
        assert not localized.keys()&lessons.keys()
        localized.update(lessons)
        import repairs
        localized[repairs.MEMBER]=repairs.assemble(f,xs)
        import story_cards
        cards=story_cards.assemble(f,xs)
        assert not localized.keys()&cards.keys()
        localized.update(cards)
        import signs
        backgrounds=signs.assemble(f,xs)
        assert not localized.keys()&backgrounds.keys()
        localized.update(backgrounds)
        assert not sheets.keys()&localized.keys()
        sheets.update(localized)
        files={}
        writes=[]
        check={}
        q=xs[13200]
        assert q.name=='QUEST.AQA'
        terms=quest_terms(unpack(readat(f,DATA+q.offset,q.stored),q),edits.pop('13200'))
        labels.update({jp.decode('932'):en.decode('ascii') for jp,en in terms.items()})
        command_title=edits['ee'].pop('ee:2905d0',None)
        for k in hint_args.STATES:
            p=int(k[3:],16)
            labels[b[p:b.index(0,p)].decode('932')]=edits['ee'].pop(k)
        places=load(WORK/'glossary/terms.json')['places']
        for i in (11377,11428,11431,11433,11435,11437,11439,11441,11443):
            x=xs[i]
            data=unpack(readat(f,DATA+x.offset,x.stored),x)
            jp,=re.findall(rb'sttCause\s+"[^"]+", "[^"]+", "([^"]+)";',data)
            assert jp.decode('932') in places
            labels[jp.decode('932')]=places[jp.decode('932')]
        items=xs[11929]
        assert items.name=='ITEMDATA.AQA'
        inventory=unpack(readat(f,DATA+items.offset,items.stored),items)
        ceremony=xs[11531]
        keys={'11929':inventory,'ee':b,'free':readat(f,*MAIN['OVL_FREE.BIN']),
              '11531':unpack(readat(f,DATA+ceremony.offset,ceremony.stored),ceremony)}
        for row in load(WORK/'glossary/visitors.json')['war']:
            k,jp,en=row['id'],row['jp'],row['en']
            member,pos=k.split(':')
            assert keys[member].startswith(jp.encode('932'),int(pos,16))
            assert edits[member].pop(k)==en and jp not in labels
            labels[jp]=en
        glossary=display_names(edits,labels,b,inventory)
        dining=cs_bytecode.cs_lunch.dining(keys,edits) if 'ee:2929a8' in edits['ee'] else {}
        # The map list bypasses the HUD lookup. Keep its exact names as well.
        map_targets=edits.get('free',{}).copy()
        area_labels(edits,labels,f,xs)
        for i,name in {**QUEST_SCENES,**HINT_SCENES}.items():
            assert xs[i].name==name
            edits.setdefault(str(i),{})
        for key,changes in edits.items():
            print(key,len(changes),ascii(next(iter(changes.items()),'quest display')))
            if key in corpus.EXE:
                name=corpus.EXE[key]
                base,n=MAIN[name]
                data=readat(f,base,n)
                if key=='ee':
                    for row in corpus.scan(key,name,data):
                        if row['id'] in changes and row['id'] in {'ee:2968c8','ee:296178','ee:296188','ee:296198','ee:2964b8','ee:2964d0','ee:2964e8','ee:296500'}:
                            labels[row['jp']]=changes.pop(row['id'])
                if key=='free':
                    import report_date
                    for row in corpus.scan(key,name,data):
                        if row['id'] in changes and row['id']>='free:0d0000':
                            text=changes.pop(row['id'])
                            # Report date counters reuse weekday characters.
                            # Do not alias these fragments globally.
                            pos=int(row['id'][5:],16)
                            if pos not in report_date.ALL or pos in report_date.WEATHER:
                                labels[row['jp']]=text
                if key=='free' and 'free:0ce348' in changes:
                    import daily_overlay as daily
                    fixed={k:v for k,v in changes.items() if not daily.START<=int(k[5:],16)<daily.END}
                    buf=bytearray(patch(key,name,data,fixed))
                    changes=map_targets
                    for p,raw in daily.pack(data,changes).items():
                        buf[p:p+len(raw)]=raw
                    patched=bytes(buf)
                elif key=='ee' and 'ee:2a6d10' in changes:
                    import postwar
                    fixed={k:v for k,v in changes.items() if k not in postwar.KEYS}
                    if 'ee:28119c' in changes:
                        import support_cast
                        for k in support_cast.KEYS:
                            fixed.pop(k)
                    if 'ee:2aa268' in changes:
                        import hangar
                        for k in hangar.INDIRECT:
                            fixed.pop(k)
                    if 'ee:2b10f8' in changes:
                        import combat_ui
                        fixed=combat_ui.direct(data,fixed)
                    if 'ee:2c1740' in changes:
                        import equipment_catalog as catalog
                        for k in catalog.fields():
                            fixed.pop(k)
                    import option_layout
                    for k in option_layout.LABELS:
                        fixed[k]=option_layout.padded(fixed[k])
                    patched=postwar.place(data,patch(key,name,data,fixed),changes)
                    option_layout.verify(patched,changes)
                    if 'ee:2c1740' in changes:
                        buf=bytearray(patched)
                        for p,raw in catalog.place(data,changes).items():
                            assert patched[p:p+len(raw)]==data[p:p+len(raw)]
                            buf[p:p+len(raw)]=raw
                        patched=bytes(buf)
                        catalog.verify(data,patched,changes)
                    if 'ee:2b10f8' in changes:
                        buf=bytearray(patched)
                        for p,raw in combat_ui.place(data,changes).items():
                            assert patched[p:p+len(raw)]==data[p:p+len(raw)]
                            buf[p:p+len(raw)]=raw
                        patched=bytes(buf)
                        combat_ui.verify(data,patched,changes)
                    postwar.verify(data,patched,changes)
                else:
                    patched=patch(key,name,data,changes)
                if key=='btl':
                    import battle_overlay
                    battle_overlay.verify(data,patched,changes)
                if key=='free' and 'free:0cc1a8' in changes:
                    # Month suffix shares the Monday string. Use the year separator instead.
                    assert data[0x49470:0x49474]==bytes.fromhex('b073a524')
                    patched=patched[:0x49470]+bytes.fromhex('2874a524')+patched[0x49474:]
                    if 'free:0ce348' in changes:
                        daily.verify(data,patched,changes)
                if key=='ee':
                    for p,(a,v) in enumerate(zip(data,patched)):
                        if a!=v:elf[p]=v
                else:writes.append((base,patched))
            else:
                x=xs[int(key)]
                data=unpack(readat(f,DATA+x.offset,x.stored),x)
                if key=='11918':
                    assert x.name=='CHARADATABASE.DBX'
                    for row in corpus.scan(key,x.name,data):
                        if row['id'] in changes:
                            label=row['jp'].split('\t')[0]
                            assert label not in labels
                            labels[label]=changes.pop(row['id'])
                    assert not changes
                    continue
                if key=='13548':
                    for row in corpus.scan(key,x.name,data):
                        jp=row['jp']
                        if len(jp)<16 and row['id'] in changes:
                            labels[jp]=changes.pop(row['id'])
                files[x.id]=patch(key,x.name,data,changes,terms,glossary)
        # The third talk_gt and second bup_name arguments can be actor keys.
        # Localize their display only, retaining all portrait lookups.
        terms_gt=load(WORK/'glossary/terms.json')['story']
        for jp,en in gt.shared_surnames().items():
            assert labels.setdefault(jp,en)==en
        for caption in ('プルム','幻獣','幻獣部下','？？？','提督','青の厚志・芝村　舞',
                        '一般男子生徒','一般女子生徒','民間人・男性','民間人・女性','民間人・子供','達成条件',
                        *gt.EXTRA_SPEAKERS):
            name=terms_gt[caption]
            assert labels.setdefault(caption,name)==name
        extra={row['jp']:labels.pop(row['jp']) for row in glossary['inventory']}
        if 'ee:2b10f8' in edits['ee']:
            for jp,en in combat_ui.extra(b,edits['ee']).items():
                assert jp not in labels and extra.setdefault(jp,en)==en
        if 'ee:28119c' in edits['ee']:
            for jp,en in support_cast.aliases(b,edits['ee']).items():
                assert jp not in labels and extra.setdefault(jp,en)==en
        if 'ee:2aa268' in edits['ee']:
            for jp,en in hangar.aliases(b,edits['ee']).items():
                assert jp not in labels and extra.setdefault(jp,en)==en
        for jp,en in dining.items():
            if jp in labels:assert labels[jp]==en
            else:assert extra.setdefault(jp,en)==en
        # The topic menu and set_txtchg both display the same key.
        # Training already has an entry in the walking location table.
        if cs_bytecode.cs_chat.START in edits['11906']:
            x=xs[11906]
            data=unpack(readat(f,DATA+x.offset,x.stored),x)
            for jp,en in cs_bytecode.cs_chat.labels(data,edits['11906']).items():
                if jp in labels:assert labels[jp]==en
                else:assert extra.setdefault(jp,en)==en
        if cs_bytecode.cs_jealousy.START in edits['11906']:
            for jp,en in cs_bytecode.cs_jealousy.labels(f,xs).items():
                assert jp not in labels and extra.setdefault(jp,en)==en
        if cs_bytecode.cs_work.START in edits['11906']:
            import cs_together
            for jp,en in cs_together.labels(f,xs).items():
                assert jp not in labels and extra.setdefault(jp,en)==en
        x=xs[font_bank.FONT]
        font=unpack(readat(f,DATA+x.offset,x.stored),x)
        import result_labels
        for jp,en in result_labels.labels(labels).items():
            assert jp not in labels and extra.setdefault(jp,en)==en
        if command_title:
            p=0x2905d0
            title=b[p:b.index(0,p)].decode('932')
            assert title not in labels and title not in extra
            extra[title]=command_title
            # The result panel uses short surnames outside the mob script.
            # Do not replace existing full-name or terrain entries.
            for jp,en in school.surnames().items():
                if jp not in labels and jp not in extra:extra[jp]=en
        import june
        june.aliases(labels,extra)
        files[x.id]=font_bank.optimized(font)+font_bank.labels(extra)
        display.install(elf,labels,debug)
        import dedication
        dedication.install(elf,files[11492],sheets[10852])
        import kerning
        kerning.install(elf)
        import day_one
        day_one.install(elf)
        june.install(elf)
        writes.append((MAIN[exe][0],bytes(elf)))
        expected={**files,**sheets}
        cache=reusable_blocks(*reuse,xs,expected) if reuse else {}
        for i,data in expected.items():
            x=xs[i]
            if i in cache:
                packed,n=cache[i]
            elif i in backgrounds:
                packed,n=signs.pack(f,x,data)
            elif i in cards:
                packed,n=story_cards.pack(x,readat(f,DATA+x.offset,x.stored),data)
            else:
                packed,n=pack_texture(f,x,data) if i in lessons or i in PRESERVE_SPANS else pack(x,data)
            current=replace(x,length=len(data),blocks=n)
            assert unpack(packed,current)==data
            print(x.name,x.length,'->',len(data),'stored',x.stored)
            writes.extend([(DATA+x.offset,packed),(TABLE+x.toc+6,struct.pack('<HII',n,x.offset,len(data)))])
            check[i]=data
    return sorted(writes),check,metrics
def verify(path,writes,check):
    with path.open('rb') as f:
        for p,v in writes:assert readat(f,p,len(v))==v,p
        xs=archive(f)
        for i,d in check.items():
            x=xs[i]
            assert unpack(readat(f,DATA+x.offset,x.stored),x)==d,i
    print('Verified patched bytes and decoded entries.')
def build(debug,write,verify_only):
    assert __debug__,'Do not run with -O'
    writes,check,metrics=plan(debug)
    if verify_only:return verify(OUTPUT,writes,check)
    print('Debug hooks:',debug,'target',OUTPUT)
    if not write:return
    target=SRC/(VERSION+'.partial')
    OUTPUT.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(original(),target)
    assert target.stat().st_size==original().stat().st_size
    with target.open('r+b') as f:
        for p,v in writes:
            f.seek(p)
            f.write(v)
    verify(target,writes,check)
    dump(WORK/'ui/widths.json',metrics)
    target.replace(OUTPUT)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    p.add_argument('--debug',action='store_true')
    p.add_argument('--verify',action='store_true')
    a=p.parse_args()
    build(a.debug,a.write,a.verify)




