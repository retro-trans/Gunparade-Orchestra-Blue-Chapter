"""Compile first-impression captions and the squirrel's exchange branches."""
import re
import school
from gpo import load, WORK


# Quoted speaker names in character events. Keep their actor arguments intact.
EXTRA_SPEAKERS = ('水前寺丸','神社のとりさん','全員','石塚　弘・永野　英太郎','？？？？？','みんな',
                  '長老Ａ','長老Ｂ','長老Ｃ','鈴木　俊郎・武田　裕和','愛子','ウシガエル')

SAMPLES = {'12136','12151','12232','12245','12262','12267','12268','12270','12284','12377',
           '12524','12554','12684','12690','12733','12735','12738','12741','12786','12974','12977'}


def role_sample(text, member=None):
    # Long actor from the 25 introduction scripts and stress case for the
    # protagonist slot. Scipio's full display key exceeds the usual 18 letters.
    player = 'Scipio Numa Bufuricola'
    if member=='12977':
        return text.replace('%001E','Lieutenant Colonel')
    if member in ('12786','12974'):
        return text.replace('%001S',player)
    if member=='12741':
        return text.replace('%001A','Shimashima')
    if member in ('12733','12735','12738'):
        return text.replace('%001A',player)
    if member=='12554':
        return text.replace('%001A','Higashihara').replace('%001B','Big Bro')
    if member=='12524':
        text=text.replace('%001M',player)
        for suffix,short in zip('ABCD',('Shimashima','Masayoshi','Yasumitsu','Nakatoshi')):
            text=text.replace('%001'+suffix,short)
        return text
    if member=='12232':
        return text.replace('%001N',player)
    if member=='12245':
        return text.replace('%001N','Chie Nakayama').replace('%002N',player)
    if member in ('12262','12267','12268'):
        return text.replace('%001E',player)
    if member=='12270':
        return text.replace('%001E','Special Cookies')
    if member=='12284':
        return text.replace('%001A',player)
    if member=='12377':
        return text.replace('%001K',player)
    if member in ('12684','12690'):
        return text.replace('%001O',player)
    return text.replace('%001A','Yasumitsu Wakamiya').replace('%001B',player)

INTRO = re.compile(rb'(\bmess0[01]\s*=\s*)cast2\s*\+\s*("[^"]*";)')
CHOICE = re.compile(rb'\bselect3\s*\([^;]*\)\s*;')
CASE = re.compile(rb'\bcase\s+"([^"]+)":')
COMMENT = rb'(?m)^[ \t]*#[^\r\n]*'


def miyako_names(data):
    """Keep the player full name and fit the four friends on a single line."""
    roles=('ヒロイン','友人','仲間0','仲間1')
    roster=load(WORK/'glossary/characters.json')
    names={p['game_name']:p['en'].split()[0] for p in roster}
    assert len(set(names.values()))==len(names)==len(roster)==69
    assert not re.search(rb'\b(friendname|nameix)\b',data)
    original=[]
    setup=['nameix = 0;', 'while( nameix < 4 ){']
    bind=[]
    for n,(mark,role) in enumerate(zip('ABCD',roles)):
        expr=f'$chr["{role}"].name'
        original.append(f'set_txtchg("%001{mark}",{expr});')
        setup.append(f'if( nameix == {n} ){{ friendname = {expr}; }}')
        bind.append(f'if( nameix == {n} ){{ set_txtchg("%001{mark}",friendname); }}')
    for jp,en in names.items():
        assert en.isascii() and en.isalpha()
        setup.append(f'if( friendname == "{jp}" ){{ friendname = "{en}"; }}')
    # Use a bounded counter, like the roster walk in GY008. Only the
    # temporary display string changes. The original role expressions remain.
    old='\r\n\t\t'.join(original).encode('932')
    assert data.count(old)==1
    new='\r\n'.join(setup+bind+['nameix = nameix + 1;', '}']).encode('932')
    return data.replace(old,new)


def sara_name(data):
    """Use only a given name in Sara's last question. Leave cast1 intact."""
    before,rest=data.split(b'sara_010:')
    scene,end,after=rest.partition(b'return;')
    assert end and b'talk_gt("gt_sara_010"' in scene
    marker=b'set_txtchg( "%001A", cast1 );'
    assert scene.count(marker)==1 and not re.search(rb'\bsn\b',data)
    cast=load(WORK/'glossary/characters.json')
    names={p['game_name']:p['en'].split()[0] for p in cast}
    assert len(names)==len(cast)==69
    code=['sn=cast1;']
    for jp,en in names.items():
        assert en.isascii() and en.isalpha()
        code.append(f'if(cast1=="{jp}"){{sn="{en}";}}')
    code.append('set_txtchg( "%001A", sn );')
    return before+b'sara_010:'+scene.replace(marker,'\r\n'.join(code).encode('932'))+end+after


def shared_surnames():
    # Leave common one-character words and special full-name keys local.
    return {k:v for k,v in school.surnames().items()
            if len(k)>1 and len(v)>=8 and k not in ('紅・エステル・ヴァラ','青の厚志','シマシマ')}


def civilian_names(data):
    original=b'set_txtchg( "%001A", $chr[ cast1 ].family_name );'
    assert data.count(original)==1 and b'moblabel' not in data
    lines=['moblabel = $chr[ cast1 ].family_name;']
    shared=shared_surnames()
    for jp,en in school.surnames().items():
        if jp not in shared:
            lines.append(f'if( moblabel == "{jp}" ){{ moblabel = "{en}"; }}')
    lines.append('set_txtchg( "%001A", moblabel );')
    return data.replace(original,'\r\n'.join(lines).encode('932'))


def wakamiya_grade(data):
    # A spoken form for the salutation. The database and UI keys stay intact.
    old=b'set_txtchg("%001E",$chr["pas"].grade);'
    assert data.count(old)==1 and b'grlabel' not in data
    ranks=load(WORK/'glossary/terms.json')['spoken_ranks']
    assert len(ranks)==7
    lines=['grlabel = $chr["pas"].grade;']
    for jp,en in ranks.items():
        assert re.fullmatch('[A-Za-z ]+',en)
        lines.append(f'if( grlabel == "{jp}" ){{ grlabel = "{en}"; }}')
    lines.append('set_txtchg("%001E",grlabel);')
    return data.replace(old,'\r\n'.join(lines).encode('932'))


def compile_menu(name, source, result):
    if name=='GT_WAKA.AQA':
        result=wakamiya_grade(result)
    if name=='GTA_MOB.AQA':
        result=civilian_names(result)
    if name=='GT_MIYA.AQA':
        result=miyako_names(result)
    if name=='GT_SARA.AQA':
        result=sara_name(result)
    # Actor names are internal keys. Only the two local menu labels are
    # precomposed. Leave cast2, portrait arguments and evaluation keys alone.
    caption = INTRO.findall(source)
    if caption:
        actor = re.search(rb'#act\s*=\s*(\S+)',source)[1].decode('932')
        code = name.split('_')[1].split('.')[0].lower()
        person, = [p for p in load(WORK/'glossary/characters.json') if p['code_name']==code]
        assert person['jp'].replace('\u3000','')==actor, name
        fields = INTRO.findall(result)
        assert len(caption)==len(fields)==2 and person['en'].encode('ascii') in fields[1][1]
        result = INTRO.sub(rb'\1\2',result)
    if name=='GT_RISU.AQA':
        def options(buf):
            menu, = CHOICE.findall(buf)
            fields = re.findall(rb'"([^"]*)"',menu)
            assert len(fields)==5 and not fields[0]
            return fields[2:]
        table = dict(zip(options(source),options(result)))
        assert len(table)==len(set(table.values()))==3
        assert set(CASE.findall(result))==table.keys()
        result,n = CASE.subn(lambda m: m[0].replace(m[1],table[m[1]]), result)
        assert n==3
    result=re.sub(COMMENT,b'',result)
    if name=='GT_SARA.AQA':
        result=re.sub(rb'(?m)^\r\n',b'',result)
        assert len(result)<=len(source)
    return result
