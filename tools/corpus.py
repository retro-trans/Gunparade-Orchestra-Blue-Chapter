"""SCPS-15110 text inventory. Archive keys are table ordinals, never filenames."""
from gpo import *
import re, collections

JAP = re.compile(r'[\u3000-\u30ff\u3400-\u9fff\uff01-\uff9f\u2026\u25a0-\u26ff]')
BASE = {'ee':0x270000, 'free':0xc3000, 'btl':0xcc000}
EXE = dict(zip(BASE, MAIN))
def sections(data):
    n, = struct.unpack_from('<I',data)
    if not 0 < n <= 4096 or n*4+4 >= len(data): return []
    offsets = struct.unpack_from('<%dI'%n,data,4)
    if offsets[0] != n*4+4 or offsets[-1]>=len(data) or sorted(offsets)!=list(offsets): return []
    return list(zip(offsets, offsets[1:]+(len(data),)))

def scan(key,name,data):
    if key.isdigit() and 3182<=int(key)<=3258:
        import battle_text
        yield from battle_text.scan(int(key),name,data)
        return
    if key=='13317':
        import staffroll
        assert name==staffroll.FILE
        yield from staffroll.scan(data)
        return
    def row(p,s,kind,part=0,**extra):
        v=s.encode('932')
        assert data[p:p+len(v)]==v,(key,p)
        return dict(id=f'{key}:{p:06x}',file=name,kind=kind,part=part,jp=s,**extra)
    if key=='11916':
        assert len(data)%20==0
        for p in range(0,len(data),20):
            s=data[p:p+20].split(b'\0')[0].decode('932')
            if s:yield row(p,s,'address')
        return
    packed=name.endswith('.BIN') and name.startswith(('SC','CS')) and key.isdigit() and int(key)<11903
    parts=sections(data) if packed else []
    if parts or name.endswith(('.TXT','.DBX','.AQA','.FILTER','.PT','.TBL')):
        dialogue=name.endswith(('TXT.BIN','.TXT'))
        cinema=name.endswith('.TXT') and int(key)>=13222
        for ix,(a,b) in enumerate(parts or [(0,len(data))]):
            voice=event=''
            for line in re.finditer(rb'[^\0\r\n]+',data[a:b]):
                s=line[0].decode('932','surrogateescape')
                t=s.strip(' \t')
                if t.startswith('/*'):
                    # The indented comment inside Saito's farewell is discarded speech.
                    if key=='11768' and ix==0 and event=='072:' and voice=='斎藤　奈津子' and s.startswith('\t/*'):
                        continue
                    # CS150 event 036 includes a discarded line after the Count's role.
                    if key=='11878' and ix==1 and event=='036:' and voice=='伯爵：':
                        continue
                    # CS118 uses mess in the compiled script for the bed narration.
                    if key=='11846' and t[2:].strip().startswith('<'):continue
                    if len(t)<38: voice=t[2:].strip()
                    continue
                if not t or t.startswith(('#',';','//')):continue
                if re.fullmatch(r'[0-9]+:',t):event=t;voice=''
                if not JAP.search(t):continue
                if dialogue:
                    if cinema:
                        t=t.split(';',1)[0].rstrip(' \t')
                        if not JAP.search(t):continue
                        tag='command' if re.match(r'(:|♪|[A-Za-z_]+[ \t]+\[|bustup |goto |destiny )',t) else 'cinematic'
                    # Verified speaker annotations and the unnumbered proposal heading.
                    # Keep each header verbatim even when earlier text moves it.
                    elif (key,t) in {('11099','1,男'),('11848','0,共通'),
                                     ('11866','222,、'),('11990','320,。'),
                                     ('12350','/石塚：'),('12691','○プロポーズ')}:tag='command'
                    else:tag='dialogue'
                    fields=[(s.index(t),t,tag)]
                else:
                    fields=[]
                    for m in re.finditer(r'"([^"]*)"|#.*$',s):
                        if m[1] is not None: fields.append((m.start(1),m[1],'quoted'))
                    if not fields:
                        v=t.split('#',1)[0].rstrip(' \t')
                        m=re.match(r'^[a-zA-Z_][\w.]*[ \t]+(.+)',v)
                        v=m[1] if m else v
                        fields=[(s.index(v),v,'field')]
                for start,v,kind in fields:
                    if not JAP.search(v) or re.search('[\udc80-\udcff]',v):continue
                    p=a+line.start()+len(s[:start].encode('932','surrogateescape'))
                    if data[p:p+len(v.encode('932'))]!=v.encode('932'):continue
                    ctx=dict(event=event,cue=voice.encode('utf8','replace').decode()) if kind=='dialogue' else {}
                    yield row(p,v,kind,ix,**ctx)
        return
    # NUL strings are candidates only. Keep unaligned data in a separate review class.
    base=BASE.get(key,0)
    for m in re.finditer(rb'[^\0]{1,4096}\0',data[base:]):
        p=base+m.start()
        v=m[0][:-1]
        try:s=v.decode('932')
        except UnicodeError:continue
        if not JAP.search(s) or re.search(r'[\x01-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ue000-\uf8ff]',s):continue
        if v!=s.encode('932'):continue
        typ='native' if key in BASE and p%4==0 else 'candidate'
        if not re.search('[ぁ-ヿ一-龠]',s):typ='symbols'
        yield row(p,s,typ)
def inventory(f):
    for k,n in EXE.items():yield k,n,readat(f,*MAIN[n])
    for x in archive(f):
        if x.name.endswith(('.AQA','.AQT','.TXT','.DBX','.FILTER','.PT','.TBL','.BIN')) and x.id not in (10853,10854,10855,10856,13220):
            yield f'{x.id:05}',x.name,unpack(readat(f,DATA+x.offset,x.stored),x)
def extract(image,write=False):
    total=collections.Counter()
    records=[]
    report={}
    with image.open('rb') as f:
        for key,name,data in inventory(f):
            group=list(scan(key,name,data))
            counts=collections.Counter(r['kind'] for r in group)
            report[key]=dict(file=name,counts=counts,sha256=hashlib.sha256(data).hexdigest())
            total.update(counts)
            records.extend(group)
    assert len(records)==len(set(r['id'] for r in records))
    print(len(records),'rows,',len(set(r['jp'] for r in records)),'unique',total)
    for r in records[::max(1,len(records)//8)]:print(r['id'],r['file'],ascii(r['jp'][:30]))
    if write:
        dump(SRC/'rows.json',records)
        dump(SRC/'inventory.json',report)
    return records,report
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true')
    extract(original(),parser.parse_args().write)

