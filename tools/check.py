"""Read-only localization checks and contextual dialogue slice viewer."""
import argparse
from collections import Counter
import re
import struct
import sys
import build
import kerning
import corpus
import cinema
import cs_parallel
import cs_actions
import cs_chat
import school
from gpo import SRC, TR, WORK, archive, load, original, readat, DATA, unpack

from romcom_fit import TIME_LIMITS, bounds as scenario_bounds

def check_endings(targets):
    """Compare the actual script assets on the test disc to the original."""
    choices=r'select2\s*\(\s*""\s*,\s*"([^"]*)"\s*,\s*"([^"]*)"\s*,\s*"([^"]*)"\s*\)'
    with original().open('rb') as src,build.OUTPUT.open('rb') as iso:
        old,new=archive(src),archive(iso)
        for i in (10972,12107,12259,12260):
            x,y=old[i],new[i]
            assert (x.name,x.offset,x.stored)==(y.name,y.offset,y.stored)
            before=unpack(readat(src,DATA+x.offset,x.stored),x)
            after=unpack(readat(iso,DATA+y.offset,y.stored),y)
            changed={k:v for k,v in targets.items() if k.startswith(str(i)+':')}
            assert build.patch(str(i),x.name,before,changed)==after
            a,b=before.decode('932'),after.decode('932')
            if i==12107:
                runs=re.findall(choices,b)
                assert len(runs)==64 and all(p and l and r for p,l,r in runs)
                assert re.sub(choices,'X',a)==re.sub(choices,'X',b)
                print('Ending choice triplets',len(runs),'other script bytes identical')
                continue
            assert not any(re.search(r'[\u3040-\u30ff\u3400-\u9fff]',r['jp'])
                           for r in corpus.scan(str(i),x.name,after))
            if i==10972:
                quoted=r'"[^"]*"'
                assert re.sub(quoted,'X',a)==re.sub(quoted,'X',b)
                print('Status help fields',len(changed),'structure intact')
            else:
                pattern=r'(?m)^\d+:'
                labels=re.findall(pattern,a)
                assert labels and labels==re.findall(pattern,b)
                print(x.name,len(labels),'event labels intact')
    widths=load(WORK/'ui/widths.json')['18']
    runs=[(build.help_wrap(s).split('\\n'),k)for k,s in targets.items()if k.startswith('10972:')]
    px=max(sum(widths[ord(c)-32] for c in line) for lines,k in runs for line in lines)
    print('Help hard breaks, longest field',max((len(lines),k)for lines,k in runs),'widest line',px)
    assert px<=248

def test_sections():
    with original().open('rb') as f:
        files = archive(f)
    totals = Counter()
    for x in files:
        if not x.name.endswith('TXT.BIN'):
            continue
        data = x.path.read_bytes()
        key = f'{x.id:05}'
        parts = corpus.sections(data)
        changes = {}
        expected = [data[a:b] for a,b in parts]
        seen = set()
        for r in corpus.scan(key, x.name, data):
            i = r['part']
            if i in seen or build.TOKEN.search(r['jp']):
                continue
            seen.add(i)
            marker = f'Test {i} ' + 'x'*(i%13)
            changes[r['id']] = marker
            start = int(r['id'].split(':')[1], 16) - parts[i][0]
            end = start + len(r['jp'].encode('932'))
            expected[i] = expected[i][:start] + marker.encode() + expected[i][end:]
        result = build.patch(key, x.name, data, changes)
        new = corpus.sections(result)
        assert len(new)==len(parts)>0, key
        for i,(a,b) in enumerate(new):
            clean = re.sub(rb'(?m)^/[*][^\r\n]*\r?\n', b'', expected[i])
            assert result[a:b]==clean, (key,i)
        totals.update(files=1, sections=len(new), probes=len(changes), multi=int(len(new)>1))
    print('Section tests', dict(totals))

def check_gt(i, name, original_data, compiled, targets):
    """Compare all statement bytes including branch indices and name bindings."""
    data = bytearray(original_data)
    dialogue = name.endswith('.TXT')
    rows = list(corpus.scan(str(i),name,original_data))
    if i in (12350,12691):
        header,=[r for r in rows if r['kind']=='command']
        expected_id, label = {12350: ('12350:000053','/石塚：'),
                              12691: ('12691:000045','○プロポーズ')}[i]
        assert header['id']==expected_id and header['id'] not in targets
        marker=label.encode('932')
        assert original_data.splitlines().count(marker)==compiled.splitlines().count(marker)==1
        rows.remove(header)
    edits = [r for r in rows if r['id'] in targets]
    assert edits
    if dialogue:
        assert len(rows)==len(edits)
    for r in reversed(edits):
        p=int(r['id'][6:],16)
        assert r['kind']==('dialogue' if dialogue else 'quoted')
        assert data[p-1]==(9 if dialogue else 34),r['id']
        value=build.hint_args.typeset(r['id'],targets[r['id']]).encode('932')
        assert not re.search(rb'[\t\r\n\0]',value)
        data[p:p+len(r['jp'].encode('932'))]=value
    if dialogue:
        expected=b''.join(l for l in data.splitlines(True) if not l.startswith(b'/*'))
        assert expected==compiled,i
        return len(edits)
    for num in [b'0',b'1']:
        key=b'mess0'+num+b' = cast2 + "'
        assert data.count(key)<=1
        data=data.replace(key,b'mess0'+num+b' = "')
    if i==12133:
        for key in (b'set_txtchg("%001S", $chr["pas"].name );', b'caption("\x81@");'):
            assert original_data.count(key)==compiled.count(key)==1
    if i==12743:
        # The toast is visible. The identical term on the next line is an ability key.
        key='set_cau_chr("pas","精霊手");'.encode('932')
        assert original_data.count(key)==compiled.count(key)==1
        title=targets['12743:0068d8']
        assert targets['12767:00031e']=='<'+title+'>'
        assert compiled.count(f'title("{title}");'.encode('ascii'))==1
    if i==12693:
        def select3(s):
            call,=re.findall(rb'(?m)^\s*select3\(([^;]+)\);',s)
            return re.findall(rb'"([^"]*)"',call)[2:]
        old=select3(original_data)
        new=select3(data)
        assert len(old)==len(set(new))==3
        for key,label in zip(old,new):
            test=b'case "'+key+b'":'
            assert data.count(test)==1
            data=data.replace(test,b'case "'+label+b'":')
    expected=b''.join(l[len(l.rstrip(b'\r\n')):] if l.lstrip().startswith(b'#') else l
                      for l in data.splitlines(True))
    if i==12119:
        start=b'moblabel = $chr[ cast1 ].family_name;\r\n'
        stop=b'set_txtchg( "%001A", moblabel );'
        assert compiled.count(start)==compiled.count(stop)==1
        before,rest=compiled.split(start)
        lines,after=rest.split(stop)
        local=school.surnames()
        shared=build.gt.shared_surnames()
        assert len(shared)==18
        for jp,en in shared.items():
            assert local.pop(jp)==en
        assert lines.decode('932').splitlines()==[
            f'if( moblabel == "{jp}" ){{ moblabel = "{en}"; }}' for jp,en in local.items()]
        assert b'set_txtchg( "%001B", "Big Bro" );' in before
        assert b'set_txtchg( "%001B", "Big Sis" );' in before
        compiled=before+b'set_txtchg( "%001A", $chr[ cast1 ].family_name );'+after
    if i==12976:
        before,rest=compiled.split(b'grlabel = $chr["pas"].grade;\r\n')
        code,after=rest.split(b'set_txtchg("%001E",grlabel);')
        ranks=load(WORK/'glossary/terms.json')['spoken_ranks']
        keys=['戦士','十翼長','百翼長','千翼長','万翼長','上級万翼長','準竜師']
        assert list(ranks)==keys
        assert code.decode('932').splitlines()==[
            f'if( grlabel == "{jp}" ){{ grlabel = "{ranks[jp]}"; }}' for jp in keys]
        template,=[v for k,v in targets.items() if k.startswith('12977:') and '%001E' in v]
        widths=load(WORK/'ui/widths.json')['24']
        for en in ranks.values():
            expanded=template.strip('▽').replace('%001E',en)
            assert len(expanded.encode('ascii'))<=46
            assert sum(widths[ord(c)-32] for c in expanded)<=544
        compiled=before+b'set_txtchg("%001E",$chr["pas"].grade);'+after
    if i==12731:
        expected=b''.join(line for line in expected.splitlines(True) if line!=b'\r\n')
        assert len(compiled)<=len(original_data)
        before,rest=compiled.split(b'sn=cast1;\r\n')
        assert b'sara_010:' in before
        code,after=rest.split(b'set_txtchg( "%001A", sn );')
        cast=load(WORK/'glossary/characters.json')
        lines=code.decode('932').splitlines()
        assert len(lines)==len(cast)==69
        widths=load(WORK/'ui/widths.json')['24']
        template,=[v for k,v in targets.items() if k.startswith('12741:') and '%001A' in v]
        for p,line in zip(cast,lines):
            name=p['en'].split()[0]
            assert line==f'if(cast1=="{p["game_name"]}"){{sn="{name}";}}'
            value=template.replace('%001A',name)
            assert len(value.encode('932'))<=46
            assert sum(widths[ord(c)-32] for c in value)<=544
        compiled=before+b'set_txtchg( "%001A", cast1 );'+after
    if i==12505:
        begin=b'nameix = 0;\r\nwhile( nameix < 4 ){\r\n'
        end=b'nameix = nameix + 1;\r\n}'
        assert compiled.count(begin)==compiled.count(end)==1
        before,rest=compiled.split(begin)
        code,after=rest.split(end)
        steps=code.decode('932').splitlines()
        old=[]
        for n,role in enumerate(('ヒロイン','友人','仲間0','仲間1')):
            arg=f'$chr["{role}"].name'
            key='%001'+'ABCD'[n]
            assert steps[n]==f'if( nameix == {n} ){{ friendname = {arg}; }}'
            assert steps[-4+n]==f'if( nameix == {n} ){{ set_txtchg("{key}",friendname); }}'
            old.append(f'set_txtchg("{key}",{arg});')
        cast=load(WORK/'glossary/characters.json')
        assert len(cast)==len(steps)-8==69
        short=[p['en'].split()[0] for p in cast]
        assert len(set(short))==69
        assert max(map(len,short))*4+6<=46
        group=[v for k,v in targets.items() if k.startswith('12524:') and '%001A' in v]
        assert group==['%001A, %001B, %001C, %001D']
        widths=load(WORK/'ui/widths.json')['24']
        widest=max(short,key=lambda s:sum(widths[ord(c)-32] for c in s))
        assert sum(widths[ord(c)-32] for c in ', '.join([widest]*4))<=544
        for p,name,line in zip(cast,short,steps[4:-4]):
            assert line==f'if( friendname == "{p["game_name"]}" ){{ friendname = "{name}"; }}'
        compiled=before+'\r\n\t\t'.join(old).encode('932')+after
    assert expected==compiled,i
    return len(edits)


def check_homeroom(i, a, b, targets):
    """Recreate the expected bytes independently, including label-based branches."""
    expected = bytearray(a)
    rows = list(corpus.scan(str(i),build.homeroom.MENUS[i],a))
    labels = {}
    count = 0
    for row in reversed(rows):
        if row['id'] not in targets:
            continue
        pos = int(row['id'][6:],16)
        old = row['jp'].encode('932')
        new = targets[row['id']].encode('ascii')
        assert row['kind']=='quoted' and labels.setdefault(old,new)==new
        expected[pos:pos+len(old)] = new
        count += 1
    assert count == (59 if i==12081 else 17)
    expr = rb'(\$select_str\s*==\s*")([^"]+)(")'
    tests = re.findall(expr,a)
    assert len(tests) == (32 if i==12081 else 13)
    expected = re.sub(expr,lambda m:m[1]+labels[m[2]]+m[3],expected)
    expected = b''.join(b'#---\r\n' if re.fullmatch(rb'#-{40,}\r\n',s) else s
                        for s in expected.splitlines(True))
    assert b == expected and len(b)<=len(a)
    code = b''.join(s.split(b'#',1)[0]+b'\n' for s in b.splitlines())
    calls = re.findall(rb'\bselect3?\s*\([^;]*?\)\s*;',code)
    assert len(calls) == (5 if i==12081 else 2)
    shown = [v for call in calls for v in re.findall(rb'"([^"]*)"',call) if v]
    assert len(shown)==count and all(s in labels.values() for s in shown)
    print('Checked homeroom',i,count,'fields',len(tests),'branches')

def check_event_coverage(files,get,targets):
    """Audit all GT dialogue and literal menu arguments, even in untouched files."""
    counts=Counter()
    calls=re.compile(rb'\b(select[23]|comm_select2|title|caption)\s*\(((?:"[^"]*"|[^")])*)\)')
    def labels(data):
        active=re.sub(rb'(?m)#[^\r\n]*',lambda m:b' '*len(m[0]),data)
        for m in calls.finditer(active):
            yield m[1],[(m.start(2)+r.start(1),r[1]) for r in re.finditer(rb'"([^"]*)"',m[2])
                        if r[1] not in (b'',b'\x81@')]
    for i in range(12104,13040):
        x=files[i]
        if i==12121:
            assert x.name=='GTA_MOON01.AQT'
            continue
        a,b=get(i)
        if x.name.endswith('.TXT'):
            counts['text']+=1
            for row in corpus.scan(str(i),x.name,a):
                if row['kind']=='dialogue':
                    assert row['id'] in targets,row['id']
                    counts['lines']+=1
            continue
        assert x.name.endswith('.AQA')
        counts['scripts']+=1
        expected=[]
        for call,quoted in labels(a):
            counts[call.decode()]+=1
            counts['fields']+=len(quoted)
            expected.append((call,[targets[f'{i}:{pos:06x}'].encode('932') for pos,_ in quoted]))
        actual=[(call,[s for _,s in quoted]) for call,quoted in labels(b)]
        assert actual==expected,x.name
        if i==12106:
            choices=[s for cmd,values in actual if cmd==b'comm_select2' for s in values[1:]]
            assert len(choices)==6 and choices==[s for cmd,values in actual if cmd==b'caption' for s in values]
    print('Checked GT event coverage',dict(counts))
    assert counts==dict(scripts=95,text=840,lines=11569,fields=1775,caption=8,
                        select2=533,select3=1,comm_select2=2,title=15)


def check_breakup(compiled,rows,targets):
    """CS100 removes the relationship from just one party in the last outcome."""
    import hashlib
    from cs_bytecode import parse,sections
    from cs_lunch import value
    b,c=next((b,c) for j,b,c in sections(11906,compiled) if j==39)
    assert hashlib.sha256(compiled[b:c]).hexdigest()=='237ec121e07ae8df4168da9c44d726a5a291c9a41c63bce66e6ea4a7664b3db5'
    code=parse(compiled[b:c])
    bindings=[(value(code,i+2).decode(),value(code,i+6).decode())
              for i in range(len(code)) if value(code,i)==b'set_txtchg']
    assert bindings==[('%'+t,'act' if t.endswith('A') else 'pas')
                       for t in '197A 915A 915B 104A 105A 105B 106A 106B 107A 089A 089B'.split()]
    assert [value(code,i+2) for i in range(len(code)) if value(code,i)==b'del_cau_chr']==[b'act',b'pas']*3+[b'pas']
    assert len(rows)==1581 and sum(targets[r['id']].count('▽') for r in rows)==71
    assert [re.findall(r'%[0-9]{3}[AB]',targets[r['id']]) for r in rows[-6:]]==[
        ['%089B'],['%089A'],[],['%089A'],['%089B'],[]]
    cs_chat.check_pages(rows,targets)
    print('Verified 1581 CS100 rows, 11 participant bindings and asymmetric final outcome')


def check_localized_assets(targets):
    """Check English atlas builds, untouched control bytes and scene headers."""
    layouts=load(WORK/'ui/sprites.json')
    export=TR/'ui/sprites.en.json'
    sprites=load(export)
    if (TR/'ui/sprites.json').exists():assert sprites==load(TR/'ui/sprites.json')
    assert sprites.keys()==layouts.keys()
    with original().open('rb') as src,build.OUTPUT.open('rb') as out:
        old,new=archive(src),archive(out)
        def get(i):
            x,y=old[i],new[i]
            assert (x.name,x.offset,x.stored)==(y.name,y.offset,y.stored)
            return unpack(readat(src,DATA+x.offset,x.stored),x),unpack(readat(out,DATA+y.offset,y.stored),y)
        compiled=build.sprite_data(src,old)
        import packed_ui
        packed_ui.verify(src,out,old,new,compiled)
        import repairs
        repairs.verify(src,old,get)
        import story_cards, shared_white
        story_cards.verify(src,out,old,new)
        shared_white.verify(src,out,targets)
        import panel_text
        panel_text.verify(get,targets)
        import signs
        signs.verify(src,out,old,new)
        import edit_names
        edit_names.verify(get,targets)
        import option_layout, postwar
        option_layout.verify(postwar.read(build.OUTPUT),targets)
        a,b=get(11915)
        expr=rb'(?m)^\s*n(\d+)\s+"([^"]*)",\s*"([^"]*)"'
        pairs=list(re.finditer(expr,a))
        assert len(pairs)==336
        expected=bytearray(a)
        for m in reversed(pairs):
            for j in (2,1):
                off=m.start(j+1)
                key=f'11915:{off:06x}'
                expected[off:m.end(j+1)]=targets[key].encode('ascii')
        assert expected==b
        a,b=get(11918)
        assert a==b
        print('Verified 336 attribute pairs, unchanged skill keys, stats and rank DBX')
        for i,value in compiled.items():
            a,b=get(i)
            assert b==value and len(a)==len(b)
            if i in build.PRESERVE_SPANS:
                assert old[i]==new[i]
                pos=DATA+old[i].offset
                for _ in range(old[i].blocks):
                    head=readat(src,pos,12)
                    assert head==readat(out,pos,12)
                    pos+=abs(struct.unpack_from('<i',head)[0])
                assert pos==DATA+old[i].offset+old[i].stored
        count=sum(bool(s) for v in sprites.values() for s in v)
        slots=sum(len(layouts[k]['ids'])*sum(bool(s) for s in v) for k,v in sprites.items())
        print(len(compiled),'atlases',count,'nonempty labels',slots,'physical placements')
        layouts=load(WORK/'ui/lesson.json')
        labels=load(TR/'ui/lesson.en.json')
        if (TR/'ui/lesson.json').exists():assert labels==load(TR/'ui/lesson.json')
        assert labels.keys()==layouts.keys()
        lessons=build.sprite_data(src,old,lesson=True)
        for i,value in lessons.items():
            assert old[i]==new[i] and get(i)[1]==value
            pos=DATA+old[i].offset
            for _ in range(old[i].blocks):
                header=readat(src,pos,12)
                assert header==readat(out,pos,12)
                pos-=struct.unpack_from('<i',header)[0]
            assert pos==DATA+old[i].offset+old[i].stored
        slots=sum(len(layouts[k]['ids'])*sum(bool(s) for s in v) for k,v in labels.items())
        print('Verified',len(lessons),'tutorial illustrations,',slots,'label placements and original block boundaries')
        packed={int(k.split(':')[0]) for k in targets if k.split(':')[0].isdigit()}
        for i in sorted(packed.intersection(build.cs_menus.FILES)):
            build.cs_menus.verify(i,*get(i),targets)
        import cs_npc
        for member,name in cs_npc.FILES.items():
            changes={k:v for k,v in targets.items() if k.startswith(str(member)+':')}
            original_script,compiled_script=get(member)
            assert cs_npc.rebuild(member,name,original_script,changes)==compiled_script
            assert old[member].blocks==new[member].blocks
            print('Verified NPC',member,len(changes),'fields and all references')
        if 11906 in packed:
            changes={k:v for k,v in targets.items() if k.startswith('11906:')}
            build.cs_bytecode.verify(*get(11906),changes)
            if build.cs_bytecode.cs_guides.START in changes:
                build.cs_bytecode.cs_guides.verify_index(get(11906)[1],new,load(SRC/'rows.json'))
            check_cs_answers(targets)
            if build.cs_bytecode.cs_dining.START in changes:
                import lunch_roster
                for j in (78,79):lunch_roster.outing(get(11906)[1],j)
            assert old[11906].blocks==new[11906].blocks==16
            pos=dest=DATA+old[11906].offset
            party=build.cs_bytecode.cs_party.START in changes
            if build.cs_bytecode.cs_outings.START in changes:
                build.cs_bytecode.cs_outings.verify_names(get(11906)[1])
            if build.cs_bytecode.cs_date.START in changes:
                build.cs_bytecode.cs_outings.verify_names(get(11906)[1],build.cs_bytecode.cs_date.SLOT)
            if party:
                import lunch_roster
                lunch_roster.outing(get(11906)[1],80)
            for j in range(16):
                a=-struct.unpack('<i',readat(src,pos,4))[0]
                span,n,m,packed_size=struct.unpack('<iIII',readat(out,dest,16))
                delta={6:-1,7:1,14:-1,15:1}.get(j,0) if party else 0
                assert -span==a+2048*delta and 16+packed_size<=-span
                assert n==m==min(65536,new[11906].length-j*65536)
                pos+=a
                dest-=span
            assert pos==dest==DATA+old[11906].offset+old[11906].stored
            topics=len(build.cs_bytecode.TOPICS) if build.cs_bytecode.TOPIC_START in changes else 0
            if build.cs_bytecode.cs_orders.START in changes:
                check_cs_orders(targets)
            print('Verified 42 CS answers,',topics,'topics and',len(changes)-42-topics,'other compiled fields, instruction operands and 16 block spans')
        for i in sorted(packed.intersection(build.homeroom.MENUS)):
            check_homeroom(i,*get(i),targets)
        total=Counter()
        for i in sorted(packed):
            if not old[i].name.endswith('TXT.BIN'):continue
            a,b=get(i)
            left,right=corpus.sections(a),corpus.sections(b)
            assert len(left)==len(right)>0
            rows=list(corpus.scan(str(i),old[i].name,a))
            if i in build.cs_bytecode.cs_requests.MEMBERS:
                build.cs_bytecode.cs_requests.pages(i,rows,targets)
            if i in (11845,11773):build.cs_bytecode.cs_outings.pages(i,rows,targets)
            if i==11858:build.cs_bytecode.cs_tv.pages(rows,targets)
            if i==11789:build.cs_bytecode.cs_jealousy.pages(rows,targets)
            if i in (11768,11803,11807,11812,11859,11864,11865,11866):
                cs_chat.check_pages([r for r in rows if r['kind']=='dialogue'],targets)
            if i==11748:build.cs_bytecode.cs_meeting.pages(rows,targets)
            if i==11792:build.cs_bytecode.cs_gifts.check_gifts(rows,targets)
            if i==11818:build.cs_bytecode.cs_duel.pages(rows,targets)
            if i==11828:check_breakup(get(11906)[1],rows,targets)
            if i in (11880,11881):
                build.cs_bytecode.cs_guides.pages(i,a,rows,targets)
            if i==11882:
                build.cs_bytecode.cs_combat.pages(a,rows,targets)
            if str(i) in (*cs_chat.MEMBERS[2:],'11792','11808','11809','11810','11867','11868','11760','11751','11860','11862','11863'):
                cs_chat.check_pages(rows,targets)
            for part,((p,q),(m,n)) in enumerate(zip(left,right)):
                expected=bytearray()
                cursor=p
                for row in rows:
                    if row['part']!=part or row['id'] not in targets:continue
                    offset=int(row['id'].split(':')[1],16)
                    assert cursor<=offset<q and row['kind']=='dialogue'
                    v=build.hint_args.typeset(row['id'],targets[row['id']])
                    assert v.replace(r'\n',' ')==build.hint_args.restore_tokens(row['id'],targets[row['id']])
                    assert not any(c in v for c in '\r\n\0')
                    expected+=a[cursor:offset]+v.encode('932')
                    cursor=offset+len(row['jp'].encode('932'))
                    total['rows']+=1
                expected+=a[cursor:q]
                actual=b[m:n]
                assert actual.endswith(b'\0')
                assert b''.join(s for s in expected.splitlines(True) if not s.startswith(b'/*'))==actual,(i,part)
                tags=rb'(?m)^\d+[:,]'
                assert re.findall(tags,a[p:q])==re.findall(tags,actual),(i,part)
                total['sections']+=1
            total['files']+=1
        print('Packed dialogue, event and speaker order',dict(total))
        cs_parallel.compare(src,old,targets)
        standalone=0
        for i in sorted(packed.intersection(range(12096,12104))):
            a,b=get(i)
            standalone+=check_gt(i,old[i].name,a,b,targets)
        print('Checked standalone CS lines',standalone)
        conversations=Counter()
        for i in sorted(packed.intersection(range(11951,12017))):
            a,b=get(i)
            assert old[i].name==f'GH_{i-11950:03d}.TXT'
            rows=list(corpus.scan(str(i),old[i].name,a))
            if i==11990:
                # A stray full stop makes this header show up in the source inventory.
                header,=[r for r in rows if r['kind']=='command']
                assert header['id']=='11990:002fce' and header['id'] not in targets
                marker='320,。'.encode('932')
                assert a.splitlines().count(marker)==b.splitlines().count(marker)==1
                rows.remove(header)
            assert rows
            for r in reversed(rows):
                p=int(r['id'][6:],16)
                en=targets[r['id']].encode('932')
                jp=r['jp'].encode('932')
                assert r['kind']=='dialogue' and a[p-1]==9 and a[p:p+len(jp)]==jp,r['id']
                assert not re.search(rb'[\0\r\n\t]',en),r['id']
                a=a[:p]+en+a[p+len(jp):]
            assert b==b''.join(s for s in a.splitlines(True) if not s.startswith(b'/*')),i
            assert re.findall(rb'(?m)^\d+[,:]',a)==re.findall(rb'(?m)^\d+[,:]',b)
            conversations['files']+=1
            conversations['rows']+=len(rows)
        print('Checked everyday conversations',dict(conversations))
        for i,count in {**school.FIELDS,**school.DIALOGUE}.items():
            a,b=get(i)
            rows=list(corpus.scan(str(i),old[i].name,a))
            edits=[r for r in rows if r['id'] in targets]
            assert len(edits)==count and (i in school.FIELDS or rows==edits)
            for r in reversed(edits):
                p=int(r['id'][6:],16)
                en=targets[r['id']].encode('932')
                assert a[p-1]==(34 if i in school.FIELDS else 9),r['id']
                assert not re.search(br'[\0\r\n]',en),r['id']
                a=a[:p]+en+a[p+len(r['jp'].encode('932')):]
            if i in (13167,13169,13172):
                # Undo only the additions to local display variables before
                # comparing all other statements and portrait references.
                def statements(buf):
                    return [l.lstrip() for l in buf.splitlines() if l.strip() and not l.lstrip().startswith(b'#')]
                before=statements(a)
                after=statements(b)
                people=load(WORK/'glossary/characters.json')
                for row in people:
                    after.remove(f'if( gyname == "{row["jp"]}" ){{ gyname = "{row["en"]}"; }}'.encode('932'))
                binding,=[s for s in after if s.startswith(b'gyname = ')]
                after.remove(binding)
                expr={13167:b'$chr[ chara ].name',13169:'$chr["主人公"].name'.encode('932'),13172:b'chara'}[i]
                assert binding==b'gyname = '+expr+b';'
                if i==13167:
                    for jp,en in school.surnames().items():
                        after.remove(f'if( chara == "{jp}" ){{ chara = "{en}"; }}'.encode('932'))
                    after.remove(b'member_dummy[4] = chara;')
                    after=[s.replace(b'member_dummy[eisya]',b'chara').replace(
                        br'member_dummy[ 0 ] + ",\n"',b'member_dummy[ 0 ] + ", "').replace(
                        b'"%100A", player','"%100A", $chr["主人公"].family_name'.encode('932')) for s in after]
                assert before==[s.replace(b'gyname',expr) for s in after],i
            else:
                assert a==b,i
        print('Checked school event dialogue',sum(school.DIALOGUE.values()),'fields',sum(school.FIELDS.values()))
        telescope=Counter()
        for i in range(13040,13165):
            a,b=get(i)
            rows=list(corpus.scan(str(i),old[i].name,a))
            assert old[i].name.startswith('TELESCO') and rows
            for r in reversed(rows):
                p=int(r['id'].split(':')[1],16)
                en=targets[r['id']].encode('932')
                assert a[p-1]==9 and not re.search(br'[\0\r\n]',en),r['id']
                a=a[:p]+en+a[p+len(r['jp'].encode('932')):]
            assert a==b,i
            telescope['rows']+=len(rows)
        story=Counter()
        for i in sorted(packed.intersection({12106,12108,12109,12110,12113,12115,12116,12119,12123,12124,12126,12128,12133,12134,*range(12136,13040)})-{12259,12260,12572}):
            a,b=get(i)
            story[old[i].name[-3:]]+=check_gt(i,old[i].name,a,b,targets)
        print('Checked character scenes and menus',dict(story))
        check_event_coverage(old,get,targets)
        title_calls=re.compile(rb'\btitle\s*\(\s*"([^"]+)"')
        captions=set()
        for i in (12120,12133,12381,12743):
            a,b=get(i)
            def active(data):
                return re.sub(rb'(?m)#[^\r\n]*',lambda m:b' '*len(m[0]),data)
            keys=[f'{i}:{m.start(1):06x}' for m in title_calls.finditer(active(a))]
            assert title_calls.findall(active(b))==[targets[k].encode('932') for k in keys]
            captions.update(keys)
        assert len(captions)==15 and '12381:0030ac' in captions
        print('Checked event title captions',len(captions))
        for i in (12137,12215,12261,12296,12381,12505,12530,12598,12657,12841,12911,12976):
            a,b=get(i)
            edits=[r for r in corpus.scan(str(i),old[i].name,a) if r['id'] in targets and
                   r['id'] not in captions and
                   re.findall(rb'(?m)^(\w+):',a[:int(r['id'][6:],16)])[-1].startswith(b'telesco')]
            assert edits and len(edits)%3==0
            # check_gt already compared the complete script and every translated quote.
            telescope['choices']+=len(edits)//3
        assert telescope==dict(rows=759,choices=24)
        print('Checked telescope',dict(telescope))
        for i,count in {**cinema.MOVIES,**cinema.TERMINALS,13202:5}.items():
            a,b=get(i)
            edits=[r for r in corpus.scan(str(i),old[i].name,a) if r['id'] in targets]
            assert len(edits)==count
            for r in reversed(edits):
                p=int(r['id'].split(':')[1],16)
                en=targets[r['id']]
                if i in cinema.MOVIES:
                    assert r['kind']=='cinematic' and (a[p-1]==9 or r['jp'].startswith('【'))
                    assert cinema.PARTS.findall(r['jp'])==cinema.PARTS.findall(cinema.expand(en))
                    en=cinema.expand(en)
                a=a[:p]+en.encode('932')+a[p+len(r['jp'].encode('932')):]
            if i in cinema.MOVIES:
                if i==13382:
                    a=b''.join(b';===\r\n' if line.startswith(b';=======') else line for line in a.splitlines(True))
                assert a==b.replace(br'\n',b' '),i
                assert cinema.DYNAMIC.findall(a.decode('932'))==cinema.DYNAMIC.findall(b.decode('932'))
                widths=load(WORK/'ui/widths.json')['24']
                for row in edits:
                    for line in cinema.sample(cinema.wrap(targets[row['id']])).split(r'\n'):
                        assert sum(widths[ord(c)-32] if ' '<=c<='~' else 24 for c in line)<=544
            else:assert a==b,i
        print('Verified',sum(cinema.MOVIES.values()),'movie fields, ten terminal strings and timeout')
        for i,count in ((13354,11),(13358,10)):
            a,b=get(i)
            edits=[r for r in corpus.scan(str(i),old[i].name,a) if r['id'] in targets]
            assert len(edits)==count
            for r in reversed(edits):
                p=int(r['id'].split(':')[1],16)
                assert a[p-1]==9 and r['kind']=='cinematic' and r['jp'].strip()
                v=targets[r['id']].encode('ascii')
                assert v and not any(c in v for c in b'\0\r\n;')
                a=a[:p]+v+a[p+len(r['jp'].encode('932')):]
            assert a==b
            print('Checked',old[i].name,count,'narration lines, all command bytes intact')
        hints=0
        for i in range(13179,13200):
            a,b=get(i)
            assert old[i].name==f'HINT{i-13178:03}.TXT'
            rows=list(corpus.scan(str(i),old[i].name,a))
            source=[v for v in a.splitlines(True) if not v.startswith(b'/*')]
            actual=b.splitlines(True)
            assert len(source)==len(actual)
            pending=iter(rows)
            for u,v in zip(source,actual):
                if not u.startswith(b'\t'):
                    assert u==v
                    continue
                r=next(pending)
                assert r['jp'].encode('932')==u.strip()
                assert u[:1]==v[:1] and u[-2:]==v[-2:]
                assert v.strip().decode('932').replace(r'\n',' ')==targets[r['id']]
                hints+=1
            assert next(pending,None) is None
        assert hints==142
        print('Checked hint records',hints)
        quest,unchanged=get(13200)
        assert quest==unchanged
        pairs={}
        for match in re.finditer(rb'(?m)^\s*qu\d+\s+"([^"]+)"',quest):
            pairs[match[1]]=targets[f'13200:{match.start(1):06x}'].encode('ascii')
        assert len(pairs)==9
        glossary=load(WORK/'glossary/visitors.json')
        items,after=get(11929)
        build.item_text.verify(items,after,targets)
        ee=readat(out,*build.MAIN['SCPS_151.10'])
        assert ee[0x1ff8a8-build.vwf.BASE:0x1ff8ac-build.vwf.BASE]==bytes.fromhex('08000224')
        widths=load(WORK/'ui/widths.json')['24']
        for k in load(TR/'area_labels.json'):
            if 'free:0cc7e0'<=k<='free:0cc9c0':
                assert sum(widths[ord(c)-32] for c in targets[k])<=192,k
        pos=build.display.TABLE-build.vwf.BASE
        lookup={}
        while ee[pos]:
            n,m=ee[pos:pos+2]
            pos+=2
            lookup[ee[pos:pos+n]]=ee[pos+n:pos+n+m]
            assert ee[pos+n+m]==0
            pos+=n+m+1
        _,large_font=get(build.font_bank.FONT)
        extended=build.font_bank.read_labels(large_font)
        assert not lookup.keys()&extended.keys()
        lookup.update(extended)
        if 'ee:2905d0' in targets:
            p=0x2905d0
            title=ee[p:ee.index(0,p)]
            assert title=='コマンド選択'.encode('932') and extended[title]==b'Commands'
            names={jp:en for jp,en in school.surnames().items() if jp not in ('青の厚志','紅・エステル・ヴァラ','森')}
            for jp,en in names.items():assert lookup[jp.encode('932')]==en.encode('ascii'),jp
            assert lookup['森'.encode('932')]==b'Forest'
            print('Verified command title and',len(names),'result surnames')
        import result_labels
        result_labels.verify(lookup,widths)
        if 'ee:28119c' in targets:
            import support_cast
            support_cast.verify(ee,extended,targets)
        if cs_chat.START in targets:
            cs_chat.check(get(11906)[0],targets,lookup)
        if '11808:000059' in targets or '11810:000057' in targets:
            import cs_actions as sunday
            sunday.check_sunday(get(11906)[1],lookup)
        if build.cs_bytecode.cs_jealousy.START in targets:
            build.cs_bytecode.cs_jealousy.check(src,old,lookup)
        if build.cs_bytecode.cs_work.START in targets:
            import cs_together
            cs_together.check(src,old,lookup)
        item_names=load(WORK/'glossary/items.json')
        assert len(item_names)==489
        for row in item_names:
            k,jp=row['id'],row['jp'].encode('932')
            assert items.startswith(jp,int(k.split(':')[1],16))
            assert extended[jp]==targets[k].encode('ascii')==row['en'].encode('ascii')
        print('Verified all 489 inventory labels and unchanged internal fields')
        free=readat(out,*build.MAIN['OVL_FREE.BIN'])
        if 'ee:2929a8' in targets:
            cb=build.cs_bytecode
            script=get(11906)[0]
            p,q=next((p,q) for j,p,q in cb.sections(11906,script) if j==cb.cs_lunch.SLOT)
            cb.cs_lunch.check_lookup(cb.parse(script[p:q]),lookup)
            edits={m:{k:v for k,v in targets.items() if k.startswith(m+':')} for m in ('free','ee')}
            dining=cb.cs_lunch.dining({'free':free,'ee':ee},edits)
            assert all(lookup[k.encode('932')]==v.encode('ascii') for k,v in dining.items())
            print('Verified 38 dining labels, six lunch items and Cafeteria')
        if '00033:00105a' in targets:
            hits=Counter()
            for i in [33]+[i for i in sorted(packed) if old[i].name.endswith('_SIGN.DBX')]:
                a,b=get(i)
                assert a==b
                for row in corpus.scan(f'{i:05}',old[i].name,a):
                    k=row['id']
                    if k not in targets:
                        assert i==33
                        continue
                    jp=row['jp'].encode('932')
                    assert lookup[jp]==targets[k].encode('ascii')
                    hits[jp]+=1
            assert sum(hits.values())==135
            for key in ('ee','free'):
                a=readat(src,*build.MAIN[corpus.EXE[key]])
                for k in targets:
                    if not k.startswith(key+':'):continue
                    if k not in ('ee:28fae8','ee:28faf0','free:0c8a40') and not 'free:0cc7e0'<=k<='free:0cc9d0':continue
                    p=int(k.split(':')[1],16)
                    jp=a[p:a.index(0,p)]
                    if 'free:0cb2c8' in targets and 'free:0cc7e0'<=k<='free:0cc9d0':
                        import campus_map
                        field=next(f for f,_,q in campus_map.fields(a) if q==p)
                        q=next(q for f,_,q in campus_map.fields(free) if f==field)
                        assert campus_map.string(free,q)==targets[k].encode('ascii')
                    else:
                        assert (ee if key=='ee' else free).startswith(jp+b'\0',p)
                    assert lookup[jp]==targets[k].encode('ascii')
                    hits[jp]+=1
            assert sum(hits.values())==164 and len(hits)==59
            print('Verified 164 map, sign and UI entries, 59 labels and original keys')
        glossary['search']=[r for r in glossary['clover']+glossary['lost']
                            if r['id'] in {'11929:00a81c','11929:004c6d'}]
        ceremony,_=get(11531)
        _,eris=get(12261)
        assert eris.count(b'set_txtchg("%001E", item_name);')==2
        assert eris.count(b'get_item(item_name, "pas", 0);')==1
        for row in glossary['cookies']:
            assert eris.count(b'item_name = "'+row['jp'].encode('932')+b'";')==1
        print('Verified cookie inventory keys, substitutions and award')
        for group in ('people','roles','items','lost','clover','faction','school','spirit','errands','supplies','war','cookies','crafts'):
            for row in glossary[group]:
                k,jp=row['id'],row['jp'].encode('932')
                original_keys={'11929':items,'ee':ee,'free':free,'11531':ceremony}
                assert original_keys[k.split(':')[0]].startswith(jp,int(k.split(':')[1],16))
                assert lookup[jp]==targets[k].encode('ascii')
        assert all(lookup[k]==v for k,v in pairs.items())
        captions=load(WORK/'glossary/terms.json')['story']
        # Count quoted talk_gt actor arguments before and after recompiling.
        speaker=re.compile(r'talk_gt\s*\(\s*"[^"]+"\s*,\s*"[^"]+"\s*,\s*"([^"]+)"')
        def speaker_keys(data):
            return speaker.findall(re.sub(r'(?m)#[^\r\n]*','',data.decode('932')))
        calls=Counter()
        for i in range(12104,13040):
            if not old[i].name.endswith('.AQA'):continue
            before,after=map(speaker_keys,get(i))
            assert before==after,i
            calls.update(before)
        assert {k for k in calls if k.encode('932') not in lookup}=={'pas','主人公'}
        for jp in build.gt.EXTRA_SPEAKERS:
            assert calls[jp] and lookup[jp.encode('932')]==captions[jp].encode('ascii')
        assert sum(calls[k] for k in build.gt.EXTRA_SPEAKERS)==70
        print('Verified',sum(calls.values()),'quoted character speaker arguments including 70 new captions')
        _,mob=get(12119)
        for jp in ('一般男子生徒','一般女子生徒','民間人・男性','民間人・女性','民間人・子供'):
            assert ('mname = "'+jp+'";').encode('932') in mob
            assert lookup[jp.encode('932')]==captions[jp].encode('ascii')
        for jp,en in school.surnames().items():
            local=f'if( moblabel == "{jp}" ){{ moblabel = "{en}"; }}'.encode('932')
            assert local in mob or lookup[jp.encode('932')]==en.encode('ascii')
        assert '⊃①'.encode('932') in get(12554)[1]
        print('Verified civilian names, speaker captions and button icon')
        _,auto=get(12110)
        assert 'talk_gt("gt_nogu_007", "024", "達成条件" );'.encode('932') in auto
        assert lookup['達成条件'.encode('932')]==b'Objective'
        assert b'if( sinrai_cnt >= 8 )' in auto and b'day <= 830' in auto
        assert '.eva["信頼", cast1 ] >= 300'.encode('932') in auto
        print('Verified Noguchi quest caption, deadline and Trust threshold')
        _,mai=get(12442)
        assert 'if( cast1 == "青の厚志" )'.encode('932') in mai
        assert 'str = $chr["pas"].name + "・" + "芝村　舞";'.encode('932') in mai
        assert b'talk_gt("gt_mai_106", "010", str );' in mai
        assert lookup['青の厚志・芝村　舞'.encode('932')]==b'Atsushi & Mai'
        print('Verified duet caption, route and speaker binding')
        _,hiro=get(12113)
        _,kaen=get(12368)
        assert '"提督"'.encode('932') in hiro and lookup['提督'.encode('932')]==b'Admiral'
        assert 'get_item( "ちょっとＨなビデオ", "主人公", 0 );'.encode('932') in kaen
        print('Verified Admiral and Kaen gift keys')
        for i in (12106,12126):
            _,script=get(i)
            for label in ('プルム','幻獣','幻獣部下','？？？'):
                key=label.encode('932')
                assert b'"'+key+b'"' in script and lookup[key]==captions[label].encode('ascii')
            assert lookup['中山　千恵'.encode('932')]==b'Chie Nakayama'
        print('Verified both reunion scripts and four display names')
        for k in build.hint_args.STATES:
            off=int(k[3:],16)
            assert lookup[ee[off:ee.index(0,off)]]==targets[k].encode('ascii')
        print('Verified visitor, role and item lookup, ELF free bytes',0x388200-build.vwf.BASE-pos-1)
        rule=rb'if\( objct == "([^"]+)" \) \{\r\n\tobjct = "([^"]+)";\r\n\}\r\n'
        for x in old:
            if x.name not in build.SCENE_SCRIPTS:continue
            a,b=get(x.id)
            left,right=corpus.sections(a),corpus.sections(b)
            assert len(left)==len(right)>0
            matches=0
            quest_blocks=0
            for part,((p,q),(m,n)) in enumerate(zip(left,right)):
                original_part=a[p:q]
                updated=b[m:n]
                assert original_part.endswith(b'\0') and updated.endswith(b'\0')
                # Reconstruct each section independently in forward source order.
                parts=[]
                start=p
                for r in corpus.scan(str(x.id),x.name,a):
                    offset=int(r['id'].split(':')[1],16)
                    if not p<=offset<q or r['id'] not in targets:continue
                    if r['id']=='11531:000365':
                        assert original_part.count(b'cast5 = "'+r['jp'].encode('932')+b'";')==1
                        continue
                    assert a[offset-1]==34 and start<=offset
                    parts.extend([a[start:offset],targets[r['id']].encode('932')])
                    start=offset+len(r['jp'].encode('932'))
                    matches+=1
                expected=b''.join(parts)+a[start:q]
                if x.id in build.HINT_SCENES:
                    expected=b''.join(line for line in expected.splitlines(True)
                                      if not line.lstrip().startswith(b'#'))
                    if part==2:
                        var,=re.findall(rb'(obj\w+) = \$cau\[',expected)
                        pattern=rule.replace(b'objct',var)
                        rows=list(re.finditer(pattern,updated))
                        assert len(rows)==9 and {r[1]:r[2] for r in rows}==pairs
                        assert rows[-1].end()-rows[0].start()==sum(len(r[0]) for r in rows)
                        first=updated.index(b'set_txtchg( "%001C", '+var+b' );')
                        assert first==rows[-1].end()<updated.index(b'talk_hint(0);')
                        updated=re.sub(pattern,b'',updated)
                        quest_blocks+=1
                if x.id in (11405,11416,11418,11431,11433,11435,11456) and part==1:
                    token,var=(b'I',b'obj1') if x.id==11405 else (b'D',b'obj2')
                    jp,=re.findall(var+rb' = "([^"]+)";',original_part)
                    marker=b'set_txtchg( "%001'+token+b'", shown );'
                    code=b'shown = "'+lookup[jp]+b'";\r\n\t\t'+marker
                    assert updated.count(code)==1
                    updated=updated.replace(code,marker.replace(b'shown',var))
                if x.id in build.QUEST_SCENES:
                    expected=b''.join(line for line in expected.splitlines(True)
                                      if not line.lstrip().startswith(b'#'))
                    rules=list(re.finditer(rule,updated))
                    if rules:
                        quest_blocks+=1
                        assert len(rules)==len(pairs)
                        assert {m[1]:m[2] for m in rules}==pairs
                        assert rules[-1].end()-rules[0].start()==sum(len(m[0]) for m in rules)
                        token=b'%001C' if x.id==11105 else b'%001A'
                        assert updated[rules[-1].end():].lstrip().startswith(b'set_txtchg( "'+token+b'", objct );')
                        if x.id==11105:assert b'talk_sc( "001","011", cast2 );' in updated
                        updated=re.sub(rule,b'',updated)
                lost_parts={11223:(2,),11226:(1,3,4,5),11229:(1,2),11232:(1,2)}
                if x.id==11211 or x.id in lost_parts:
                    expected=b''.join(line for line in expected.splitlines(True) if not line.lstrip().startswith(b'#'))
                if x.id in (11326,11329,11332,11335,11338) and part:
                    jp,=re.findall(rb'item = "([^"]+)";',original_part)
                    code=b'shown = "'+lookup[jp]+b'";\r\n\t\tset_txtchg( "%001I", shown );'
                    assert updated.count(code)==1
                    updated=updated.replace(code,b'set_txtchg( "%001I", item );')
                if x.id in (11241,11243) and part==3:
                    place=b'behind the school' if x.id==11241 else b'at the school gate'
                    marker=b'place = "'+place+b'";\r\n\t\t'
                    assert updated.count(marker)==1
                    assert updated.split(marker)[1].startswith(b'set_txtchg( "%001P", place );')
                    updated=updated.replace(marker,b'')
                if ((x.id in (11197,11200) and part in (1,2)) or (x.id==11211 and part in (1,3,4))
                        or (x.id==11243 and part in (3,4,5))
                        or part in lost_parts.get(x.id,())):
                    group,token,var=('items',b'I',b'item') if x.id==11211 else ('people',b'D',b'cast4')
                    if x.id in lost_parts:group,token,var='lost',b'I',b'item'
                    if x.id==11243:group,token,var='search',b'I',b'item'
                    pattern=rb'if\( shown == "([^"]+)" \) \{\r\n\tshown = "([^"]+)";\r\n\}\r\n'
                    rows=re.findall(pattern,updated)
                    assert len(rows)==len(glossary[group])
                    assert dict(rows)=={r['jp'].encode('932'):targets[r['id']].encode('ascii') for r in glossary[group]}
                    marker=b'set_txtchg( "%001'+token+b'", shown );'
                    surround=b'shown = '+var+b';\r\n'+marker
                    updated=re.sub(pattern,b'',updated)
                    assert updated.count(surround)==1
                    updated=updated.replace(surround,marker.replace(b'shown',var))
                assert expected==updated,(x.name,part)
            assert quest_blocks==int(x.id in build.QUEST_SCENES or x.id in build.HINT_SCENES)
            print(x.name,len(left),'sections',matches,'arguments verified')
        import battle_text
        radio={k:v for k,v in targets.items() if '03182'<=k[:5]<='03258'}
        if radio:
            checked=0
            for i in sorted({int(k[:5]) for k in radio}):
                checked+=battle_text.verify(i,old[i].name,*get(i),radio)
            assert checked==len(radio)
            px,n=battle_text.measure(radio)
            assert px<=544 and n<=46
            print('Verified',checked,'battle text fields and unchanged message structure')
        if '13317:001796' in targets:
            import staffroll
            commands,actual=get(13316)
            assert commands==actual
            staffroll.verify(*get(staffroll.MEMBER),targets,commands)
        a,b=get(13319)
        def fixed(data):
            return [s for s in data.splitlines() if not s.startswith(b'\t') or not s.strip()]
        assert fixed(a)==fixed(b) and len(a.splitlines())==len(b.splitlines())
        for r in corpus.scan('13319',old[13319].name,b):
            if r['kind']=='cinematic':assert not r['jp'].strip(),r['id']
        print('D-04 command lines intact, no Japanese biography text found')

def show(rows, targets, key, number, context):
    group = [r for r in rows if r['kind']=='dialogue' and r['id'].split(':')[0]==key]
    first = (number-1)*80
    if first < 0 or first >= len(group) or context<0:
        raise SystemExit('Choose an existing file and one-based slice number with nonnegative context.')
    stop = min(first+80,len(group))
    visible = range(max(first-context,0),min(stop+context,len(group)))
    print(group[0]['file'], 'slice',number,'of',(len(group)+79)//80,'rows',stop-first,'including context',len(visible))
    for n in visible:
        r=group[n]
        print('*' if first<=n<stop else '-',r['id'],r['part'],r['event'],r['cue'],r['jp'],targets.get(r['id'],''))

def moon_variants(targets):
    """Exercise all four text-assembly branches used by event 901."""
    key='12572:006030'
    if key not in targets:
        return
    with original().open('rb') as f:
        x=archive(f)[12120]
    changes={k:v for k,v in targets.items() if k.startswith('12120:')}
    script=build.patch('12120',x.name,x.path.read_bytes(),changes).decode('932')
    branches=re.findall(r'(?m)^\s*txt_cast\s*=\s*(.*?);',script)
    assert len(branches)==4
    names=['Hikomuro','Shinoyama','Ishizuka','Yamamoto']
    for size,expr in enumerate(reversed(branches),1):
        values={'cast7':names[1],'cast8':names[2],'cast9':names[3]}
        terms=[part.strip() for part in expr.split('+')]
        tail=''.join(values[t] if t in values else t[1:-1] for t in terms)
        s=targets[key].strip('<>').replace('%001D',names[0]).replace('%001E',tail)
        expected=', '.join(names[:size-1])+' and '+names[size-1] if size>1 else names[0]
        assert s.replace('\\n',' ').startswith(expected+(' sit ' if size>1 else ' sits ')),s
        yield s.replace('\\n','\n')

def check_cs_orders(targets):
    """Render the substituted orders, including the two concatenated suffixes."""
    widths=load(WORK/'ui/widths.json')['24']
    def fields(a,b):
        return [targets[k] for k in sorted(targets) if '11906:'+a<=k<='11906:'+b]
    skills=fields('00de12','00df00')
    stats=fields('00e1a8','00e547')
    assert len(skills)==18 and len(stats)==9
    suffix=''.join(fields('00df6f','00df78'))
    assert suffix==' skill training'
    assert targets['11833:001194']=='<'+targets['11906:00dd6a']+'>'
    values=[s+suffix for s in skills]+stats
    assert len(set(values))==27
    measures=[]
    for value in values:
        text=targets['11833:0011cb'].strip('<>').replace('%202A',value)
        assert value in text and '%' not in text
        px=sum(widths[c-32] for c in text.encode('ascii'))
        assert px<=544 and len(text)<=46,text
        measures.append((px,len(text),text))
    print('Verified 27 order descriptions, widest',max(measures))

def check_cs_answers(targets):
    """Exercise the alternative values from the three compiled talk calls."""
    widths=load(WORK/'ui/widths.json')['24']
    peak=(0,0,'')
    results=Counter()
    def render(key,token,value):
        line=build.hint_args.typeset(key,targets[key].strip('<>')).replace(token,value)
        return cs_parallel.sample(key,line).split(r'\n')
    for token,start,stop,rows,count in [
        ('%094C','04143d','0414ab',['11824:002a17','11824:002a32'],9),
        ('%094A','041dbf','041dbf',['11822:0029c5','11822:0029dd','11822:0029f5'],1),
        ('%094B','042046','042271',['11823:0027e2','11823:0027f7'],32),
    ]:
        values=[v for k,v in targets.items() if '11906:'+start<=k<='11906:'+stop]
        assert len(values)==count and any(token in targets[k] for k in rows)
        if token=='%094A':
            assert values==['you']
            values.append('Masatoshi Fukazawa')
        for value in values:
            lines=[r for k in rows for r in render(k,token,value)]
            assert 1<=len(lines)<=3 and any(value in r for r in lines)
            for line in lines:
                assert '%' not in line
                px=sum(widths[c-32] for c in line.encode('ascii'))
                assert px<=544 and len(line)<=46,(token,line)
                peak=max(peak,(px,len(line),rows[0]))
            results[token]+=1
    if build.cs_bytecode.TOPIC_START in targets:
        topics=[v for k,v in targets.items() if '11906:0bc6ec'<=k<='11906:0bcc72']
        assert len(topics)==len(set(topics))==20
        for key in ('11753:00254c','11753:00257e'):
            template=build.hint_args.typeset(key,targets[key].strip('<>'))
            assert template.count('%170A')==1
            for topic in topics:
                lines=template.replace('%170A',topic).split(r'\n')
                assert 1<=len(lines)<=3
                for line in lines:
                    px=sum(widths[c-32] for c in line.encode('ascii'))
                    assert px<=544 and len(line)<=46,(key,line)
                    peak=max(peak,(px,len(line),key))
                results['%170A']+=1
    print('Verified CS answer variants',dict(results),'widest',peak)

def check(rows, targets, stress=False):
    pairs=kerning.pairs()
    def pixels(line):
        codes=list(map(ord,line))
        width=sum(widths[c-32] if 32<=c<=126 else 24 for c in codes)
        return width+sum(kerning.shift(pairs,a,b) for a,b in zip(codes,codes[1:]))
    bounds={} if stress else scenario_bounds(targets)
    if bounds:
        print('Modeled dynamic scenario rows',len(bounds),'(use --stress for 20 wide glyphs per role)')
    widths=load(WORK/'ui/widths.json')['24']
    assert len(widths)==96
    for path in TR.glob('*.en.json'):
        local=path.with_name(path.name.replace('.en.json','.json'))
        if local.exists():
            assert load(local)==load(path), f'Stale export {path}'
    counts=Counter()
    measured=[]
    for r in rows:
        key=r['id']
        if key not in targets:
            continue
        v=targets[key]
        assert build.TOKEN.findall(r['jp'])==build.TOKEN.findall(v),key
        assert v and '\0' not in v and v.encode('932').decode('932')==v,key
        counts[r['kind']]+=1
        if r['kind']!='dialogue':
            continue
        # Use a conservative 20 wide glyphs per generic name, and the actual
        # AQA joiners for the roster. The lead plane is the longer Z option.
        s=v.strip('<>▽').replace('%A','W'*20)
        if r['file'].startswith('HINT') and r['file'].endswith('.TXT'):
            s=build.hint_args.typeset(key,s)
            variants=[build.hint_args.sample(s).replace(r'\n','\n')]
        elif key.split(':')[0].isdigit() and int(key.split(':')[0]) in school.DIALOGUE:
            variants=[school.sample(key,s)]
        elif key[:5] in cs_chat.MEMBERS:
            variants=[cs_chat.sample(key,build.hint_args.typeset(key,s)).replace(r'\n','\n')]
        elif key[:5] in cs_actions.MEMBERS:
            line=build.hint_args.typeset(key,v.strip('<>▽▼'))
            variants=[cs_actions.sample(key,line,True).replace(r'\n','\n')]
        elif key.split(':')[0] in cs_parallel.MEMBERS:
            variants=[cs_parallel.sample(key,build.hint_args.typeset(key,s),targets).replace(r'\n','\n')]
        elif key.split(':')[0] in build.gt.SAMPLES:
            variants=[build.gt.role_sample(s,key.split(':')[0])]
        elif key=='11858:0000af':
            variants=[s.replace('%130A',targets[k]) for k in build.cs_bytecode.cs_tv.PROGRAM_KEYS]
        elif key in bounds:
            variants=[v.replace(r'\n','\n') for v in sorted(bounds[key])]
        elif key=='12572:006030':
            variants=list(moon_variants(targets))
        elif key.startswith('12572:'):
            s=build.hint_args.typeset(key,s).replace(r'\n','\n')
            variants=[re.sub(r'%001[A-J]','W'*20,s.replace('%001Z','the lead plane'))]
        else:
            member=key.split(':')[0]
            if member in TIME_LIMITS:
                s=s.replace('%001T',str(TIME_LIMITS[member]))
            s=build.hint_args.typeset(key,s).replace(r'\n','\n')
            variants=[re.sub(r'%(?:001|348|090|050|085|023|042)[A-FIP]','W'*20,s)]
        for value in variants:
            if '%' in value:
                raise ValueError(('Unchecked expansion',key))
            px=max(pixels(line) for line in value.split('\n'))
            n=max(len(line.encode('932')) for line in value.split('\n'))
            measured.append((px,n,key))
            if len(variants)>1 and key not in bounds:
                print('Roster sample',ascii(value),px,'px',n,'bytes')
            if px>544 or n>46:
                print('Check layout',key,px,'px',n,'bytes')
    assert sum(counts.values())==len(targets)
    print('Checked',len(targets),dict(counts))
    if measured:
        print('Widest dialogue estimate (pixels, bytes, ID)',max(measured))
        print('Longest by byte count',max(n for _,n,_ in measured))

if __name__=='__main__':
    if not __debug__:
        sys.exit('Assertions required')
    p=argparse.ArgumentParser()
    p.add_argument('--sections',action='store_true')
    p.add_argument('--stress',action='store_true',help='Test generic scenario variables with 20 Ws each')
    p.add_argument('--endings',action='store_true')
    p.add_argument('--assets',action='store_true')
    p.add_argument('--slice',nargs=2,metavar=('FILE_ID','NUMBER'))
    p.add_argument('--context',type=int,default=5)
    a=p.parse_args()
    if a.sections:
        test_sections()
    rows=load(SRC/'rows.json')
    targets=build.translations()
    if a.endings:
        check_endings(targets)
    if a.assets:
        check_localized_assets(targets)
        overlay={k:v for k,v in targets.items() if k.startswith('btl:')}
        if overlay:
            import battle_overlay as ov
            ov.verify(ov.read(original()),ov.read(build.OUTPUT),overlay)
        if 'ee:2aa268' in targets:
            import hangar
            import postwar
            hangar.verify(postwar.read(original()),postwar.read(build.OUTPUT),targets,hangar.lookup(build.OUTPUT))
        if 'ee:2c1740' in targets:
            import equipment_catalog as catalog
            import postwar
            catalog.verify(postwar.read(original()),postwar.read(build.OUTPUT),targets)
        if 'ee:2b10f8' in targets:
            import combat_ui
            combat_ui.check_iso(build.OUTPUT,targets)
        if 'ee:2a6d10' in targets:
            import postwar
            postwar.verify(postwar.read(original()),postwar.read(build.OUTPUT),targets)
        if 'free:0ce348' in targets:
            import daily_overlay as daily
            daily.verify(daily.read(original()),daily.read(build.OUTPUT),
                         {k:v for k,v in targets.items() if k.startswith('free:')})
    if a.slice:
        sys.stdout.reconfigure(encoding='utf-8')
        show(rows,targets,a.slice[0],int(a.slice[1]),a.context)
    else:
        check(rows,targets,a.stress)

