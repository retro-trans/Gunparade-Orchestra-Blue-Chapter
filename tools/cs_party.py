"""CS136 and CS138. Translate karaoke displays while preserving the game's cast keys."""
import hashlib
import cs_dining
from cs_caller import check_tree
from cs_lunch import roster,value
from cs_pair import caller
from gpo import load,WORK

SHA={80:'d1c4accd66cd025fe00ad8ad482651444b5a13138e3852940b8d635f06a35b27',
     105:'30de61cd004e760a43898d08d11f65bb459ff7b3e4b6bf556243ddfe0894cdb0'}
START='11906:05d320'
KING=(1740,1744,1853,1859,1873,2087,2092,2097,*range(2101,2174,8),2309,2489,*range(2493,2548,6))
END=(3561,3707,3716,3727,3729,3735,3737)
FIELDS={
    80:(*range(29,47),619,885,899,920,1111,1115,1124,*range(1148,1193,11),1265,1457,1498,
        *KING,*END,3755,4144,4299,4301,4305,4311,4323,4329,4711,4717),
    105:(*range(38,56),62,66,68,74,76,107,247,249,255,263,301,314,316,318,360,362,
         568,570,578,588,598,608,781,1849,1853,1862,2003,*(i+722 for i in KING),*(i+718 for i in END))}
COUNT=sum(map(len,FIELDS.values()))


def cast_tables(group):
    pairs=cs_dining.labels()
    for col,name in enumerate((b'lunch_jp',b'lunch_en')):
        yield (0x64,len(pairs),name,0)
        for pair in pairs:yield (0x15a,0,pair[col],0)
    if group:
        yield (0x64,9,b'num_table',0)
        for i in range(1,10):
            yield (0x15a,0,(b' (' if i==9 else br'\n(')+str(i).encode(),0)


def pair_labels():
    # Display copies for the two simultaneous speakers.
    for side in (b'a',b'b'):
        temp=b'pair_'+side
        yield from [(0x14,1,b'',0),(0x49b,2,b'',0),(0x77,0,temp,0),(0x77,0,b'chara_'+side,0)]
        for op,n,s,p in roster(69):
            yield op,n,temp if s==b'chara' else s,p


def convert(j,source,b,changes,used):
    from cs_bytecode import parse
    assert hashlib.sha256(source).hexdigest()==SHA[j]
    rows=parse(source)
    group=j==80
    start,parent,pair=(47,49,3555) if group else (56,58,4273)
    widths=load(WORK/'ui/widths.json')['24']
    for i in FIELDS[j]:
        op,n,v,p=rows[i]
        assert (op,n)==(0x15a,0) and not v.isascii()
        k=f'11906:{b+p:06x}'
        en=changes[k].encode('ascii')
        assert en.count(b'\\')==en.count(br'\n')==v.count(br'\n')
        assert en.count(b':')==v.count(b':')
        for line in en.replace(b':',br'\n').split(br'\n'):
            assert line and all(32<=x<=126 and x not in b'<>%' for x in line)
            assert len(line)<=46 and sum(widths[x-32] for x in line)<=544
        rows[i]=(op,n,en,p)
        used.add(k)
    # Player branches of E/F and roulette C/D need real names, too.
    # Reuse the variable read from each corresponding NPC branch.
    subjects=(3606,3627,4000,4215) if group else (4324,4345)
    out=[]
    pos={}
    for i,(op,n,v,p) in enumerate(rows):
        if i==3:n+=2+group
        if i==start:out.extend(cast_tables(group))
        if i==parent:n+=7
        if i==parent+1:out.extend(caller())
        if i==pair:out.extend(pair_labels())
        if group and i==647:
            out.extend(cs_dining.display(rows,0,{929:885,943:899,964:920}))
        if group and 647<=i<960:continue
        pos[i]=len(out)
        if i in subjects:
            assert value(rows,i)==b'You' and rows[i+6][:2]==(0x14,1)
            out.append(rows[i+6])
            op,n,v,p=rows[i+7]
        if not group and i==118:
            op,v=0x15a,parse(source)[62][2]
        elif not group and i==154:
            v=pos[118]
        elif i in (pair+5,pair+7):
            op,v=0x77,b'pair_a' if i==pair+5 else b'pair_b'
        elif op&32768:
            if v not in pos:
                # Two literals formerly defined inside the guest-list display.
                assert group and v in (915,751)
                pos[v]=len(out)
                op,v=op&32767,value(rows,v)
            else:v=pos[v]
        out.append((op,n,v,p))
    verify(j,rows,out,pos)
    return out


def verify(j,old,new,pos):
    group=j==80
    parent,pair,k,e=(49,3555,0,0) if group else (58,4273,722,718)
    def at(i):return value(new,pos[i])
    check_tree(new,pos[parent]+1,pos[parent])
    check_tree(new,pos[pair],pos[parent])
    assert [value(new,pos[parent]+i) for i in (1,3,6,7,8)]==[b'set_txtchg',b'%103A',b'chr',b'act',b'name']
    for i,(op,n,v,_) in enumerate(old):
        if group and 647<=i<960:continue
        if i in (pair+5,pair+7,3606+e,3627+e):continue
        if group and i in (4000,4215):continue
        if not group and i in (118,154):continue
        op2,n2,_,_=new[pos[i]]
        assert op&32767==op2&32767 and n2==n+(2+group)*(i==3)+7*(i==parent)
        assert at(i)==value(old,i),i
    assert at(pair+5)==b'pair_a' and at(pair+6)==b' & ' and at(pair+7)==b'pair_b'
    for i in ((3606,3627,4000,4215) if group else (4324,4345)):
        assert at(i-2)==at(i+4) and value(new,pos[i]+1)==at(i+7)
    assert [at(i+k) for i in (1851,1871,1969,2572,2584)]==[b'%138H',b'%138B',b'%138G',b'%138C',b'%138D']
    assert [at(i+e) for i in (3604,3625)]==[b'%138E',b'%138F']
    assert [at(i+k) for i in (2093,2305,2485)]==[b'select3']*3
    assert at(3721+e)==b'shop_time_list2' and at(3733+e)==b'1000'
    widths=load(WORK/'ui/widths.json')['24']
    def short(s):
        assert 0<len(s)<=19 and sum(widths[x-32] for x in s)<=192,s
    for i in (*range(2101,2174,8),*range(2493,2548,6)):short(at(i+k))
    for i in (3727,3735):short(at(i+e))
    first=29 if group else 38
    assert [at(i) for i in range(first,first+18)]==[str(i).encode() for i in range(1,19)]
    genres=[b'Pop',b'Hip-Hop',b'Rock',b'Anime',b'Enka']
    assert [at(i+(0 if group else 738)) for i in range(1148,1193,11)]==genres
    assert at(1265+(0 if group else 738))==at(1429+(0 if group else 738))==b"King's Game"
    if group:
        assert at(168)==b'%004E' and at(193)==b'%020A' and at(196)==b'chara'
        assert at(3941)==b'%138B' and at(3944)==b'king_round'
        assert at(4317)==at(2535)==b'Sniff socks'
        assert at(1090)==value(old,1090) and at(1498)==b' Karaoke'
        for i in (1111,1265,1457,4305,4311,4317,4323,4329):short(at(i))
    else:
        assert at(118)==at(154) and not at(118).isascii()
        assert at(62)==at(564)==at(1017)==b'Karaoke'
        for i in (66,74,249,255,263,316,318,360,1849):short(at(i))
        for i in (568,1021):assert [at(i+10*z) for z in range(5)]==genres
        assert at(781)==at(1234)==at(2204)==b' Karaoke'
