"""CS032 group lunch. Keep movement, inventory and portrait keys intact."""
import hashlib
import school
from gpo import WORK,load

SLOT=77
SHA='676153ac4e540fe3f4ca52edc7556e0bb24101230a3e3f26eabcd2da7b75bf8c'
START='11906:0525c3'
FIELDS=(655,717,742,767,792,817,842,853,888,899,911,916,928,941,958,971,
        1037,2088,2109,2121,2123,2125,2127,2159,2212,2214)
ITEMS=(1952,1971,1990,2009,2028,2047)


def value(rows,i):
    op,_,v,_=rows[i]
    return rows[v][2] if op&32768 else v


def names():
    return [(jp.encode('932'),en.encode('ascii')) for jp,en in school.surnames().items()]


def tables():
    pairs=names()
    for column,key in enumerate((b'lunch_jp',b'lunch_en')):
        yield (0x64,len(pairs),key,0)
        for pair in pairs:yield (0x15a,0,pair[column],0)


def roster(count=None):
    # Mirror the chara_table loop at 682. Only chara, the surname display
    # copy, is changed. The local array, actor and participant IDs survive.
    def op(code,arg=0,data=b''):return (code,arg,data,0)
    var=op(0x77,0,b'lunch_i')
    chara=op(0x77,0,b'chara')
    expr=op(0x14,1)
    assign=op(0x49b,2)
    return [
        expr,assign,var,op(0x5b1a,0,b'0'),
        op(0x3c2c,2),expr,op(0xa9b,2),var,op(0x5b1a,0,str(count or len(names())).encode()),
        op(8,2),
        op(0x362a,2),expr,op(0x69b,2),chara,op(0x77,1,b'lunch_jp'),expr,var,
        op(8,1),expr,assign,chara,op(0x77,1,b'lunch_en'),expr,var,
        expr,assign,var,op(0x149b,2),var,op(0x5b1a,0,b'1')]


def convert(source,rows,b,changes,used):
    assert hashlib.sha256(source).hexdigest()==SHA
    assert rows[2][2]==b'CS_032_001' and rows[4][:3]==(0x64,5,b'chara_table')
    assert rows[687][:2]==(8,4) and rows[861][2]==b'family_name'
    assert [value(rows,i) for i in (21,23,27,115,117,120,140,142,145)]==[
        b'set_txtchg',b'%180A',b'act',b'set_txtchg',b'%004E',b'chara',
        b'set_txtchg',b'%020A',b'chara']
    assert value(rows,995)==b'select4' and value(rows,2137)==b'pow_list'
    assert value(rows,2305)==b'select_str' and value(rows,2306)==b'del_item'
    out=[]
    index={}
    for i,(op,arg,v,p) in enumerate(rows):
        if i==3:
            assert (op,arg)==(3,3)
            arg+=2
        if i==18:out.extend(tables())
        if i==862:out.extend(roster())
        if i==881:
            # Inside the nonfinal-name branch only, use a line break
            # instead of a space after guest three. The description has
            # a separate line, so five participants need at most three.
            for code,count,item,addr in [*rows[868:872],(0x5b1a,0,b'3',0),
                    *rows[880:888],(0x15a,0,br',\n',0),rows[880]]:
                out.append((code,count,index[item] if code&32768 else item,addr))
        index[i]=len(out)
        if i==687:
            arg+=2
        if i in FIELDS:
            assert (op,arg)==(0x15a,0) and not v.isascii()
            key=f'11906:{b+p:06x}'
            en=changes[key].encode('ascii')
            assert en and all(32<=c<=126 and c not in b'<>%' for c in en)
            assert en.count(b'\\')==en.count(br'\n')==v.count(br'\n')
            if i==888:assert en==b', '
            if i in (899,911,916,2121,2125,2127,2212):assert len(en)<=19
            used.add(key)
            v=en
        elif op&32768:
            v=index[v]
        out.append((op,arg,v,p))
    return out


def verify(old,new):
    # Compare all old instructions by resolved value, including those
    # beyond both inserted ranges. Nothing outside the approved fields
    # should acquire English, except repeated references to those fields.
    size=len(list(tables()))
    delta=len(roster())
    assert len(new)==len(old)+size+delta+15
    def pos(i):return i+(size if i>=18 else 0)+(delta if i>=862 else 0)+(15 if i>=881 else 0)
    for i,(op,arg,v,_) in enumerate(old):
        j=pos(i)
        assert new[j][:2]==(op,arg+2 if i in (3,687) else arg)
        if op&32768:
            assert new[j][2]==pos(v)
        elif i not in FIELDS:
            assert new[j][2]==v
    # Read the arrays back and exercise the loop's lookup for every
    # surname and the branches that arrive already translated.
    total=len(names())
    a=18
    b=a+total+1
    for start,key in ((a,b'lunch_jp'),(b,b'lunch_en')):
        assert new[start][:3]==(0x64,total,key)
    pairs=[(value(new,a+t),value(new,b+t)) for t in range(1,total+1)]
    assert pairs==names() and new[pos(862)-22][2]==str(total).encode()
    def lookup(s):
        for jp,en in pairs:
            if s==jp:s=en
        return s
    for jp,en in pairs:assert lookup(jp)==en
    for i in FIELDS[1:8]:assert lookup(value(new,pos(i)))==value(new,pos(i))
    n=pos(880)+1
    assert value(new,n+3)==b'chk_num' and value(new,n+4)==b'3'
    assert value(new,n+13)==br',\n' and value(new,pos(888))==b', '
    widths=load(WORK/'ui/widths.json')['24']
    def fits(s):
        assert 0<len(s)<=46 and sum(widths[c-32] for c in s)<=544,s
    labels=[*(en for _,en in pairs),*(value(new,pos(i)) for i in FIELDS[1:8])]
    for name in labels:
        fits(3*(name+b', '))
    for i in FIELDS:
        for line in value(new,pos(i)).split(br'\n'):fits(line)
    for i in (899,911,916):fits(value(new,pos(i))+value(new,pos(1037)))
    # The internal cancel comparison follows its translated local label.
    assert value(new,pos(2292))==value(new,pos(2212))
    for i in (*ITEMS,1001,1085,1507,2326,4284):
        assert value(new,pos(i))==value(old,i)


def check_lookup(rows,lookup):
    items={r['jp']:r['en'] for r in load(WORK/'glossary/items.json')}
    for i in ITEMS:
        key=value(rows,i)
        assert lookup[key]==items[key.decode('932')].encode('ascii')
    assert lookup[value(rows,1001)]==b'Cafeteria'


def dining(files,edits):
    """Read the two native menu tables. Preserve all original string keys."""
    import re
    widths=load(WORK/'ui/widths.json')['24']
    glossary=load(WORK/'glossary/dining.json')
    result={}
    for i,row in enumerate(glossary):
        key,jp,en=row['id'],row['jp'],row['en']
        module,pos=key.split(':')
        assert files[module].startswith(jp.encode('932')+b'\0',int(pos,16))
        assert edits[module].pop(key)==en and jp not in result
        assert re.findall('[0-9]+',jp)==re.findall('[0-9]+',en)
        size=sum(widths[c-32] for c in en.encode('ascii'))
        if i<20 or module=='free':
            assert len(en)<=19 and size<=192
        else:
            assert len(en)<=46 and size<=544
        result[jp]=en
    assert len(result)==38
    return result

