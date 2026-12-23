"""Display-only changes for the restaurant and Sunday outing functions."""
import hashlib
from cs_lunch import value, roster
from gpo import load, WORK

SHA={
    10:'a49174839dad8a6c08f1e7397a20cf9408193362decac2ffd8857b69f322d2ab',
    78:'bdaefdbdaa674d59cebcf39a3fd2d4eee15c5ae26006837ce22630b0f6633fd0',
    79:'41c609a27814eccf6368c1f8ad0dfa699106220ece833b2e10f238a5cb1702f0',
}
FIELDS={10:(*range(59,64),341,343,345,349),78:(*range(16,25),*range(26,31),663,929,943,964),
        79:(*range(12,21),43,49,1021,1287,1301,1322)}
START='11906:022af9'
COUNT=sum(map(len,FIELDS.values()))


def labels():
    # Short, unambiguous cast labels even for both members of a family.
    pairs=[(r['game_name'].encode('932'),r['en'].split()[0].encode('ascii'))
           for r in load(WORK/'glossary/characters.json')]
    assert len(pairs)==len(set(x for x,_ in pairs))==len(set(y for _,y in pairs))==69
    assert max(len(y) for _,y in pairs)<=10
    return pairs


def display(rows,offset,positions=None):
    # Four names per line. With nine guests the count follows the ninth
    # name on line three. Never store a display string in chara_table.
    def op(code,arg=0,data=b''):return (code,arg,data,0)
    def var(name):return op(0x77,0,name)
    def literal(n):return op(0x15a,0,value(rows,positions[n] if positions else n+offset))
    def number(n):return op(0x5b1a,0,str(n).encode())
    i,chk,chara,s=map(var,(b'i',b'chk',b'chara',b'chara_name'))
    expr,assign,add,eq=op(0x14,1),op(0x49b,2),op(0x149b,2),op(0x69b,2)
    one=op(8,1)
    append=[expr,assign,s,add,s]
    # The caller retains i=0, chara_name="" and the original while header.
    return [
        op(8,6),
        expr,assign,chara,op(0x77,1,b'chara_table'),expr,i,
        *roster(len(labels())),
        expr,assign,i,add,i,number(1),
        *append,chara,
        op(0x362a,2),expr,op(0xa9b,2),i,chk,one,
        op(0x362a,3),expr,op(0x249b,2),eq,i,number(4),eq,i,number(8),
        one,*append,op(0x15a,0,br',\n'),one,*append,literal(929),
        op(0x362a,3),expr,eq,chk,number(1),one,*append,literal(943),
        one,expr,assign,s,add,add,s,op(0x77,1,b'num_table'),expr,
        op(0x169b,2),chk,number(1),literal(964)]


def convert(j,source,b,changes,used):
    from cs_bytecode import parse
    assert hashlib.sha256(source).hexdigest()==SHA[j]
    rows=parse(source)
    nums={78:16,79:12}.get(j)
    for i in FIELDS[j]:
        op,arg,v,p=rows[i]
        assert (op,arg)==(0x15a,0) and not v.isascii()
        key=f'11906:{b+p:06x}'
        en=changes[key].encode('ascii')
        assert en and all(32<=c<=126 and c not in b'<>%\\' for c in en)
        if nums and nums<=i<nums+9:
            assert int(v.decode('932'))==int(en)==i-nums+1
            en=(b' (' if en==b'9' else br'\n(')+en
        if j==10 or i<100:assert len(en)<=19
        rows[i]=(op,arg,en,p)
        used.add(key)
    if j==10:return rows
    offset=0 if j==78 else 358
    code=33 if j==78 else 21
    assert value(rows,nums-1)==b'num_table' and value(rows,1004+offset)==b'mess'
    assert value(rows,929+offset)==b', ' and rows[691+offset][:2]==(8,5)
    out=[]
    index={}
    for i,(op,arg,v,p) in enumerate(rows):
        if i==3:arg+=2
        if i==code:
            pairs=labels()
            for col,name in enumerate((b'lunch_jp',b'lunch_en')):
                out.append((0x64,len(pairs),name,0))
                out.extend((0x15a,0,pair[col],0) for pair in pairs)
        if j==78 and i==35:
            assert (op,arg)==(8,49)
            arg+=1
        if j==78 and i==36:
            # Same call shape as CS023 instructions 24-31.
            out.extend([(0x69,2,b'set_txtchg',0),(0x16,1,b'',0),(0x15a,0,b'%180A',0),
                        (0x16,1,b'',0),(0x18,3,b'',0),(0x79,0,b'chr',0),
                        (0x15c,0,b'act',0),(0x79,0,b'name',0)])
        if i==691+offset:out.extend(display(rows,offset))
        if 691+offset<=i<1004+offset:continue
        index[i]=len(out)
        out.append((op,arg,index[v] if op&32768 else v,p))
    return out

