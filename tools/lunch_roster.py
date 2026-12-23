"""Read and exercise the guest-list expression tree from the built ISO."""
import build
import cs_bytecode as cb
import cs_lunch as lunch
import school
from gpo import DATA, WORK, archive, load, readat, unpack


def tree(rows,group=False):
    # Only the restricted set of operators in the display loop.
    p=next(i for i in range(len(rows)) if rows[i][0]==0x3c2c and
           (lunch.value(rows,i+3),lunch.value(rows,i+4))==
           ((b'chk',b'i') if group else (b'chk_num',b'chk')))
    def parse():
        nonlocal p
        op,n,_,_=rows[p]
        op&=32767
        val=lunch.value(rows,p).decode('932')
        p+=1
        return op,val,[parse() for _ in range(n)]
    result=parse()
    if group:
        root=(8,'',[result,parse()])
        assert lunch.value(rows,p)==b'mess' and lunch.value(rows,p+3)==b'chara_name'
        return root
    assert rows[p][:2]==(0x362a,3) and lunch.value(rows,p+4)==b'part'
    return result


def run(root,ids,cast,tables,active=1):
    field='game_name' if 'num_table' in tables else 'jp'
    original=[cast[i][field] for i in ids]
    state=dict(chara_table=original.copy(),chk=len(ids),name_str='',chk_num=0,i=0,chara_name='',**tables)
    def evaluate(node):
        op,v,children=node
        def arg(i):return evaluate(children[i])
        if op==0x8:
            for child in children:evaluate(child)
        elif op==0x14:return arg(0)
        elif op==0x77:return state[v][arg(0)] if children else state[v]
        elif op==0x15a:return v
        elif op==0x5b1a:return int(v)
        elif op==0x49b:
            assert children[0][0]==0x77 and children[0][1] in ('chara','name_str','chk_num','lunch_i','i','chara_name')
            state[children[0][1]]=arg(1)
        elif op==0x169b:return arg(0)-arg(1)
        elif op==0x149b:return arg(0)+arg(1)
        elif op==0x69b:return arg(0)==arg(1)
        elif op==0xa9b:return arg(0)!=arg(1)
        elif op==0x209b:return arg(0) and arg(1)
        elif op==0x249b:return arg(0) or arg(1)
        elif op==0x18:
            assert children[0][1]=='chr'
            if children[2][1]=='entry':return active
            assert children[2][1]=='family_name'
            return state[children[1][1]].split('　')[0]
        elif op==0x362a:
            if arg(0):arg(1)
            elif len(children)==3:arg(2)
        elif op==0x3c2c:
            for _ in range(100):
                if not arg(0):break
                arg(1)
            else:raise AssertionError('Nonterminating roster loop')
        else:raise AssertionError(hex(op))
    evaluate(root)
    assert state['chara_table']==original
    if 'num_table' in tables:
        assert state['i']==len(ids)
        return state['chara_name']
    assert state['chk_num']==len(ids)
    return state['name_str']


def outing(data,j):
    assert j in (78,79,80)
    p,q=next((p,q) for n,p,q in cb.sections(11906,data) if n==j)
    rows=cb.parse(data[p:q])
    tables={lunch.value(rows,i).decode():[lunch.value(rows,k).decode('932')
            for k in range(i+1,i+n+1)] for i,(op,n,v,_) in enumerate(rows)
            if op==0x64 and v in (b'lunch_jp',b'lunch_en',b'num_table')}
    root=tree(rows,True)
    cast={r['id']:r for r in load(WORK/'glossary/characters.json')}
    widths=load(WORK/'ui/widths.json')['24']
    def width(s):return sum(widths[ord(c)-32] for c in s)
    labels={i:r['en'].split()[0] for i,r in cast.items()}
    single,plural=(' will join you at the restaurant.',' guests at the restaurant)') if j==78 else (
        ' agreed to meet you on Sunday.',' agreed to meet you on Sunday)') if j==79 else (
        ' will join you for karaoke.',' guests for karaoke)')
    def check(group):
        names=[labels[i] for i in group]
        n=len(group)
        s=run(root,group,cast,tables)
        expected=r',\n'.join(', '.join(names[i:i+4]) for i in range(0,n,4))
        expected+=single if n==1 else (' (' if n==9 else r'\n(')+str(n)+plural
        assert s==expected,(j,s,expected)
        lines=s.split(r'\n')
        assert len(lines)<=3 and all(0<len(x)<=46 and width(x)<=544 for x in lines),lines
        return s
    for person in cast:check([person])
    limit=5 if j==79 else 9
    for key in (len,width):
        group=sorted(labels,key=lambda i:key(labels[i]),reverse=True)
        for n in range(2,limit+1):
            check(group[1:n]+group[:1])
            sample=check(group[:n])
    print('Verified slot',j,'for',len(cast),'characters and 1 to',limit,'guests')
    return sample


def outing_iso(iso,j):
    x=archive(iso)[11906]
    return outing(unpack(readat(iso,DATA+x.offset,x.stored),x),j)


def verify(iso):
    x=archive(iso)[11906]
    data=unpack(readat(iso,DATA+x.offset,x.stored),x)
    p,q=next((p,q) for j,p,q in cb.sections(11906,data) if j==lunch.SLOT)
    rows=cb.parse(data[p:q])
    tables={lunch.value(rows,i).decode():[lunch.value(rows,j).decode('932')
            for j in range(i+1,i+n+1)] for i,(op,n,v,_) in enumerate(rows)
            if op==0x64 and v in (b'lunch_jp',b'lunch_en')}
    root=tree(rows)
    cast={r['id']:r for r in load(WORK/'glossary/characters.json')}
    names=school.surnames()
    short={'牧原　倖':'Y. Makihara','牧原　輝春':'H. Makihara','芝村　英吏':'E. Shibamura',
           '芝村　舞':'M. Shibamura','鈴木　真央':'M. Suzuki','鈴木　俊郎':'T. Suzuki'}
    for i,r in cast.items():
        for status in (0,1,2):
            expected=names[r['jp'].split('　')[0]]
            if status:expected=short.get(r['jp'],expected)
            assert run(root,[i],cast,tables,status)==expected,(i,status)
    group=['芝村　英吏','芝村　舞','東原　希望','牧原　倖','牧原　輝春']
    guests=[next(i for i,r in cast.items() if r['jp']==name) for name in group]
    labels=['E. Shibamura','M. Shibamura','Higashihara','Y. Makihara','H. Makihara']
    for n in range(1,6):
        s=run(root,guests[:n],cast,tables)
        expected=', '.join(labels[:min(3,n)])
        if n>3:expected+=r',\n'+', '.join(labels[3:n])
        assert s==expected,(n,s)
    print('Verified CS032 roster for',len(cast),'characters, three entry states and 1-5 guests')
    return s


if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions required')
    with build.OUTPUT.open('rb') as iso:
        print(verify(iso))
        for j in (78,79):print(outing_iso(iso,j))

