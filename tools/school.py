"""School event layout, cast labels and sample values for SCPS-15110."""
import re
from gpo import WORK, load

FIELDS={13165:18,13167:48,13169:20,13172:19,13173:1,13175:1,13177:1}
DIALOGUE={13166:578,13168:577,13170:243,13171:289,13174:101,13176:97,13178:87}

def surnames():
    result={}
    for row in load(WORK/'glossary/characters.json'):
        jp=row['jp'].split('　')[0]
        en=row['en'].split()[-1] if '　' in row['jp'] else row['en']
        if row['id']==21:en='Atsushi'
        if row['id']==33:en='Huang'
        assert result.setdefault(jp,en)==en
    return result

def relay(data):
    # The original script already prepares display copies of the five names.
    # Keep member[] and player identifiers intact for portrait and stat logic.
    marker=b'chara = $chr[chara].family_name;'
    assert data.count(marker)==1
    code=marker+b'\r\n'
    for source,target in surnames().items():
        code+=f'if( chara == "{source}" ){{ chara = "{target}"; }}\r\n'.encode('932')
    data=data.replace(marker,code)
    for before,after in (
        (b'player = chara;',b'player = chara;\r\nmember_dummy[4] = chara;'),
        ('set_txtchg( "%100A", $chr["主人公"].family_name );'.encode('932'),
         b'set_txtchg( "%100A", player );'),
        (b'" swimmer" + "  " + chara;',b'" swimmer" + "  " + member_dummy[eisya];'),
        (b'member_dummy[ 0 ] + ", "',br'member_dummy[ 0 ] + ",\n"'),
    ):
        assert data.count(before)==1,before
        data=data.replace(before,after)
    # Only whole comment lines. The event also contains inline comments.
    return re.sub(rb'(?m)^[ \t]*#[^\r\n]*\r?\n',b'',data)

def presentation(name,data):
    # Build the full name in a local variable. For the trip initialize it
    # before the branch to the two different tours.
    if name=='GY004.AQA':
        data=relay(data)
        call=b'set_txtchg( "%004A", $chr[ chara ].name );'
        expr=b'$chr[ chara ].name'
    elif name=='GY008.AQA':
        expr='$chr["主人公"].name'.encode('932')
        call=b'set_txtchg( "%003A", '+expr+b' );'
    elif name=='GY013.AQA':
        call=b'set_txtchg("%001F", chara );'
        expr=b'chara'
    else:
        return data
    assert data.count(call)==(2 if name=='GY008.AQA' else 1)
    assert b'gyname' not in data
    code=b'gyname = '+expr+b';\r\n'
    for row in load(WORK/'glossary/characters.json'):
        code+=f'if( gyname == "{row["jp"]}" ){{ gyname = "{row["en"]}"; }}\r\n'.encode('932')
    edited=call.replace(expr,b'gyname')
    data=data.replace(call,edited)
    marker=b'caption("Kumamoto School Trip");' if name=='GY008.AQA' else edited
    assert data.count(marker)==1
    data=data.replace(marker,code+marker)
    return b''.join(l.lstrip(b' \t') for l in data.splitlines(True)
                    if l.strip() and not l.lstrip().startswith(b'#'))

def roster():
    return 'Higashihara, M. Shibamura,\nE. Shibamura, H. Makihara, Y. Makihara'

def sample(key,s):
    if key.startswith('13166:'):
        values={'001A':'2','001B':'5','001D':'9','001E':'1000','001F':'Masatoshi Fukazawa'}
    elif key.startswith('13168:'):
        values={'100A':'M. Shibamura','004A':'Masatoshi Fukazawa','005A':'M. Shibamura Platoon',
                '006A':'Higashihara Platoon','007A':'almost zero.','008A':'Higashihara Platoon',
                '009A':'almost zero.','010A':'Higashihara Platoon','011A':'almost zero.'}
        off=int(key[6:],16)
        if off==0x1213:values['010A']='second'
        if 0x1251<=off<=0x1300 or off==0x13b7:
            values.update({'005A':'second','007A':'9999'})
    else:
        values={'003A':'Masatoshi Fukazawa'}
    return re.sub(r'%(\d{3}[A-Z])',lambda m:values[m[1]],s).replace('Higashihara Platoon','M. Shibamura Platoon')
