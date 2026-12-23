"""Display-only samples for the short packed CS messages."""
import re

MEMBERS={str(i) for i in (
    11732,11734,11736,11738,11743,11745,11746,11747,11748,11749,11756,
    11757,11758,11768,11769,11774,11775,11776,11777,11779,11780,11781,
    11785,11786,11787,11788,11805,11806,11843,11847,11848,11849,
    11850,11851,11852,11853,11854,11856,11857,11870,11871,11872,
    11873,11874,11875,11877,11883,11886,11887,11888,11889,11890,
    11891,11892,11893,11894,11898,11899,11900,11901,11902,11778,
    11742,11804,11832,11855,11876,11885,11895,11896,11897,
    11766,11831,11861,11731,11796,11840,11752,11753,11833,11737,
    11789,11803,11864,11865,11866,11845,11773,
    11807,11812,11859,
    11841,11797,11819,11836,11837,11839,
    11735,11765,11783,11794,11799,
    11730,11754,11800,11825,11826,
    11744,11767,11791,11801,11827,
    11790,11802,11814,11815,11879,
    11750,11795,11816,
    11739,11829,11830,11838,11884,
    11755,11764,11834,11835,11842,
    11733,11772,11782,11793,11820,
    11784,11817,11818,11792,
    11741,11771,11798,11880,11881,11828,11808,11809,11810,11867,11868,
    11811,11813,11844,11869,11878,11846,11760,11860,11862,11863,11751)}


def sample(key,text,stress=False):
    member=key[:5]
    assert member in MEMBERS
    name='Scipio Numa Bufuricola'
    # The longest reviewed English item name is 25 bytes.
    # Stress the full 30 bytes too. The item and course translations
    # are examples, not replacements for the actual engine labels.
    item='Ｗ'*15 if stress else 'Secret Yakisoba Bun'
    values=dict.fromkeys(('014A 016A 017A 018A 030A 030B 047A 053A 136A 139B 141B '
                          '157B 311A 325B 327A 328A 328B 329A 371B 371C 372B '
                          '115B 125A 125B 144A 145A 158B 164A 164B 166A 167A '
                          '004A 020B 073A 148A 174A 305A 305B 306A 306B 950A A').split(),name)
    values['127A']="Lady Teacher's Socks?" if stress else "Sora Kojima's Socks"
    values.update({'434A':name,'093B':name,'093A':'2147483647' if stress else '999999',
                   '092A':'2147483647' if stress else '999999',
                   '198A':'2147483647' if stress else '999999',
                   '199A':'2147483647' if stress else '999999',
                   '156D':'Humanoid Tank Factory',
                   '003A':'12','003B':'31','003C':'Wed'})
    values.update(dict.fromkeys(('010A','011A','025A','160A'),name))
    values['170A']='dreams for the future'
    values['202A']='Synchronization skill training'
    values.update(dict.fromkeys(('048A','048B','049A','051A',
                                 '031A','033A','034A','044A','044B','045A','046A','046B',
                                 '055A','055B','333A','333B','334A',
                                 '005A','005B','006A','007A','035A','035B','036A','037A','037B',
                                 '098A','099A','100A','171A','171B','172A','173A','193A','194A',
                                 '038A','038B','039A','039B','040A','040B','042A','042B','043A','043B',
                                 '071A','071B','078A','079A','195A','390A','390B','390C','392A','393A',
                                 '022A','024A','057A','057B','058A','085A','144B','144C','163A','163B',
                                 '187A','187B','389A','389B',
                                 '004E','020A','074A','081A','081B','183A',
                                 '011B','050A','059A','060A','060B','092B',
                                 '114A','115A','156A','156B','156C','207A','209A',
                                 '027A','027B','065A','065B','072A','072B','095A','114C',
                                 '177A','177B','178A','203A','203B','204A','204B',
                                 '310D','430A','430B','924A',
                                 '005E','021A','023A','023B','348A','348B','348C','349A',
                                 '401A','402A','403A','403B','452A','453A','453B',
                                 '090A','090B','091A','184A','910A','910B','911A',
                                 '912A','912B','913A','913B',
                                 '018B','018C','018D','018E','018F','018G','018H','018I',
                                 '019A','019B','019C','070A','070B'),name))
    if not stress:values['048B']='Masatoshi Fukazawa'
    values.update(dict.fromkeys('075A 090C 114B 131A 132A 141A 142A 305C 306C'.split(),item))
    values.update({'157A':'Dexterity','140B':'Geography','140D':'4',
                   '140E':'Geography','028A':'Science, Health, Politics, Geography',
                   '146A':'Secret Yakisoba Bun','321A':'Calorie Counter Cell',
                   '325A':'World Affairs','327B':'999999','371A':'Four-Leaf Clover',
                   '371D':'Friendship','372A':'Charred Centipede','372C':'Stamina',
                   '373A':'Purple Seeds','922A':'Misshapen Chocolate','923A':'Special Cookies',
                   '926A':'Ordinary Painting','165A':'Supernatural','165B':'Intellectual',
                   '950B':'Friendship','950C':'decreased',
                   '326D':name,'326A':'Secret Meetings','326B':'2','326C':'3'})
    if member in ('11757','11758'):
        values['144A']='999999'
    if key in ('11891:000634','11891:000652'):
        values.update({'165A':'1','165B':'3'})
    if member=='11893' and key!='11893:000122':
        values['167A']='Slightly Sexy Swimsuit' if stress else 'Flirty Swimsuit'
    if key=='11891:00039d':
        values['165A']='Iron Stomach'
    if not stress:
        for token in ('030B','125B','371C','164A','305B','306B'):
            if text.count('%')>1 or token in ('305B','306B') or key=='11853:00009a' or key=='11853:0000e0':
                values[token]='Masatoshi Fukazawa'
    if key=='11835:0013b1':
        text=text.replace('%204',name)
    values.update(dict.fromkeys(('111A','113A','083A','208A','208B','117A'),name))
    if member in ('11751','11860','11862','11863'):
        values.update(dict.fromkeys('132A 133A 134A 135A 180A'.split(),name))
        values.update({'134B':'Japanese','135B':'Canadian','023Z':'Village Center'})
    if member in ('11760','11860'):
        values.update({'004E':name,'180A':name,'020A':name,
                       '032A':'Akebono Diner' if key=='11760:003bcd' else name,
                       '032B':item if stress else 'Deluxe Bento'})
    if member=='11846':
        values['118A']={'11846:000bc1':'World-Repelling Classics',
                        '11846:001b4a':'December'}.get(key,'Wednesday')
    if member in ('11808','11810'):
        values.update({'103A':name,'109A':name,'023Z':'Village Center'})
    if member=='11809':
        values.update({'108A':name,'032A':name,'032B':item if stress else 'Deluxe Bento'})
    if member in ('11841','11797','11819','11836','11837','11839'):
        values.update(dict.fromkeys('020A 020B 020C 922A 186A 186B 205B 055A 055B 191B 191C 206C 405B 406A 406B 085A 022A'.split(),name))
        values.update(dict.fromkeys('205A 191A 206A 206B 200A 200B 405A 406C'.split(),item))
        values['375A']='medical supplies' if stress else 'study aids'
        if not stress:
            values.update(dict.fromkeys('186A 055B 191C 406B'.split(),'Mizuho Kurano'))
            values.update(dict.fromkeys(('191B','406A'),'Masatoshi Fukazawa'))
            values.update(dict.fromkeys(('206B','200B'),'Spiked Bracelet'))
            if key=='11819:0029c5':values['186A']='Masatoshi Fukazawa'
    if member in ('11807','11812','11859'):
        values.update(dict.fromkeys('364A 364B 922A 131A 131B 007E 112A 097A 458B'.split(),name))
        if not stress:
            values.update(dict.fromkeys('364B 131B 035B 037B 038B 039B'.split(),'Mizuho Kurano'))
    if member=='11789':
        for prefix in ('369','382','383','384'):
            values.update(dict.fromkeys((prefix+s for s in 'ABC'),name))
            if not stress:
                values[prefix+'B']='Mizuho Kurano'
                values[prefix+'C']='Masatoshi Fukazawa'
    if member=='11803':
        values.update(dict.fromkeys('119A 119B 119C 120A 121A 122A 122B'.split(),name))
        if not stress:
            values.update(dict.fromkeys(('119C','122B'),'Mizuho Kurano'))
    if member=='11768':
        values.update({'310C':name,'310B':name,'310A':'Botanical Garden'})
    if member in ('11845','11773'):
        values.update({'310C':name,'316A':'Botanical Garden','316B':name,'045A':name})
    if member in ('11864','11866'):
        values.update(dict.fromkeys('103A 137B 138B 138E 138F'.split(),name))
        values.update({'136A':'Hip-Hop','137A':'Hip-Hop','138A':'Hip-Hop',
                       '138C':'10','138D':'10','138G':'10','138H':'Queen'})
        if key in ('11864:009cda','11866:00d289','11866:03620e'):values['138A']='18'
        if '11866:03620e'<=key<'11867:':
            values.update({'138B':'10','138C':name,'138D':name})
        if not stress:values['138F']='Mizuho Kurano'
    if member=='11865':
        values.update({'103A':name,'137A':'Hip-Hop','137B':name})
    if member=='11748':
        values.update({'020A':name,'020B':name,'020I':'Stylish Swimsuit','152A':name,'152B':name})
        if '11748:025b7e'<=key<'11748:026c66':
            values['152A']='Higashihara & Higashihara' if stress else 'Kurano & Fukazawa'
        if not stress:
            values.update({'020B':'Mizuho Kurano','152B':'Masatoshi Fukazawa'})
    if member=='11792':
        values.update({'391A':name,'391B':item,'391C':name})
        if not stress:
            values.update({'391A':'Mizuho Kurano','055B':'Masatoshi Fukazawa'})
            if key=='11792:00076e':values['391B']='Spirit of Samurai Scalpel'
    if member=='11818':
        values.update(dict.fromkeys(('185A','185B','090D','090E'),name))
        values.update({'185K':item,'185L':item})
        if not stress:
            values.update({'185L':'Spiked Bracelet','090B':'Masatoshi Fukazawa',
                           '090D':'Masatoshi Fukazawa','090E':'Mizuho Kurano'})
            if key in ('11818:005e3b','11818:005e78'):
                values['090A'],values['090B']=values['090B'],values['090A']
    if member=='11867':
        values.update(dict.fromkeys(('316B','103A','140B','141B'),name))
    if member=='11868':
        values.update({'103A':name,'140B':name})
    if member=='11828':
        # The two participants disagree in the last section. Use distinct
        # proof names there, but stress both with the longest name in check.
        values.update(dict.fromkeys('197A 915A 915B 104A 105A 105B 106A 106B 107A 089A 089B'.split(),name))
        if not stress:
            values.update(dict.fromkeys(('915A','105A','106A','089A'),'Masatoshi Fukazawa'))
    if member=='11878':
        values.update(dict.fromkeys(('150A','001A','001B'),name))
    if member=='11844':
        # CS116 reuses 326A for the instructor on acquisition and the skill on level-up.
        values['926A']=name
        if key=='11844:0053a9':
            values.update({'326A':name,'326B':'Synchronization'})
        elif key=='11844:0053d0':
            values.update({'326C':'2','326D':'3'})
        else:
            values.update({'326A':'Synchronization','326B':'2','326C':'3'})
    return re.sub(r'%(\d{3}[A-Z]|A)',lambda m:values[m[1]],text)


def check_sunday(data,lookup):
    """Resolve CS080/082 names and rendezvous locations through the actual label bank."""
    import cs_bytecode as cb
    for slot,start,person,locations in ((16,9,b'%103A',(95,101)),(17,12,b'%109A',(57,63))):
        a,b=next((a,b) for j,a,b in cb.sections(11906,data) if j==slot)
        rows=cb.parse(data[a:b])
        def at(i):return cb.cs_lunch.value(rows,i)
        assert at(start)==person
        tokens=[i+2 for i in range(len(rows)) if at(i)==b'set_txtchg']
        assert [at(i) for i in tokens]==[person,b'%023Z',b'%023Z',b'%085A',b'%022A']
        for i in (tokens[0],*tokens[-2:]):
            assert [at(i+j) for j in (3,4,5)]==[b'chr',b'act',b'name']
        assert tuple(i+2 for i in tokens[1:3])==locations
        assert [lookup[at(i)] for i in locations]==[b'Downtown',b'Village Center']
        if slot==17:
            assert at(174)==b'003_002' and lookup[at(176)]==b'Toshiro Suzuki'
            assert at(187)==b'003_001'
    print('Verified Sunday invitations, actor names and both meeting locations')

